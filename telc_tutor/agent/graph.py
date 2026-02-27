"""LangGraph state and tutor node: RAG + LLM Socratic response."""
from typing import Annotated, List, Literal, Optional, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage
from telc_tutor.agent.gemini_client import gemini_chat
from telc_tutor.agent.ollama_client import ollama_chat
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from telc_tutor.agent.prompts import build_system_prompt, intro_message
from telc_tutor.agent.rag import retrieve_context
from telc_tutor.curriculum.levels import get_grammar_milestones
from telc_tutor.config import OLLAMA_ENABLED, USE_GEMINI
from telc_tutor.data.anki_sync import get_front_mastery_scores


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
    # Router: greeting -> skip RAG and return short reply; substantive -> RAG + LLM
    q = query.strip().lower()
    greeting_only = (
        q in ("hallo", "hi", "hey", "guten tag", "guten morgen", "guten abend", "servus", "moin",
              "wie geht's", "wie geht es ihnen", "wie geht es dir", "guten tag")
        or (q.startswith("hallo") and len(q) <= 25)
    )
    if greeting_only:
        short = "Hallo! Bereit für eine C1-Diskussion? Worüber möchtest du sprechen?" if cefr == "C1" else "Hallo! Worüber möchtest du sprechen?"
        return {"messages": [{"role": "assistant", "content": short}], "step": "chat"}
    curriculum = retrieve_context(query, cefr, theme_id, prefer_weak=True)
    grammar = get_grammar_milestones(cefr)
    system = build_system_prompt(cefr, curriculum, grammar)

    # Optional learner summary for Gemini: weak words from Anki to tailor examples
    if USE_GEMINI:
        try:
            scores = get_front_mastery_scores()
            weak = [f for f, s in scores.items() if s < 0.4][:20]
            if weak:
                system = system.rstrip() + "\n\nLearner's weak words (prioritize in examples): " + ", ".join(weak[:15]) + "."
        except Exception:
            pass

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
    if USE_GEMINI:
        try:
            content = gemini_chat(system=system, messages=chat_msgs, temperature=0.3)
        except Exception:
            content = ""
    if not content and OLLAMA_ENABLED:
        try:
            content = ollama_chat(system=system, messages=chat_msgs, temperature=0.3)
        except Exception:
            content = ""
    if not content:
        content = "Starte bitte Ollama (z. B. „ollama run llama2:13b“) oder setze GEMINI_API_KEY, damit ich antworten kann."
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
