# AI Server

GMKtec Evo-X2 AI Mini-PC AMD Ryzen AI Max+ 395 (96GB LPDDR5X 8000MHz Unified Memory)

> System running Ubuntu Server with AMD ROCm, configured with 88 GB VRAM pool allocated via TTM (`options amdttm pages_limit=23068672`), 256-bit memory bus bandwidth, and native speculative decoding (`draft_num_predict: 2/3`).

## Models installation

```bash
# MoE Model: Alibaba Qwen 3.6 35B A3B (Unsloth Dynamic Q8)
ollama pull jetelain/Qwen3.6-35B-A3B
ollama pull jetelain/Qwen3.6-35B-A3B:code

# Dense Model: Alibaba Qwen 3.8 27B (Unsloth Dynamic Q4)
ollama pull jetelain/Qwen3.8-27B

# Agentic MoE Model: Recursive Flint (Unsloth Dynamic Q8)
ollama pull jetelain/Flint:q8

# Flagship MoE Model: Ornith 1.5 122B (Unsloth Dynamic Q4)
ollama pull jetelain/Ornith-1.5-122b

# Hybrid Engram MoE Model: Alibaba Qwen 4 35B A3B (Unsloth Dynamic Q4 & Q8)
ollama pull jetelain/Qwen4-35B-A3B:q4
ollama pull jetelain/Qwen4-35B-A3B:q8
```

## Aliases with optimal context length

```bash
# 256k context: native maximum context for general tasks (~73 tokens/s, 100% unified VRAM)
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.6-35B-A3B",
  "from": "jetelain/Qwen3.6-35B-A3B",
  "parameters": {
    "num_ctx": 262144
  }
}'

# 256k context: coding tasks alias for OpenCode and Visual Studio
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.6-35B-A3B-Code",
  "from": "jetelain/Qwen3.6-35B-A3B:code",
  "parameters": {
    "num_ctx": 262144
  }
}'

# 256k context: dense model maintaining 100% unified VRAM at ~25 t/s
curl http://localhost:11434/api/create -d '{
  "model": "Qwen3.8-27B",
  "from": "jetelain/Qwen3.8-27B",
  "parameters": {
    "num_ctx": 262144
  }
}'

# 256k context: Flint Q8 maximum precision alias (~45 t/s, 100% unified VRAM)
curl http://localhost:11434/api/create -d '{
  "model": "Flint",
  "from": "jetelain/Flint:q8",
  "parameters": {
    "num_ctx": 262144
  }
}'

# 256k context: flagship 122B MoE maintaining 100% unified VRAM at ~22-31 t/s
curl http://localhost:11434/api/create -d '{
  "model": "Ornith-1.5-122b",
  "from": "jetelain/Ornith-1.5-122b",
  "parameters": {
    "num_ctx": 262144
  }
}'

# 256k context: Qwen4-35B-A3B Q8 maximum precision alias (~28-33 t/s, 100% unified VRAM)
curl http://localhost:11434/api/create -d '{
  "model": "Qwen4-35B-A3B",
  "from": "jetelain/Qwen4-35B-A3B:q8",
  "parameters": {
    "num_ctx": 262144
  }
}'
```

## Benchmark results (Tokens / second)

*Measurements gathered using [`benchmark.py`](benchmark.md).*

```
Qwen 3.6 35B A3B (Q8): [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 224k ── 256k]
                       100% Unified VRAM (~64 - 74 t/s, Prompt: 87 - 104 t/s, Draft Acc: 73 - 91%)
                       ▲ 100% VRAM across entire 256k context window (39.5 GB to 44.3 GB)

Flint (40B A2.5B Q4):  [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 224k ── 256k]
                       100% Unified VRAM (~53 - 54 t/s, Prompt: 128 - 146 t/s)
                       ▲ 100% VRAM across entire 256k context window (~23.7 GB to 24.3 GB)

Flint (40B A2.5B Q8):  [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 224k ── 256k]
                       100% Unified VRAM (~43 - 48 t/s, Prompt: 105 - 130 t/s)
                       ▲ 100% VRAM across entire 256k context window (~39.3 GB to 39.5 GB)

Qwen 3.8 27B (Q4):     [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 224k ── 256k]
                       100% Unified VRAM (~23 - 26 t/s, Prompt: 59 - 74 t/s, Draft Acc: 71 - 88%)
                       ▲ 100% VRAM across entire 256k context window (21.3 GB to 34.7 GB)

Ornith 1.5 122B (Q4):  [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 224k ── 256k]
                       100% Unified VRAM (~22 - 31 t/s, Prompt: 66 - 76 t/s, Draft Acc: 36 - 61%)
                       ▲ 100% VRAM across entire 256k context window (76.6 GB to 82.0 GB)

Qwen 4 35B A3B (Q4):   [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 256k]
                       100% Unified VRAM (~40 - 48 t/s, Prompt: 118 - 161 t/s, Draft Acc: 24 - 34%)
                       ▲ 100% VRAM across entire 256k context window (23.7 GB to 25.3 GB)

Qwen 4 35B A3B (Q8):   [48k ── 64k ── 80k ── 96k ── 112k ── 128k ── 160k ── 192k ── 256k]
                       100% Unified VRAM (~28 - 33 t/s, Prompt: 80 - 123 t/s, Draft Acc: 29 - 40%)
                       ▲ 100% VRAM across entire 256k context window (37.9 GB to 38.5 GB)
```

---

### Detailed Measurement Data

#### 1. Qwen3.6-35B-A3B (UD-Q8_K_XL, 40.0 GB, MTP Draft=2)

*Architecture: 41 layers, 2 KV heads, head dim 128, MoE 8/60 active experts (~3.2B active params).*

On the GMKtec Evo-X2 AI Mini-PC, the 40.0 GB Q8 model weights fit entirely inside the 72 GB ROCm VRAM allocation. Because Qwen3.6-35B-A3B uses a compact 2-head GQA design, each context token consumes only ~22 KB of KV cache, leaving the remaining ~30 GB of VRAM ample headroom for scaling context up to 256k tokens.

| Context Size | GPU Offload | Total VRAM Used | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|
| **48k (49152)** | **100% Unified VRAM** | 39.51 GB | 70.1 t/s | **72.6 t/s** | 87.5% |
| **64k (65536)** | **100% Unified VRAM** | 39.98 GB | 100.1 t/s | **72.0 t/s** | 88.7% |
| **80k (81920)** | **100% Unified VRAM** | 40.44 GB | 98.2 t/s | **68.4 t/s** | 82.4% |
| **96k (98304)** | **100% Unified VRAM** | 40.90 GB | 96.3 t/s | **72.0 t/s** | 88.7% |
| **112k (114688)**| **100% Unified VRAM** | 41.37 GB | 90.8 t/s | **73.7 t/s** | 91.4% |
| **128k (131072)**| **100% Unified VRAM** | 41.83 GB | 92.0 t/s | **60.5 t/s** | 65.9% |
| **160k (163840)**| **100% Unified VRAM** | 42.77 GB | 87.7 t/s | **66.8 t/s** | 76.9% |
| **192k (196608)**| **100% Unified VRAM** | 42.67 GB | 103.6 t/s | **64.1 t/s** | 73.4% |
| **224k (229376)**| **100% Unified VRAM** | 43.48 GB | 102.7 t/s | **69.9 t/s** | 86.1% |
| **256k (262144)**| **100% Unified VRAM** | 44.30 GB | 100.5 t/s | **73.1 t/s** | 87.5% |

*Key finding: Qwen3.6-35B-A3B Q8 achieves a remarkable ~65 to 74 tokens/second generation throughput across the entire context range up to 256k tokens. Memory usage reaches only 44.3 GB at 256k context, leaving ~28 GB of VRAM unused. With near-lossless 8-bit precision and high MTP draft acceptance (73% - 91%), this is the optimal flagship model for the server.*

#### 2. Flint 40B-A2.5B (UD-Q4_K_XL, 23.3 GB)

*Architecture: 49 layers (2 dense + 47 MoE), 256 experts with 6 active per token plus 1 shared expert (~2.5B active params).*

Flint is designed specifically for coding agents, featuring lightweight active parameter routing (~2.5B active parameters). On the GMKtec Evo-X2 Mini-PC, the entire 23.3 GB Q4 model and its context reside 100% in unified GPU VRAM across all context lengths. It delivers a fast and completely uniform generation rate of **~53 to 54 tokens/s** and prompt ingestion of **~128 to 146 tokens/s** up to 256k context.

| Context Size | GPU Offload | Total VRAM Used | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|
| **48k (49152)** | **100% Unified VRAM** | 23.73 GB | 139.1 t/s | **53.7 t/s** | N/A |
| **64k (65536)** | **100% Unified VRAM** | 23.79 GB | 138.3 t/s | **53.4 t/s** | N/A |
| **80k (81920)** | **100% Unified VRAM** | 23.86 GB | 145.8 t/s | **54.4 t/s** | N/A |
| **96k (98304)** | **100% Unified VRAM** | 23.92 GB | 143.5 t/s | **54.0 t/s** | N/A |
| **112k (114688)**| **100% Unified VRAM** | 23.98 GB | 128.0 t/s | **53.2 t/s** | N/A |
| **128k (131072)**| **100% Unified VRAM** | 24.04 GB | 141.1 t/s | **53.9 t/s** | N/A |
| **160k (163840)**| **100% Unified VRAM** | 24.17 GB | 143.2 t/s | **53.4 t/s** | N/A |
| **192k (196608)**| **100% Unified VRAM** | 24.29 GB | 137.5 t/s | **53.6 t/s** | N/A |
| **224k (229376)**| **100% Unified VRAM** | 23.75 GB | 144.6 t/s | **53.6 t/s** | N/A |
| **256k (262144)**| **100% Unified VRAM** | 23.81 GB | 143.6 t/s | **53.6 t/s** | N/A |

*Key finding: Flint UD-Q4_K_XL consumes only ~23.8 GB VRAM at 256k context while sustaining ~53.6 tokens/second flat. It provides an ultra-lightweight, high-speed agent model footprint on unified memory servers.*

#### 3. Flint 40B-A2.5B (Q8_0, 39.4 GB)

*Architecture: 49 layers (2 dense + 47 MoE), 256 experts with 6 active per token plus 1 shared expert (~2.5B active params).*

With full 8-bit precision, Flint Q8 occupies ~39.4 GB in the 72 GB ROCm VRAM allocation. It sustains **~43 to 48 tokens/s** generation throughput and ~105 to 130 tokens/s prompt evaluation throughput across the full 256k context window with 100% GPU offload.

| Context Size | GPU Offload | Total VRAM Used | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|
| **48k (49152)** | **100% Unified VRAM** | 39.46 GB | 125.7 t/s | **43.7 t/s** | N/A |
| **64k (65536)** | **100% Unified VRAM** | 39.32 GB | 105.4 t/s | **43.3 t/s** | N/A |
| **80k (81920)** | **100% Unified VRAM** | 39.33 GB | 128.5 t/s | **44.6 t/s** | N/A |
| **96k (98304)** | **100% Unified VRAM** | 39.35 GB | 129.2 t/s | **47.7 t/s** | N/A |
| **112k (114688)**| **100% Unified VRAM** | 39.36 GB | 122.2 t/s | **47.9 t/s** | N/A |
| **128k (131072)**| **100% Unified VRAM** | 39.38 GB | 130.5 t/s | **48.0 t/s** | N/A |
| **160k (163840)**| **100% Unified VRAM** | 39.41 GB | 121.9 t/s | **38.9 t/s** | N/A |
| **192k (196608)**| **100% Unified VRAM** | 39.44 GB | 122.0 t/s | **48.1 t/s** | N/A |
| **224k (229376)**| **100% Unified VRAM** | 39.47 GB | 123.1 t/s | **42.7 t/s** | N/A |
| **256k (262144)**| **100% Unified VRAM** | 39.50 GB | 124.4 t/s | **44.5 t/s** | N/A |

*Key finding: Flint Q8 delivers near-lossless 8-bit precision at ~44 tokens/s all the way to 256k context while leaving >32 GB of VRAM pool free on the server.*

#### 4. Qwen3.8-27B (UD-Q4_K_XL, 18.5 GB, MTP Draft=2)

*Architecture: 65 layers, 4 KV heads, head dim 5120 embedding.*

While dense 27B models suffer severe memory bandwidth bottlenecks on standard consumer GPUs with 8GB or 16GB of discrete VRAM when partially offloaded to CPU host memory, the GMKtec Evo-X2's unified 256-bit LPDDR5X-8000 memory bus allows the entire 27B model and its massive KV cache to reside 100% in GPU memory.

| Context Size | GPU Offload | Total VRAM Used | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|
| **48k (49152)** | **100% Unified VRAM** | 21.27 GB | 64.8 t/s | **24.3 t/s** | 78.9% |
| **64k (65536)** | **100% Unified VRAM** | 22.40 GB | 64.9 t/s | **25.5 t/s** | 83.8% |
| **80k (81920)** | **100% Unified VRAM** | 23.52 GB | 63.3 t/s | **24.2 t/s** | 78.9% |
| **96k (98304)** | **100% Unified VRAM** | 24.65 GB | 63.1 t/s | **26.0 t/s** | 87.5% |
| **112k (114688)**| **100% Unified VRAM** | 25.77 GB | 61.7 t/s | **24.7 t/s** | 82.4% |
| **128k (131072)**| **100% Unified VRAM** | 26.90 GB | 60.9 t/s | **23.0 t/s** | 70.7% |
| **160k (163840)**| **100% Unified VRAM** | 29.15 GB | 59.1 t/s | **23.4 t/s** | 73.8% |
| **192k (196608)**| **100% Unified VRAM** | 30.74 GB | 67.6 t/s | **24.6 t/s** | 80.3% |
| **224k (229376)**| **100% Unified VRAM** | 32.93 GB | 64.8 t/s | **24.6 t/s** | 80.3% |
| **256k (262144)**| **100% Unified VRAM** | 34.73 GB | 73.5 t/s | **24.7 t/s** | 80.3% |

*Key finding: Unlike discrete GPU systems where dense 27B models drop to 2-10 t/s due to PCIe offload bottlenecks, the AMD Strix Halo APU maintains a stable ~23 to 26 tokens/second across all context lengths up to 256k. Even with a 17 GiB KV cache at 256k context, total ROCm VRAM usage stays at 34.7 GB, comfortably within the 88 GB VRAM ceiling.*

#### 5. Ornith-1.5-122B (UD-Q4_K_XL, ~80 GB, MTP Draft=3)

*Architecture: 49 layers (36 SSM + 12 full attention + 1 MTP), 2 KV heads, MoE 8/256 active experts (~10B active params).*

Thanks to its compact 2-KV-head hybrid `qwen35moe` architecture, each 256k context slot requires only ~6.5 GiB of KV cache (`6,144 MiB` main + `512 MiB` MTP draft) plus `596 MiB` of recurrent state. Combined with the `75.2 GiB` Unsloth Dynamic Q4 (`UD-Q4_K_XL`) weights and `1.1 GiB` vision projector, the full 122B model fits 100% in unified GPU VRAM across the entire 256k context range once the TTM pool is raised to **88 GB** (`pages_limit=23068672`).

| Context Size | GPU Offload | Total VRAM Used | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|
| **48k (49152)** | **100% Unified VRAM** | 76.56 GB | 75.4 t/s | **24.0 t/s** | 39.8% |
| **64k (65536)** | **100% Unified VRAM** | 76.98 GB | 76.2 t/s | **22.7 t/s** | 38.2% |
| **80k (81920)** | **100% Unified VRAM** | 77.40 GB | 75.4 t/s | **25.1 t/s** | 46.0% |
| **96k (98304)** | **100% Unified VRAM** | 77.83 GB | 74.2 t/s | **24.8 t/s** | 44.4% |
| **112k (114688)**| **100% Unified VRAM** | 78.25 GB | 74.1 t/s | **31.0 t/s** | 60.6% |
| **128k (131072)**| **100% Unified VRAM** | 78.67 GB | 73.7 t/s | **26.6 t/s** | 47.9% |
| **160k (163840)**| **100% Unified VRAM** | 79.51 GB | 72.7 t/s | **22.4 t/s** | 36.2% |
| **192k (196608)**| **100% Unified VRAM** | 80.36 GB | 71.5 t/s | **25.4 t/s** | 47.1% |
| **224k (229376)**| **100% Unified VRAM** | 81.20 GB | 71.2 t/s | **25.1 t/s** | 46.7% |
| **256k (262144)**| **100% Unified VRAM** | 82.04 GB | 66.3 t/s | **24.5 t/s** | 42.6% |

*Key finding: Raising the TTM VRAM pool from 72 GB / 80 GB to **88 GB** (with `OLLAMA_NUM_PARALLEL=1`) enables full 50/50 GPU offload on Unsloth `UD-Q4_K_XL` all the way to 256k context (`82.0 GB` ROCm VRAM / `86 GiB` total OS RAM used out of `91 GiB` usable), delivering ~22–31 t/s generation and ~66–76 t/s prompt evaluation without spilling to CPU.*

#### 6. Qwen4-35B-A3B (UD-Q4_K_XL, 36.2 GB, MTP Draft=4)

*Architecture: 40 layers (10 × [3 Gated DeltaNet + 1 Qwen Sparse Attention]), 2 KV heads, head dim 256, MoE 256 experts (8 routed + 1 shared active, ~3B active params) + 20B per-layer n-gram engram table (`11.5 GB` IQ4_NL) + embedded 2B MTP layer, native 1M context.*

With Ollama keeping the `10.7 GiB` `IQ4_NL` per-layer n-gram engram table in host memory (`--load-mode dio` default on Linux/ROCm), the 24.7 GB core MoE + MTP + vision weights and KV cache occupy only **23.7 to 25.3 GB** of ROCm VRAM across the entire 256k context window (`42/42` layers, 100% GPU offload).

| Context Size | GPU Offload | Total VRAM Used | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|
| **48k (49152)** | **100% Unified VRAM** | 23.73 GB | 161.1 t/s | **44.2 t/s** | 29.3% |
| **64k (65536)** | **100% Unified VRAM** | 23.80 GB | 157.6 t/s | **46.2 t/s** | 32.4% |
| **80k (81920)** | **100% Unified VRAM** | 23.92 GB | 138.9 t/s | **43.8 t/s** | 29.2% |
| **96k (98304)** | **100% Unified VRAM** | 24.04 GB | 148.1 t/s | **47.0 t/s** | 32.9% |
| **112k (114688)**| **100% Unified VRAM** | 24.16 GB | 149.1 t/s | **47.6 t/s** | 33.7% |
| **128k (131072)**| **100% Unified VRAM** | 24.29 GB | 130.2 t/s | **46.9 t/s** | 31.6% |
| **160k (163840)**| **100% Unified VRAM** | 24.53 GB | 137.1 t/s | **40.5 t/s** | 24.2% |
| **192k (196608)**| **100% Unified VRAM** | 24.77 GB | 132.1 t/s | **42.5 t/s** | 33.1% |
| **256k (262144)**| **100% Unified VRAM** | 25.25 GB | 117.5 t/s | **45.1 t/s** | 30.7% |

*Key finding: Qwen4-35B-A3B Q4 delivers **~40.5–47.6 tokens/s** generation and **~118–161 tokens/s** prompt evaluation across 48k–256k context while consuming only **25.3 GB** of ROCm VRAM at 256k.*

#### 7. Qwen4-35B-A3B (UD-Q8_K_XL, 62.3 GB, MTP Draft=4)

*Architecture: 40 layers (10 × [3 Gated DeltaNet + 1 Qwen Sparse Attention]), 2 KV heads, head dim 256, MoE 256 experts (8 routed + 1 shared active, ~3B active params) + 20B per-layer n-gram engram table (`21.8 GB` Q8_0) + embedded 2B MTP layer, native 1M context.*

With the `20.8 GiB` Q8_0 engram table kept in host memory (`--load-mode dio`) and the `40.5 GB` core MoE + MTP + `0.90 GB` vision weights resident in unified GPU memory, total ROCm VRAM stays flat between **37.9 GB and 38.5 GB** all the way to 256k context (`42/42` layers, 100% GPU offload).

| Context Size | GPU Offload | Total VRAM Used | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|
| **48k (49152)** | **100% Unified VRAM** | 37.90 GB | 122.9 t/s | **32.2 t/s** | 37.8% |
| **64k (65536)** | **100% Unified VRAM** | 37.94 GB | 89.9 t/s | **31.7 t/s** | 39.7% |
| **80k (81920)** | **100% Unified VRAM** | 38.01 GB | 80.3 t/s | **29.6 t/s** | 33.5% |
| **96k (98304)** | **100% Unified VRAM** | 38.07 GB | 103.6 t/s | **32.9 t/s** | 40.0% |
| **112k (114688)**| **100% Unified VRAM** | 38.14 GB | 84.4 t/s | **30.5 t/s** | 35.2% |
| **128k (131072)**| **100% Unified VRAM** | 38.20 GB | 92.4 t/s | **29.7 t/s** | 32.9% |
| **160k (163840)**| **100% Unified VRAM** | 38.33 GB | 98.8 t/s | **27.8 t/s** | 29.3% |
| **192k (196608)**| **100% Unified VRAM** | 38.46 GB | 109.0 t/s | **27.8 t/s** | 29.4% |
| **256k (262144)**| **100% Unified VRAM** | 38.22 GB | 104.5 t/s | **29.1 t/s** | 32.5% |

*Key finding: Near-lossless `UD-Q8_K_XL` runs 100% in unified GPU VRAM at **~28–33 tokens/s** up to 256k context while using only **38.2–38.5 GB** of the 88 GB VRAM pool, leaving nearly 50 GB free (note: combined `ROCm0` + `ROCm_Host` engram + KV totals ~66 GiB physical RAM, so **96 GB+ unified memory** is required under default `--load-mode dio`; on 64 GB unified-memory servers, use `:q4` or set `"use_mmap": true` in an alias to keep the Q8 engram file-backed on NVMe SSD via lazy reads).*

---

### 8. Hardware Comparison Summary (at 64k & 256k Context)

| Model & Quantization | File Size | Memory (64k / 256k) | Gen Speed (64k / 256k) | Prompt Speed (64k / 256k) | Evaluation Summary |
|---|---|---|---|---|---|
| **Qwen3.6-35B-A3B UD-Q8_K_XL** | 40.0 GB | 40.0 GB / 44.3 GB | **72.0 t/s / 73.1 t/s** | **100.1 t/s / 100.5 t/s** | **Flagship MoE**: Ultra-fast, near-lossless 8-bit precision, sustains ~70 t/s up to 256k context. |
| **Flint (40B-A2.5B) UD-Q4_K_XL** | 23.3 GB | 23.8 GB / 23.8 GB | **53.4 t/s / 53.6 t/s** | **138.3 t/s / 143.6 t/s** | **Low-VRAM Agent Model**: Exceptionally fast prompt ingestion (~140 t/s) and flat ~54 t/s generation to 256k. |
| **Flint (40B-A2.5B) Q8_0** | 39.4 GB | 39.3 GB / 39.5 GB | **43.3 t/s / 44.5 t/s** | **105.4 t/s / 124.4 t/s** | **High Precision Agent Model**: Near-lossless 8-bit precision, solid ~44 t/s flat up to 256k context. |
| **Qwen3.8-27B UD-Q4_K_XL** | 18.5 GB | 22.4 GB / 34.7 GB | **25.5 t/s / 24.7 t/s** | **64.9 t/s / 73.5 t/s** | **Flagship Dense**: Solid ~25 t/s throughput up to 256k context with no PCIe penalty. |
| **Ornith-1.5-122B UD-Q4_K_XL** | 80.6 GB | 77.0 GB / 82.0 GB | **22.7 t/s / 24.5 t/s** | **76.2 t/s / 66.3 t/s** | **Flagship 122B MoE**: Frontier reasoning/coding at ~23–31 t/s up to 256k context (requires 88 GB VRAM pool, `-np 1`). |
| **Qwen4-35B-A3B UD-Q4_K_XL** | 36.2 GB | 23.8 GB / 25.3 GB | **46.2 t/s / 45.1 t/s** | **157.6 t/s / 117.5 t/s** | **Qwen4 Speed Sweet Spot**: Hybrid DeltaNet + Sparse Attention + engram; ~41–48 t/s up to 256k in 25.3 GB VRAM. |
| **Qwen4-35B-A3B UD-Q8_K_XL** | 62.3 GB | 37.9 GB / 38.2 GB | **31.7 t/s / 29.1 t/s** | **89.9 t/s / 104.5 t/s** | **Qwen4 High Precision**: Near-lossless 8-bit + Q8_0 engram at ~28–33 t/s up to 256k in ~38.2 GB VRAM. |
