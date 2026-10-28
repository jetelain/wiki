#!/usr/bin/env python3
"""
Ollama Hardware & Context Benchmark Tool
=========================================
Measures LLM inference performance, layer offloading, VRAM allocation,
prompt evaluation speed, generation throughput, and MTP speculative decoding
acceptance rates across varying context sizes (num_ctx).

Designed for Ollama instances on:
  - Windows (CUDA / NVIDIA Mobile & Desktop)
  - Linux / Ubuntu Server (AMD ROCm / GMKtec Evo-X2)
  - WSL2 / Mac / Remote Ollama endpoints

Usage:
  python benchmark.py <model> [context_sizes...] [options]

Examples:
  # Quick sweep on laptop (8GB VRAM)
  python benchmark.py jetelain/Qwen3.5-4B:q6 48k 64k 78k 80k 96k 112k 128k

  # Desktop with Ollama on port 11435
  python benchmark.py jetelain/Qwen3.6-35B-A3B:q4 48k 64k 80k 128k 160k --host http://localhost:11435

  # AMD AI Server with custom prompt and markdown file output
  python benchmark.py jetelain/Qwen3.6-35B-A3B 64k 128k 192k 256k --output results.md
"""

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import time
from typing import Dict, List, Optional, Tuple
import requests


def parse_context_size(val: str) -> int:
    """Parses context size strings like '48k', '64K', '128k', or raw integers."""
    val_clean = str(val).strip().lower()
    if val_clean.endswith('k'):
        try:
            return int(float(val_clean[:-1]) * 1024)
        except ValueError:
            raise argparse.ArgumentTypeError(f"Invalid context format: {val}")
    elif val_clean.endswith('m'):
        try:
            return int(float(val_clean[:-1]) * 1024 * 1024)
        except ValueError:
            raise argparse.ArgumentTypeError(f"Invalid context format: {val}")
    try:
        return int(val_clean)
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid integer context value: {val}")


def find_ollama_log() -> Optional[str]:
    """Auto-detects the location of Ollama's server.log across platforms."""
    candidates = []

    # 1. Explicit environment variable
    if os.environ.get("OLLAMA_LOG_PATH"):
        candidates.append(os.environ["OLLAMA_LOG_PATH"])

    # 2. Windows standard location
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates.append(os.path.join(local_app_data, "Ollama", "server.log"))

    # 3. User profile ~/.ollama
    user_home = os.path.expanduser("~")
    candidates.append(os.path.join(user_home, ".ollama", "logs", "server.log"))

    # 4. WSL cross-mount access to Windows Ollama logs
    username = os.environ.get("USERNAME") or os.environ.get("USER", "julien")
    candidates.append(f"/mnt/c/Users/{username}/AppData/Local/Ollama/server.log")

    # 5. Linux system service logs
    candidates.extend([
        "/var/log/ollama/server.log",
        "/var/log/ollama.log"
    ])

    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def get_gpu_vram_smi() -> float:
    """Attempts to query GPU VRAM usage in GB via nvidia-smi or rocm-smi."""
    # Try NVIDIA
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3
        ).strip().splitlines()
        if out:
            return float(out[0]) / 1024.0
    except Exception:
        pass

    # Try AMD ROCm
    try:
        out = subprocess.check_output(
            ["rocm-smi", "--showmeminfo", "vram"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3
        ).strip()
        m = re.search(r'VRAM Total Used Memory \(B\):\s*(\d+)', out)
        if m:
            return float(m.group(1)) / (1024.0 ** 3)
    except Exception:
        pass

    return 0.0


def unload_model(host: str, model_name: str) -> None:
    """Evicts model from memory to ensure cold-start context allocation."""
    try:
        requests.post(
            f"{host}/api/generate",
            json={"model": model_name, "keep_alive": 0},
            timeout=30
        )
    except Exception:
        pass
    time.sleep(2)


def run_single_test(
    host: str,
    model_name: str,
    ctx: int,
    log_path: Optional[str],
    prompt: str,
    num_predict: int,
    temperature: float = 0.7
) -> Optional[Dict]:
    """Executes a single inference request at the specified context size."""
    ctx_label = f"{ctx // 1024}k ({ctx})" if ctx % 1024 == 0 else f"{ctx} tokens"
    print(f"\n==================================================================")
    print(f"Testing {model_name} at ctx {ctx_label} ...")
    print(f"==================================================================")

    # Note server log position prior to running request
    log_offset = 0
    if log_path and os.path.exists(log_path):
        try:
            log_offset = os.path.getsize(log_path)
        except OSError:
            log_offset = 0

    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_ctx": ctx,
            "num_predict": num_predict,
            "temperature": temperature
        }
    }

    t0 = time.time()
    try:
        resp = requests.post(f"{host}/api/generate", json=payload, timeout=600).json()
    except Exception as e:
        print(f"Error during generate request: {e}", file=sys.stderr)
        return None
    t1 = time.time()

    # Query Ollama PS endpoint for active memory split
    proc = "N/A"
    vram_gb = 0.0
    host_ram_gb = 0.0
    try:
        ps_resp = requests.get(f"{host}/api/ps", timeout=10).json()
        running = [
            m for m in ps_resp.get('models', [])
            if model_name in m.get('name', '') or m.get('name', '') in model_name
        ]
        if running:
            r = running[0]
            total_size = r.get('size', 0)
            vram_bytes = r.get('size_vram', 0)
            vram_gb = vram_bytes / (1024 ** 3)
            host_ram_gb = (total_size - vram_bytes) / (1024 ** 3)
            if total_size > 0:
                pct = (vram_bytes / total_size) * 100
                if pct >= 99.9:
                    proc = "100% GPU"
                else:
                    proc = f"{pct:.0f}% GPU / {100-pct:.0f}% CPU"
            else:
                proc = r.get('details', {}).get('processor', 'N/A')
    except Exception as e:
        print(f"Warning: could not query /api/ps: {e}", file=sys.stderr)

    # Read newly appended server.log content
    new_log = ""
    if log_path and os.path.exists(log_path):
        try:
            with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                f.seek(log_offset)
                new_log = f.read()
        except OSError:
            pass

    # Extract layer offloading info from log
    offload_m = re.findall(r'offloaded (\d+)/(\d+) layers to GPU', new_log)
    offload = f"{offload_m[-1][0]}/{offload_m[-1][1]}" if offload_m else "N/A"

    overflow_m = re.findall(r'\((\d+) overflowing\)', new_log)
    overflow = f"{overflow_m[-1]} overflowing" if overflow_m else ""

    # Parse generation speed from server.log
    eval_m = re.findall(
        r'eval time =\s*[\d\.]+ ms /\s*(\d+) tokens \(\s*[\d\.]+ ms per token,\s*([\d\.]+) tokens per second\)',
        new_log
    )
    eval_tps = float(eval_m[-1][1]) if eval_m else 0.0

    # Parse prompt eval speed from server.log
    prompt_m = re.findall(
        r'prompt eval time =\s*[\d\.]+ ms /\s*(\d+) tokens \(\s*[\d\.]+ ms per token,\s*([\d\.]+) tokens per second\)',
        new_log
    )
    prompt_tps = float(prompt_m[-1][1]) if prompt_m else 0.0

    # Parse MTP draft acceptance rate from server.log
    draft_m = re.findall(r'draft acceptance =\s*([\d\.]+)', new_log)
    draft_acc = f"{float(draft_m[-1])*100:.1f}%" if draft_m else "N/A"

    # API fallback if server.log parsing was unavailable
    if eval_tps == 0.0:
        eval_count = resp.get('eval_count', 0)
        eval_duration = resp.get('eval_duration', 1) / 1e9
        eval_tps = eval_count / eval_duration if eval_duration > 0 else 0.0

    if prompt_tps == 0.0:
        p_count = resp.get('prompt_eval_count', 0)
        p_duration = resp.get('prompt_eval_duration', 1) / 1e9
        prompt_tps = p_count / p_duration if p_duration > 0 else 0.0

    result = {
        "ctx": ctx,
        "ctx_k": ctx_label,
        "proc": proc,
        "offload": offload,
        "overflow": overflow,
        "host_ram": f"{host_ram_gb:.2f} GB",
        "vram": f"{vram_gb:.2f} GB",
        "prompt_tps": f"{prompt_tps:.1f} t/s",
        "gen_tps": f"{eval_tps:.1f} t/s",
        "draft_acc": draft_acc,
        "elapsed": f"{t1 - t0:.2f}s"
    }

    print(f"Result for {result['ctx_k']}:", flush=True)
    print(f"  Processor:   {result['proc']} (Layers: {result['offload']})", flush=True)
    print(f"  Host RAM:    {result['host_ram']} | VRAM: {result['vram']}", flush=True)
    print(f"  Prompt Eval: {result['prompt_tps']} | Generation: {result['gen_tps']} | MTP Draft Acceptance: {result['draft_acc']}", flush=True)
    print(f"  Elapsed:     {result['elapsed']}", flush=True)

    return result


def format_markdown_table(model_name: str, results: List[Dict]) -> str:
    """Formats benchmark results into a copy-paste ready Markdown table."""
    lines = [
        f"### Benchmark Results: `{model_name}`",
        "",
        "| Context Size | GPU Offload | Host RAM (CUDA_Host) | Peak VRAM | Prompt Eval Speed | Generation Speed | MTP Acceptance Rate |",
        "|---|---|---|---|---|---|---|"
    ]
    for r in results:
        lines.append(
            f"| **{r['ctx_k']}** | {r['proc']} | {r['host_ram']} | {r['vram']} | {r['prompt_tps']} | **{r['gen_tps']}** | {r['draft_acc']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Ollama Hardware & Context Scaling Benchmark Tool"
    )
    parser.add_argument(
        "model",
        nargs="?",
        default="jetelain/Qwen3.5-4B:q6",
        help="Ollama model tag to test (default: jetelain/Qwen3.5-4B:q6)"
    )
    parser.add_argument(
        "contexts",
        nargs="*",
        default=[],
        help="Context sizes in tokens or 'k' notation (e.g., 48k 64k 128k). Defaults to standard hardware sweep."
    )
    parser.add_argument(
        "--host",
        default=os.environ.get("OLLAMA_HOST", "http://localhost:11434"),
        help="Ollama server URL (default: http://localhost:11434 or $OLLAMA_HOST)"
    )
    parser.add_argument(
        "--log",
        default=None,
        help="Path to Ollama server.log (auto-detected if omitted)"
    )
    parser.add_argument(
        "--prompt",
        default="Explain how speculative decoding with multi-token prediction works in modern LLMs.",
        help="Benchmark prompt text"
    )
    parser.add_argument(
        "--num-predict",
        type=int,
        default=100,
        help="Number of tokens to generate per test (default: 100)"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature (default: 0.7)"
    )
    parser.add_argument(
        "--output",
        "-o",
        default=None,
        help="Optional file path to append/write markdown results"
    )
    parser.add_argument(
        "--no-unload",
        action="store_true",
        help="Do not evict the model between context tests"
    )

    args = parser.parse_args()

    # Normalize host URL
    host = args.host.strip()
    if not host.startswith("http://") and not host.startswith("https://"):
        host = f"http://{host}"
    host = host.rstrip("/")

    # Detect server log
    log_path = args.log or find_ollama_log()
    print(f"Connecting to Ollama at: {host}")
    print(f"Using server.log:        {log_path or 'Not found (will use API metrics fallback)'}")

    # Determine context sizes
    if args.contexts:
        contexts = [parse_context_size(c) for c in args.contexts]
    else:
        # Default representative sweep
        contexts = [49152, 65536, 73728, 79872, 81920, 98304, 114688, 131072]

    print(f"Target model:            {args.model}")
    print(f"Context sizes to sweep:  {[f'{c//1024}k' if c % 1024 == 0 else str(c) for c in contexts]}")

    results = []
    for ctx in contexts:
        if not args.no_unload:
            unload_model(host, args.model)

        r = run_single_test(
            host=host,
            model_name=args.model,
            ctx=ctx,
            log_path=log_path,
            prompt=args.prompt,
            num_predict=args.num_predict,
            temperature=args.temperature
        )
        if r:
            results.append(r)
        time.sleep(1)

    table_md = format_markdown_table(args.model, results)
    print("\n" + "=" * 80)
    print(table_md)
    print("=" * 80)

    if args.output:
        try:
            with open(args.output, "a", encoding="utf-8") as f:
                f.write(table_md + "\n")
            print(f"Markdown table saved to: {args.output}")
        except Exception as e:
            print(f"Failed to write output file {args.output}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
