# SupportOps MCP

SupportOps exposes exactly five tools: `get_order_status`, `search_faq`,
`create_ticket`, `initiate_refund`, and `escalate_to_human`.

## Stdio

```powershell
$env:MCP_CUSTOMER_ID="cust-001"
$env:MCP_DB_PATH="supportops.db"
$env:USE_MCP="true"
$env:MCP_TRANSPORT="stdio"
C:\Users\mahab\AppData\Local\Programs\Python\Python312\python.exe -m mcp_server
```

The MCP server owns authorization and reads `MCP_CUSTOMER_ID` from its
server-side environment. `customer_id` must not be sent as a tool argument.

## HTTP

Set `MCP_AUTH_TOKEN`, then run:

```powershell
$env:MCP_AUTH_TOKEN="replace-with-a-secret"
C:\Users\mahab\AppData\Local\Programs\Python\Python312\python.exe -m uvicorn mcp_http:app --host 127.0.0.1 --port 8001
```

The default endpoint is `http://127.0.0.1:8001/mcp`; clients send
`Authorization: Bearer <MCP_AUTH_TOKEN>`.

## Claude/Cursor

Configuration formats and MCP support vary by desktop client version.
`verify in docs: Claude Desktop/Cursor MCP configuration for your installed
version`. A typical stdio entry uses the project Python and `-m mcp_server`,
with `MCP_CUSTOMER_ID` and `MCP_DB_PATH` in the server environment.

## Security

- MCP clients are untrusted.
- Customer identity is server-side configuration.
- Tool arguments are Pydantic validated.
- Refund authorization and limits are enforced by the server.
- HTTP transport is bound to loopback unless explicitly changed and bearer
  authentication is required.

## Interview questions

1. **What problem does the MCP server solve?** It standardizes access to the five tools for MCP clients and centralizes server-side execution/security.
2. **Why should guardrails live on the MCP server?** MCP clients are untrusted; prompt instructions cannot enforce authorization or limits.
3. **Why must `customer_id` be server-side?** Accepting it as a tool argument lets a client spoof another customer.
4. **How does the gateway preserve fallback?** `USE_MCP=false` uses registered in-process functions; `USE_MCP=true` uses MCP.
5. **How are MCP schemas converted for Gemini?** MCP tool `name`, `description`, and `inputSchema` are mapped to OpenAI function-tool objects.
6. **How are assistant function-call messages preserved?** The SDK assistant object is appended unchanged rather than reconstructed as a dict.
7. **Why deterministic refund request keys?** They make retrying the same customer/order/amount/reason refund return an already-processed result.
8. **How does bearer auth protect HTTP?** The middleware compares Authorization bearer tokens before forwarding MCP requests.
9. **What are stdio versus HTTP tradeoffs?** Stdio is simple/local; HTTP supports remote/process-separated deployment and needs transport auth/network controls.
10. **What should be verified in docs?** Installed MCP SDK/FastMCP APIs, transports/auth, desktop-client configuration, and Gemini tool-call compatibility.
