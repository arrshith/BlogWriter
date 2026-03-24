from core.llm import ainvoke_with_quota_retry, get_llm, is_quota_exhausted_error
from schemas.research import EvidencePack


async def research_node(state: dict):
    llm = get_llm()
    extractor = llm.with_structured_output(EvidencePack)

    try:
        result = await ainvoke_with_quota_retry(
            lambda: extractor.ainvoke(
                [{"role": "user", "content": str(state.get("queries", []))}]
            ),
            max_attempts=2,
        )
        evidence = result.evidence
    except Exception as exc:
        if not is_quota_exhausted_error(exc):
            raise
        evidence = []

    return {
        "topic": state.get("topic", ""),
        "mode": state.get("mode", "closed_book"),
        "evidence": evidence,
    }
