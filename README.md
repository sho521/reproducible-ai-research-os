# Reproducible AI Research OS

**A small, evidence-first workflow for reasoning, on-demand compute, durable checkpoints, and independent review.**

[日本語ガイド](docs/ja.md) · [Cloud runbook](docs/cloud.md) · [Security](SECURITY.md) · [Evidence](benchmarks/README.md)

A research assistant can generate an excellent hypothesis and still lose an entire experiment when a GPU runtime disappears. This project separates reasoning from numerical execution, preserves exact experiment state outside disposable compute, and treats a successful AI review as a review—not empirical proof.

## Install with your AI agent

**Send the repository URL and [AI_SETUP.md](AI_SETUP.md) to an AI agent with terminal access.** The agent can execute the local setup, verify checkpoints and the MCP call, then guide or carry out the authorized cloud stages. [AGENTS.md](AGENTS.md) is the agent entry point. No cloud account is needed for the local demo.

```sh
git clone https://github.com/sho521/reproducible-ai-research-os.git
cd reproducible-ai-research-os
python3 scripts/setup.py --plan --with-evidence-mcp
python3 scripts/setup.py --execute --with-evidence-mcp
```

The script creates an isolated virtual environment, verifies the SHA-256 manifest, runs the CPU suite, performs checkpoint recovery and tests the optional local evidence MCP. Each execution writes a new ignored `runs/setup-*/setup-report.json` and private logs. Use `--use-current-python` only with a compatible preinstalled environment; it skips dependency installation. Fresh-install targets: CPython 3.11–3.13, Linux x86_64/aarch64 or macOS 14+ ARM64. See the setup guide for actual acceptance gates, supported cloud interfaces and authorization requirements. This is not a one-click installer for the author's private cloud connector. A chat-only AI cannot perform installation without tools.

## Architecture

```mermaid
flowchart LR
  A[Research orchestrator] --> B[Independent design review]
  B --> C[CPU or GPU experiment]
  C --> D[Private durable checkpoint]
  D --> E[Fresh runtime / resume]
  E --> F[Reference comparison]
  F --> G[Independent result review]
  G --> H[Decision and evidence]
```

The portable example runs without a model subscription, API credentials, or network calls after installing PyTorch. The cloud runbook describes how an owner can combine supported Antigravity CLI, official Colab MCP, private storage and an optional private evidence MCP. It deliberately does **not** distribute a personal-subscription model proxy or an autonomous provisioning service.

## Observed results — 2026-12-09

| Historical synthetic acceptance test | Observed result |
|---|---:|
| Separate cloud reasoning service acceptance | 6/6 checks |
| Reasoning after VM reboot and SSH closure | successful; 11.715 s arithmetic test |
| Colab recovery | CPU 30 steps → deleted runtime → fresh Tesla T4 → 60 steps |
| Checkpoint size | 611 bytes |
| Held-out MSE, before → step 30 → step 60 | 1.77360625 → 0.00117822 → 0.00094030 |
| Max state delta vs uninterrupted CPU | 8.67e-19 (threshold 1e-10) |
| Max state delta vs uninterrupted T4 | 0 |
| Recovery checks | 9/9 passed |
| Dedicated test runtimes remaining | 0 |
| Independent post-run review | completed in 37.823 s |
| Initial design-review attempt | UNVERIFIED (91.885 s); fixed by the orchestrator instead |

These are observations from the earlier private pilot, not a claim of current provider availability, speedup, AI quality, or production-grade reliability. The original synthetic experiment and checkpoint are byte-for-byte preserved. The T4 result is a sanitized historical report. New local tests are reported separately in [benchmark notes](benchmarks/README.md).

## Quick start (CPU, no cloud account)

Python 3.10+ on a POSIX-like system. Install a compatible CPU PyTorch wheel using the [official installer](https://pytorch.org/get-started/locally/). The release CPU validation uses PyTorch 2.10.0; historical Colab used a different build. Do not assume bitwise identity between arbitrary versions or devices.

```bash
python -m venv .venv
source .venv/bin/activate
## Linux CPU (macOS ARM64: omit --index-url; use the official platform instructions)
python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
python -m unittest discover -s tests -v
mkdir -p runs
python run.py initial --device cpu --out-dir runs/first
```

Record the `checkpoint_sha256` from the initial result in a trusted manifest. Copy the checkpoint and manifest to separately durable storage and confirm the uploaded bytes independently. The next command is a separate process and never reconstructs step 30:

```bash
python run.py resume \
  --checkpoint runs/first/checkpoint-step30.json \
  --expected-sha256 '<digest from the verified manifest>' \
  --device cpu --out-dir runs/resumed
```

For the included historical fixture:

```bash
python run.py resume \
  --checkpoint benchmarks/checkpoint-step30.json \
  --expected-sha256 b644d5a627b38cf26e24857cb5848b5543f6f8e15820f5fa52242ada2421eeb7 \
  --device cpu --out-dir runs/historical-replay
```

Use `--device cuda` only when a CUDA-compatible PyTorch build and an authorized GPU are available. The output directory must not already exist. A failed or partial directory is not a verified checkpoint: inspect it, preserve evidence, and choose a new run directory only after resolving the failure. Run without `python -O`.

## What this demonstrates (and does not)

- Fixed synthetic data, split, seed, update schedule and evaluation thresholds; exact weights, bias and momentum restore; SHA-256, schema and step validation; comparison against uninterrupted controls.
- A controller can use independent reasoning for design and audit while numerical code produces measurable evidence. Independent model output is not independent experimental execution.
- It does not establish general ML performance, lower compute cost, training speed, causal validity, reliable large-model recovery, indefinite authentication, real-time data access, or end-to-end autonomous scheduling. Large training needs optimizer/scheduler/scaler/RNG/sampler state and large-file transfer tests.

## Project layout

- `experiments/original_experiment.py` — unchanged synthetic pilot algorithm.
- `run.py` — bounded, non-overwriting, hash-verifying local runner.
- `tests/` — CPU acceptance and failure-mode tests.
- `benchmarks/` — sanitized historical evidence and provenance.
- `docs/` — reproducible cloud and review workflows, Japanese guide.
- `mcp/evidence_server.py`, `deploy/` — optional private, read-only evidence server and deployment template, not the private production connector.

## License

Original repository code and documentation: MIT. Third-party tools and services remain subject to their own terms. This is an independent demonstration, not an official Google or OpenAI product.
