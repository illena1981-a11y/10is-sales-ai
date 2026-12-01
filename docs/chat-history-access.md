# amoCRM chat history: technical limitation and next step

## What the CRM API gives us

1. `GET /api/v4/talks` returns conversation metadata: talk ID, contact/deal IDs, chat ID, origin, status, timestamps and read state. It does **not** return message bodies.
2. `GET /api/v4/contacts/chats` can return chat-to-contact mappings, but amoCRM documents two restrictions:
   - the request requires account administrator permissions;
   - the channel settings must include the UUID of the integration making the request, and the integration can request only chats from channels it has access to.
3. The Chat API history endpoint is `GET /v2/origin/custom/{scope_id}/chats/{conversation_id}/history`. It uses channel-specific HMAC credentials, not the normal OAuth access token. amoCRM documents that an integration can retrieve history only for chats created by that integration.

## Consequence for 10is Sales AI

The existing OAuth integration can collect CRM entities and conversation metadata, but it cannot assume it can read the message text of conversations created by the messaging integrations already installed in the 10is account.

Do not attempt to connect, import, edit, or re-send messages as a workaround. The project is strictly read-only.

## What must be confirmed with amoCRM / the messaging-channel provider

Ask the provider of each channel currently used by 10is (for example, the WhatsApp/Telegram/website-chat integration) whether they can grant the 10is Sales AI integration read access to existing chat histories through `GET /api/v4/contacts/chats`, or provide a supported read-only export/API for message bodies with sender and timestamps.

For an API access route, obtain written confirmation of:
- whether the existing channel supports granting access to another integration UUID;
- the exact integration UUID that must be added to channel settings;
- whether historical messages, not only new messages, are accessible;
- whether messages include sender identity, direction, timestamp and conversation/deal linkage.

Do not send API keys, OAuth tokens, channel secrets or customer message content in chat.

## Safe fallback

If the provider cannot grant access, request a structured export of messages for the reporting period (JSON/CSV or another documented format) containing conversation ID, linked deal/contact ID, sender, timestamp, direction and message text. Minimize personal data before sending content to the AI model.

Until one of these supported routes is confirmed, the report must mark chat-quality analysis as unavailable rather than scoring managers as zero.
