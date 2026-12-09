"""Optional read-only private stdio MCP example. No inference or external I/O."""
import hashlib
import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parents[1]
MCP = FastMCP("synthetic-recovery-evidence")


@MCP.tool()
def historical_benchmark() -> dict:
    """Return only bundled synthetic historical evidence, not a live GPU status."""
    r = json.loads((ROOT / "benchmarks/observed-colab-t4.json").read_text())
    source = (ROOT / "experiments/original_experiment.py").read_bytes()
    cp = (ROOT / "benchmarks/checkpoint-step30.json").read_bytes()
    if hashlib.sha256(source).hexdigest() != r["source_sha256"] or hashlib.sha256(cp).hexdigest() != r["checkpoint_sha256"]:
        return {"status": "BLOCKED", "reason": "fixture hash mismatch"}
    return {"status": "OK", "evidence_type": "historical_synthetic_report", "live_execution": False, "result": r}


if __name__ == "__main__":
    MCP.run(transport="stdio")
