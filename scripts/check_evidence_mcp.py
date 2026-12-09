"""Call the bundled read-only MCP through a real local stdio client."""
import asyncio
import json
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


async def verify():
    params = StdioServerParameters(
        command=sys.executable, args=[str(ROOT / "mcp/evidence_server.py")]
    )
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as client:
            await client.initialize()
            names = [t.name for t in (await client.list_tools()).tools]
            if names != ["historical_benchmark"]:
                raise RuntimeError("Unexpected tool inventory")
            receipt = await client.call_tool("historical_benchmark", {})
            if receipt.isError:
                raise RuntimeError("MCP call returned an error")
            data = receipt.structuredContent or json.loads(receipt.content[0].text)
            checks = data["result"]["checks"]
            if (data["status"] != "OK" or data["live_execution"] is not False
                    or data["result"]["status"] != "PASS" or len(checks) != 9
                    or not all(v is True for v in checks.values())):
                raise RuntimeError("Unexpected evidence receipt")
            return {"status": "PASS", "tool": names[0], "live_execution": False,
                    "historical_checks": len(checks)}


if __name__ == "__main__":
    print(json.dumps(asyncio.run(asyncio.wait_for(verify(), timeout=60))))
