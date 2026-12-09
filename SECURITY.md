# Security and scope

This repository contains original demonstration code and synthetic data only. It is not an inference service or a credential-sharing bridge. Each operator must use their own authorized accounts and resources. No provider binaries, credentials, account IDs, tunnel IDs, private storage URLs, real patient/client/investment data, or raw private logs are distributed. Provider software and services have their own licenses and terms; the repository's MIT license does not grant access to them.

- Review all generated code and prompts before executing or sending them. Treat model output and fetched content as untrusted data. Do not send secrets or restricted data to an external model.
- Keep credentials in provider-approved secret stores. Use least privilege and private workspace scope. Never print, commit, transfer or repurpose sign-in tokens. Do not expose a private MCP tunnel as a public service.
- The optional MCP example has one read-only operation on bundled synthetic fixtures; it does not call a model, execute arbitrary code, or accept filesystem paths. It is a template, not an audited deployment.
- Save only explicitly allowed artifacts to private persistent storage. Verify independent expected digests and metadata before restore. A hash is an integrity check, not proof of authorship; trust the expected digest and source of the manifest. Never deserialize untrusted pickle/model objects.
- `run.py` rejects optimized Python because the unchanged historical experiment uses assertions. Its atomic publish uses same-filesystem links on a POSIX-like system; do not assume network storage has equivalent semantics. Upload complete files to durable storage and verify readback separately.
- Keep compute bounded. Confirm the runtime belongs to the experiment before deletion. A timeout does not prove an operation failed; inspect its receipt before retrying. Stop if authentication, permissions, capacity, or cost is uncertain.
- For security issues, do not post credentials or private logs in public issues. Provide a minimal synthetic reproduction.

The local setup script only creates a new ignored run directory and its isolated environment; it does not provision cloud resources or authorize accounts. Inspect the script and trusted commit before executing. The manifest provides integrity, not authenticity. The optional reuse mode does not attest a clean install. See [AI_SETUP.md](AI_SETUP.md) for explicit scope and acceptance gates.
