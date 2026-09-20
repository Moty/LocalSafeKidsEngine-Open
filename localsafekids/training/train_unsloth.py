"""Unsloth Fast QLoRA Training Script for Kids Traffic Safety SLM.
Optimized for 2-5x faster training, ~70% lower VRAM usage (<6GB VRAM).
Can run in Google Colab (free T4/A100), NVIDIA Cloud instances, or via Unsloth Studio.
"""

import os
import sys

def train_with_unsloth(
    model_name: str = "unsloth/Llama-3.2-3B-Instruct",
    data_dir: str = "data",
    output_dir: str = "models/localsafekids-llama-3b-lora",
    max_seq_length: int = 1024,
    batch_size: int = 2,
    gradient_accumulation_steps: int = 4,
    epochs: int = 3,
    learning_rate: float = 2e-4,
    export_gguf_for_mac: bool = True,
):
    """
    Fine-tunes a kid safety SLM using Unsloth and exports GGUF quantized weights for Mac Mini M4.
    """
    try:
        from unsloth import FastLanguageModel
        from unsloth.chat_templates import get_chat_template
        from datasets import load_dataset
        from trl import SFTTrainer
        from transformers import TrainingArguments
    except ImportError as e:
        print("\n[!] Unsloth dependencies not installed in current environment.")
        print("To run this training script:")
        print("1. In Google Colab or Linux with GPU: pip install \"unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git\"")
        print("2. On macOS with Unsloth Studio: curl -fsSL https://unsloth.ai/install.sh | sh")
        print(f"Details: {e}\n")
        return False

    print(f"[*] Initializing Unsloth FastLanguageModel with {model_name} (4-bit QLoRA)...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_name,
        max_seq_length=max_seq_length,
        dtype=None,  # Auto-detect Float16 / Bfloat16
        load_in_4bit=True,
    )

    # Attach LoRA adapters
    print("[*] Configuring PEFT LoRA adapters (rank 16, target modules: all linear layers)...")
    model = FastLanguageModel.get_peft_model(
        model,
        r=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=16,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=42,
    )

    # Configure chat template
    tokenizer = get_chat_template(
        tokenizer,
        chat_template="llama-3.1",
        mapping={"role": "role", "content": "content", "user": "user", "assistant": "assistant"},
    )

    def formatting_prompts_func(examples):
        convos = examples["messages"]
        texts = [tokenizer.apply_chat_template(convo, tokenize=False, add_generation_prompt=False) for convo in convos]
        return {"text": texts}

    # Ensure dataset exists
    train_file = os.path.join(data_dir, "train.jsonl")
    val_file = os.path.join(data_dir, "val.jsonl")
    if not os.path.exists(train_file):
        from .dataset_generator import SafetyDatasetGenerator
        print(f"[*] Generating training dataset in {data_dir}...")
        SafetyDatasetGenerator.export_dataset(data_dir)

    print(f"[*] Loading dataset from {data_dir}...")
    dataset = load_dataset("json", data_files={"train": train_file, "validation": val_file})
    dataset = dataset.map(formatting_prompts_func, batched=True)

    # Configure Trainer
    print("[*] Starting SFTTrainer execution...")
    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        dataset_text_field="text",
        max_seq_length=max_seq_length,
        dataset_num_proc=2,
        packing=False,
        args=TrainingArguments(
            per_device_train_batch_size=batch_size,
            gradient_accumulation_steps=gradient_accumulation_steps,
            warmup_steps=5,
            num_train_epochs=epochs,
            learning_rate=learning_rate,
            fp16=not FastLanguageModel.is_bfloat16_supported(),
            bf16=FastLanguageModel.is_bfloat16_supported(),
            logging_steps=1,
            optim="adamw_8bit",
            weight_decay=0.01,
            lr_scheduler_type="linear",
            seed=42,
            output_dir=output_dir,
            save_strategy="epoch",
            report_to="none",
        ),
    )

    trainer_stats = trainer.train()
    print(f"[+] Training complete! Train stats: {trainer_stats}")

    # Save fine-tuned LoRA weights
    print(f"[*] Saving adapter weights to {output_dir}...")
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)

    # Export to GGUF format for Mac Mini M4 deployment
    if export_gguf_for_mac:
        gguf_dir = os.path.join(output_dir, "gguf_q4_k_m")
        print(f"[*] Exporting GGUF q4_k_m quantized model for Mac Mini M4 to {gguf_dir}...")
        model.save_pretrained_gguf(
            gguf_dir,
            tokenizer,
            quantization_method="q4_k_m",
        )
        print(f"[+] GGUF model ready for M4 inference in: {gguf_dir}")

    return True


if __name__ == "__main__":
    train_with_unsloth()
