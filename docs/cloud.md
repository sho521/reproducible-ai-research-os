# Cloud runbook: owner-operated, bounded workflows

Reviewed 2026-12-09. This runbook describes supported interfaces, not a packaged hosted service. Exact provider availability, permissions, models, quotas, prices and commands may change. Verify with the linked official documentation before provisioning. The earlier private implementation used an always-on VM and official Colab MCP; this public package does not include its private deployment configuration or provider-account bridge.

For an execution-capable AI, use [AI_SETUP.md](../AI_SETUP.md) as the step-by-step acceptance workflow. Run the local setup and report first; cloud stages are explicitly scoped and authorized separately. Do not count a local MCP demo as a verified tunnel or Antigravity integration.

## A. Separate reasoning and execution

1. Predefine the question, data permissions, fixed split/seed, comparison baseline, resource ceiling, failure modes and end condition. Review proposed code before running it.
2. Obtain a bounded design review using a permitted official tool. For Antigravity, install the official CLI and authenticate on the same machine using its supported login. Consult [headless mode](https://antigravity.google/docs/cli/headless/) and [FAQ](https://antigravity.google/docs/faq/). Use your own account, pin an available model and explicit timeout, disable any paid fallback if required by your budget, and restrict tools and data access in the documented settings. Never disable permission checks or copy tokens between machines.
3. Pass only public/synthetic or explicitly permitted material. A review can identify weaknesses; it does not establish truth. On error or uncertain receipt, record UNVERIFIED and stop or use an explicitly documented fallback. Do not manufacture a PASS.
4. Provider policy permits supported official CLI/agent interfaces but prohibits converting personal entitlements into a raw model proxy, copying credentials into other clients, or pooling/sharing/reselling access. See [Antigravity terms](https://antigravity.google/terms/) and the FAQ. Do not expose a generic inference endpoint. Use official separately authorized APIs for programmatic inference backends.

## B. Official Colab MCP (remote, not the browser-bridge variant)

Read Google's [Colab MCP reference](https://developers.google.com/colab/api/reference/mcp) and [Colab FAQ](https://research.google.com/colaboratory/faq.html). Enable the service and authenticate through the supported host's Google OAuth flow. The official remote endpoint is `https://colaboratory.googleapis.com/mcp`. Availability of paid GPUs and runtime lifetimes is not guaranteed. A runtime token expiring does not automatically imply that the user must sign in again; use the provider's supported refresh path.

Example operator sequence (tool names as in the official reference; use the actual host's tool schema):

| Stage | Operation and acceptance gate |
|---|---|
| Preflight | `get_subscription`, `list_runtimes`, `list_runtime_specs`; confirm eligibility and actual budget. Reuse an owned compatible idle runtime when appropriate. |
| Allocate | `create_runtime` with eligible spec and a fresh stable UUID requestId; record the returned runtime ID. CPU first. Only allocate GPU when justified. |
| Isolate | `create_session` on the selected runtime; record its session ID. Do not use someone else's kernel. |
| Train | `execute_code` on that session, with a new executionId for each logical call. Run the verified `initial` stage of this project and capture JSON/checkpoint. |
| Persist | Copy checkpoint, source, settings and manifest to private durable storage. Verify byte count and SHA-256 by readback. Keep expected hashes independent of untrusted inputs. |
| Release | Only after verified save, delete the dedicated test runtime that the operator authorized for deletion. Confirm absence via `list_runtimes`. |
| Resume | Allocate a distinct eligible runtime; verify its actual device, restore source and checkpoint with verified hashes and run only remaining updates. Compare with uninterrupted controls. |
| Close | Persist results, verify readback, release only owned dedicated resources, confirm status and review the metrics. |

### Run the same source in a Colab kernel

This example assumes the operator has already placed the trusted repository in the runtime (using a supported file-transfer or notebook workflow). Do not put long-lived credentials in a notebook or execute unreviewed model-generated code. The experiment is offline once dependencies and files are present.

```python
# In the repository directory, after verifying source and dependencies:
import subprocess, sys
subprocess.run([sys.executable, 'run.py', 'initial', '--out-dir', 'first'], check=True)
```

Save `first/checkpoint-step30.json` and `first/initial-result.json` outside the runtime. In the next runtime, restore the exact bytes, then use the `resume` command from the README with the recorded digest. Keep the saved file until the new result is verified. For small JSON the controller may relay the bounded text through MCP; for larger files use the provider's documented authenticated transfer, not giant base64 pasted into chat. Never treat an in-memory variable or a file on a disposable runtime as durable storage.

### Retry and failure semantics

- `create_runtime` timeout: reuse the **same requestId** and unchanged request to observe the original allocation; do not create duplicates.
- `execute_code` timeout/UNAVAILABLE: use the **same session, executionId and code** to reconnect to the unresolved invocation. Once a result has been returned, reusing an executionId may execute code again. Do not blindly retry completed calls.
- GPU unavailable, quota insufficient, invalid/unknown cost: stop or use a pre-approved CPU fallback. Do not purchase capacity automatically.
- Save failure: do not deliberately delete the only complete state. A runtime can still expire; checkpoint at appropriate intervals. Test interrupted writes, rotating generations and restore before long runs.

## C. Private MCP tunnel and VM recovery (optional example)

See [OpenAI Secure MCP Tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels) and [plugin testing](https://developers.openai.com/plugins/deploy/connect-chatgpt). Use only a private custom MCP in your own workspace. The tunnel runs outbound and does not require exposing inbound ports. It is not for public plugin distribution.

1. Create a private tunnel in your authorized Platform organization/workspace. Use a distinct least-privilege runtime key with Tunnels Read + Use, not a management key. Install the supported `tunnel-client` from the official distribution and consult `tunnel-client help quickstart`.
2. Create a dedicated unprivileged service account and Python environment on a private VM. Install `requirements-mcp.txt`. The optional `mcp/evidence_server.py` exposes only the bundled historical synthetic report; it is **not** a model bridge. Configure stdio using the officially documented named profile and your own tunnel identifier. Example template, paths/ID must be replaced:

```bash
tunnel-client init --sample sample_mcp_stdio_local \
  --profile research-evidence \
  --tunnel-id "$YOUR_PRIVATE_TUNNEL_ID" \
  --mcp-command "/opt/research-os/.venv/bin/python /opt/research-os/mcp/evidence_server.py"
```

3. Supply the runtime credential via the client's documented secret-reference mechanism. Never enter it in a prompt, public command history, repository or log. The optional systemd example in `deploy/` shows encrypted-credential injection; verify your installed client accepts the credential file reference and configure that profile accordingly. Adapt the unit to the real service account, paths and profile; it is not a one-click installer. Run `tunnel-client doctor --profile research-evidence --explain`; check the loopback readiness/polling and private workspace association. Authenticate at the actual private MCP endpoint when required; the read-only synthetic fixture example does not grant broader access.
4. In ChatGPT, add a private custom MCP server using the Tunnel connection and your own tunnel. Refresh tools. Call `historical_benchmark` and inspect the actual receipt. This reports historical data only, not a new training run.
5. After verifying service enablement, reboot the dedicated VM once, confirm the boot identity changed and service recovered. Close the SSH session and repeat an actual MCP call from another client. Record failures honestly. The optional public template has not been deployed during the release CPU test; the historical 6/6 result refers to the prior private implementation.

Never expose the tunnel/admin listener to the public internet. VM billing, operating-system updates, provider service changes and credential revocation remain operational risks.

## D. Independent review and promotion

Use [review prompt](review-prompt.md) for a second model or human reviewer. Only include permitted synthetic metrics or approved text. Require actual execution receipts and frozen criteria, distinguish observed and inferred claims, and record critique plus a decision. A successful review is not proof of external validity. Save code/data/checkpoint hashes, environment, test IDs, measured cost if known, and exceptions. Keep the prior result immutable; new attempts get their own identities.
