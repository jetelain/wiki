# Demystifying AI Agents

Notes for a presentation explaining what an AI agent actually is, how its components fit together, and what happens under the hood.

---

## 1. An LLM is a message predictor

An LLM (Large Language Model) can be simplified as a function:

```text
f(conversation = list of messages) -> next message
```

- It predicts the most likely next message in a conversation — this is why running a model is called **inference**.
- The **context** (context window) is the largest conversation the LLM can handle. It must fit both the entire conversation history and the newly predicted message.
- From the LLM's point of view, everything is text represented as **tokens**.
  - A token is a numeric ID specific to the model's tokenizer (the mapping between text and tokens varies by model family).
  - A typical token is roughly 3 to 4 characters.
- Technically, on every single call, the **entire conversation** is sent to the LLM.

---

## 2. LLMs are trained with special formatting

Agentic LLMs are trained to structure each predicted message into up to three parts:

- A **chain of thought** (internal reasoning)
- A **message to the user**
- One or more **tool calls** formatted as JSON

Key properties:

- Every predicted message is appended to the conversation.
- Not every LLM can act as an agent: the model must be specifically trained for tool calling and structured reasoning.
- Each LLM family has its own internal formatting dialect. The inference host (such as **vLLM** or **Ollama**) translates between the model's native dialect and standard API protocols.

---

## 3. The harness (often mistakenly called "the agent")

The **harness** is a classic computer program that calls the LLM over a standard protocol and acts as the **host** of the conversation.

- It sends the conversation to the LLM.
- If the predicted message contains **tool calls**, the harness executes them, appends a new message containing the tool results to the conversation, and calls the LLM again.
- This loop repeats until the LLM responds with a final message that ends its turn.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Harness as "Harness (Host)"
    participant LLM as "LLM"
    participant Tool as "Tool"

    User->>Harness: "Initial request"
    loop "Until LLM finishes its turn"
        Harness->>LLM: "Send full conversation"
        LLM-->>Harness: "Predicted message (reasoning + tool call JSON)"
        Harness->>Tool: "Execute tool call"
        Tool-->>Harness: "Tool result (text)"
        Harness->>Harness: "Append tool result to conversation"
    end
    Harness->>LLM: "Send updated conversation"
    LLM-->>Harness: "Final message to user"
    Harness-->>User: "Display response"
```

---

## 4. The tools

Tools can be **built into** the harness or exposed by external applications through protocols such as **MCP (Model Context Protocol)**.

- Technically, a tool is anything that accepts **JSON** as input and returns **text** that is fed back to the LLM as an answer.
- Typical examples: `file_read` (sometimes `read`), `bash`, or any domain-specific operation.

### Security and validation

- **Security risks start with tools.** Because an LLM is probabilistic, it can make mistakes (wrong predictions) and request tool calls that wipe or exfiltrate data.
- Tool calls must be **strictly validated**, **carefully scoped**, and general-purpose shells/terminals must be **isolated** (sandboxed).
- **Human validation per tool call is impractical:** an agent can trigger more than 1 tool call per second. Instead, human validation should focus on reviewing the **final result** before applying changes permanently.

---

## 5. Skills

**Skills** are Markdown files that a model can load on demand to obtain detailed instructions or reference information on a specific topic.

- Technically, a skill is backed by a tool that loads the Markdown file from its name, for example:

```json
load_skill { "name": "project-management" }
```

- Usually, the model receives the list of available skills in its initial message so it knows what expertise it can load when needed.

---

## 6. System prompt

The **system prompt** is the first message in the conversation, placed before the first user message.

- It gives the LLM a **persona** and general instructions on how to carry out its tasks.
- It typically contains the list of available **tools** and **skills**.
- **Context budget trade-off:** the more instructions, tools, and skills you include in the system prompt, the more context is consumed upfront — leaving less room for the actual conversation.

---

## 7. What an Agent actually is

An **AI agent** is not just an LLM; it is the combination of five pieces working together:

- **LLM**: the brain
- **Harness**: the host / orchestrator ("man in the middle")
- **Tool set**: the eyes, hands, and actuators
- **Skills**: on-demand domain instructions
- **System prompt**: the persona, rules, and initial capabilities

```mermaid
flowchart LR
    SP["System Prompt (persona + rules)"] --> Agent["AI Agent"]
    LLM["LLM (the brain)"] --> Agent
    Harness["Harness (host / loop)"] --> Agent
    Tools["Tool Set (eyes & hands)"] --> Agent
    Skills["Skills (Markdown guides)"] --> Agent
```

### Measuring performance with benchmarks

- Agent quality is measured using **benchmarks**: the agent starts from a defined initial situation and its final output is scored (usually by a deterministic check).
- Because the system is probabilistic, changing any single piece (model, prompt, tool, or skill) can have a huge effect — or none at all.
- It is very hard to anticipate the impact of a change in advance. The only reliable method is to **re-run the benchmark** and check whether the results are better and/or faster.

---

## 8. Specialized agents

Building a single "do-everything" agent equipped with every imaginable tool and skill is not viable:

- Its **system prompt** would consume far too much context before the user even types a message.
- Too many tools and competing instructions confuse the model.

Instead, we create **specialized agents** for distinct task categories (e.g., coding, code review, project management):

- Each agent gets a focused persona.
- Each agent receives only the **tools** and **skills** relevant to its role, keeping context lean and behavior reliable.

---

## 9. Typical harness features

- **Memory:** a tool allowing the agent to "take notes" and read them back later, either later in the same conversation or in future conversations.
- **Context compaction:** when a conversation approaches the context window limit, older messages are summarized using the LLM.
  - The **system prompt** and the **initial user message** are always preserved.
  - Not everything is sent or kept verbatim: chains of thought and tool calls/results are usually truncated to reduce **prefill cost**.

---

## 10. What is the token cache (KV Cache)?

The "token cache" refers to the **KV Cache** (Key-Value Cache) inside the inference server.

- To predict the next message, a model would normally have to replay the entire conversation token by token to rebuild its internal KV state — which is slow and computationally expensive.
- To avoid this, part of **GPU memory** is reserved for one or more KV caches.
- When a request arrives, the model runner looks for an existing KV cache matching the longest prefix of the requested conversation, **ingests only the missing gap** (typically new tool results or a new user message), and then starts inference.

```mermaid
flowchart LR
    Req["Incoming Conversation"] --> Match["Find longest matching KV Cache prefix"]
    Match --> Gap["Ingest only the new gap (e.g. tool results / user reply)"]
    Gap --> Infer["Generate next message (inference)"]
```

### Why this matters in practice

- Ingesting **100k tokens** takes roughly **~10 minutes** on a consumer-grade GPU, compared to **less than 1 minute** on an enterprise-grade GPU.
- That is why **compacting** a conversation that has been idle for a few hours is so important: once its KV cache has been evicted, a smaller, compacted conversation will answer much faster and consume far less GPU compute.
