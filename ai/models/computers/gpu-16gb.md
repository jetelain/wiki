# Desktop

NVIDIA GeForce RTX 4080 16GB with Intel Core i7-14700KF (64GB RAM)

> System configured with `OLLAMA_KV_CACHE_TYPE=q8_0` and ~3 GB VRAM reserved for display and OS processes (~13 GB usable model VRAM budget).
> **Network Notice**: On this machine, Ollama runs on port **11435** (`OLLAMA_HOST=127.0.0.1:11435`), while port **11434** is reserved for [OllamaRouter](https://github.com/jetelain/OllamaRouter). Direct model management and alias creation must use port `11435`.

## Models installation

```bash
# Option A: Maximum Reasoning Precision (UD-Q8_K_XL - ~55 tokens/s)
ollama pull jetelain/Qwen3.6-35B-A3B
ollama pull jetelain/Qwen3.6-35B-A3B:code

# Option B: Maximum Generation Speed (UD-Q4_K_XL - ~90 tokens/s)
ollama pull jetelain/Qwen3.6-35B-A3B:q4
ollama pull jetelain/Qwen3.6-35B-A3B:q4-code

# Option C: Recommended Low VRAM Agentic Model (Flint 1.1 / Flint 40B-A2.5B)
# - Flint 1.1 UD-Q4_K_XL: Balanced speed (~74-82 tokens/s, 11-13 GB VRAM / 11-13 GB RAM)
ollama pull jetelain/Flint-1.1:q4
# - Flint 1.1 Q8_0: Maximum coding quality (~50-53 tokens/s, 11-13 GB VRAM / 27-29 GB RAM)
ollama pull jetelain/Flint-1.1:q8
# - Legacy Flint v1 (UD-Q4_K_XL / Q8_0)
ollama pull jetelain/Flint:q4
ollama pull jetelain/Flint:q8

# Dense Model: Full GPU offload up to 48k context
ollama pull jetelain/Qwen3.8-27B:iq3

# Option D: Looped Multimodal MoE (Inkling 2 Mini 26.2B A5.4B)
# - UD-Q4_K_XL: ~43-54 tokens/s up to 16k context (~18 t/s at 20k-40k)
ollama pull jetelain/Inkling-2-Mini:q4
# - UD-Q8_K_XL: ~38 tokens/s up to 8k context (~15-19 t/s at 12k-40k)
ollama pull jetelain/Inkling-2-Mini:q8

# Option E: Qwen4 Sparse MoE + Engram (UD-Q4_K_XL - ~49-60 tokens/s up to 256k)
ollama pull jetelain/Qwen4-35B-A3B:q4
```

## Aliases with optimal context length

```bash
# 160k context: ultra-large context (Q8 achieves ~58 t/s; i3 achieves ~115 t/s; draft_num_predict=2)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Qwen3.6-35B-A3B",
  "from": "jetelain/Qwen3.6-35B-A3B",
  "parameters": {
    "num_ctx": 163840
  }
}'

# 160k context: coding tasks alias for OpenCode and Visual Studio
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Qwen3.6-35B-A3B-Code",
  "from": "jetelain/Qwen3.6-35B-A3B:code",
  "parameters": {
    "num_ctx": 163840
  }
}'

# 160k context: Flint 1.1 recommended low VRAM alias for coding agents (~74-82 t/s, 11-13 GB VRAM / 11-13 GB RAM)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Flint-1.1",
  "from": "jetelain/Flint-1.1:q4",
  "parameters": {
    "num_ctx": 163840
  }
}'

# 160k context: Flint 1.1 high precision coding alias (~50-53 t/s, 11-13 GB VRAM / 27-29 GB RAM)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Flint-1.1-Q8",
  "from": "jetelain/Flint-1.1:q8",
  "parameters": {
    "num_ctx": 163840
  }
}'

# 160k context: Flint recommended low VRAM alias for coding agents (~63 t/s, 11-13 GB VRAM / 11-13 GB RAM)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Flint",
  "from": "jetelain/Flint:q4",
  "parameters": {
    "num_ctx": 163840
  }
}'

# 160k context: Flint high precision coding alias (~45 t/s, 11-13 GB VRAM / 27-29 GB RAM)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Flint-Q8",
  "from": "jetelain/Flint:q8",
  "parameters": {
    "num_ctx": 163840
  }
}'

# 48k context: largest size maintaining 100% Full GPU offload (66/66 layers) at ~40 t/s (max context >= 20 t/s: 56k)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Qwen3.8-27B",
  "from": "jetelain/Qwen3.8-27B:iq3",
  "parameters": {
    "num_ctx": 49152
  }
}'

# 24k context: high-speed speculative decoding alias maintaining 100% Full GPU offload with MTP at ~77 t/s
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Qwen3.8-27B:mtp",
  "from": "jetelain/Qwen3.8-27B:iq3",
  "parameters": {
    "num_ctx": 24576,
    "draft_num_predict": 2
  }
}'

# 16k context: Inkling 2 Mini Q4 maximum context sustaining >= 20 t/s (~42.7 t/s, 49/49 layers offloaded)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Inkling-2-Mini",
  "from": "jetelain/Inkling-2-Mini:q4",
  "parameters": {
    "num_ctx": 16384
  }
}'

# 8k context: Inkling 2 Mini Q8 maximum context sustaining >= 20 t/s (~38.3 t/s, 49/49 layers offloaded)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Inkling-2-Mini-Q8",
  "from": "jetelain/Inkling-2-Mini:q8",
  "parameters": {
    "num_ctx": 8192
  }
}'

# 256k context: Qwen4-35B-A3B Q4 maximum context sustaining ~49-60 t/s (42/42 layers offloaded)
curl http://localhost:11435/api/create -H "Content-Type: application/json" -d '{
  "model": "Qwen4-35B-A3B",
  "from": "jetelain/Qwen4-35B-A3B:q4",
  "parameters": {
    "num_ctx": 262144
  }
}'
```

*Note: If you prefer maximum speed (~115 t/s) over Q8 precision (~58 t/s), change the `from` field in the Qwen3.6-35B-A3B aliases to `jetelain/Qwen3.6-35B-A3B:i3` and `jetelain/Qwen3.6-35B-A3B:i3-code`.*

## Benchmark results (Tokens / second)

*Measurements gathered using [`benchmark.py`](benchmark.md).*

```
Qwen 3.6 35B A3B (q4): [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k]
                       ~84 - 100 tokens/s (Prompt: 645 - 757 t/s, Draft Acc: 77-93%)
                       ▲ Partial Offload (22-25 CPU ovf) ▲ Tested up to 160k

Qwen 3.6 35B A3B (q8): [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k]
                       ~54 - 59 tokens/s (Prompt: 329 - 367 t/s, Draft Acc: 79-91%)
                       ▲ Partial Offload (31-33 CPU ovf) ▲ Recommended Alias: 160k (Highest Quality)

Flint (40B A2.5B q4):  [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k]
                       ~61 - 66 tokens/s (Prompt: 54 - 63 t/s, 50/50 layers)
                       ▲ Partial Offload (11-13 GB VRAM / 11-13 GB RAM) ▲ Recommended Low-VRAM: 160k

Flint (40B A2.5B q8):  [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k]
                       ~41 - 46 tokens/s (Prompt: 52 - 62 t/s, 50/50 layers)
                       ▲ Partial Offload (11-13 GB VRAM / 27-29 GB RAM) ▲ Maximum Precision Coding: 160k

Flint 1.1 (40B A2.5B q4): [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k]
                          ~74 - 82 tokens/s (Prompt: 57 - 70 t/s, 50/50 layers)
                          ▲ Partial Offload (11-13 GB VRAM / 11-13 GB RAM) ▲ Updated Recommended Low-VRAM: 160k

Flint 1.1 (40B A2.5B q8): [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k]
                          ~50 - 53 tokens/s (Prompt: 51 - 58 t/s, 50/50 layers)
                          ▲ Partial Offload (11-13 GB VRAM / 27-29 GB RAM) ▲ Updated Maximum Precision Coding: 160k

Qwen 3.8 27B (i3 No MTP): [24k ── 32k ── 48k] ──────────── 56k ───────────── 64k ──────── 72k ─── 80k
                          100% GPU (~40.0 - 40.4 t/s)    (23.1 t/s)        (14.7 t/s)   (18.7 t/s) (20.1 t/s)
                          ▲ Max 100% GPU: 48k            ▲ Max ≥ 20 t/s: 56k

Qwen 3.8 27B (i3 + MTP):  [16k ── 20k ── 24k] ──────────── 28k ──────── 32k ──────── 40k ──────── 48k
                          100% GPU (~71 - 77 t/s)        (52.8 t/s)     (46.0 t/s)   (34.6 t/s)   (27.4 t/s)
                          ▲ Max 100% GPU MTP: 24k                                                 ▲ Max ≥ 20 t/s: 48k

Inkling 2 Mini (q4):      [4k ── 8k ── 16k] ──────────── 20k ── 24k ── 32k ── 40k ──────── 48k
                          ~42.7 - 53.7 t/s               (~17.3 - 18.7 t/s)               (9.4 t/s, 25/49 GPU)
                          ▲ Max ≥ 20 t/s: 16k            ▲ Compute buffer jump (~8.8-10.8 GB)

Inkling 2 Mini (q8):      [4k ── 8k] ──────────── 12k ── 16k ── 24k ── 32k ── 40k ──────── 48k
                          ~37.8 - 38.3 t/s        (~15.1 - 19.1 t/s)                      (10.1 t/s, 7/49 GPU)
                          ▲ Max ≥ 20 t/s: 8k      ▲ Compute buffer jump (~8.0-10.2 GB)

Qwen 4 35B A3B (q4):      [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 256k]
                          ~49.1 - 59.5 tokens/s (Prompt: 60.3 - 70.1 t/s, 42/42 layers)
                          ▲ Partial Offload (8.6 - 12.2 GB VRAM / 22.3 - 26.7 GB RAM) ▲ Optimal Alias: 256k
```

---

### Detailed Measurement Data

#### 1. Qwen3.6-35B-A3B: Quantization & Context Sweep

Because Qwen3.6-35B-A3B is a Sparse Mixture-of-Experts (MoE) model activating only **~3.2B parameters per token**, memory transfers across the PCIe bus are minimal compared to dense models. Even when a large portion of the model is offloaded to DDR5 host memory, token generation remains exceptionally fast.

##### A. UD-IQ3_S (`jetelain/Qwen3.6-35B-A3B:i3`, 14.3 GB, MTP Draft=2)

| Context Size | GPU Offload | Host Memory (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | **42/42 layers (100% VRAM)** | 0 MiB | 15,810 MiB | 1,083.6 t/s | **118.5 t/s** | 91.4% |
| **64k (65536)** | **42/42 layers (100% GPU)** | 2,224 MiB | 15,820 MiB | 1,175.3 t/s | **122.0 t/s** | 86.1% |
| **80k (81920)** | **42/42 layers (100% GPU)** | 2,724 MiB | 15,806 MiB | 1,117.3 t/s | **117.1 t/s** | 92.8% |
| **96k (98304)** | **42/42 layers (100% GPU)** | 3,224 MiB | 15,806 MiB | 1,091.3 t/s | **111.6 t/s** | 87.5% |
| **112k (114688)**| **42/42 layers (100% GPU)** | 3,724 MiB | 15,810 MiB | 1,081.7 t/s | **113.1 t/s** | 92.8% |
| **128k (131072)**| **42/42 layers (100% GPU)** | 4,124 MiB | 15,814 MiB | 1,063.7 t/s | **109.4 t/s** | 82.4% |
| **160k (163840)**| **42/42 layers (100% GPU)** | 4,724 MiB | 15,724 MiB | 1,029.7 t/s | **114.9 t/s** | 95.6% |
| **192k (196608)**| **42/42 layers (100% GPU)** | 5,324 MiB | 15,789 MiB | 1,122.8 t/s | **111.0 t/s** | 91.4% |
| **256k (262144)**| **42/42 layers (100% GPU)** | 6,524 MiB | 15,820 MiB | 1,023.9 t/s | **98.5 t/s** | 83.8% |

##### B. UD-Q4_K_XL (21.3 GB, MTP Draft=2)

| Context Size | GPU Offload | CPU Overflow | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | ~10.5 GB in VRAM | 22 overflowing | 15,810 MiB | 757.0 t/s | **100.5 t/s** | 87.5% |
| **64k (65536)** | ~10.5 GB in VRAM | 23 overflowing | 15,814 MiB | 701.2 t/s | **93.4 t/s** | 82.4% |
| **80k (81920)** | ~10.5 GB in VRAM | 23 overflowing | 15,814 MiB | 694.1 t/s | **87.2 t/s** | 76.9% |
| **96k (98304)** | ~10.4 GB in VRAM | 24 overflowing | 15,810 MiB | 724.3 t/s | **91.7 t/s** | 90.0% |
| **112k (114688)**| ~10.4 GB in VRAM | 24 overflowing | 15,810 MiB | 668.0 t/s | **92.6 t/s** | 92.8% |
| **128k (131072)**| ~10.4 GB in VRAM | 25 overflowing | 15,814 MiB | 654.4 t/s | **91.1 t/s** | 90.0% |
| **160k (163840)**| ~10.3 GB in VRAM | 25 overflowing | 15,810 MiB | 645.2 t/s | **84.3 t/s** | 83.8% |

##### C. UD-Q8_K_XL (`jetelain/Qwen3.6-35B-A3B`, 36.4 GB, MTP Draft=2)

| Context Size | GPU Offload | CPU Overflow | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | ~10.0 GB in VRAM | 31 overflowing | 15,798 MiB | 333.1 t/s | **42.5 t/s** | 78.9% |
| **64k (65536)** | ~9.8 GB in VRAM | 32 overflowing | 15,810 MiB | 367.4 t/s | **59.4 t/s** | 91.4% |
| **80k (81920)** | ~9.8 GB in VRAM | 32 overflowing | 15,814 MiB | 363.0 t/s | **57.0 t/s** | 88.7% |
| **96k (98304)** | ~9.8 GB in VRAM | 32 overflowing | 15,810 MiB | 358.8 t/s | **54.7 t/s** | 80.3% |
| **112k (114688)**| ~9.7 GB in VRAM | 33 overflowing | 15,810 MiB | 329.1 t/s | **58.9 t/s** | 88.7% |
| **128k (131072)**| ~9.7 GB in VRAM | 33 overflowing | 15,810 MiB | 328.7 t/s | **54.6 t/s** | 81.3% |
| **160k (163840)**| ~9.6 GB in VRAM | 33 overflowing | 15,806 MiB | 355.6 t/s | **58.2 t/s** | 90.0% |

*Key finding: Both Q4 and Q8 effortlessly maintain high throughput (84 t/s and 58 t/s respectively) at 160k context, far exceeding the 20 t/s threshold. For maximum reasoning quality and accuracy, the official Q8 model (`jetelain/Qwen3.6-35B-A3B`) is the recommended default on this 64 GB system.*

#### 2. Qwen3.8-27B (UD-IQ3_S, No MTP vs MTP Draft=2)

**A. Standard Generation (`draft_num_predict: 0`)**

| Context Size | GPU Offload | CPU Offload | Peak VRAM | Prompt Eval Speed | Generation Speed |
|---|---|---|---|---|---|
| **24k (24576)** | **66/66 layers (100%)** | 0 layers | 14,663 MiB | 943.9 t/s | **40.4 t/s** |
| **32k (32768)** | **66/66 layers (100%)** | 0 layers | 14,975 MiB | 1,033.0 t/s | **40.3 t/s** |
| **48k (49152)** | **66/66 layers (100%)** | 0 layers | 15,599 MiB | 1,021.8 t/s | **40.0 t/s** |
| **56k (57344)** | 65/66 layers | 1 layer | 15,739 MiB | 858.1 t/s | **23.1 t/s** |
| **64k (65536)** | 63/66 layers | 3 layers | 15,785 MiB | 649.8 t/s | **14.7 t/s** |
| **72k (73728)** | 61/66 layers | 5 layers | 15,783 MiB | 765.4 t/s | **18.7 t/s** |
| **80k (81920)** | 58/66 layers | 8 layers | 15,649 MiB | 748.3 t/s | **20.1 t/s** |

**B. Speculative Decoding (`draft_num_predict: 2`)**

| Context Size | GPU Offload | CPU Offload | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **16k (16384)** | **66/66 layers (100%)** | 0 layers | 15,177 MiB | 998.1 t/s | **71.4 t/s** | 78.9% |
| **20k (20480)** | **66/66 layers (100%)** | 0 layers | 15,353 MiB | 1,005.6 t/s | **73.7 t/s** | 80.3% |
| **24k (24576)** | **66/66 layers (100%)** | 0 layers | 15,529 MiB | 1,017.4 t/s | **77.1 t/s** | 88.7% |
| **28k (28672)** | 64/66 layers | 2 layers | 15,451 MiB | 912.4 t/s | **52.8 t/s** | 84.9% |
| **32k (32768)** | 63/66 layers | 3 layers | 15,467 MiB | 885.3 t/s | **46.0 t/s** | 83.8% |
| **40k (40960)** | 61/66 layers | 5 layers | 15,521 MiB | 800.2 t/s | **34.6 t/s** | 80.0% |
| **48k (49152)** | 58/66 layers | 8 layers | 15,396 MiB | 695.9 t/s | **27.4 t/s** | 80.3% |

*Key finding: Because Qwen3.8-27B is a dense model, running even 1-3 layers on CPU creates a memory bus bottleneck that drops performance below 20 t/s at 64k context. However, with 100% GPU offload (at 48k context without MTP or 24k context with MTP), it achieves 40.0 t/s and 77.1 t/s respectively.*

#### 3. Flint 40B-A2.5B (UD-Q4_K_XL, 23.3 GB)

*Architecture: 49 layers (2 dense + 47 MoE), 256 experts with 6 active per token plus 1 shared expert (~2.5B active params).*

Flint is designed specifically for coding agents, featuring lightweight active parameter routing (~2.5B active parameters). On the RTX 4080 16GB desktop, it offloads all 50/50 layers with approximately 11.3–12.8 GB in GPU VRAM and 10.9–12.8 GB in DDR5 host RAM. It maintains a rock-solid **~61 to 66 tokens/s** generation throughput and ~54 to 63 t/s prompt evaluation throughput across the entire context window up to 160k.

| Context Size | GPU Offload | Host Memory (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | 54% GPU / 46% CPU (50/50 layers) | 10.88 GB | 12.82 GB | 63.4 t/s | **64.3 t/s** | N/A |
| **64k (65536)** | 53% GPU / 47% CPU (50/50 layers) | 11.07 GB | 12.68 GB | 53.7 t/s | **63.9 t/s** | N/A |
| **80k (81920)** | 52% GPU / 48% CPU (50/50 layers) | 11.37 GB | 12.40 GB | 57.6 t/s | **66.4 t/s** | N/A |
| **96k (98304)** | 52% GPU / 48% CPU (50/50 layers) | 11.55 GB | 12.27 GB | 59.2 t/s | **64.8 t/s** | N/A |
| **112k (114688)**| 50% GPU / 50% CPU (50/50 layers) | 11.85 GB | 12.03 GB | 58.6 t/s | **63.9 t/s** | N/A |
| **128k (131072)**| 49% GPU / 51% CPU (50/50 layers) | 12.18 GB | 11.81 GB | 60.6 t/s | **61.2 t/s** | N/A |
| **160k (163840)**| 47% GPU / 53% CPU (50/50 layers) | 12.79 GB | 11.28 GB | 54.8 t/s | **63.0 t/s** | N/A |

*Key finding: Flint (UD-Q4_K_XL) delivers remarkably uniform performance (~64 tokens/s) across all context sizes from 48k to 160k with zero degradation. With its high Terminal-Bench 2.1 coding score (54.9%) and low VRAM footprint, Flint is our new recommended model for low VRAM agentic workflows.*

#### 4. Flint 40B-A2.5B (Q8_0, 39.4 GB)

*Architecture: 49 layers (2 dense + 47 MoE), 256 experts with 6 active per token plus 1 shared expert (~2.5B active params).*

For users prioritizing maximum coding quality and reasoning accuracy, the 8-bit precision model (`jetelain/Flint:q8`) runs with all 50/50 layers offloaded across GPU VRAM (11.2–12.9 GB) and DDR5 host RAM (26.9–28.9 GB). Despite the 39.4 GB model size, the lightweight ~2.5B active parameter routing allows token generation to sustain **~41 to 46 tokens/s** and prompt ingestion of **~52 to 62 tokens/s** flat across all context sizes up to 160k.

| Context Size | GPU Offload | Host Memory (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | 32% GPU / 68% CPU (50/50 layers) | 26.93 GB | 12.94 GB | 62.4 t/s | **44.8 t/s** | N/A |
| **64k (65536)** | 32% GPU / 68% CPU (50/50 layers) | 27.22 GB | 12.68 GB | 62.5 t/s | **46.3 t/s** | N/A |
| **80k (81920)** | 31% GPU / 69% CPU (50/50 layers) | 27.50 GB | 12.42 GB | 58.6 t/s | **44.0 t/s** | N/A |
| **96k (98304)** | 30% GPU / 70% CPU (50/50 layers) | 27.78 GB | 12.19 GB | 61.6 t/s | **44.8 t/s** | N/A |
| **112k (114688)**| 30% GPU / 70% CPU (50/50 layers) | 28.06 GB | 11.93 GB | 52.2 t/s | **40.8 t/s** | N/A |
| **128k (131072)**| 29% GPU / 71% CPU (50/50 layers) | 28.34 GB | 11.67 GB | 58.4 t/s | **43.9 t/s** | N/A |
| **160k (163840)**| 28% GPU / 72% CPU (50/50 layers) | 28.91 GB | 11.23 GB | 58.3 t/s | **46.4 t/s** | N/A |

*Key finding: Flint Q8 delivers near-lossless 8-bit precision on a standard 16GB GPU at an impressive ~45 tokens/second flat all the way to 160k context, making it an outstanding choice when coding quality is the primary objective.*

#### 5. Flint 1.1 40B-A2.5B (UD-Q4_K_XL, 23.4 GB)

*Architecture: 49 layers (2 dense + 47 MoE), 256 experts with 6 active per token plus 1 shared expert (~2.5B active params).*

Flint 1.1 retains the exact same 40B-A2.5B footprint while significantly improving agentic coding (64.5% Terminal-Bench 2.1 vs 54.9% on Flint v1) and reducing unexecutable tool-call errors to ≤0.4% across coding-agent harnesses. On the RTX 4080 16GB desktop, `jetelain/Flint-1.1:q4` offloads all 50/50 layers across GPU VRAM (11.23–12.95 GB) and DDR5 host RAM (10.80–12.89 GB), generating at **74.3 to 81.5 tokens/s** with **57.4 to 70.2 tokens/s** prompt evaluation across 48k–160k context.

| Context Size | GPU Offload | Host Memory (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | 55% GPU / 45% CPU (50/50 layers) | 10.80 GB | 12.95 GB | 57.4 t/s | **81.1 t/s** | N/A |
| **64k (65536)** | 53% GPU / 47% CPU (50/50 layers) | 11.27 GB | 12.52 GB | 62.7 t/s | **80.9 t/s** | N/A |
| **80k (81920)** | 53% GPU / 47% CPU (50/50 layers) | 11.28 GB | 12.53 GB | 61.5 t/s | **81.5 t/s** | N/A |
| **96k (98304)** | 51% GPU / 49% CPU (50/50 layers) | 11.75 GB | 12.12 GB | 66.7 t/s | **78.4 t/s** | N/A |
| **112k (114688)**| 50% GPU / 50% CPU (50/50 layers) | 11.93 GB | 12.00 GB | 70.2 t/s | **79.4 t/s** | N/A |
| **128k (131072)**| 49% GPU / 51% CPU (50/50 layers) | 12.24 GB | 11.76 GB | 61.0 t/s | **76.6 t/s** | N/A |
| **160k (163840)**| 47% GPU / 53% CPU (50/50 layers) | 12.89 GB | 11.23 GB | 65.3 t/s | **74.3 t/s** | N/A |

*Key finding: `jetelain/Flint-1.1:q4` sustains **74.3–81.5 tokens/s** all the way to 160k context—faster than Flint v1—while jumping to 64.5% on Terminal-Bench 2.1 and ≤0.4% tool-call errors, making it the top low-VRAM agentic coding model.*

#### 6. Flint 1.1 40B-A2.5B (Q8_0, 39.4 GB)

*Architecture: 49 layers (2 dense + 47 MoE), 256 experts with 6 active per token plus 1 shared expert (~2.5B active params).*

For maximum coding precision, `jetelain/Flint-1.1:q8` offloads all 50/50 layers across GPU VRAM (11.27–12.99 GB) and DDR5 host RAM (26.93–28.91 GB), delivering **50.0 to 52.6 tokens/s** generation and **51.4 to 57.9 tokens/s** prompt ingestion uniformly across 48k–160k context.

| Context Size | GPU Offload | Host Memory (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | 33% GPU / 67% CPU (50/50 layers) | 26.93 GB | 12.99 GB | 57.9 t/s | **51.6 t/s** | N/A |
| **64k (65536)** | 32% GPU / 68% CPU (50/50 layers) | 27.22 GB | 12.73 GB | 54.5 t/s | **52.6 t/s** | N/A |
| **80k (81920)** | 31% GPU / 69% CPU (50/50 layers) | 27.50 GB | 12.47 GB | 53.1 t/s | **51.5 t/s** | N/A |
| **96k (98304)** | 31% GPU / 69% CPU (50/50 layers) | 27.78 GB | 12.24 GB | 54.5 t/s | **50.8 t/s** | N/A |
| **112k (114688)**| 30% GPU / 70% CPU (50/50 layers) | 28.06 GB | 11.98 GB | 51.4 t/s | **50.6 t/s** | N/A |
| **128k (131072)**| 29% GPU / 71% CPU (50/50 layers) | 28.35 GB | 11.72 GB | 54.6 t/s | **51.2 t/s** | N/A |
| **160k (163840)**| 28% GPU / 72% CPU (50/50 layers) | 28.91 GB | 11.27 GB | 55.0 t/s | **50.0 t/s** | N/A |

*Key finding: `jetelain/Flint-1.1:q8` sustains **~50–53 tokens/s** flat up to 160k context on a 16 GB GPU with 64 GB RAM, providing near-lossless 8-bit accuracy with improved agentic tool-calling reliability.*

#### 7. Inkling 2 Mini (UD-Q4_K_XL, 17.6 GB)

*Architecture: 24-layer looped MoE (`inkling2_loop`), 26.2B total parameters (~3.4B active base, ~5.4B effective active across 3 passes of middle 12 layers = 48 layer applications), 8 of 128 routed experts, hybrid local SWA (1024) + global attention, `mmproj-BF16` vision (642 MB), and DSpark block drafter (`dspark-Inkling-2-Mini-Q8_0.gguf`, `draft_num_predict: 4`).*

> **Measurement Note**: Because Ollama 0.40.19's `/api/ps` under-reports total model memory when a `DRAFT` model is attached, the offload split, Host RAM, and Peak VRAM columns below are extracted directly from Ollama `server.log` buffer allocations (`CUDA0` vs `CUDA_Host` across target, DSpark draft, `mmproj`, KV cache, and compute buffers).

Unlike `Flint` and `Qwen3.6-35B-A3B`, `inkling2_loop`'s GPU compute buffer scales sharply with context length on 16 GB VRAM. Up to **16k**, the compute buffer stays small (`0.8–1.8 GB`), keeping **66–73%** of model weights in VRAM (`49/49` layers) for **42.7–53.7 t/s**. Above 16k (`20k–40k`), the `CUDA0` compute buffer jumps to **8.8–10.8 GB**, pushing 76–89% of weights into DDR5 host RAM and dropping generation to **17.3–18.7 t/s**. At **48k** (`12.0 GB` compute buffer), layer offload falls to `25/49` (`9.4 t/s`), and at **64k** (`13.7 GB` compute buffer) all layers fall back to CPU (`0/49`).

| Context Size | GPU Offload | Host RAM (CUDA_Host) | Peak VRAM | Compute Buffer (CUDA0) | Prompt Eval Speed | Generation Speed | DSpark Acceptance Rate |
|---|---|---|---|---|---|---|---|
| **4k (4096)** | 73% GPU weights (49/49 layers) | 4.52 GiB | 14.08 GiB | 795 MiB | 59.9 t/s | **53.5 t/s** | 35.2% (len 2.39) |
| **8k (8192)** | 72% GPU weights (49/49 layers) | 4.71 GiB | 14.20 GiB | 1,014 MiB | 69.9 t/s | **53.7 t/s** | 36.9% (len 2.48) |
| **16k (16384)** | 66% GPU weights (49/49 layers) | 5.62 GiB | 14.25 GiB | 1,806 MiB | 50.1 t/s | **42.7 t/s** | 26.3% (len 2.02) |
| **20k (20480)** | 24% GPU weights (49/49 layers) | 12.57 GiB | 14.17 GiB | 8,754 MiB | 32.0 t/s | **17.8 t/s** | 35.0% (len 2.39) |
| **24k (24576)** | 21% GPU weights (49/49 layers) | 13.12 GiB | 14.16 GiB | 9,208 MiB | 32.6 t/s | **18.7 t/s** | 37.2% (len 2.45) |
| **32k (32768)** | 16% GPU weights (49/49 layers) | 13.85 GiB | 14.39 GiB | 10,000 MiB | 32.2 t/s | **17.3 t/s** | 31.0% (len 2.23) |
| **40k (40960)** | 11% GPU weights (49/49 layers) | 14.77 GiB | 14.44 GiB | 10,792 MiB | 30.2 t/s | **17.9 t/s** | 36.5% (len 2.45) |
| **48k (49152)** | 3% GPU weights (25/49 layers) | 16.58 GiB | 13.99 GiB | 11,993 MiB | 26.7 t/s | **9.4 t/s** | 33.9% (len 2.33) |

*Key finding: On 16 GB VRAM, `jetelain/Inkling-2-Mini:q4` is fast (**42.7–53.7 t/s**) up to **16k context**, after which the compute buffer expansion forces weights to CPU RAM (~17–19 t/s at 20k–40k, 9.4 t/s at 48k). For long-context agentic workloads on 16 GB GPUs, `Flint` or `Qwen3.6-35B-A3B` remain far better suited; Inkling 2 Mini prefers 24–32 GB+ VRAM for contexts beyond 16k.*

#### 8. Inkling 2 Mini (UD-Q8_K_XL, 22.9 GB)

With the 22.9 GB `UD-Q8_K_XL` weights (`jetelain/Inkling-2-Mini:q8`), the compute buffer jump happens earlier—above **8k context**—where `CUDA0` compute allocation climbs from `1,566 MiB` (8k) to `7,962 MiB` (12k).

| Context Size | GPU Offload | Host RAM (CUDA_Host) | Peak VRAM | Compute Buffer (CUDA0) | Prompt Eval Speed | Generation Speed | DSpark Acceptance Rate |
|---|---|---|---|---|---|---|---|
| **4k (4096)** | 53% GPU weights (49/49 layers) | 10.08 GiB | 14.00 GiB | 1,412 MiB | 59.7 t/s | **37.8 t/s** | 33.1% (len 2.30) |
| **8k (8192)** | 53% GPU weights (49/49 layers) | 10.10 GiB | 14.23 GiB | 1,566 MiB | 59.3 t/s | **38.3 t/s** | 36.9% (len 2.45) |
| **12k (12288)** | 23% GPU weights (49/49 layers) | 16.51 GiB | 14.15 GiB | 7,962 MiB | 31.3 t/s | **17.0 t/s** | 34.5% (len 2.36) |
| **16k (16384)** | 20% GPU weights (49/49 layers) | 17.06 GiB | 14.14 GiB | 8,416 MiB | 30.6 t/s | **19.1 t/s** | 42.2% (len 2.68) |
| **24k (24576)** | 17% GPU weights (49/49 layers) | 17.79 GiB | 14.37 GiB | 9,208 MiB | 29.7 t/s | **16.7 t/s** | 36.5% (len 2.45) |
| **32k (32768)** | 13% GPU weights (49/49 layers) | 18.71 GiB | 14.41 GiB | 10,000 MiB | 28.8 t/s | **15.1 t/s** | 29.9% (len 2.18) |
| **40k (40960)** | 11% GPU weights (43/49 layers) | 19.15 GiB | 14.39 GiB | 10,221 MiB | 29.5 t/s | **16.3 t/s** | 35.6% (len 2.39) |
| **48k (49152)** | 4% GPU weights (7/49 layers) | 21.40 GiB | 14.38 GiB | 12,333 MiB | 23.8 t/s | **10.1 t/s** | 32.9% (len 2.30) |

*Key finding: `jetelain/Inkling-2-Mini:q8` sustains **38.3 t/s** up to **8k context** (and ~19.1 t/s at 16k), making it suitable for short-context high-precision tasks on 16 GB VRAM while requiring 32 GB+ VRAM / unified memory for larger contexts.*

#### 9. Qwen4-35B-A3B (UD-Q4_K_XL, 37.1 GB)

*Architecture: 40 layers (10 × [3 Gated DeltaNet + 1 Qwen Sparse Attention]), 2 KV heads, head dim 256, MoE 256 experts (8 routed + 1 shared active, ~3B active params) + 20B per-layer n-gram engram table + embedded 2B MTP layer (`draft_num_predict: 4`), native 1M context.*

With the 37.1 GB `UD-Q4_K_XL` footprint (`jetelain/Qwen4-35B-A3B:q4`), all 42/42 layers offload across GPU VRAM (`8.62–12.16 GB`) and DDR5 host RAM (`22.30–26.73 GB`). Generation throughput remains remarkably steady at **49.1 to 59.5 tokens/s** with **60.3 to 70.1 tokens/s** prompt evaluation all the way up to **256k context**.

| Context Size | GPU Offload | Host RAM (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | 35% GPU / 65% CPU (42/42 layers) | 22.30 GB | 12.16 GB | 70.1 t/s | **49.1 t/s** | 33.7% |
| **64k (65536)** | 35% GPU / 65% CPU (42/42 layers) | 22.51 GB | 11.97 GB | 69.7 t/s | **58.6 t/s** | 47.1% |
| **80k (81920)** | 33% GPU / 67% CPU (42/42 layers) | 23.00 GB | 11.55 GB | 64.1 t/s | **57.9 t/s** | 48.5% |
| **96k (98304)** | 33% GPU / 67% CPU (42/42 layers) | 23.29 GB | 11.34 GB | 66.6 t/s | **55.4 t/s** | 47.1% |
| **112k (114688)**| 32% GPU / 68% CPU (42/42 layers) | 23.63 GB | 11.06 GB | 66.9 t/s | **49.5 t/s** | 37.1% |
| **128k (131072)**| 31% GPU / 69% CPU (42/42 layers) | 23.98 GB | 10.79 GB | 65.1 t/s | **50.9 t/s** | 41.2% |
| **160k (163840)**| 30% GPU / 70% CPU (42/42 layers) | 24.59 GB | 10.33 GB | 62.2 t/s | **49.9 t/s** | 40.1% |
| **192k (196608)**| 28% GPU / 72% CPU (42/42 layers) | 25.36 GB | 9.70 GB | 62.6 t/s | **55.5 t/s** | 50.8% |
| **256k (262144)**| 24% GPU / 76% CPU (42/42 layers) | 26.73 GB | 8.62 GB | 60.3 t/s | **59.5 t/s** | 61.9% |

*Key finding: `jetelain/Qwen4-35B-A3B:q4` sustains **49.1–59.5 tokens/s** all the way to **256k context** (`59.5 t/s` at 256k) with zero layer eviction, making `262144` the optimal alias context size on this 16 GB GPU + 64 GB RAM desktop.*

#### 10. Quantization Format Comparison (at 48k Context)

| Model & Quantization | File Size | GPU Offload | Generation Speed | Prompt Speed | Evaluation Summary |
|---|---|---|---|---|---|
| **Qwen4-35B-A3B UD-Q4_K_XL** | 37.1 GB | 12.16 GB VRAM (42/42 layers) | **49.1 t/s** *(59.5 t/s @ 256k)* | 70.1 t/s | **Long-Context Qwen4 MoE + Engram**: Sustains ~49–60 t/s flat up to 256k context. |
| **Flint 1.1 (40B-A2.5B) UD-Q4_K_XL** | 23.4 GB | 12.95 GB VRAM (50/50 layers) | **81.1 t/s** | 57.4 t/s | **Updated Low-VRAM Agent Model**: ~74–82 t/s up to 160k, 64.5% Terminal-Bench 2.1, ≤0.4% tool-call errors. |
| **Flint 1.1 (40B-A2.5B) Q8_0** | 39.4 GB | 12.99 GB VRAM (50/50 layers) | **51.6 t/s** | 57.9 t/s | **Updated High Precision Coding Model**: Near-lossless 8-bit quality at ~50–53 t/s flat up to 160k context. |
| **Flint (40B-A2.5B) UD-Q4_K_XL** | 23.3 GB | 12.82 GB VRAM (50/50 layers) | **64.3 t/s** | 63.4 t/s | **Recommended Low-VRAM Agent Model**: Superb balance, ~64 t/s flat up to 160k context. |
| **Flint (40B-A2.5B) Q8_0** | 39.4 GB | 12.94 GB VRAM (50/50 layers) | **44.8 t/s** | 62.4 t/s | **High Precision Coding Model**: Near-lossless 8-bit quality at ~45 t/s flat up to 160k context. |
| **Inkling 2 Mini UD-Q4_K_XL** | 17.6 GB | 13.99 GiB VRAM (25/49 layers) | 9.4 t/s *(42.7 t/s @ 16k)* | 26.7 t/s | **Short/Medium Context on 16 GB**: Fast up to 16k; 12 GB compute buffer stalls 48k on 16 GB VRAM. |
| **Inkling 2 Mini UD-Q8_K_XL** | 22.9 GB | 14.38 GiB VRAM (7/49 layers) | 10.1 t/s *(38.3 t/s @ 8k)* | 23.8 t/s | **Short Context Precision on 16 GB**: Fast up to 8k; needs 32 GB+ VRAM for long contexts. |
| **Qwen3.6-35B-A3B UD-IQ3_S** | 14.3 GB | **42/42 (100%)** | **118.5 t/s** | **1,083.6 t/s** | **Max Speed**: Blazing fast, fits entirely in 16GB VRAM budget. |
| **Qwen3.6-35B-A3B UD-Q4_K_XL** | 21.3 GB | ~10.5 GB VRAM (22 CPU ovf) | **100.5 t/s** | 757.0 t/s | Excellent balance, runs >84 t/s up to 160k context. |
| **Qwen3.6-35B-A3B UD-Q8_K_XL** | 36.4 GB | ~10.0 GB VRAM (31 CPU ovf) | **42.5 - 59.4 t/s** | 333.1 - 367.4 t/s | **Max Precision (Recommended)**: Near-lossless FP16 quality at ~58 t/s at 160k. |
| **Qwen3.8-27B UD-IQ3_S** | 11.2 GB | **66/66 (100%)** | **40.0 t/s** | **1,021.8 t/s** | **Optimal for 27B**: 100% GPU offload up to 48k context. |
| **Qwen3.8-27B UD-Q4_K_XL** | 16.4 GB | 44/66 (22 on CPU) | 10.1 t/s | 596.7 t/s | Fails ≥ 20 t/s target (22 layers on CPU). |
| **Qwen3.8-27B UD-Q8_K_XL** | 29.3 GB | ~25/66 (41 on CPU) | ~3 - 4 t/s | ~200 t/s | Severe memory bandwidth stall on CPU. |
