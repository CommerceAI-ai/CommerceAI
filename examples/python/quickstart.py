"""Minimal CommerceAI call with the official MCP Python SDK (mcp 2.x).

    pip install -r requirements.txt
    export COMMERCEAI_API_KEY="<YOUR_API_KEY>"
    python quickstart.py

One completed call costs around 30 credits plus token usage (1 credit = $0.001).
"""

import asyncio
import os

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client

URL = "https://commerceai.ai/mcp/"
HEADERS = {"Authorization": f"Bearer {os.environ['COMMERCEAI_API_KEY']}"}
# A call usually takes 20 to 40 seconds and can take up to about 2 minutes.
TIMEOUT = httpx2.Timeout(30, read=130)


async def main() -> None:
    async with (
        create_mcp_http_client(headers=HEADERS, timeout=TIMEOUT) as http,
        streamable_http_client(URL, http_client=http) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()

        # First turn: search.
        result = await session.call_tool(
            "shopping_agent",
            {"query": "wireless earbuds under $50 with long battery life"},
            read_timeout_seconds=130,
        )
        data = result.structured_content
        if result.is_error:
            print(data["error"]["code"], data["error"]["message"])
            return
        print("outcome:", data["outcome"])
        print(data["answer_text"])
        for item in data["answer_items"]:
            print(item["item_id"], item["name"], item.get("price_formatted"), item.get("purchase_url"))
        print("credits used:", data["usage"]["credits_used"])

        # Second turn: compare the first two products in the same conversation.
        ids = [item["item_id"] for item in data["answer_items"][:2]]
        if len(ids) == 2:
            follow = await session.call_tool(
                "shopping_agent",
                {
                    "query": "compare these two on battery life and price",
                    "conversation_id": data["conversation_id"],
                    "selected_item_ids": ids,
                },
                read_timeout_seconds=130,
            )
            print(follow.content[0].text)


asyncio.run(main())
