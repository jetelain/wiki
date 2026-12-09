# Ollama Model Descriptions & Usage Recommendations

This document contains copy-paste ready descriptions for [ollama.com](https://ollama.com) for each published model family under `jetelain/*`, accompanied by hardware sizing, usage recommendations, and the zero-disk-overhead alias pattern.

---

## 🧭 Quick Hardware Sizing Matrix

| Hardware Tier | Usable VRAM / RAM | Recommended Model & Tag | Expected Throughput | Max Efficient Context |
|---|---|---|---|---|
| **Entry / Laptop (8 GB VRAM)** | 8 GB GPU + 32–64 GB RAM | `jetelain/Qwen3.5-4B:latest` (Q4 MTP)<br>`jetelain/Qwen3.5-4B:q6` (Q6 MTP)<br>`jetelain/Qwen3.6-35B-A3B:q4`<br>`jetelain/Qwen4-35B-A3B:q4`<br>`jetelain/Qwen3.6-35B-A3B:latest` (Q8) | ~112 t/s (4B Q4)<br>~43 t/s (4B Q6)<br>~35 t/s (3.6 35B q4)<br>~21–25 t/s (4 35B q4)<br>~23 t/s (3.6 35B Q8) | 78k (100% GPU)<br>128k (4B Q6 MTP)<br>160k–192k (3.6 q4)<br>112k (4 q4 ≥ 20 t/s)<br>112k (3.6 Q8) |
| **Midrange / Desktop (16 GB VRAM)** | 16 GB GPU + 64 GB RAM | `jetelain/Qwen3.6-35B-A3B:q4`<br>`jetelain/Qwen4-35B-A3B:q4`<br>`jetelain/Flint-1.1:q4` (Q4)<br>`jetelain/Qwen3.6-35B-A3B:latest` (Q8)<br>`jetelain/Qwen3.8-27B:i3`<br>`jetelain/Qwen3.5-9B:latest`<br>`jetelain/Inkling-2-Mini:q4` | ~90–100 t/s (3.6 q4)<br>Fast (hybrid offload)<br>~74–82 t/s (Flint 1.1 q4)<br>~58 t/s (3.6 Q8)<br>~40–77 t/s (27B i3)<br>~65 t/s (9B)<br>~43–54 t/s (Inkling Q4) | 160k (3.6 q4 / Q8)<br>160k+<br>160k (Flint 1.1 q4)<br>160k<br>48k (100% GPU)<br>160k+ (100% GPU)<br>16k (≥ 20 t/s) |
| **High-End Enthusiast (24 GB VRAM)** | 24 GB GPU (RTX 3090/4090) | `jetelain/Qwen3.6-35B-A3B:latest` (Q8)<br>`jetelain/Qwen4-35B-A3B:q4`<br>`jetelain/Flint-1.1:q4` (Q4)<br>`jetelain/Qwen3.8-27B:latest` (Q4)<br>`jetelain/Gemma-4-31B:latest`<br>`jetelain/Inkling-2-Mini:q4` | ~70–85 t/s<br>Fast (24.7 GB core)<br>Fast (23.4 GB weights)<br>~35–45 t/s<br>~40–50 t/s<br>Fast (full GPU) | 64k–128k<br>128k–256k<br>64k–128k<br>64k<br>64k<br>32k–64k+ |
| **Unified Memory Server / Mac (64–96 GB+)** | 56–88 GB VRAM (64–96 GB Unified) | `jetelain/Qwen3.6-35B-A3B:code` (Q8)<br>`jetelain/Qwen4-35B-A3B:q4` (64 GB+)<br>`jetelain/Qwen4-35B-A3B:q8` (96 GB+)<br>`jetelain/Flint-1.1:q8` (Q8)<br>`jetelain/Flint:q8` (Q8)<br>`jetelain/Qwen3.8-27B:latest` (Q4)<br>`jetelain/Gemma-4-26B-A4B:latest` (Q8) | ~70–74 t/s (3.6 Q8)<br>~41–48 t/s (4 q4)<br>~28–33 t/s (4 Q8)<br>~43–48 t/s (Flint 1.1 Q8 est.)<br>~43–48 t/s (Flint Q8)<br>~23–26 t/s (27B Q4)<br>~50 t/s (Gemma Q8) | **256k** (100% VRAM)<br>**256k** (100% VRAM)<br>**256k** (100% VRAM)<br>**256k** (100% VRAM)<br>**256k** (100% VRAM)<br>**256k** (100% VRAM)<br>128k+ |
| **High-Memory Unified Server / Mac (96–128 GB+)** | 88–120 GB VRAM (96–128 GB+ Unified) | `jetelain/Ornith-1.5-122b:latest` (Q4 MTP) | ~22–31 t/s (122B Q4) | **256k** (100% VRAM, `-np 1`) |

---

## 💡 The "Zero-Cost Alias" Tip

Instead of modifying environment variables or re-entering context flags on every CLI invocation, Ollama allows you to create **custom local aliases** via its `/api/create` endpoint.

### Why use aliases?
1. **Zero Disk Overhead**: Ollama reuses existing model layers via internal pointers. Creating an alias is instantaneous and consumes virtually 0 bytes of extra disk space.
2. **Hardware-Tailored Context Window (`num_ctx`)**: Lock in the maximum context size that fits your GPU VRAM (e.g. 78k on 8 GB laptops, 160k on 16 GB GPUs, 256k on 96 GB unified memory).
3. **Clean & Standard Model Names**: Drop the `jetelain/` namespace so frontend clients (Open WebUI, OpenCode, Cursor, Continue, Visual Studio) reference clean names like `Qwen3.6-35B-A3B-Code`.
4. **Task-Specific Presets**: Lock in temperature (e.g., 0.6 for coding, 1.0 for general chat) without needing to configure it in every client.

```bash
# General Syntax:
curl http://localhost:11434/api/create -d '{
  "model": "<CleanAliasName>",
  "from": "jetelain/<ModelName>:<Tag>",
  "parameters": {
    "num_ctx": <OptimalContextSize>
  }
}'
```

---

# 1. Family: `jetelain/Qwen3.6-35B-A3B`

### Ollama Model Card Description (`jetelain/Qwen3.6-35B-A3B`)

````markdown
# Qwen 3.6 35B A3B (Unsloth Dynamic & Speculative Decoding)

Advanced Mixture-of-Experts (MoE) model with **8 of 60 active experts (~3.2B active parameters)** from Alibaba Cloud, packaged with **Unsloth Dynamic Quantization**, native **Multi-Token Prediction (MTP / Speculative Decoding)**, and full **Multimodal Vision (`mmproj`)** support.

Optimized specifically for high-throughput coding, agentic workflows, and ultra-large context processing (up to 256k tokens).

## 🚀 Key Highlights

- **Unsloth Dynamic Quantization (UD)**: Selective precision keeps critical attention and gate layers at high precision for near-lossless output while compressing expert weights.
- **Native MTP Speculative Decoding (`draft_num_predict: 2`)**: Delivers an instant 1.3x–1.8x generation speedup with zero quality degradation.
- **Multimodal Vision Included**: Bundled with `mmproj-BF16` for high-resolution image analysis and OCR.
- **Extended Context Window**: Default configured at 64k or 128k, scalable up to the native **262,144** RoPE context limit.
- **GQA Efficiency**: Uses a 2-KV-head architecture consuming only ~22 KB of KV cache per token, enabling massive context on modest memory.

## 📦 Tags & Variants

| Tag | Quantization | Size | Default Context | Target Use Case |
|---|---|---|---|---|
| `latest` | UD-Q8_K_XL | 40 GB | 128k (`131072`) | Maximum general reasoning precision (temp 1.0) |
| `code` | UD-Q8_K_XL | 40 GB | 128k (`131072`) | High-precision coding and architecture tasks (temp 0.6) |
| `q4` | UD-Q4_K_XL | 22 GB | 128k (`131072`) | **Recommended Sweet Spot**: High quality + fast speed (~35 t/s on 8GB, ~90 t/s on 16GB) |
| `q4-code` | UD-Q4_K_XL | 22 GB | 128k (`131072`) | Coding sweet spot for OpenCode, Cline, Visual Studio |
| `i3` | UD-IQ3_S | 15.3 GB | 64k (`65536`) | Maximum raw throughput (~115 t/s on 16GB GPU), lower precision |
| `i3-code` | UD-IQ3_S | 15.3 GB | 64k (`65536`) | Ultra-high-speed draft/coding, lower precision |

## 💡 Usage Recommendations

### 1. Fast CLI Run
```bash
# Recommended sweet spot (quality + speed):
ollama run jetelain/Qwen3.6-35B-A3B:q4

# For highest precision coding tasks:
ollama run jetelain/Qwen3.6-35B-A3B:code

# For maximum speed on 16GB GPUs:
ollama run jetelain/Qwen3.6-35B-A3B:i3-code
```

### 2. Hardware Recommendations
- **8 GB VRAM (Laptops with 64GB RAM)**:
  - **Recommended Sweet Spot**: Use `:q4` (or `:q4-code`). Fixes `i3` quality/fidelity issues while sustaining **>30 tokens/s up to 128k context** and **23.5 tokens/s at 160k**.
  - **Maximum Quality**: Use `:latest` or `:code` (Q8). Sustains **≥ 20 tokens/s up to 112k context** and ~17 t/s at 160k with near-lossless FP16 reasoning.
  - **Maximum Speed**: Use `:i3` or `:i3-code` if raw throughput (~31–41 t/s) is prioritized over nuance.
- **16 GB VRAM (RTX 4080 / 4090 Mobile)**:
  - Use `:q4` for an ideal balance of quality and speed (**~85–100 tokens/s** up to 160k context).
  - Use `:latest` or `:code` (Q8) for maximum precision with 64GB host RAM (~58 tokens/s).
  - Use `:i3` or `:i3-code` for **100% full GPU offload** at **~115 tokens/s** up to 160k context.
- **Unified Memory (64–96 GB / Apple Silicon / AMD Strix Halo)**: Use `:latest` or `:code` (Q8). Runs 100% in VRAM at **~70–74 tokens/s** all the way to **256k context**.

### 3. 💡 Hardware Alias Tip (Zero Disk Overhead)
Create a clean local alias tailored to your GPU VRAM ceiling:

```bash
# On 8 GB Laptops with 64 GB RAM (160k context, q4 sweet spot at ~24-35 t/s):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.6-35B-A3B-Code",
  "from": "jetelain/Qwen3.6-35B-A3B:q4",
  "parameters": {
    "num_ctx": 163840
  }
}'

# On 16 GB Desktop GPUs (160k context, full GPU offload at ~115 t/s):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.6-35B-A3B-Code",
  "from": "jetelain/Qwen3.6-35B-A3B:i3-code",
  "parameters": {
    "num_ctx": 163840
  }
}'

# On 64-96 GB Unified Memory Servers (256k native max context at ~73 t/s):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.6-35B-A3B-Code",
  "from": "jetelain/Qwen3.6-35B-A3B:code",
  "parameters": {
    "num_ctx": 262144
  }
}'
```

### 4. OpenCode / Agent Integration
Recommended settings for `~/.config/opencode/opencode.json`:
```json
{
  "model": "ollama/Qwen3.6-35B-A3B-Code:latest",
  "limit": {
    "context": 262144,
    "output": 65536
  },
  "reasoning": true
}
```
````

---

# 2. Family: `jetelain/Qwen3.8-27B`

### Ollama Model Card Description (`jetelain/Qwen3.8-27B`)

````markdown
# Qwen 3.8 27B (Dense Flagship with Unsloth Dynamic & MTP)

Alibaba Qwen 3.8 27B dense foundation model with 65 transformer layers, packaged with **Unsloth Dynamic Quantization**, **Multi-Token Prediction (MTP / Speculative Decoding)**, and integrated **Multimodal Vision (`mmproj`)**.

Ideal for tasks requiring exhaustive knowledge depth, continuous dense attention, and structured logical deduction where MoE routing is not desired.

## 🚀 Key Highlights

- **Dense Flagship Architecture**: 65 layers with 4 KV heads and 5120 hidden dimension.
- **Unsloth Dynamic (UD)**: Significantly outperforms standard GGUF quantizations by preserving weight sensitivity across critical matrices.
- **MTP Speculative Decoding (`draft_num_predict: 2`)**: Up to 1.5x throughput acceleration on supported GPUs.
- **Multimodal Vision Included**: Bundled with `mmproj-BF16` for visual understanding.
- **Full Context Scalability**: Native support up to 256k tokens.

## 📦 Tags & Variants

| Tag | Quantization | Size | Default Context | Target Use Case |
|---|---|---|---|---|
| `latest` | UD-Q4_K_XL | 18.5 GB | 128k (`131072`) | Balanced quality & memory footprint |
| `q8` | UD-Q8_K_XL | 32 GB | 128k (`131072`) | Near-lossless 8-bit precision for high-VRAM systems |
| `i3` | UD-IQ3_S | 12.0 GB | 64k (`65536`) | Optimized to fit inside 16 GB VRAM GPUs |

## 💡 Usage Recommendations

### 1. Fast CLI Run
```bash
ollama run jetelain/Qwen3.8-27B
```

### 2. Hardware Recommendations
- **16 GB VRAM GPUs**: Use `:i3`. Achieves **100% GPU offload** up to 48k context at **~40 tokens/s**, or up to **~77 tokens/s** with MTP speculative decoding at 24k context.
- **24 GB VRAM (RTX 3090 / 4090)**: Use `:latest` (Q4). Fits entirely in VRAM for standard context lengths.
- **Unified Memory (64–96 GB / AMD Strix Halo / Apple Silicon)**: Use `:latest` (Q4) or `:q8`. Delivers a rock-solid **~23–26 tokens/s** across the entire **256k context window** (`34.7 GB` VRAM at 256k with `OLLAMA_NUM_PARALLEL=1`) without PCIe bandwidth drops.

### 3. 💡 Hardware Alias Tip (Zero Disk Overhead)
Lock in the exact context size suitable for your hardware without copying files:

```bash
# On 16 GB GPUs (48k context, 100% full GPU offload):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.8-27B",
  "from": "jetelain/Qwen3.8-27B:i3",
  "parameters": {
    "num_ctx": 49152
  }
}'

# On 64-96 GB Unified Memory Systems (256k context, 100% unified VRAM):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.8-27B",
  "from": "jetelain/Qwen3.8-27B",
  "parameters": {
    "num_ctx": 262144
  }
}'
```
````

---

# 3. Family: `jetelain/Qwen3.5-4B`

### Ollama Model Card Description (`jetelain/Qwen3.5-4B`)

````markdown
# Qwen 3.5 4B (Unsloth Dynamic Q4 & Q6 with MTP & Vision)

Ultra-fast, compact multimodal foundation model from Alibaba Cloud, packaged with **Unsloth Dynamic quantization (Q4_K_XL & Q6_K_XL)**, native **Multi-Token Prediction (`draft_num_predict: 2`)**, and **Multimodal Vision (`mmproj-BF16`)**.

Engineered for edge devices, laptops, fast agent reasoning loops, and real-time interactive chats.

## 🚀 Key Highlights

- **Blazing Speed**: Generates at **~112–115 tokens/s** on standard 8 GB mobile GPUs (Q4).
- **Massive Context in Small VRAM**: Maintains **100% full GPU offload up to 78k context** in Q4 within an 8 GB VRAM budget.
- **High-Precision Q6 Option**: Sustains **>22 tokens/s across the entire 128k context range** (~43 t/s at 64k) with superior code/reasoning fidelity.
- **Integrated Vision**: Process images, screenshots, diagrams, and OCR natively via `mmproj-BF16`.
- **MTP Speculative Decoding**: Preconfigured with `draft_num_predict: 2` (60%–96% draft acceptance rate).
- **Default 64k Context**: Ready out-of-the-box for large documents and multi-turn conversations.

## 📦 Tags

- `latest`: Unsloth Dynamic Q4_K_XL (~3.0 GB model + 675 MB mmproj), 64k default context. Maximum speed (~112 t/s) with 100% GPU offload up to 78k context.
- `q6`: Unsloth Dynamic Q6_K_XL with MTP (~4.26 GB model + 675 MB mmproj), 64k default context. Higher reasoning/coding precision, sustaining >22 t/s across the entire 128k context range (~43 t/s at 64k).

## 💡 Usage Recommendations

```bash
# Run interactive chat (Q4 speed champion)
ollama run jetelain/Qwen3.5-4B

# High precision Q6 chat
ollama run jetelain/Qwen3.5-4B:q6

# Multimodal prompt with an image
ollama run jetelain/Qwen3.5-4B "Describe this diagram: /path/to/diagram.png"
```

### Hardware Recommendations
- **Any 8 GB GPU (RTX 3060/3070/4060/4070)**:
  - `latest` (Q4 MTP): 100% full GPU offload up to 78k tokens at **>110 t/s**.
  - `q6` (Q6 MTP): High-precision reasoning, maintains **>22 t/s up to 128k context** (~43 t/s at 64k).
- **CPU / Apple Silicon M-series**: Runs effortlessly with minimal RAM consumption (< 5 GB).

### 💡 Hardware Alias Tip (Zero Disk Overhead)
Lock in hardware-tailored context for maximum performance on 8 GB GPUs:

```bash
# 78k context alias for maximum 100% GPU offload (Q4)
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.5-4B",
  "from": "jetelain/Qwen3.5-4B",
  "parameters": {
    "num_ctx": 79872
  }
}'

# 64k context alias for high-precision Q6
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.5-4B-Q6",
  "from": "jetelain/Qwen3.5-4B:q6",
  "parameters": {
    "num_ctx": 65536
  }
}'
```
````

---

# 4. Family: `jetelain/Qwen3.5-9B`

### Ollama Model Card Description (`jetelain/Qwen3.5-9B`)

````markdown
# Qwen 3.5 9B (Unsloth Dynamic Q4_K_XL with MTP & Vision)

High-performance compact foundation model balancing high intelligence with lightweight hardware requirements. Features **Unsloth Dynamic Q4_K_XL quantization**, **MTP Speculative Decoding**, and integrated **Multimodal Vision (`mmproj-BF16`)**.

The sweet spot for local reasoning, tool calling, document summarization, and vision-language tasks on consumer GPUs.

## 🚀 Key Highlights

- **Unsloth Dynamic Q4_K_XL**: Enhanced quantization maintaining critical matrix fidelity.
- **High Throughput**: Generates at **~60–70 tokens/s** on 16GB GPUs and up to 24k context on 8GB GPUs.
- **Extended Context**: Out-of-the-box 64k context window with native RoPE scalability up to 256k.
- **MTP Speculative Decoding**: Pre-tuned `draft_num_predict: 2` for faster generation.
- **Vision Multimodal**: Includes `mmproj-BF16` (921 MB) for visual perception.

## 📦 Tags

- `latest`: Unsloth Dynamic Q4_K_XL (~6.1 GB model + 921 MB mmproj), 64k default context.

## 💡 Usage Recommendations

```bash
ollama run jetelain/Qwen3.5-9B
```

### Hardware Recommendations
- **8 GB VRAM GPUs**: Full GPU offload up to 24k context (~60 t/s). Maintains responsive flow (>22 t/s) up to 88k context with hybrid memory.
- **16 GB VRAM GPUs**: 100% full GPU offload across 160k+ context at **~65 tokens/s**.
- **Unified Memory (32 GB+)**: Runs entirely in memory with vast context headroom.

### 💡 Hardware Alias Tip (Zero Disk Overhead)
Lock in the optimal context threshold for 8 GB or 16 GB GPUs:

```bash
# On 8 GB GPUs (88k context maintaining >22 t/s):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.5-9B",
  "from": "jetelain/Qwen3.5-9B",
  "parameters": {
    "num_ctx": 90112
  }
}'

# On 16 GB GPUs (160k context, full GPU offload):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.5-9B",
  "from": "jetelain/Qwen3.5-9B",
  "parameters": {
    "num_ctx": 163840
  }
}'
```
````

---

# 5. Family: `jetelain/Qwen3.6-27B`

### Ollama Model Card Description (`jetelain/Qwen3.6-27B`)

````markdown
# Qwen 3.6 27B (Dense with Unsloth Dynamic & Vision)

Alibaba Qwen 3.6 27B dense foundation model featuring **Unsloth Dynamic Q4_K_XL quantization**, **MTP Speculative Decoding**, and **Multimodal Vision (`mmproj-BF16`)**.

## 🚀 Key Highlights

- **Dense 27B Architecture**: Full-parameter attention for comprehensive reasoning and synthesis.
- **Unsloth Dynamic Precision**: Minimal perplexity loss compared to 16-bit baseline.
- **Speculative Acceleration**: Configured with `draft_num_predict: 2`.
- **Large Context**: 128k default context window (`num_ctx: 131072`).
- **Vision Support**: Multimodal input enabled via `mmproj-BF16`.

## 📦 Tags

- `latest`: Unsloth Dynamic Q4_K_XL (~18 GB), 128k default context.

## 💡 Usage Recommendations

```bash
ollama run jetelain/Qwen3.6-27B
```

### Hardware Recommendations
- **24 GB VRAM GPUs (RTX 3090 / RTX 4090)**: Optimal setup for full GPU offload.
- **Unified Memory (64 GB+)**: Excellent performance for large-context dense generation.

### 💡 Hardware Alias Tip (Zero Disk Overhead)
```bash
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.6-27B",
  "from": "jetelain/Qwen3.6-27B",
  "parameters": {
    "num_ctx": 131072
  }
}'
```
````

---

# 6. Family: `jetelain/Gemma-4-26B-A4B`

### Ollama Model Card Description (`jetelain/Gemma-4-26B-A4B`)

````markdown
# Gemma 4 26B A4B (Google MoE with Unsloth Dynamic Q8 & MTP Draft)

Google Gemma 4 Mixture-of-Experts (MoE) architecture with **~4B active parameters**, packaged with **Unsloth Dynamic Q8_K_XL quantization**, dedicated **MTP draft model (`mtp-gemma-4-26B-A4B-it.gguf`)**, and **Multimodal Vision (`mmproj-BF16`)**.

Delivers Google's state-of-the-art conversational fluency, instruction-following precision, and safety alignment with the speed of an MoE.

## 🚀 Key Highlights

- **Near-Lossless 8-bit Precision**: UD-Q8_K_XL ensures pristine model reasoning and math capability.
- **Dedicated Speculative Draft Model**: Features an explicit `DRAFT mtp-gemma-4-26B-A4B-it.gguf` pairing with `draft_num_predict: 2` for accelerated generation.
- **Gemma 4 Multimodal Template**: Formatted with Google's Gemma 4 parser and vision projection.
- **MoE Efficiency**: Only activates ~4B parameters per token for fast response times.

## 📦 Tags

- `latest`: UD-Q8_K_XL (~29 GB) + dedicated MTP draft module + mmproj-BF16.

## 💡 Usage Recommendations

```bash
ollama run jetelain/Gemma-4-26B-A4B
```

### Hardware Recommendations
- **32 GB+ VRAM / Unified Memory (Mac Studio, AMD Strix Halo 96GB)**: Best suited for holding the 29 GB Q8 weights completely in GPU memory.
- **Parameters**: Best used at `temperature: 1.0`, `top_k: 64`, `top_p: 0.95`.

### 💡 Hardware Alias Tip (Zero Disk Overhead)
```bash
curl http://localhost:11434/api/create -d '{
  "model": "Gemma-4-26B-A4B",
  "from": "jetelain/Gemma-4-26B-A4B",
  "parameters": {
    "num_ctx": 131072
  }
}'
```
````

---

# 7. Family: `jetelain/Gemma-4-31B`

### Ollama Model Card Description (`jetelain/Gemma-4-31B`)

````markdown
# Gemma 4 31B (Google Dense with Unsloth Dynamic Q4 & MTP Draft)

Google Gemma 4 31B dense foundation model packaged with **Unsloth Dynamic Q4_K_XL quantization**, dedicated **MTP draft model (`mtp-gemma-4-31B-it.gguf`)**, and **Multimodal Vision (`mmproj-BF16`)**.

The premier choice for dense Gemma 4 reasoning, code generation, creative writing, and multimodal analysis.

## 🚀 Key Highlights

- **Dense Google Gemma 4 Architecture**: Full dense attention across all 31B parameters.
- **Unsloth Dynamic Q4_K_XL**: Compact 20 GB footprint with superior quality retention over standard Q4.
- **Explicit Speculative Decoding**: Uses `DRAFT mtp-gemma-4-31B-it.gguf` with `draft_num_predict: 2` for increased tokens per second.
- **Multimodal Support**: Analyze images, figures, and charts via `mmproj-BF16`.

## 📦 Tags

- `latest`: UD-Q4_K_XL (~20 GB) + dedicated MTP draft module + mmproj-BF16.

## 💡 Usage Recommendations

```bash
ollama run jetelain/Gemma-4-31B
```

### Hardware Recommendations
- **24 GB VRAM GPUs (RTX 3090 / 4090)**: Fits comfortably in VRAM for fast, unthrottled generation.
- **Unified Memory (64 GB+)**: Flawless full offload with large context headroom.

### 💡 Hardware Alias Tip (Zero Disk Overhead)
```bash
curl http://localhost:11434/api/create -d '{
  "model": "Gemma-4-31B",
  "from": "jetelain/Gemma-4-31B",
  "parameters": {
    "num_ctx": 131072
  }
}'
```
````


---

# 8. Family: `jetelain/Flint`

### Ollama Model Card Description (`jetelain/Flint`)

````markdown
# Recursive Flint (Unsloth Dynamic Q4 & Q8)

Recursive Flint is a mixture-of-experts language model specifically designed for coding agents, featuring **39.8 billion total parameters and approximately 2.5 billion active per token (40B-A2.5B)**.

Engineered to investigate codebases, fix bugs, implement complex features, and write comprehensive tests with native support for reasoning, multi-turn tool use, and long-horizon agentic workflows.

## 🚀 Key Highlights

- **Sparse MoE Architecture (40B-A2.5B)**: 256 routed experts with 6 active per token plus an always-active shared expert, delivering 40B-class intelligence at 2.5B parameter inference speed and efficiency.
- **Unsloth Dynamic Quantization (UD)**: Selective precision keeps critical attention and routing layers at high precision for near-lossless output.
- **Hybrid Attention**: 35 sliding-window layers (513 tokens) with RoPE and 14 full-attention layers with learned attention sinks, optimized for both local code cache and global project comprehension.
- **Massive Context Support**: Native context length of up to **262,144** tokens.
- **Agent-First Native Parser & Renderer**: Fully integrated with Ollama's native `flint` renderer and parser for reasoning traces and structured tool calling.

## 📦 Tags & Variants

| Tag | Quantization | Size | Default Settings | Target Use Case |
|---|---|---|---|---|
| `latest` / `q4` | UD-Q4_K_XL | 23.3 GB | temp 1.0, top_k 20, top_p 0.95 | **Recommended Sweet Spot**: High quality + fast generation for coding agents |
| `q8` | Q8_0 | 39.4 GB | temp 1.0, top_k 20, top_p 0.95 | Maximum reasoning precision for complex architectures |

## 💡 Usage Recommendations

### 1. Fast CLI Run
```bash
# Recommended sweet spot (quality + speed):
ollama run jetelain/Flint:q4

# Maximum precision:
ollama run jetelain/Flint:q8
```

### 2. Hardware Recommendations
- **16 GB VRAM GPUs**: Offload with host RAM (~64 GB); ideal with `q4`.
- **24 GB VRAM GPUs (RTX 3090 / 4090)**: Fits the 23.3 GB `q4` model with generous context in VRAM.
- **Unified Memory (64–96 GB / Apple Silicon / AMD Strix Halo)**: Flawless full offload for `q4` and `q8` with ultra-large context up to 256k tokens.

### 3. 💡 Hardware Alias Tip (Zero Disk Overhead)

```bash
curl http://localhost:11434/api/create -d '{
  "model": "Flint",
  "from": "jetelain/Flint:q4",
  "parameters": {
    "num_ctx": 163840
  }
}'
```

```bash
curl http://localhost:11434/api/create -d '{
  "model": "Flint",
  "from": "jetelain/Flint:q8",
  "parameters": {
    "num_ctx": 262144
  }
}'
```
````

---

# 9. Family: `jetelain/Ornith-1.5-122b`

### Ollama Model Card Description (`jetelain/Ornith-1.5-122b`)

````markdown
# Ornith 1.5 122B (Unsloth Dynamic 3.0 Q4, MTP & Vision)

**Ornith-1.5-122B** from Ornith AI is a 122B-class Mixture-of-Experts foundation model featuring **124.6 billion total parameters (~10B active per token, 8 of 256 routed experts)** on a hybrid `qwen35moe` architecture, trained via end-to-end self-improvement for frontier coding, agentic workflows, and deep reasoning.

Packaged with **Unsloth Dynamic 3.0 Quantization (`UD-Q4_K_XL`)**, native **Multi-Token Prediction (`draft_num_predict: 3`)**, and **Multimodal Vision (`mmproj-BF16`)**.

## 🚀 Key Highlights

- **Sparse Hybrid MoE (124.6B total / ~10B active)**: 49 layers (36 SSM/recurrent + 12 full-attention + 1 MTP) with 8 of 256 experts active per token, delivering frontier coding and reasoning intelligence at ~10B active parameter inference speed.
- **Unsloth Dynamic 3.0 (`UD-Q4_K_XL`)**: 80.6 GB total footprint (79.7 GB across 3 split GGUF shards + 0.91 GB `mmproj-BF16`), retaining higher precision on critical attention and routing matrices over standard Q4.
- **Native MTP Speculative Decoding (`draft_num_predict: 3`)**: Integrated multi-token prediction head (36%–61% measured draft acceptance rate) boosting generation throughput up to ~31 t/s.
- **Compact Hybrid KV Cache**: 2-KV-head `qwen35moe` design uses only ~6.5 GiB of KV cache plus ~0.6 GiB recurrent state at the full **262,144** native context limit.
- **Vision & Embedded Chat Template**: Bundled with `mmproj-BF16` and uses the embedded GGUF Jinja chat template (`gguf_chat_template`) with native thinking traces, structured tool calling, and multimodal vision support.
- **Coding-Optimized Defaults**: Configured for precise coding and agentic workflows (`num_ctx: 131072`, `temperature: 0.6`, `top_p: 0.95`, `top_k: 20`, `min_p: 0`, `presence_penalty: 0`, `repeat_penalty: 1`).

## 📦 Tags & Variants

| Tag | Quantization | Size | Default Context | Target Use Case |
|---|---|---|---|---|
| `latest` | UD-Q4_K_XL | 80.6 GB | 128k (`131072`) | Frontier coding, reasoning & agentic workflows (temp 0.6, MTP draft=3, vision) |

## 💡 Usage Recommendations

### 1. Fast CLI Run
```bash
ollama run jetelain/Ornith-1.5-122b
```

For general non-coding chat, Unsloth recommends `temperature: 1.0` and `presence_penalty: 1.5`.

### 2. Hardware Recommendations
- **96 GB Unified Memory (AMD Strix Halo / Apple Silicon 96 GB)**: Configure at least **88 GB VRAM** (e.g., `options amdttm pages_limit=23068672` on Ubuntu/ROCm) and `OLLAMA_NUM_PARALLEL=1`. Runs **100% in unified GPU VRAM (50/50 layers)** up to **256k context** (`76.6 GB` at 48k → `82.0 GB` at 256k), delivering **~22–31 tokens/s** generation and **~66–76 tokens/s** prompt evaluation without CPU offload.
- **128 GB+ Unified Memory / Multi-GPU (96 GB+ VRAM)**: Fits comfortably 100% in VRAM up to 256k context with headroom for concurrent workloads.
- **64 GB Systems**: Not recommended — model weights alone exceed 75 GiB and will spill heavily to CPU RAM or swap.

### 3. 💡 Hardware Alias Tip (Zero Disk Overhead)
Create a clean local alias locked at the full 256k native context window without duplicating weights:

```bash
# On 96 GB+ Unified Memory Servers with >= 88 GB VRAM and OLLAMA_NUM_PARALLEL=1 (256k context at ~22-31 t/s):
curl http://localhost:11434/api/create -d '{
  "model": "Ornith-1.5-122b",
  "from": "jetelain/Ornith-1.5-122b",
  "parameters": {
    "num_ctx": 262144
  }
}'
```
````

---

# 10. Family: `jetelain/Inkling-2-Mini`

### Ollama Model Card Description (`jetelain/Inkling-2-Mini`)

````markdown
# Inkling 2 Mini (Looped Multimodal MoE with Unsloth Dynamic, DSpark & Vision)

**Inkling 2 Mini** from Thinking Machines Lab is a 26.2B-class autoregressive looped Mixture-of-Experts multimodal model (**~3.4B active base parameters, ~5.4B effective active per token** across 3 looped passes through its middle 12 layers = 48 layer applications, routing 8 of 128 experts per token).

Packaged with **Unsloth Dynamic Quantization (`UD-Q4_K_XL` & `UD-Q8_K_XL`)**, integrated **Multimodal Vision (`mmproj-BF16`)**, **DSpark speculative decoding (`dspark-Inkling-2-Mini-Q8_0.gguf`, `draft_num_predict: 4`)**, and Ollama's native `inkling2` renderer/parser for thinking traces, tool calling, and multimodal inputs.

## 🚀 Key Highlights

- **Looped MoE Architecture (26.2B total / ~5.4B effective active)**: 24 transformer layers where the middle 12 layers execute 3 times with shared weights, paired with hybrid local (1024-token SWA) and global attention.
- **Unsloth Dynamic Quantization (UD)**: `UD-Q4_K_XL` preserves 98.0% top-token agreement vs `UD-Q8_K_XL` (mean KLD 0.0107).
- **DSpark Speculative Decoding (`draft_num_predict: 4`)**: 3-layer DSpark block drafter (`block_size: 8`) achieving ~26–42% draft acceptance (mean acceptance length ~2.0–2.7).
- **Multimodal Vision Included**: Bundled with `mmproj-BF16` (642 MB) for text + image understanding.
- **Native 1M Context Support**: Supports up to `1,048,576` tokens (note: compute buffer scales with context length; 32 GB+ VRAM/unified memory is recommended for long contexts).

## 📦 Tags & Variants

| Tag | Quantization | Size | Default Settings | Target Use Case |
|---|---|---|---|---|
| `latest` / `q4` | UD-Q4_K_XL | 17.6 GB | temp 1.0, top_p 1.0, top_k 0, min_p 0, draft 4 | **Recommended Sweet Spot**: Fast generation (~43–54 t/s up to 16k on 16 GB VRAM) |
| `q8` | UD-Q8_K_XL | 22.9 GB | temp 1.0, top_p 1.0, top_k 0, min_p 0, draft 4 | Near-lossless 8-bit precision (~38 t/s up to 8k on 16 GB VRAM; ideal for 32 GB+ systems) |

## 💡 Usage Recommendations

### 1. Fast CLI Run
```bash
# Recommended sweet spot:
ollama run jetelain/Inkling-2-Mini

# Near-lossless Q8 precision:
ollama run jetelain/Inkling-2-Mini:q8
```

### 2. Hardware Recommendations
- **16 GB VRAM GPUs (RTX 4080 + 64 GB RAM)**:
  - Use `:q4` up to **16k context** (**42.7–53.7 t/s** generation, `49/49` layers offloaded). Beyond 16k (`20k–40k`), the `inkling2_loop` compute buffer expands to 8.8–10.8 GB, dropping speed to **~17.3–18.7 t/s** (and **9.4 t/s** at 48k).
  - Use `:q8` up to **8k context** (**37.8–38.3 t/s**; **19.1 t/s** at 16k).
- **24–32 GB+ VRAM / Unified Memory (RTX 3090/4090, Apple Silicon 32 GB+, AMD Strix Halo)**: Recommended for running `q4` or `q8` comfortably at 32k+ contexts without compute-buffer weight eviction.

### 3. 💡 Hardware Alias Tip (Zero Disk Overhead)

```bash
# On 16 GB VRAM GPUs (16k context sustaining ~42.7 t/s on Q4):
curl http://localhost:11434/api/create -d '{
  "model": "Inkling-2-Mini",
  "from": "jetelain/Inkling-2-Mini:q4",
  "parameters": {
    "num_ctx": 16384
  }
}'

# On 16 GB VRAM GPUs (8k context sustaining ~38.3 t/s on Q8):
curl http://localhost:11434/api/create -d '{
  "model": "Inkling-2-Mini-Q8",
  "from": "jetelain/Inkling-2-Mini:q8",
  "parameters": {
    "num_ctx": 8192
  }
}'
```
````

---

# 11. Family: `jetelain/Qwen4-35B-A3B`

### Ollama Model Card Description (`jetelain/Qwen4-35B-A3B`)

````markdown
# Qwen 4 35B A3B (Unsloth Dynamic, Engram, MTP & Vision)

Alibaba Qwen 4 Mixture-of-Experts (MoE) foundation model featuring **35B core parameters (~3B active per token, 8 routed + 1 shared out of 256 experts)**, a **20B per-layer n-gram embedding table (engram)**, and an embedded **2B Multi-Token Prediction (MTP)** head on a hybrid **Gated DeltaNet + Qwen Sparse Attention** architecture (40 layers, 2 KV heads, native **1M context**).

Packaged with **Unsloth Dynamic v3.1 Quantization (`UD-Q4_K_XL` & `UD-Q8_K_XL`)**, integrated **Multimodal Vision (`mmproj-BF16`)**, and Ollama's native `qwen4` renderer/parser for thinking traces, tool calling, and multimodal inputs.

## 🚀 Key Highlights

- **Hybrid Linear + Sparse Attention (40 Layers)**: 10 blocks of 3 Gated DeltaNet layers + 1 Qwen Sparse Attention layer (2 KV heads, head dim 256), minimizing KV cache growth all the way to **1,048,576** native context.
- **20B Per-Layer Engram Table**: Split into `-00002-of-00002.gguf` (`11.5 GB` `IQ4_NL` in Q4, `21.8 GB` `Q8_0` in Q8). By default Ollama keeps it resident in host RAM (`--load-mode none` on Windows/CUDA, `--load-mode dio` on Linux/ROCm); setting `use_mmap: true` enables `llama-server` lazy SSD reading (`--load-mode mmap` + `--lazy-mode auto` for tensors > 4 GiB) when RAM is tight.
- **Unsloth Dynamic v3.1 (`UD-Q4_K_XL` & `UD-Q8_K_XL`)**: `UD-Q4_K_XL` preserves 95.0% accuracy vs 95.3% BF16 across GSM8K/MATH-500/CRUXEval-O/MMLU-Pro and scores 1.000 on RULER up to 128K.
- **Native MTP Speculative Decoding (`draft_num_predict: 4`)**: Embedded MTP head (~24–40% draft acceptance) accelerating generation without a separate draft model.
- **Multimodal Vision Included**: Bundled with `mmproj-BF16` (`903 MB`) for image and visual-coding tasks.

## 📦 Tags & Variants

| Tag | Quantization | Total Size | Default Settings | Target Use Case |
|---|---|---|---|---|
| `latest` / `q4` | UD-Q4_K_XL | 37 GB (24.7 GB core + 11.5 GB IQ4_NL engram + 0.9 GB mmproj) | temp 1.0, top_p 0.95, top_k 20, draft 4 | **Recommended Sweet Spot**: ~21–25 t/s up to 112k on 8 GB laptops; ~41–48 t/s up to 256k on unified memory |
| `q8` | UD-Q8_K_XL | 63 GB (40.5 GB core + 21.8 GB Q8_0 engram + 0.9 GB mmproj) | temp 1.0, top_p 0.95, top_k 20, draft 4 | Near-lossless 8-bit precision (~28–33 t/s up to 256k in ~38.2 GB VRAM on unified memory) |

## 💡 Usage Recommendations

### 1. Fast CLI Run
```bash
# Recommended sweet spot (quality + speed):
ollama run jetelain/Qwen4-35B-A3B:q4

# Near-lossless Q8 precision:
ollama run jetelain/Qwen4-35B-A3B:q8
```

### 2. Hardware Recommendations
- **8 GB VRAM (Laptops with 32–64 GB RAM)**:
  - Use `:q4` up to **112k context** on 64 GB RAM (`20.8–24.7 t/s` generation, `~30.1–31.5 GB` Host RAM). Still runs at `14.9–15.1 t/s` at 128k–160k and `10.6 t/s` at 256k.
  - `:q8` also fits 64 GB RAM (`9.2–14.6 t/s` across 48k–256k, `~54.3–57.1 GB` Host RAM).
  - On **32 GB RAM** laptops (or tight 64 GB RAM with `:q8`), add `"use_mmap": true` in an alias to stream the engram lazily from NVMe SSD instead of locking it in RAM (default `--load-mode none` remains faster for CPU-offloaded layers when RAM is sufficient).
- **24 GB VRAM GPUs (RTX 3090 / 4090) + 32–64 GB RAM**: Core Q4 weights + KV cache fit comfortably in 24 GB VRAM while the 11.5 GB engram resides in host RAM (or streams from NVMe SSD with `"use_mmap": true` on 32 GB RAM).
- **Unified Memory (64 GB — Apple Silicon / AMD Strix Halo)**:
  - `:q4`: **Recommended for 64 GB** — 100% GPU offload (`42/42` layers) at **~40.5–47.6 t/s** generation (`~118–161 t/s` prompt) all the way to **256k context** (`~25.3 GB` VRAM + `~10.7 GiB` host engram ≈ `~36–37 GiB` total unified RAM).
  - `:q8` OOMs under Ollama's default `--load-mode dio` at 256k (`ROCm0` `~38.2 GB` + `ROCm_Host` `Q8_0` engram `~20.8 GiB` + KV/mmproj `~7+ GiB` ≈ **~66 GiB** physical RAM). If you want `:q8` on a 64 GB server, enable `"use_mmap": true` so the `20.8 GiB` engram stays file-backed (`CPU_Mapped`) on NVMe SSD with lazy reads (at the cost of NVMe latency on cold engram lookups).
- **Unified Memory (96 GB+ — Apple Silicon / AMD Strix Halo)**:
  - `:q4`: 100% GPU offload (`42/42` layers) at **~40.5–47.6 t/s** generation (`~118–161 t/s` prompt) all the way to **256k context** (`23.7–25.3 GB` VRAM).
  - `:q8`: 100% GPU offload (`42/42` layers) at **~27.8–32.9 t/s** generation (`~80–123 t/s` prompt) all the way to **256k context** (`37.9–38.5 GB` VRAM + `~20.8 GiB` host engram).

### 3. 💡 Hardware Alias Tip (Zero Disk Overhead)

```bash
# On 8 GB Laptops with 64 GB RAM (112k context sustaining >= 20 t/s on Q4):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen4-35B-A3B",
  "from": "jetelain/Qwen4-35B-A3B:q4",
  "parameters": {
    "num_ctx": 114688
  }
}'

# On 64 GB Unified Memory Servers (256k context at ~41-48 t/s on Q4):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen4-35B-A3B",
  "from": "jetelain/Qwen4-35B-A3B:q4",
  "parameters": {
    "num_ctx": 262144
  }
}'

# Optional: Low-RAM / 64 GB Unified Memory with Q8 + SSD Engram Offload (mmap lazy read):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen4-35B-A3B-Mmap",
  "from": "jetelain/Qwen4-35B-A3B:q8",
  "parameters": {
    "num_ctx": 262144,
    "use_mmap": true
  }
}'

# On 96 GB+ Unified Memory Servers (256k context at ~28-33 t/s on Q8):
curl http://localhost:11434/api/create -d '{
  "model": "Qwen4-35B-A3B",
  "from": "jetelain/Qwen4-35B-A3B:q8",
  "parameters": {
    "num_ctx": 262144
  }
}'
```
````

---

# 12. Family: `jetelain/Flint-1.1`

### Ollama Model Card Description (`jetelain/Flint-1.1`)

````markdown
# Recursive Flint 1.1 (Unsloth Dynamic 3.0 Q4 & Q8)

**Recursive Flint 1.1** is an updated release of Recursive’s Mixture-of-Experts language model for coding agents, featuring **39.8 billion total parameters and approximately 2.5 billion active per token (40B-A2.5B)** with a June 2026 knowledge cutoff.

Compared with Flint v1, Flint 1.1 delivers major gains in agentic coding, tool-calling reliability, cross-harness generalization, and 4-bit quantization robustness—scoring **64.5% on Terminal-Bench 2.1**, **91.5% on SWE-bench Pro v2**, **76.6% on SWE-bench Verified**, **66.8% on MCP-Atlas (filtered)**, **66.6% on WideSearch**, and **96.2% on IFEval**, while keeping unexecutable tool-call errors to **≤0.4%** across six coding-agent harnesses.

## 🚀 Key Highlights

- **Sparse MoE Architecture (40B-A2.5B)**: 49 layers (2 dense + 47 MoE), 256 routed experts with 6 selected per token plus an always-active shared expert, delivering 40B-class intelligence at ~2.5B active parameter speed.
- **Unsloth Dynamic 3.0 (`UD-Q4_K_XL` & `Q8_0`)**: Selective high-precision retention paired with Flint 1.1's improved 4-bit robustness (only a 1.2 pt average drop under 4-bit quantization across 6 coding harnesses, vs 3.4 pt on Flint v1).
- **Hybrid Attention**: 35 sliding-window layers (513 tokens) with RoPE and 14 full-attention layers with learned per-head attention sinks.
- **Massive Context Support**: Native context length of up to **262,144** tokens.
- **Agent-First Native Parser & Renderer**: Integrated with Ollama's native `flint` renderer and parser for reasoning traces and multi-turn tool calling.

## 📦 Tags & Variants

| Tag | Quantization | Size | Default Settings | Target Use Case |
|---|---|---|---|---|
| `latest` / `q4` | UD-Q4_K_XL | 23.4 GB | temp 1.0, top_k 20, top_p 0.95 | **Recommended Sweet Spot**: Fast generation (~74–82 t/s up to 160k on 16 GB GPU + 64 GB RAM) |
| `q8` | Q8_0 | 39.4 GB | temp 1.0, top_k 20, top_p 0.95 | Maximum reasoning precision (~50–53 t/s up to 160k on 16 GB GPU + 64 GB RAM) |

## 💡 Usage Recommendations

### 1. Fast CLI Run
```bash
# Recommended sweet spot (quality + speed):
ollama run jetelain/Flint-1.1:q4

# Maximum precision:
ollama run jetelain/Flint-1.1:q8
```

### 2. Hardware Recommendations
- **16 GB VRAM GPUs (RTX 4080 + 64 GB RAM)**:
  - Use `:q4` for **74.3–81.5 t/s** generation (`57.4–70.2 t/s` prompt eval) across 48k–160k context (`50/50` layers offloaded across ~11.2–13.0 GB VRAM and ~10.8–12.9 GB DDR5 RAM).
  - Use `:q8` for **50.0–52.6 t/s** generation (`51.4–57.9 t/s` prompt eval) across 48k–160k context (~11.3–13.0 GB VRAM and ~26.9–28.9 GB DDR5 RAM).
- **24 GB VRAM GPUs (RTX 3090 / 4090)**: Fits the 23.4 GB `:q4` weights with generous context in VRAM.
- **Unified Memory (64–96 GB / Apple Silicon / AMD Strix Halo)**: Flawless 100% GPU offload for both `:q4` and `:q8` all the way to **256k** native context.

### 3. 💡 Hardware Alias Tip (Zero Disk Overhead)

```bash
# On 16 GB Desktop GPUs with 64 GB RAM (160k context at ~74-82 t/s on Q4):
curl http://localhost:11434/api/create -d '{
  "model": "Flint-1.1",
  "from": "jetelain/Flint-1.1:q4",
  "parameters": {
    "num_ctx": 163840
  }
}'

# On 64-96 GB Unified Memory Servers (256k context, 100% unified VRAM on Q8):
curl http://localhost:11434/api/create -d '{
  "model": "Flint-1.1",
  "from": "jetelain/Flint-1.1:q8",
  "parameters": {
    "num_ctx": 262144
  }
}'
```
````
