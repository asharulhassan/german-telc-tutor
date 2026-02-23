"""LangGraph state and tutor node: RAG + LLM Socratic response."""
from typing import Annotated, List, Literal, Optional, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from telc_tutor.agent.ollama_client import ollama_chat
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from telc_tutor.agent.prompts import build_system_prompt, intro_message
from telc_tutor.agent.rag import retrieve_context
from telc_tutor.curriculum.levels import get_grammar_milestones
from telc_tutor.config import OLLAMA_ENABLED, LLM_MODEL, OPENAI_API_KEY


class TutorState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    cefr: str
    theme_id: Optional[int]
    step: Literal["intro", "chat"]


def _tutor_node(state: TutorState) -> dict:
    messages = state["messages"]
    cefr = state["cefr"]
    theme_id = state.get("theme_id")
    step = state.get("step", "chat")

    if step == "intro":
        intro = intro_message(cefr)
        return {"messages": [{"role": "assistant", "content": intro}], "step": "chat"}

    last = messages[-1] if messages else None
    if not last or not getattr(last, "content", None):
        return {"messages": [{"role": "assistant", "content": "Sag etwas auf Deutsch, dann stelle ich dir Fragen."}], "step": "chat"}

    query = last.content if isinstance(last.content, str) else str(last.content)
    curriculum = retrieve_context(query, cefr, theme_id, prefer_weak=True)
    grammar = get_grammar_milestones(cefr)
    system = build_system_prompt(cefr, curriculum, grammar)

    # Build a minimal role/content chat history for the model.
    chat_msgs = []
    for m in messages[-6:]:
        if isinstance(m, HumanMessage):
            chat_msgs.append({"role": "user", "content": str(m.content)})
        else:
            # AI / other message types
            c = getattr(m, "content", "")
            if c:
                chat_msgs.append({"role": "assistant", "content": str(c)})

    content = ""
    if OLLAMA_ENABLED:
        try:
            content = ollama_chat(system=system, messages=chat_msgs, temperature=0.3)
        except Exception:
            content = ""
    # Fallback to OpenAI if Ollama is disabled/unavailable
    if not content:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(model=LLM_MODEL, api_key=OPENAI_API_KEY, temperature=0.3)
        prompt_messages = [SystemMessage(content=system)]
        for m in messages[-6:]:
            prompt_messages.append(m)
        resp = llm.invoke(prompt_messages)
        content = resp.content if hasattr(resp, "content") else str(resp)
    return {"messages": [{"role": "assistant", "content": content}], "step": "chat"}


def create_graph():
    graph = StateGraph(TutorState)
    graph.add_node("tutor", _tutor_node)
    graph.add_edge(START, "tutor")
    graph.add_edge("tutor", END)
    return graph.compile()


def run_tutor(
    user_message: str,
    cefr: str = "B1",
    theme_id: Optional[int] = None,
    history: Optional[List[BaseMessage]] = None,
) -> str:
    """
    Run tutor: given user message and optional history, return one assistant reply.
    If history is empty and user_message is empty, returns intro. Otherwise RAG + LLM reply.
    """
    comp = create_graph()
    messages = list(history or [])
    if user_message.strip():
        messages.append(HumanMessage(content=user_message))
    step = "intro" if not history and not user_message.strip() else "chat"
    initial: TutorState = {"messages": messages, "cefr": cefr, "theme_id": theme_id, "step": step}
    result = comp.invoke(initial)
    last = result["messages"][-1] if result.get("messages") else None
    return getattr(last, "content", "") if last else ""
