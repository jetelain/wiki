# Demystifying AI Agents

Notes for a presentation explaining what an AI agent actually is, how its components fit together, and what happens under the hood.

---

## 1. An LLM is a message predictor

An LLM (Large Language Model) can be simplified as a function:

```text
f(conversation = list of messages) -> next message
```

- It predicts the most likely next message in a conversation — this is why running a model is called **inference**.
- **An LLM is stateless:** it has no built-in memory between calls. On every single call, the **entire conversation** must be sent to the LLM.
- **Non-determinism:** running the exact same conversation twice can produce slightly different paths or outputs.
- The **context** (context window) is the largest conversation the LLM can handle. It must fit both the entire conversation history and the newly predicted message.
- From the LLM's point of view, everything is text represented as **tokens**.
  - A token is a numeric ID specific to the model's tokenizer (the mapping between text and tokens varies by model family).
  - A typical token is roughly 3 to 4 characters.
  - Under the hood, the LLM predicts one **token** at a time until a special stop token marks the end of the message.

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
- This loop repeats until the LLM responds with a final message (no tool calls) that ends its turn.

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
- **Accessing large knowledge bases (Search / RAG):** an agent does not "know" your codebase or company wiki by magic — it simply calls search tools (`grep`, file search, or semantic/vector search) to pull relevant excerpts into the conversation.

### Security and validation

- **Security risks start with tools.** Because an LLM is probabilistic, it can make mistakes (wrong predictions) and request tool calls that wipe or exfiltrate data.
- **Prompt injection:** because everything is just text to the LLM, malicious instructions hidden inside a file, webpage, or email returned by a tool can hijack the agent's next tool call.
- Tool calls must be **strictly validated**, **carefully scoped**, and general-purpose shells/terminals must be **isolated** (sandboxed).
- **Human validation per tool call is impractical:** an agent can trigger more than 1 tool call per second. Instead, human validation should focus on reviewing the **final result** before applying changes permanently.

---

## 5. System prompt

The **system prompt** is the first message in the conversation, placed before the first user message.

- It gives the LLM a **persona** and general instructions on how to carry out its tasks.
- It typically contains the list of available **tools** and **skills**.
- **Context budget trade-off:** the more instructions, tools, and skills you include upfront in the system prompt, the more context is consumed before the conversation even starts — leaving less room for the actual task.

---

## 6. Skills

**Skills** solve the system-prompt bloat problem by loading instructions **on demand** instead of putting everything upfront.

- Skills are Markdown files that a model can load when needed to obtain detailed instructions or reference information on a specific topic.
- Technically, a skill is backed by a tool that loads the Markdown file from its name, for example:

```text
load_skill { "name": "project-management" }
```

- Usually, the system prompt only lists the names and short descriptions of available skills so the model knows what expertise it can load when relevant.

---

## 7. What an Agent actually is

An **AI agent** is not just an LLM; it is the combination of five pieces working together:

- **LLM**: the brain
- **Harness**: the host / orchestrator ("man in the middle")
- **Tool set**: the eyes, hands, and actuators
- **System prompt**: the persona, rules, and initial capabilities
- **Skills**: on-demand domain instructions

```mermaid
flowchart LR
    SP["System Prompt (persona + rules)"] --> Agent["AI Agent"]
    LLM["LLM (the brain)"] --> Agent
    Harness["Harness (host / loop)"] --> Agent
    Tools["Tool Set (eyes & hands)"] --> Agent
    Skills["Skills (Markdown guides)"] --> Agent
```

### Measuring performance: benchmarks and real-world usage

- Agent quality is measured using **benchmarks**: the agent starts from a defined initial situation and its final output is scored (usually by a deterministic check).
- Because the system is probabilistic and non-deterministic, changing any single piece (model, prompt, tool, or skill) can have a huge effect — or none at all.
- It is very hard to anticipate the impact of a change in advance. The only reliable method is to **re-run the benchmark** and check whether the results are better and/or faster.
- **Real-world usage metrics:** beyond benchmarks, it is essential to track actual usage — which tools and skills are called, error rates, completion time, and token consumption — to verify the system is genuinely efficient in practice.
- **Transcript analysis:** regularly reviewing conversation transcripts helps uncover concrete issues such as unclear wording in a skill, poor tool ergonomics, or repeated dead ends.
- **Data and codebase friction:** friction factors do not only live in the agent itself — they can also reside in the data it has to process (e.g., extremely large source files mixing multiple programming languages make the agent's work significantly harder). There is often substantial room for improvement in the manipulated data or code structure itself.

---

## 8. Specialized agents and sub-agents

Building a single "do-everything" agent equipped with every imaginable tool and skill is not viable:

- Its **system prompt** would consume far too much context before the user even types a message.
- Too many tools and competing instructions confuse the model.

Instead, we create **specialized agents** for distinct task categories (e.g., coding, code review, project management):

- Each agent gets a focused persona.
- Each agent receives only the **tools** and **skills** relevant to its role, keeping context lean and behavior reliable.

### Sub-agents (demystifying "multi-agent systems")

- A "multi-agent system" is often just a main agent calling a tool that launches **another harness loop** (a **sub-agent**) with its own system prompt, specialized tools, and a fresh context window.
- Once the sub-agent finishes its subtask, it returns only a concise summary to the main agent — preventing noisy intermediate steps and tool outputs from polluting the main conversation's context.

---

## 9. Typical harness features

- **Memory:** a tool allowing the agent to "take notes" and read them back later, either later in the same conversation or in future conversations (bridging the LLM's statelessness).
- **Context rot:** even before hitting the hard context window limit, reasoning quality degrades as noisy tool outputs and dead ends accumulate.
- **Context compaction:** when a conversation grows too large or approaches the context limit, older messages are summarized using the LLM.
  - The **system prompt** and the **initial user message** are always preserved.
  - Not everything is sent or kept verbatim: chains of thought and tool calls/results are usually truncated to reduce **prefill cost** and keep the context clean.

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

- **Agent loops cost much more than chat:** a 20-step agent task makes 20 LLM calls with a growing conversation (quadratic input token growth without caching), making KV/prompt caching critical for both latency and cost.
- **Prefix invalidation:** because caching matches from the *beginning* of the conversation, changing anything early (such as inserting a live timestamp into the system prompt, or rewriting history during compaction) breaks the prefix match and forces full re-ingestion.
- **Hardware gap:** depending on model size and hardware, ingesting **100k tokens** can take **several minutes (up to ~10 minutes)** on a consumer-grade GPU, compared to **seconds / under 1 minute** on an enterprise-grade GPU.
- That is why **compacting** a conversation that has been idle for a few hours is so important: once its KV cache has been evicted, a smaller, compacted conversation will answer much faster and consume far less GPU compute.

---

## 11. Workflows vs. Agents (when *not* to use an agent)

- Not every AI problem needs an autonomous agent loop.
- **Workflows:** if the steps are fixed and predictable, a classic deterministic program making targeted LLM calls is **faster, cheaper, safer, and more reliable**.
- **Agents:** reserve agent loops for open-ended tasks where the exact sequence of steps cannot be hardcoded in advance and must adapt to intermediate tool results.

---

## Advanced concepts

### 12. Temperature

- In Section 1, we noted that an LLM is non-deterministic — that is not strictly true.
- An LLM can behave like a **pure function** and consistently return the exact same output when **temperature = 0** (assuming identical runtime conditions).
- **Temperature** is the randomness factor applied during token selection.
- Setting `temperature = 0` forces the model to always pick the most probable next token, which can trap it in a **local optimum** far from the best overall answer it is capable of generating.
  - *Analogy:* to reach the highest summit of a mountain chain, you should not stop at the first peak where you can no longer climb higher — you may need to descend into a valley first to reach the true highest summit.
- In practice, reasoning and coding models can degrade or get stuck in repetition loops at `temperature = 0`, so agents typically use a low non-zero temperature (or the model's recommended default).

### 13. Distillation

- **Distillation** uses a very capable (frontier) model to generate "ideal conversations" in order to train a smaller model (from scratch or from an existing base model).
- Typical workflow: gather real cases (scraped from the Internet, or extracted from internal GitLab repositories and documentation), ask a frontier model to solve them, rework and curate the conversations (potentially using the frontier model itself to improve them), and run training.
- **Extremely costly:** requires huge volumes of data/conversations and massive amounts of GPU time.
- **Terms-of-service warning:** most frontier model providers explicitly prohibit using their outputs to train competing models — always double-check that this usage is allowed.

### 14. Fine-tuning and Reinforcement Training

- Similar in spirit to distillation, but at a **much smaller scale**, adjusting an existing model's weights so it behaves more reliably as expected:
  - **Supervised Fine-Tuning (SFT):** you hand-craft (or generate with a capable-enough model) a relatively small dataset of "ideal conversations" tailored to your own tooling and business cases so the model learns to imitate them.
  - **Reinforcement Training (RL):** you let the agent attempt tasks on its own, score the outcome with a deterministic verifier or benchmark (e.g., unit tests), and reinforce the trajectories that succeeded.
- **Realistic scope:** this will **not** make the model fully aware of all your internal knowledge, but it will significantly improve how reliably it uses your tools and procedures.
- **Relatively cheap:** requires a small dataset and only a few hours of GPU compute.

---

## VRAM Memory

### 15. The bottleneck

- Token generation (decode) computation is relatively simple; the real bottleneck is **memory bandwidth**.
- Speed depends not only on token count, but on **how many parameters of the model must be activated** (read across the memory bus) to predict each token.
- **Dense models:** all parameters are activated for every token, meaning every weight must travel across the memory bus.
  - Example: **Qwen3.8 27B** is a dense model, so all **27 billion** parameters must be activated per token.
- **Sparse / Mixture-of-Experts (MoE) models:** only a small fraction of parameters are activated per token.
  - Example: **DeepSeek-V4.1-Flash** has **763B** total parameters, but only **13B** active per token.
- As a result, a smaller model can actually be **slower** than a much larger MoE model if the smaller model is dense.

### 16. Hardware

In native **16-bit floating point (FP16 / BF16)**, each parameter requires **2 bytes** (`A27B` = **54 GB** read per token; `A13B` = **26 GB** read per token).

Theoretical bandwidth ceiling: `max t/s ≈ Bandwidth (GB/s) / (Active params × 2 bytes)` *(real-world decode typically reaches ~70–85% of this ceiling due to KV cache reads and overhead).*

| Hardware | Memory | Bandwidth | Max A27B (FP16) | Max A13B (FP16) |
|---|---|---:|---:|---:|
| Unified Memory (128-bit) | LPDDR5X | ~150 GB/s | ~3 t/s | ~6 t/s* |
| NVIDIA RTX 4080 (16 GB) | GDDR6X | ~717 GB/s | ~13 t/s* | ~28 t/s* |
| NVIDIA RTX 5090 (32 GB) | GDDR7 | ~1,792 GB/s | ~33 t/s* | ~69 t/s* |
| NVIDIA B300 (288 GB) | HBM3E | ~8,000 GB/s | ~148 t/s | ~308 t/s* |

- Higher-end unified memory scales linearly with bandwidth: **256-bit unified memory** (e.g., Ryzen AI Max+) reaches **~256 GB/s** (~5 t/s A27B / ~10 t/s A13B in FP16).
- `(*)` **Memory capacity constraint:** these numbers reflect bandwidth only (assuming the model fits in memory). In FP16, a 27B dense model needs **~54 GB** (exceeding 16–32 GB consumer GPUs without quantization), and a 763B MoE model like DeepSeek-V4.1-Flash needs **~1.5 TB** in FP16 (**~400 GB** even in 4-bit) — it will not fit in typical unified memory (usually ≤ 256 GB) or a single GPU, requiring a multi-GPU server or cluster.

### 17. Quantization

- Model weights can be **quantized** into a more compact numeric representation (fewer bytes per parameter), reducing both VRAM footprint and the amount of data read per token.
- **8-bit quantization (1 byte/param):** usually preserves near-full model quality while cutting memory usage in half and roughly **doubling (~2×)** token generation speed.
- **4-bit quantization (0.5 byte/param):** reduces quality slightly, but is often good enough in practice — cutting memory usage by 4 and enabling roughly **~4×** faster token generation (e.g., turning ~3 / ~13 / ~33 / ~148 t/s on A27B into ~11 / ~53 / ~133 / ~590 t/s theoretical max).
- **NVFP4 (NVIDIA Blackwell):** NVIDIA's hardware-accelerated 4-bit floating-point format (RTX 50xx, B200/B300) uses fine-grained block scaling to preserve higher quality and achieve faster 4-bit performance than generic Q4 quantization on other manufacturers' hardware.

Theoretical bandwidth-bound projections for **NVIDIA B300** (288 GB HBM3E, ~8,000 GB/s):

| Precision | Bytes / param | A27B (Weights / Max t/s) | A13B · 763B (Weights / Max t/s) |
|---|---:|---|---|
| **FP16** | 2 B | ~54 GB / ~148 t/s | ~1.5 TB* / ~308 t/s* |
| **Q8** | 1 B | ~27 GB / ~296 t/s | ~763 GB* / ~615 t/s* |
| **Q4** | 0.5 B | ~14 GB / ~590 t/s | ~382 GB* / ~1,230 t/s* |

- `(*)` Exceeds a single 288 GB B300 (763B requires ~6× B300 in FP16, ~3× in Q8, or ~2× in Q4, where multi-GPU tensor parallelism also multiplies aggregate bandwidth).
