"""Support Ticket Copilot UI. Run from this folder:

uv run streamlit run app.py
"""

import streamlit as st

from copilot.config import get_settings
from copilot.llm import LLM, LLMError, TriageError

st.set_page_config(page_title="Support Ticket Copilot", page_icon="🎧")


def get_llm() -> LLM:
    """One LLM per browser session (tests put a fake one in session_state)."""
    if "llm" not in st.session_state:
        st.session_state.llm = LLM(get_settings())
    return st.session_state.llm


def render_sidebar(llm: LLM) -> None:
    with st.sidebar:
        st.header("Session")
        st.caption(f"Model: `{llm.settings.model}`")
        st.caption(f"Endpoint: `{llm.settings.base_url}`")
        st.metric("LLM calls", llm.tracker.calls)
        st.metric(
            "Tokens in / out",
            f"{llm.tracker.input_tokens} / {llm.tracker.output_tokens}",
        )
        st.metric("Cost (USD)", f"{llm.tracker.cost_usd:.6f}")
        if st.button("Clear chat"):
            st.session_state.messages = []


def render_chat(llm: LLM) -> None:
    """Chat tab.

    - history lives in st.session_state.messages (list of {"role", "content"})
    - re-draw every message with st.chat_message(role).write(content)
    - on new input: append + show the user message, then stream the answer with
      st.write_stream(llm.stream_reply(messages)) inside
      st.chat_message("assistant"), and append the full reply to the history
    - on LLMError: show st.error(str(error)) and drop the unanswered user
      message from the history
    """
    messages = st.session_state.setdefault("messages", [])
    for message in messages:
        st.chat_message(message["role"]).write(message["content"])

    if prompt := st.chat_input("Ask about orders, returns, shipping..."):
        messages.append({"role": "user", "content": prompt})
        st.chat_message("user").write(prompt)
        with st.chat_message("assistant"):
            try:
                reply = st.write_stream(llm.stream_reply(messages))
            except LLMError as exc:
                messages.pop()
                st.error(str(exc))
                return
        messages.append({"role": "assistant", "content": reply})


def render_triage(llm: LLM) -> None:
    """Triage tab.

    - a text area for the ticket and a "Triage" button
    - on click with empty text: st.warning("Paste a ticket first.")
    - otherwise call llm.triage(text) and show
        st.success(f"{category} · priority {priority}"),
        st.json(result.model_dump()), and
        st.warning("Needs a human agent") if needs_human
    - on LLMError or TriageError: st.error(str(error))
    """
    ticket = st.text_area("Ticket text", height=160, key="ticket")
    if st.button("Triage", type="primary"):
        if not ticket.strip():
            st.warning("Paste a ticket first.")
            return
        try:
            result = llm.triage(ticket)
        except (LLMError, TriageError) as exc:
            st.error(str(exc))
            return
        st.success(f"{result.category} · priority {result.priority}")
        st.json(result.model_dump())
        if result.needs_human:
            st.warning("Needs a human agent")


def main() -> None:
    st.title("🎧 Support Ticket Copilot")
    llm = get_llm()
    chat_tab, triage_tab = st.tabs(["Chat", "Triage"])
    with chat_tab:
        render_chat(llm)
    with triage_tab:
        render_triage(llm)
    render_sidebar(llm)  # last, so the numbers include this run's calls


main()
