import json
import logging
import statistics
import time
from pathlib import Path

from app.config import get_settings
from app.db import initialize
from app.mcp_client import MCPToolGateway
from app.tools.orders import get_order_status

logger = logging.getLogger(__name__)


def measure_in_process(rounds: int = 3) -> list[float]:
    connection = initialize()
    try:
        latencies = []
        for _ in range(rounds):
            started = time.perf_counter()
            get_order_status("ORD-1001", "cust-001", connection)
            latencies.append(time.perf_counter() - started)
        return latencies
    finally:
        connection.close()


def measure_mcp(rounds: int = 3) -> list[float]:
    settings = get_settings().model_copy(
        update={
            "MCP_CUSTOMER_ID": "cust-001",
            "MCP_DB_PATH": "supportops.db",
            "MCP_TRANSPORT": "stdio",
        }
    )
    gateway = MCPToolGateway(settings)
    latencies = []
    for _ in range(rounds):
        started = time.perf_counter()
        gateway.call_tool("get_order_status", {"order_id": "ORD-1001"})
        latencies.append(time.perf_counter() - started)
    return latencies


def run() -> dict:
    in_process = measure_in_process()
    mcp = measure_mcp()
    summary = {
        "in_process": {
            "rounds": len(in_process),
            "average_seconds": statistics.fmean(in_process),
        },
        "mcp_stdio": {
            "rounds": len(mcp),
            "average_seconds": statistics.fmean(mcp),
        },
        "note": "Local tool latency comparison only; Gemini evaluation not run.",
    }
    output = Path("evals/results/mcp_modes.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logger.info(json.dumps(run(), indent=2))
