# Portfolio AI Backend

FastAPI RAG backend for the AI portfolio. Postgres + pgvector is the vector store, Redis is the cache.

## Stack

- **FastAPI** + uvicorn
- **Postgres 16 + pgvector**: documents, chunks, embeddings (HNSW, cosine)
- **Redis 7**: cache / rate limiting
- **LLM**: OpenAI SDK; `LLMStrategy` (abstract) with `GroqStrategy` and `OllamaStrategy`
- Embedding provider is pluggable (`core/embeddings`)

## Running

### Development (hot reload)

```bash
cp .env.example .env        # fill in values
docker compose up --build
# or, to also rebuild automatically when requirements.txt changes:
docker compose watch
```

- API: http://localhost:8000 (Swagger at `/docs`)
- Source is bind-mounted, so `uvicorn --reload` picks up edits immediately.
- Postgres (`5432`) and Redis (`6379`) are published to the host for local tooling.
- `db/init/*.sql` runs only on an **empty** volume. To re-run it: `docker compose down -v`.

### Production

```bash
cp .env.example .env.prod   # set ENVIRONMENT=production, strong passwords, real CORS_ORIGINS
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
```

- Multi-stage image, non-root user, read-only root filesystem, `no-new-privileges`.
- API published on `127.0.0.1:${API_PORT}` only. Put a TLS reverse proxy (Caddy / Nginx / Cloudflare Tunnel) in front.
- Postgres and Redis are not published; they are reachable only on the internal network.
- Redis runs with AOF persistence and an LRU memory cap.
- Worker count: `WEB_CONCURRENCY`. Resource limits and log rotation are set per service.
- `/docs`, `/redoc` and `/openapi.json` are disabled in production.

### Local (no Docker for the app)

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
docker compose up -d postgres redis
uvicorn main:app --reload
```

## Endpoints

| Endpoint             | Method | Auth        | Description                          |
|----------------------|--------|-------------|--------------------------------------|
| `/health`            | GET    | none        | Liveness                             |
| `/ready`             | GET    | none        | Readiness (Postgres + Redis)         |
| `/chat`             | POST   | none        | Ask a question, full answer          |
| `/chat/stream`       | POST   | none        | Ask a question, streamed over SSE    |
| `/ingest`            | POST   | `X-API-Key` | Chunk, embed and store a document. TODO |
| `/ingest/{id}`       | DELETE | `X-API-Key` | Delete a document. TODO              |

### Chat

Pick the model with `LLM_PROVIDER` (`groq` | `ollama`) and `LLM_MODEL`. Startup fails if the model, or the Groq key, is missing. Retrieval (RAG context) is not wired in yet.

```bash
curl -X POST localhost:8000/chat -H 'content-type: application/json' \
  -d '{"message": "What projects have you built?", "history": []}'
```

`/chat/stream` sends Server-Sent Events:

```
event: token   data: {"content": "..."}     # repeated
event: done    data: {"sources": []}
event: error   data: {"detail": "..."}      # instead of done, on failure
```

`history` accepts only `user` and `assistant` roles, so visitors cannot inject a system prompt.

## Layout

```
.
├── main.py                 # app, middleware, routers
├── lifespan.py             # startup/shutdown: Postgres pool + Redis
├── config.py               # pydantic-settings
├── dependencies.py         # Annotated DI aliases (DBPoolDep, RedisDep, AdminDep)
├── core/
│   ├── db/                 # postgres_client.py (asyncpg pool, pgvector registered)
│   ├── cache/              # redis_client.py (async)
│   ├── llm/                # LLMStrategy (abstract), GroqStrategy, OllamaStrategy
│   ├── embeddings/         # embedding_strategy.py (abstract)
│   └── vectorstore/        # vector_store_strategy.py + pg_vector_store.py
├── routes/
│   ├── health/
│   ├── chat/               # chat_routes.py + schema.py + prompts.py
│   └── ingest/             # ingest_routes.py + schema.py
├── middlewares/            # CatchAllErrorsMiddleware, require_admin
├── db/init/                # SQL run on first Postgres start
├── Dockerfile              # production (multi-stage)
├── Dockerfile.dev          # development (reload)
├── docker-compose.yml      # dev stack
└── docker-compose.prod.yml # prod stack
```

## Notes

- `EMBEDDING_DIMENSIONS` must match the `vector(N)` column in `db/init/001_extensions.sql` (default 1536).
