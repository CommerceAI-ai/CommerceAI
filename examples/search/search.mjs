// Minimal CommerceAI Search API call with the built-in fetch (Node.js 18+).
//
//   export COMMERCEAI_API_KEY="<YOUR_API_KEY>"
//   node search.mjs
//
// Each request costs 5 credits (1 credit = $0.001).

const response = await fetch('https://commerceai.ai/api/v1/catalog/search', {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${process.env.COMMERCEAI_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ query: 'wireless earbuds', filters: { price_max: 50 }, limit: 5 }),
  signal: AbortSignal.timeout(30_000),
})
const data = await response.json()
if (!response.ok) throw new Error(`${data.error}: ${data.message} (request_id ${data.request_id})`)

console.log('outcome:', data.outcome)
for (const product of data.products) {
  const [cheapest] = product.offers
  console.log(product.title, cheapest.price, cheapest.source_site, cheapest.buy_url)
}
console.log('credits used:', data.usage.credits_used)
