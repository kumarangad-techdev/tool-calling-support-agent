from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = "demo"


class ChatResponse(BaseModel):
    answer: str
    tools_called: list[str] = []
    escalated: bool = False


class OrderStatusArgs(StrictModel):
    order_id: str = Field(min_length=1)


class FAQArgs(StrictModel):
    query: str = Field(min_length=1, max_length=1000)


class TicketArgs(StrictModel):
    issue: str = Field(min_length=1, max_length=2000)
    priority: str = Field(pattern="^(low|medium|high)$")


class RefundArgs(StrictModel):
    order_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    reason: str = Field(min_length=1, max_length=1000)


class EscalationArgs(StrictModel):
    reason: str = Field(min_length=1, max_length=1000)
    summary: str = Field(min_length=1, max_length=4000)
