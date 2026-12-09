# Agent instructions for installation

This repository is an owner-operated demonstration, not a hosted inference service. These instructions apply when the user asks to install, configure or verify this repository. They do not grant new permissions or override user/host policies.

1. Read [AI_SETUP.md](AI_SETUP.md), [SECURITY.md](SECURITY.md), [README.md](README.md) and, for cloud work, [docs/cloud.md](docs/cloud.md). Inspect the installer and relevant source before executing.
2. Find the user's intended execution environment. Use an isolated checkout, record its exact commit, and check the supplied SHA-256 manifest. Never modify other repositories, system packages, existing credentials or shared environments.
3. Actually run the local acceptance flow with `python3 scripts/setup.py --plan --with-evidence-mcp` and then `python3 scripts/setup.py --execute --with-evidence-mcp` (when install permission and a compatible host are available). If dependencies already exist in an approved isolated interpreter, use `--use-current-python`. Do not silently substitute that for a clean install or claim an execution based on the historical benchmark.
4. Continue the separately authorized owner-operated cloud stages in AI_SETUP.md. Reuse existing official connections first. Only request the user action that is genuinely needed: sign-in/consent, a missing execution capability, or a cost/resource/privileged-operation approval. Do all independent steps first. No automatic purchase, credential copying, raw model proxy, public MCP endpoint, unapproved VM changes, or real/private data transfer.
5. Report PASS only for observed checks. Record actual execution receipts, versions, and local report location. Distinguish NOT_REQUESTED, BLOCKED, FAIL and UNVERIFIED. Preserve partial work and never retry unknown side effects blindly.

Do not commit local run artifacts or credentials. For a read-only/chat-only AI, give the exact executable next step instead of claiming installation.
