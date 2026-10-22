"""Minimal CommerceAI Search API call with requests.

    pip install -r requirements.txt
    export COMMERCEAI_API_KEY="<YOUR_API_KEY>"
    python search.py

Each request costs 5 credits (1 credit = $0.001).
"""

import os

import requests

URL = "https://commerceai.ai/api/v1/catalog/search"

response = requests.post(
    URL,
    headers={"Authorization": f"Bearer {os.environ['COMMERCEAI_API_KEY']}"},
    json={"query": "wireless earbuds", "filters": {"price_max": 50}, "limit": 5},
    timeout=30,
)
data = response.json()
if not response.ok:
    raise SystemExit(f"{data['error']}: {data['message']} (request_id {data['request_id']})")

print("outcome:", data["outcome"])
for product in data["products"]:
    cheapest = product["offers"][0]
    print(product["title"], cheapest["price"], cheapest["source_site"], cheapest.get("buy_url"))
print("credits used:", data["usage"]["credits_used"])
