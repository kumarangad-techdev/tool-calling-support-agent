from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException

import app.tools.escalation
import app.tools.faq
import app.tools.orders
import app.tools.refunds
import app.tools.tickets
from app.agent import agent_loop
from app.config import get_settings
from app.db import initialize
from app.llm import create_client
from app.prompts import SYSTEM_PROMPT
from app.schemas import ChatRequest, ChatResponse
from app.tool_gateway import ToolGateway


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.connection = initialize()
    app.state.settings = get_settings()
    app.state.client = create_client(app.state.settings)
    yield
    app.state.connection.close()


app = FastAPI(title="SupportOps Agent", lifespan=lifespan)


@app.get("/")
def index() -> dict:
    return {"service": "SupportOps Agent", "health": "/health", "chat": "/chat"}


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, x_customer_id: str = Header(...)) -> ChatResponse:
    if not x_customer_id:
        raise HTTPException(status_code=401, detail="Missing customer session")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": request.message},
    ]
    mcp_settings = app.state.settings.model_copy(update={"MCP_CUSTOMER_ID": x_customer_id})
    gateway = ToolGateway(mcp_settings)
    answer, tools_called, escalated = agent_loop(
        app.state.client,
        app.state.settings,
        messages,
        x_customer_id,
        app.state.connection,
        gateway,
    )
    return ChatResponse(answer=answer, tools_called=tools_called, escalated=escalated)
