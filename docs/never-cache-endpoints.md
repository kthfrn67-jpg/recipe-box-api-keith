# Never-Cache Endpoints

These endpoints must never use `@cache.cached` or any other caching.
Only `GET /recipes` (the public list) is cached, and every write route
clears it with `cache.delete("all_recipes")`.

| Endpoint | Why it must never be cached |
|---|---|
| `POST /login` | It must check the real credentials every time, and a cached response could hand one user's token to another. |
| `POST /users` | It must check the database for username and email uniqueness on every call, so a cached answer could allow or block a registration wrongly. |
| `GET /recipes/count` | It depends on the logged-in user (`g.user_id`), so a cached copy would show one user's count to everyone else. |
| `POST`, `PATCH` and `DELETE` on `/recipes` | They change data and must run every time. They clear the list cache instead of using it. |

## Rules

- Never cache a response that depends on who is logged in.
- Never cache a response that contains a token or a security decision.
- If you cache a list, every route that changes it must delete its key.
- A cache key with no per-user part is only safe for public data.