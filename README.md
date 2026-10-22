# CommerceAI

A shopping agent for AI agents. Connect one remote MCP server and your agent can search the US product catalog, compare products, and answer product questions, with merchant links for checkout. When your code needs product data directly, the Search API returns ranked US products with retailer offers in one REST request.

- **One tool:** `shopping_agent`. The `query` text decides whether it searches, compares, or answers a question.
- **Remote MCP server:** `https://commerceai.ai/mcp/` over Streamable HTTP. Nothing to install or host.
- **Two outputs per call:** self-contained text for your model, and structured products, comparison tables, and outcome for your code.
- **Search API:** `POST https://commerceai.ai/api/v1/catalog/search` with the same API key. One request returns products and their offers from Amazon, Walmart, and Macy's. See [Search API](#search-api).
- **Free to start:** 1,000 free credits every month, at 1 credit = $0.001. A Search API request costs 5 credits. A completed `shopping_agent` turn is billed by input tokens, output tokens, and tool calls. See [Price](https://commerceai.ai/docs/pricing).

This repository holds the documentation, client configuration examples, code examples, and an agent skill. The server itself is a hosted service.

## Example requests

| Use case | Example `query` |
|---|---|
| Product search | `wireless earbuds under $50 with long battery life` |
| Comparison | `compare the first two on battery life and price` (follow-up in the same conversation) |
| Product Q&A | `does this one come with a charger?` (follow-up in the same conversation) |
| Refinement | `only ones with noise cancelling` (follow-up in the same conversation) |

## Get started

1. Sign in to the CommerceAI console with Google and create an API key under **API Keys**. The key is shown only once.
2. Export it in your terminal:

   ```bash
   export COMMERCEAI_API_KEY="<YOUR_API_KEY>"
   ```

3. Connect a client below, or let your coding agent write the integration with the prompt in the [Quickstart](https://commerceai.ai/docs/guide/quickstart). To call the Search API from your code, see [Search API](#search-api).

## Connect a client

Every client uses the same endpoint and the same header: `Authorization: Bearer <YOUR_API_KEY>`. Keep the trailing slash on the URL.

| Client | Config file | Example |
|---|---|---|
| Cursor | `~/.cursor/mcp.json` or `.cursor/mcp.json` | [cursor.json](examples/clients/cursor.json) |
| Claude Desktop | `claude_desktop_config.json` | [claude-desktop.json](examples/clients/claude-desktop.json) |
| VS Code | `.vscode/mcp.json` | [vscode.json](examples/clients/vscode.json) |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | [windsurf.json](examples/clients/windsurf.json) |
| Python (MCP SDK) | n/a | [quickstart.py](examples/python/quickstart.py) |

Cursor:

```json
{
  "mcpServers": {
    "commerceai": {
      "url": "https://commerceai.ai/mcp/",
      "headers": { "Authorization": "Bearer <YOUR_API_KEY>" }
    }
  }
}
```

Set your client's tool-call timeout to at least 130 seconds. A call usually takes 20 to 40 seconds and can take up to about 2 minutes.

## Tool: `shopping_agent`

### Authentication

Send `Authorization: Bearer <YOUR_API_KEY>` on every request. A missing, invalid, or deleted key fails with HTTP 401. There is no OAuth.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `query` | string | Yes | The shopper's request in natural language, 1 to 4,000 characters. |
| `conversation_id` | string | No | Id from an earlier response. Send it to continue a conversation; omit it to start a new one. |
| `selected_item_ids` | string[] | No | `item_id` values from an earlier answer in the same conversation, at most 10. Use them to compare products or ask about one. Requires `conversation_id`. |
| `market` | string | No | Two uppercase letters. Default `US`, the only supported market. |
| `locale` | string | No | BCP 47 locale, for example `en-US`. Replies are in English. |
| `request_id` | string | No | Your own UUID for this call. Each id runs one turn. |

### Response

| Part | Read it with | Content |
|---|---|---|
| `content[0].text` | Your model | The answer as self-contained text: each product on one line with its `item_id`, name, price, rating, merchant, and link; comparisons as Markdown tables; `conversation_id` on the last line. |
| `structuredContent` | Your code | `request_id`, `conversation_id`, `outcome`, `answer_text`, `answer_items`, `item_comparison_table` (when present), `usage`. |

`outcome` is one of `SUCCESS`, `NEEDS_CLARIFICATION`, `NO_RESULTS`, or `UNSUPPORTED`. Full field reference: [Agent Capabilities](https://commerceai.ai/docs/reference/shopping-agent) and [Outcomes](https://commerceai.ai/docs/reference/outcomes).

### Scope

| Supported | Not supported |
|---|---|
| US catalog, English replies | Other markets |
| Search, comparison, product Q&A | Carts, orders, checkout, coupons, store account sign-in |
| Text queries | Images and image URLs |

Out-of-scope requests get a short refusal and cost 0 credits. The tool is read-only: it never places orders or changes anything on the shopper's behalf.

## Common `shopping_agent` errors

Errors cost 0 credits. Branch on `structuredContent.error.code` and retry only when `error.retryable` is `true`.

| Code | Cause | What to do |
|---|---|---|
| HTTP 401 `UNAUTHENTICATED` | Missing, invalid, or deleted API key | Check the `Authorization` header and the trailing slash in the URL. Create a new key if needed. |
| `INSUFFICIENT_CREDITS` | Balance too low to start a turn | Top up in **Billing**, or wait for the monthly free credits. |
| `INVALID_ARGUMENT` | Bad parameter, an image in `query`, or an `item_id` from another conversation | Fix the request. For stale `item_id` values, search again. |
| `CONVERSATION_EXPIRED` / `NOT_FOUND` | Conversation expired or unknown | Omit `conversation_id` to start a new conversation. |
| `RATE_LIMITED` / `SHARED_CAPACITY` | Too many calls, or the service is busy | Wait `error.details.retry_after_seconds`, then retry. |
| `UPSTREAM_TIMEOUT` | The call took too long | Retry once. Check that your client timeout is at least 130 seconds. |

All error codes and retry rules: [Errors & Retries](https://commerceai.ai/docs/reference/errors).

## Search API

One request takes a product query and returns a ranked list of US products, each with offers from the retailers that sell it. It does not hold a conversation; use `shopping_agent` for comparison, product Q&A, and follow-ups. Search is REST only and is not available as an MCP tool.

```bash
curl https://commerceai.ai/api/v1/catalog/search \
  -H "Authorization: Bearer $COMMERCEAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "wireless earbuds", "filters": {"price_max": 50}, "limit": 5}'
```

| Example | Requires |
|---|---|
| [search.py](examples/search/search.py) | Python 3.9+ and `requests` ([requirements.txt](examples/search/requirements.txt)) |
| [search.mjs](examples/search/search.mjs) | Node.js 18+, no package to install |

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `query` | string | Yes | Product keywords or a short description, 1 to 200 characters. |
| `filters` | object | No | `price_min` and `price_max` in USD, `websites` (`amazon`, `walmart`, `macys`), and `brands` (at most 20). |
| `limit` | integer | No | Number of products, 1 to 20. Default 20. There is no next page. |
| `offer_limit` | integer | No | Offers per product, 1 to 20. Default 3. Each retailer contributes at most its cheapest offer. |
| `market` | string | No | Default `US`, the only supported market. |
| `request_id` | string | No | Your own UUID for this request. Reusing an id returns `IDEMPOTENCY_CONFLICT`. |

Unknown parameters and filters are rejected with `INVALID_ARGUMENT`.

### Response

| Field | Content |
|---|---|
| `outcome` | `SUCCESS`: products found. `NO_RESULTS`: nothing matched. `UNSUPPORTED`: the market is not supported; nothing was searched. |
| `products` | Best match first. Fields include `title`, `brand`, `image_url`, `price_min`, `price_max`, `availability`, `rating`, and `offers`. Fields with no value are omitted. |
| `products[].offers` | Lowest price first. Fields include `source_site`, `price`, `availability`, `buy_url`, and `updated_at`. |
| `usage.credits_used` | Credits this request used. |
| `request_id` | Quote it when you contact support. |

### Billing and errors

A request costs 5 credits when it returns `SUCCESS` or `NO_RESULTS`. An unsupported market and a request that ends in an error cost 0 credits. Search requests are billed separately from `shopping_agent`.

Errors return an HTTP status and a body with `error`, `message`, `request_id`, and `retryable`. Retry only when `retryable` is `true`.

| HTTP | `error` | What to do |
|---|---|---|
| 400 | `INVALID_ARGUMENT` | Fix the request. |
| 401 | `UNAUTHENTICATED` | Check the `Authorization` header. Create a new key if needed. |
| 403 | `INSUFFICIENT_CREDITS` | Top up in **Billing**, or wait for the monthly free credits. |
| 409 | `IDEMPOTENCY_CONFLICT` | Send a new `request_id`. |
| 429 | `RATE_LIMITED`, `SHARED_CAPACITY` | Wait for the `Retry-After` header, then retry. |
| 503, 504 | `SERVICE_UNAVAILABLE`, `UPSTREAM_TIMEOUT` | Retry with backoff. |

Search has its own rate limits, separate from `shopping_agent`. Full reference: [Search API](https://commerceai.ai/docs/reference/search-api).

## Documentation

| Section | Pages |
|---|---|
| Get started | [Overview](https://commerceai.ai/docs/), [Quickstart](https://commerceai.ai/docs/guide/quickstart) |
| API reference | [Search API](https://commerceai.ai/docs/reference/search-api), [Agent Capabilities](https://commerceai.ai/docs/reference/shopping-agent), [Outcomes](https://commerceai.ai/docs/reference/outcomes), [Errors & Retries](https://commerceai.ai/docs/reference/errors) |
| Guides | [Conversations](https://commerceai.ai/docs/guide/conversations), [Credits](https://commerceai.ai/docs/guide/credits), [Limits & Scope](https://commerceai.ai/docs/guide/rate-limits) |
| Pricing | [Price](https://commerceai.ai/docs/pricing) |

For AI tools, [llms.txt](llms.txt) indexes these pages. Agents that support skills can load [skills/commerceai-shopping](skills/commerceai-shopping/SKILL.md).

## Support

- Bugs and documentation issues: open a GitHub issue. See [CONTRIBUTING.md](CONTRIBUTING.md).
- Account, billing, and higher limits: support@commerceai.ai
- Security issues: see [SECURITY.md](SECURITY.md). Do not open a public issue.

## License

© Marvelous Technology, Inc. All rights reserved. Use is subject to the CommerceAI [Terms of Use](https://commerceai.ai/terms-of-service). See [LICENSE.md](LICENSE.md).
