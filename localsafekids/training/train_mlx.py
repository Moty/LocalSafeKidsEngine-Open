"""Apple Silicon Native M4 Training Script using MLX-LM.
Fine-tunes a kid safety SLM natively on macOS using Apple Metal and unified memory (<5GB RAM).
"""

import os
import sys
import subprocess
import shutil

def prepare_mlx_data(data_dir: str = "data", mlx_data_dir: str = "data/mlx") -> str:
    """Formats datasets to match MLX-LM training format (train.jsonl, valid.jsonl)."""
    os.makedirs(mlx_data_dir, exist_ok=True)
    train_src = os.path.join(data_dir, "train.jsonl")
    val_src = os.path.join(data_dir, "val.jsonl")

    if not os.path.exists(train_src):
        from .dataset_generator import SafetyDatasetGenerator
        print(f"[*] Generating synthetic kid traffic dataset in {data_dir}...")
        SafetyDatasetGenerator.export_dataset(data_dir)

    train_dst = os.path.join(mlx_data_dir, "train.jsonl")
    val_dst = os.path.join(mlx_data_dir, "valid.jsonl")

    shutil.copyfile(train_src, train_dst)
    shutil.copyfile(val_src, val_dst)
    print(f"[+] Prepared MLX training data in: {mlx_data_dir}")
    return mlx_data_dir


def run_mlx_training(
    model_name: str = "mlx-community/Llama-3.2-3B-Instruct-4bit",
    data_dir: str = "data/mlx",
    adapter_path: str = "adapters/localsafekids-m4-lora.npz",
    iters: int = 150,
    batch_size: int = 2,
    lora_layers: int = 16,
    learning_rate: float = 1e-4,
):
    """
    Executes native Apple Silicon LoRA fine-tuning directly on the M4 GPU.
    Runs within ~4.5GB of unified memory.
    """
    try:
        import mlx.core as mx
        import mlx_lm
    except ImportError:
        print("\n[!] Apple MLX dependencies not found in current environment.")
        print("To install on your Mac Mini M4:")
        print("  pip install mlx mlx-lm\n")
        return False

    prepare_mlx_data("data", data_dir)
    os.makedirs(os.path.dirname(adapter_path) or ".", exist_ok=True)

    print(f"\n{'='*70}")
    print(f"[*] Launching Apple Silicon Native M4 LoRA Fine-Tuning")
    print(f"    Base Model: {model_name}")
    print(f"    Training Data: {data_dir}")
    print(f"    Max Unified Memory Allocated: ~4.5 GB (out of 16 GB M4)")
    print(f"    Iterations: {iters} | Batch Size: {batch_size} | Layers: {lora_layers}")
    print(f"{'='*70}\n")

    cmd = [
        sys.executable,
        "-m", "mlx_lm.lora",
        "--model", model_name,
        "--train",
        "--data", data_dir,
        "--iters", str(iters),
        "--batch-size", str(batch_size),
        "--lora-layers", str(lora_layers),
        "--learning-rate", str(learning_rate),
        "--adapter-path", adapter_path,
    ]

    print(f"[*] Executing command:\n    {' '.join(cmd)}\n")
    try:
        subprocess.run(cmd, check=True)
        print(f"\n[+] Fine-tuning successful! Adapter saved to: {adapter_path}")
        print(f"[*] To fuse into a standalone model for on-device deployment:")
        print(f"    python -m mlx_lm.fuse --model {model_name} --adapter-path {adapter_path} --save-path models/localsafekids-m4-fused")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[-] Training encountered an error: {e}")
        return False


if __name__ == "__main__":
    run_mlx_training()
