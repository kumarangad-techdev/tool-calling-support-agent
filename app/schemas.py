from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = "demo"


class ChatResponse(BaseModel):
    answer: str
    tools_called: list[str] = []
    escalated: bool = False


class OrderStatusArgs(BaseModel):
    order_id: str = Field(min_length=1)


class FAQArgs(BaseModel):
    query: str = Field(min_length=1, max_length=1000)


class TicketArgs(BaseModel):
    issue: str = Field(min_length=1, max_length=2000)
    priority: str = Field(pattern="^(low|medium|high)$")


class RefundArgs(BaseModel):
    order_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    reason: str = Field(min_length=1, max_length=1000)


class EscalationArgs(BaseModel):
    reason: str = Field(min_length=1, max_length=1000)
    summary: str = Field(min_length=1, max_length=4000)
