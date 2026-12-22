import json
import os

import httpx
import streamlit as st

st.set_page_config(page_title="SupportOps Agent", page_icon=":material/support_agent:")
st.title("SupportOps")
api_url = os.getenv("SUPPORTOPS_API_URL", "http://127.0.0.1:8000")

st.session_state.setdefault("messages", [])
st.session_state.setdefault("tools_called", [])

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

customer_id = st.sidebar.text_input(
    "Demo customer ID", value=os.getenv("DEMO_CUSTOMER_ID", "cust-001")
)

try:
    health_response = httpx.get(f"{api_url.rstrip('/')}/health", timeout=3)
    health_response.raise_for_status()
    api_ready = health_response.json().get("ok") is True
except (httpx.HTTPError, json.JSONDecodeError, KeyError):
    api_ready = False

if api_ready:
    st.sidebar.success("API connected", icon=":material/check_circle:")
else:
    st.sidebar.error("API not reachable at port 8000", icon=":material/error:")

with st.sidebar.expander("Example prompts"):
    st.write("Where is order ORD-1001?")
    st.write("How do refunds work?")
    st.write("Create a high-priority ticket for a damaged item.")

pending = st.session_state.get("pending_approval", False)
if pending:
    st.warning("A refund request is pending human approval.", icon=":material/pending:")

prompt = st.chat_input("Ask about an order, refund, or support question")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    try:
        response = httpx.post(
            f"{api_url.rstrip('/')}/chat",
            json={"message": prompt, "session_id": "demo"},
            headers={"X-Customer-ID": customer_id},
            timeout=35,
        )
        response.raise_for_status()
        payload = response.json()
        answer = payload["answer"]
        st.session_state.tools_called = payload["tools_called"]
        st.session_state.pending_approval = "pending" in answer.lower()
    except (httpx.HTTPError, json.JSONDecodeError, KeyError) as exc:
        answer = "The support service is unavailable. Please try again."
        st.session_state.tools_called = []
        st.error(
            f"Cannot connect to the SupportOps API at {api_url}. "
            f"Details: {type(exc).__name__}: {exc}. "
            "Start the FastAPI server on port 8000, then retry."
        )
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)

with st.sidebar.expander("What the agent did"):
    st.write(st.session_state.tools_called or ["No tools called"])
