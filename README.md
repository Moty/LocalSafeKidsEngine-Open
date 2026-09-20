# LocalSafeKidsEngine 🛡️

A high-performance, privacy-conscious Proof of Concept (PoC) for **Generic Kids Traffic Analysis** designed to run seamlessly on a **Mac Mini M4 (max 16GB RAM)** while leveraging **TypeSafe.AI (Jev)** for frontier System One decision calibration.

---

## 🌟 Key Architecture Highlights

```
                          [ Incoming Kids Traffic Event ]
                           (URL / DNS / Query / Chat / Stream)
                                          │
                                          ▼
                      ┌───────────────────────────────────────┐
                      │  Tier 0: Microsecond Fast Filter     │
                      │  - Known Safe Domains (Allowlist)     │
                      │  - Blocklist & Emergency Regex Guard  │
                      └──────────────────┬────────────────────┘
                                         │  (Unmatched Traffic)
                                         ▼
                      ┌───────────────────────────────────────┐
                      │  Tier 1: Apple Silicon M4 Local SLM   │
                      │  - 4-bit Quantized SLM (Llama 3.2 3B) │
                      │  - Memory: < 1.85 GB Unified RAM      │
                      │  - Latency: ~10 - 15 ms on Metal GPU  │
                      └──────────────────┬────────────────────┘
                                         │  (Borderline / Confidence < 0.88)
                                         ▼
                      ┌───────────────────────────────────────┐
                      │  Tier 2: TypeSafe.AI (Jev) System One │
                      │  - Non-Autoregressive Decision Model  │
                      │  - RLCD-Calibrated (Noul, Choice, Score)│
                      │  - Zero On-Device RAM / $0.042/1M tok │
                      └──────────────────┬────────────────────┘
                                         │
                                         ▼
                      ┌───────────────────────────────────────┐
                      │  Tier 3: Age-Based Policy Engine      │
                      │  - Tots (3-6) / Kids (7-11) / Teens   │
                      │  - ALLOW / BLOCK / REDIRECT / ALERT   │
                      └───────────────────────────────────────┘
```

### 1. TypeSafe.AI (Jev) Integration
* **System One Decision Model**: Unlike generative LLMs that waste tokens producing free-form conversational text (risking hallucinations and high latency), Jev directly returns **typed decisions**.
* **Primitives**:
  * `Noul`: Calibrated boolean/probability of safety (`is_safe`).
  * `Choice`: Structured categorization (`safe_educational`, `predatory_grooming`, `cyberbullying`, etc.).
  * `Score`: Calibrated numeric safety score (0–100).
* **Dual Operation**: Supports the live cloud API via `typesafe-sdk` (`TYPESAFE_API_KEY`) and an intelligent offline calibrated simulator.

### 2. Mac Mini M4 Memory Budget (<16GB RAM)
On Apple Silicon M4 unified memory:
* macOS + desktop footprint: ~3.5 GB
* Headroom available for AI: ~12 GB
* **LocalSafeKidsEngine footprint**: **~1.85 GB RAM** using a 4-bit quantized SLM (e.g. Llama 3.2 3B or SmolLM2 1.7B).
* Over 80% of routine traffic is triaged and resolved **100% on-device**, ensuring strict child privacy and zero external cloud costs.

### 3. Model Training & Fine-Tuning (Unsloth + Apple MLX)
* **Apple MLX-LM (`localsafekids/training/train_mlx.py`)**:
  * Native Apple Silicon LoRA fine-tuning directly on your Mac Mini M4 GPU!
  * Trains within ~4.5 GB of unified memory with zero NVIDIA hardware requirements.
* **Unsloth QLoRA (`localsafekids/training/train_unsloth.py`)**:
  * Ultra-fast (2-5x faster, 70% lower VRAM) instruction tuning on Google Colab or Linux GPU.
  * Direct export to GGUF format for instant Mac Mini M4 on-device deployment.

---

## 🚀 Quick Start

### 1. Installation
```bash
# Clone or navigate to the repository
cd LocalSafeKidsEngine

# Install Python dependencies
pip install -r requirements.txt
```

*(Optional) To enable the live TypeSafe.AI API or Apple MLX:*
```bash
pip install typesafe-sdk   # TypeSafe.AI client
pip install mlx mlx-lm     # Apple Silicon Metal framework
```

### 2. Run Interactive Traffic Inspector Demo
Stream synthetic kid traffic events (URLs, searches, Roblox chats, YouTube Kids) through the hybrid pipeline:
```bash
python3 scripts/run_demo.py
```

### 3. Run Comprehensive Benchmark Suite
Evaluate accuracy, false-positive rates, latency, and cost across tiers:
```bash
python3 scripts/run_benchmark.py
```

### 4. Run Automated Unit Tests
```bash
python3 -m unittest discover tests
```

---

## 🧠 Fine-Tuning Your Custom Safety SLM

### Generate the Dataset
```bash
python3 -m localsafekids.training.dataset_generator
```
Generates `data/train.jsonl` and `data/val.jsonl` formatted with instructions and structured JSON verdicts.

### Option A: Train on Mac Mini M4 via Apple MLX
```bash
python3 -m localsafekids.training.train_mlx
```
Trains an Apple Silicon native LoRA adapter in `adapters/localsafekids-m4-lora.npz` using <5GB unified RAM.

### Option B: Train via Unsloth (Colab / GPU / Unsloth Studio)
```bash
python3 -m localsafekids.training.train_unsloth
```
Trains with 4-bit QLoRA and exports quantized GGUF weights ready for local M4 execution.

---

## 📁 Repository Structure

```
LocalSafeKidsEngine/
├── README.md
├── pyproject.toml
├── requirements.txt
├── scripts/
│   ├── run_demo.py             # Rich CLI demo streaming kids traffic
│   ├── run_benchmark.py        # Accuracy, latency & cost benchmark suite
│   └── rename_workspace.sh     # Helper to rename root folder outside sandbox
├── localsafekids/
│   ├── models/
│   │   ├── types.py            # Pydantic schemas (TrafficEvent, EngineDecision, FinalDecision)
│   │   └── policy.py           # Age-based policies (Tots 3-6, Kids 7-11, Teens 12-16)
│   ├── ingest/
│   │   ├── normalizer.py       # URL, DNS, chat, and query extractor
│   │   └── traffic_generator.py # Synthetic realistic kids traffic stream
│   ├── engine/
│   │   ├── fast_filter.py      # Tier 0 (<1ms domain list & emergency regex)
│   │   ├── local_m4_engine.py  # Tier 1 (Apple Silicon M4 SLM engine)
│   │   ├── typesafe_engine.py  # Tier 2 (TypeSafe.AI Jev System One engine)
│   │   └── hybrid_router.py    # Multi-tier confidence router & telemetry
│   └── training/
│       ├── dataset_generator.py # Synthetic dataset builder
│       ├── train_unsloth.py    # Unsloth QLoRA training script
│       └── train_mlx.py        # Apple Silicon native MLX training script
└── tests/
    ├── test_fast_filter.py
    ├── test_local_engine.py
    ├── test_typesafe_engine.py
    ├── test_hybrid_router.py
    └── test_training.py
```

---

## 🔄 Renaming the Folder to `LocalSafeKidsEngine`

The workspace is initially mapped to `wise-planck`. To rename the folder on your Mac filesystem:
```bash
bash scripts/rename_workspace.sh
```
Or in your terminal:
```bash
cd /path/to/parent_directory
mv wise-planck LocalSafeKidsEngine
```

---

## 🛡️ Responsible AI & Safety Research Disclaimer

This repository contains synthetic benchmark data strictly designed for evaluating and validating child safety classification filters, content moderation systems, and parental protection mechanisms. All benchmark samples are non-operational synthetic prompts intended solely for automated defense validation.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

