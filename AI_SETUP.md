# AI-assisted setup — start here

Give this repository URL and the request below to an AI agent that has terminal/computer access to the machine where you want to install. A chat-only assistant cannot install software or authorize cloud accounts.

## Copy this request

> Set up https://github.com/sho521/reproducible-ai-research-os for me. Read AGENTS.md, AI_SETUP.md and SECURITY.md, inspect the code, then actually execute the setup and acceptance checks in an isolated directory. First complete the local CPU and read-only MCP demo. Then configure and verify my own Antigravity and Colab connections, and the private evidence tunnel if my host supports it and I authorize the infrastructure. Reuse my existing eligible resources and account sessions. Do not stop at instructions if you have the required tools. Ask me only for necessary sign-in, missing access, or explicit approval for cost, infrastructure changes, or resource deletion. No new charges, shared credentials, public inference proxy, or real/private data. Return the actual check results, remaining blockers and saved evidence.

日本語: 「このリポジトリの AGENTS.md・AI_SETUP.md・SECURITY.md を読み、説明で終わらずセットアップと実機テストまで行って。既存の本人専用接続を優先し、認証・費用・インフラ変更・削除に必要な承認だけ私に求めて。実測した合否と未完了項目を報告して。」

## 0. Choose the scope

| Scope | What completes it | Prerequisites and costs |
|---|---|---|
| Core (default) | Local synthetic CPU training, save, separate-process restore and controls | Python and a supported POSIX host. Internet for package installation only; no cloud/model account. |
| Local evidence MCP | Real stdio initialization, tools/list and historical_benchmark call | Core host and official MCP Python package. Does not execute training or inference. |
| Owner reasoning | One actual bounded synthetic design/review via official Antigravity harness | Own authorized Google account or approved official provider; quotas and fees depend on plan. |
| Colab recovery | Official Colab MCP execution, external save/readback, new-runtime restore and release | Own authorized Colab connection, durable storage and explicitly approved resource budget. CPU first; GPU optional. |
| Private evidence tunnel | Actual ChatGPT call to the private evidence MCP, optionally recovery after VM reboot | Supported ChatGPT workspace/Platform permissions; authorized host, network and billing. |

Do not imply every scope is free. Default to local work and read-only cloud discovery. Obtain approval before provisioning resources that might incur charges, installing into shared/system locations, rebooting a VM, or deleting a runtime. If the user asks only for the local setup, skip cloud. If full cloud setup is requested, continue every permitted stage, independently of any other blocked stage.

## 1. Local setup (execute, do not just describe)

In a new user-approved project directory:

```sh
git clone https://github.com/sho521/reproducible-ai-research-os.git
cd reproducible-ai-research-os
git rev-parse HEAD
python3 scripts/setup.py --plan --with-evidence-mcp
python3 scripts/setup.py --execute --with-evidence-mcp
```

Inspect the code and compare the commit with the intended public GitHub source before running it. The installer verifies the checkout manifest, creates a fresh virtual environment under an exclusive runs/setup-* directory, installs pinned top-level packages, runs the test suite, launches two separate training processes, verifies the new checkpoint digest and the 9 recovery checks, optionally calls the real read-only MCP, and writes setup-report.json. It never creates a cloud account or downloads a provider credential. `--use-current-python` is an explicit offline/managed-environment alternative, requiring preinstalled torch and (when requested) mcp. It installs nothing and reports actual dependency versions. A passed reuse test does not prove a fresh dependency install. On failure, inspect the per-stage log rather than deleting or reusing the run directory.

Recommended fresh-install target: standard CPython 3.11–3.13 on Linux x86_64/aarch64 (including supported WSL2 Linux) or macOS 14+ ARM64. This is a supported-install target, not a claim that every combination has been tested. Intel Mac, native Windows, Python variants and unusual filesystems require separate compatibility validation. For PyTorch wheels see https://pytorch.org/get-started/previous-versions/. Network/space limits can prevent installation; do not compile PyTorch from source or install OS packages without separate authorization.

Local success requires an actual exit code 0 and a new setup-report.json with CPU tests PASS, restore PASS (9 checks), and, if selected, evidence_mcp PASS. Read the report, not just the process launch.

## 2. Owner-operated reasoning via official Antigravity

Use the official installation/authentication instructions: https://antigravity.google/docs/install/?tab=cli ; headless mode: https://antigravity.google/docs/cli/headless/ ; policy FAQ: https://antigravity.google/docs/faq/ ; pricing: https://antigravity.google/pricing/.

- Discover an already installed official CLI or supported owner-operated connection. Inspect its version and help. If missing, install the official supported binary in an approved user-owned environment; no credential extraction, copying or unofficial endpoints.
- Authenticate interactively in the actual execution environment if the official CLI requires it. The user must perform account consent/secret entry. Check actual model availability, usage and paid fallback settings using supported controls. Stop before an unknown or extra cost.
- Run one bounded official headless agent task on synthetic information, in an isolated working directory with documented restrictions on file, shell, Web and external tool access. Example task: review the recovery test's frozen criteria and explain one limitation. Use the review template in docs/review-prompt.md. Follow the installed CLI's documented flags (including timeout and output format); do not guess unsupported flags. Inspect returned status, output and elapsed time. Never use model output as a shell command.
- After the Colab run, optionally provide the actual synthetic metrics to the official reviewer and record critique and receipt. A failed/unknown attempt is not a successful review. Check an unresolved receipt before another attempt.

This does not implement the author's private Antigravity connector. Supported owner-operated agent tasks are distinct from a shared/raw inference backend; use a separately authorized official model API if you need such a backend. No user tokens may be reused in third-party clients.

## 3. Colab MCP recovery (with the user's existing approved resources)

Discover the official Colab MCP tools in the AI host. If not connected, use the host's supported Google OAuth connection and service enablement, following https://developers.google.com/colab/api/reference/mcp and the official linked setup documentation. The endpoint is https://colaboratory.googleapis.com/mcp. Do not simulate a missing tool or print runtime tokens.

1. Read get_subscription, list_runtimes and list_runtime_specs. Record the actually eligible CPU spec and owner-approved budget. Confirm use of a dedicated runtime/session; do not disrupt user notebooks. If the user wants CPU only, do not allocate a GPU.
2. Create/reuse the authorized runtime via create_runtime (one stable UUID requestId per logical allocation; use actual returned runtime name), then create_session. Use execute_code with one session and a new UUID executionId per logical call. Verify the runtime's actual Python/PyTorch/device; do not replace packages in a shared kernel.
3. In that runtime, put the trusted repository at the same recorded commit through an approved transfer or clone workflow, and verify the source and checkpoint hashes from a trusted copy. Run the initial CLI stage, with a new output directory, using the runtime's interpreter. Capture initial-result.json, checkpoint-step30.json and SHA-256. No external data is needed. Use small text-only transfer for this 611-byte synthetic checkpoint; use provider-supported authenticated file transfer for larger data.
4. Store those exact bytes and the digest in approved **external private durable storage**, not just the disposable runtime. Verify byte-for-byte readback/hash. Save the receipt and distinguish the storage owner's access scope. Do not delete any runtime until the checkpoint is independently recoverable and deletion of that dedicated runtime is authorized.
5. For a full recovery test, allocate a distinct approved runtime (CPU by default; GPU only by explicit approval). Restore the exact bytes; verify source and checkpoint digests and run resume using the recorded digest and a new output directory. Confirm restored_step=30, final_step=60, status=PASS, all nine checks, state delta <= 1e-10 and held-out MSE < 0.02. The original historical checkpoint is a fixture, not a substitute for the new checkpoint in this cross-runtime test.
6. Persist/read back final result, then close only authorized owned test resources; verify their absence. Record resource IDs privately, actual device, versions, cost/units if known, and evidence. Pass only permitted synthetic summaries to the reviewer.

Use the actual connector schema, not guessed tool names or IDs. On create_runtime timeout, observe the same request; on execute_code timeout/UNAVAILABLE reattach with unchanged session, code and executionId while unresolved. After results have been returned, reusing the executionId can run code again. No blind duplicate allocation, retries or deletion. If no official connector/approval is available, mark BLOCKED; a local test or existing fixture cannot attest Colab recovery.

## 4. Optional private evidence tunnel

For the public package's read-only historical evidence tool (not a model proxy), follow [docs/cloud.md](docs/cloud.md) section C and current official https://developers.openai.com/api/docs/guides/secure-mcp-tunnels . Install/verify the official tunnel-client, confirm organization/workspace association and least-privilege access, then configure the actual stdio command pointing to the verified evidence_server.py and isolated Python environment from stage 1. Use a new dedicated profile only if needed; keep secrets in supported local references and never expose inbound ports. The user supplies credentials locally and approves any persistent service or VM reboot. Run doctor and readiness checks, register the private custom MCP in the supported ChatGPT host, and actually call historical_benchmark. A local MCP PASS alone is not a cloud tunnel PASS. For optional persistence, verify boot identity changes, systemd auto-recovery and a successful tool call after SSH closure, without reauthentication or manual service startup; do not modify unrelated services.

## 5. Completion receipt

Return a table for all requested scopes with PASS / FAIL / BLOCKED / UNVERIFIED / NOT_REQUESTED; report actual versions, commit, test counts, initial/resumed metrics, checkpoint digest, durable-storage readback, remaining resources, cost if known, and the exact minimal next action for any blocker. Never output secrets, access tokens, private identifiers or unsanitized logs publicly. Do not claim universal one-click cloud installation: tools, authentication, subscriptions, quotas and explicit permissions vary by user. Local artifacts remain in the ignored runs directory. Preserve historical evidence and do not rewrite benchmarks to conceal failures.
