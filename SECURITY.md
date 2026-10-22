# Security

## Reporting a vulnerability

Email support@commerceai.ai with the subject "Security" with a description, steps to reproduce, and the `request_id` of any affected call. Do not open a public GitHub issue for security problems.

We acknowledge reports within 3 business days.

## Protecting your API key

- Anyone with your API key can spend your credits. Keep it in an environment variable or a secret manager. Do not commit it, log it, or paste it into a chat with an AI assistant.
- If a key leaks, delete it in the console under **API Keys** and create a new one. A deleted key stops working immediately.
- Use one key per app or environment, so you can delete one without affecting the others. Each account can have up to 5 active keys.

## What the service does

- The Search API and `shopping_agent` are read-only. They do not place orders, change carts, or sign in to store accounts.
- Product links send the shopper to the merchant's page. Payment happens on the merchant's site, not through CommerceAI.
- Data handling is described in the [CommerceAI Privacy Policy](https://commerceai.ai/privacy-policy).
