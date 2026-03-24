import asyncio
from app.graph import build_graph


async def run(topic: str):
    app = build_graph()

    result = await app.ainvoke(
        {
            "topic": topic,
            "as_of": "2026-01-01",
        }
    )

    return result["merged_md"]


if __name__ == "__main__":
    output = asyncio.run(run("Mixture of Experts in LLMs"))
    print(output)