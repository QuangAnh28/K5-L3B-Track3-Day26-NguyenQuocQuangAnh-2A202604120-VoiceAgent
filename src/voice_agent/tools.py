"""Tool (function calling) mà LLM được phép gọi.

Logic tool viết thuần Python (``search_knowledge``) để test offline; phần adapter
cho Pipecat (``knowledge_tool_schema`` + ``make_knowledge_handler``) chỉ là lớp mỏng.
"""

from __future__ import annotations

from typing import Any

from loguru import logger

from .config import AgentConfig
from .knowledge import KnowledgeBase

SEARCH_KNOWLEDGE = "search_knowledge"


def search_knowledge(
    kb: KnowledgeBase, cfg: AgentConfig, query: str, user_text: str = ""
) -> dict[str, Any]:
    """Kết quả trả cho LLM. Luôn có ``found``; khi found=false không có dữ liệu để bịa.

    ``user_text`` là câu người dùng vừa nói (lời STT). LLM hay viết lại ``query`` kèm từ
    thừa (tên agent, "tối đa", "cách"...) làm tụt điểm dưới ``KB_MIN_SCORE``, nên tìm cả
    hai câu và giữ điểm cao nhất của từng mục.
    """
    candidates = ((query or "").strip(), (user_text or "").strip())
    queries = list(dict.fromkeys(q for q in candidates if q))
    if not queries:
        return {"found": False, "reason": "empty_query", "results": []}
    best: dict[str, Any] = {}
    for q in queries:
        for hit in kb.search(q, top_k=cfg.kb_top_k, min_score=cfg.kb_min_score):
            key = hit.entry.question
            if key not in best or hit.score > best[key].score:
                best[key] = hit
    hits = sorted(best.values(), key=lambda h: h.score, reverse=True)[: cfg.kb_top_k]
    return {
        "found": bool(hits),
        "query": queries[0],
        "results": [h.as_dict() for h in hits],
    }


def last_user_text(context: Any) -> str:
    """Câu ``user`` mới nhất trong LLM context (chuỗi hoặc danh sách phần ``text``)."""
    messages = getattr(context, "messages", None) or []
    for message in reversed(messages):
        if not isinstance(message, dict) or message.get("role") != "user":
            continue
        content = message.get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return " ".join(
                part.get("text", "") for part in content if isinstance(part, dict)
            ).strip()
    return ""


def knowledge_tool_schema():
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name=SEARCH_KNOWLEDGE,
        description=(
            "Tìm câu trả lời trong tài liệu nội bộ. Gọi tool này cho mọi câu hỏi kiến thức "
            "trước khi trả lời."
        ),
        properties={
            "query": {
                "type": "string",
                "description": (
                    "Câu hỏi của người dùng, viết lại ngắn gọn bằng chính từ khoá người dùng "
                    "nói. Không thêm từ không có trong câu hỏi, như tên agent hay tên khoá học: "
                    "từ thừa làm giảm điểm tìm kiếm."
                ),
            }
        },
        required=["query"],
    )


def make_knowledge_handler(kb: KnowledgeBase, cfg: AgentConfig):
    async def handler(params) -> None:
        query = str(params.arguments.get("query", ""))
        user_text = last_user_text(getattr(params, "context", None))
        result = search_knowledge(kb, cfg, query, user_text)
        logger.info(
            "tool={} query={!r} user={!r} found={} top_score={}",
            SEARCH_KNOWLEDGE,
            query,
            user_text,
            result["found"],
            result["results"][0]["score"] if result["results"] else None,
        )
        await params.result_callback(result)

    return handler
