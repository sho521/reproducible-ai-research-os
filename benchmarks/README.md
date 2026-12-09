# Evidence and provenance

## Historical pilot (2026-12-08 to 2026-12-09)

The author-operated private setup reported successful systemd-backed recovery after a real VM reboot and direct MCP invocation after SSH closure. Six research/development acceptance checks passed. Those private deployment settings are deliberately excluded. This is a first-party historical observation, not independent certification of the optional public MCP example.

The synthetic Colab experiment uses 64 train rows, 16 holdout rows, float64 SGD with momentum, and deterministic step-indexed batches. CPU ran through step 30; the 611-byte JSON checkpoint was saved to private storage, verified by SHA-256, and the original runtime was deleted. A distinct Tesla T4 runtime resumed to step 60 and compared the result with uninterrupted CPU and T4 controls. All nine checks passed. The two dedicated test runtimes were subsequently deleted. The independent design-review attempt was UNVERIFIED (91.885 s); the controller fixed the protocol instead. The independent post-run review completed in 37.823 s, based on the reported metrics, not independent execution.

- Original source SHA-256: `a8bb72d40b98c192f3145b49f8e699fe5c1de0a7c9c5a436feab94761afff4e9`
- Original checkpoint SHA-256: `b644d5a627b38cf26e24857cb5848b5543f6f8e15820f5fa52242ada2421eeb7`
- `observed-colab-t4.json` contains the historical result, with runtime/execution identifiers omitted. It is a derived public report, not byte-identical to the private result record. No private access links or logs are published.

The code and checkpoint are original synthetic fixtures, not data from a real study or investment strategy. The public runner preserves them and verifies their hashes. Do not alter them and still claim equivalence. Python assertions are part of the unchanged experimental fixture, so the public CLI rejects optimized Python.

## Release validation

See `release-validation.json` for a new CPU test of the public code. It is separate from the historical GPU observation and does not re-attest the private MCP deployment, Google authentication, or GPU allocation. The public evidence-server and systemd files are optional templates; the CPU test suite does not deploy them. The experiment is not a model-quality or compute-speed benchmark.
