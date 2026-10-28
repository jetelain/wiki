# Hardware & Context Scaling Benchmark Tool

This folder includes the Python benchmark tool used to generate the context scaling and hardware throughput measures recorded across [gpu-8gb.md](gpu-8gb.md), [gpu-16gb.md](gpu-16gb.md), and [server-96gb.md](server-96gb.md).

Files:
- [`benchmark.py`](benchmark.py): Core benchmark script supporting context sweeps, log parsing, multi-platform GPUs (NVIDIA CUDA / AMD ROCm), and Markdown table export.
- [`run_eval.py`](run_eval.py): Convenience alias entrypoint forwarding directly to `benchmark.py`.

---

## 🎯 What It Measures

For each context size (`num_ctx`), the script measures:
1. **GPU vs Host Memory Split**:
   - Exact layer counts offloaded to GPU vs overflowing into CPU/DDR5 (e.g. `26/34 layers to GPU (8 overflowing)`).
   - Exact VRAM and Host RAM allocation directly from Ollama's active model API (`/api/ps`).
2. **Prompt Evaluation Speed (`t/s`)**:
   - Measures time-to-first-token and prompt ingestion throughput.
3. **Token Generation Speed (`t/s`)**:
   - Measures steady-state generation rate over 100 generated tokens.
4. **MTP Speculative Decoding Acceptance Rate (`%`)**:
   - Parses native Multi-Token Prediction (MTP) draft acceptance percentage from `server.log` (e.g. `95.6%` acceptance with `draft_num_predict: 2`).

> **Cold-Start Isolation**: Prior to each context evaluation, the script calls `keep_alive: 0` to evict any cached KV context and guarantees clean memory allocation.

---

## 🚀 Usage

### Prerequisites
- Python 3.9+ with `requests` installed:
  ```bash
  pip install requests
  ```
- Ollama running locally or accessible via network.

### Basic Syntax
```bash
python benchmark.py <model> [context_sizes...] [options]
```

### Context Size Format
Context sizes can be passed as standard integers or convenient `k` notation:
```bash
# Equivalent invocations:
python benchmark.py jetelain/Qwen3.5-4B:q6 48k 64k 78k 128k
python benchmark.py jetelain/Qwen3.5-4B:q6 49152 65536 79872 131072
```

---

## 💻 Hardware-Specific Examples

### 1. Laptop (NVIDIA RTX 4070 8GB Mobile)
Sweep dense or MoE models up to 128k context on the standard Ollama port:
```bash
# Dense 4B model (Q6 with MTP)
python benchmark.py jetelain/Qwen3.5-4B:q6 48k 64k 72k 78k 80k 96k 112k 128k

# MoE 35B model (Q4 sweet spot)
python benchmark.py jetelain/Qwen3.6-35B-A3B:q4 48k 64k 80k 96k 112k 128k 160k 192k
```

### 2. Desktop (NVIDIA RTX 4080 16GB — Custom Port 11435)
On machines running [OllamaRouter](https://github.com/jetelain/OllamaRouter) on port 11434, direct Ollama inference runs on port 11435:
```bash
python benchmark.py jetelain/Qwen3.6-35B-A3B:latest 48k 64k 80k 112k 160k --host http://localhost:11435
```

### 3. AI Server (GMKtec Evo-X2 96GB — AMD ROCm / Linux)
Test ultra-large 256k context models with Markdown table export:
```bash
python3 benchmark.py jetelain/Qwen3.6-35B-A3B 64k 128k 192k 256k -o results.md
```

---

## ⚙️ Command-Line Options

| Flag | Default | Description |
|---|---|---|
| `model` | `jetelain/Qwen3.5-4B:q6` | Model tag in Ollama |
| `contexts` | `48k` to `128k` default sweep | List of context sizes to test |
| `--host` | `http://localhost:11434` or `$OLLAMA_HOST` | Ollama API endpoint |
| `--log` | Auto-detected | Path to Ollama `server.log` |
| `--prompt` | Technical MTP explanation prompt | Custom test prompt |
| `--num-predict` | `100` | Number of tokens to generate |
| `--temperature` | `0.7` | Sampling temperature |
| `--output`, `-o` | `None` | Append generated Markdown table to a file |
| `--no-unload` | `False` | Skip unloading the model between context tests |

---

## 📋 Output Format Example

```markdown
### Benchmark Results: `jetelain/Qwen3.5-4B:q6`

| Context Size | GPU Offload | Host RAM (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |
|---|---|---|---|---|---|---|
| **48k (49152)** | 77% GPU / 23% CPU | 1.30 GB | 4.47 GB | 15.9 t/s | **45.3 t/s** | 60.7% |
| **64k (65536)** | 69% GPU / 31% CPU | 1.92 GB | 4.20 GB | 51.5 t/s | **43.4 t/s** | 95.6% |
| **78k (79872)** | 65% GPU / 35% CPU | 2.21 GB | 4.14 GB | 48.7 t/s | **38.3 t/s** | 91.4% |
| **128k (131072)**| 53% GPU / 47% CPU | 3.60 GB | 4.07 GB | 38.5 t/s | **22.9 t/s** | 65.9% |
```
