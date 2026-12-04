# HR Agent

[繁體中文](README.md)

HR Agent is a demo application for recruiting, training, and knowledge-base Q&A. It brings job descriptions, résumé review, and interview preparation into one workspace where users can review the agent's plan and generated content before deciding how to proceed. A person should review any hiring assessment. Use fictional résumés and documents for demonstrations.

## Architecture

| Component | Implementation |
| --- | --- |
| Frontend | Vue 3, Vite, Element Plus |
| Backend | FastAPI, SQLAlchemy, Python 3.11 |
| Data and retrieval | PostgreSQL 16, pgvector, LangChain |
| AI integrations | OpenAI-compatible model API, Dify Chatflow, optional reranking |

Try the [fictional résumé](examples/fictional-resume.txt) and the [sample equipment policy](examples/fictional-equipment-policy.md).

## How the features work

| Feature | Technologies | How it works |
| --- | --- | --- |
| Agent workspace | FastAPI, Python rules, OpenAI-compatible model API, SSE | The agent detects intent, identifies missing information, and either asks for confirmation or calls the relevant tool. The frontend receives progress and generated text over Server-Sent Events (SSE). |
| Job descriptions and scoring rubrics | Dify Chatflow, HTTPX, remote HR API | Dify generates job descriptions (`type=1`) and scoring rubrics (`type=2`). The backend reads and saves recruiting records through the remote HR API. |
| Résumé review | PyPDF2, pdfplumber, python-docx, Dify, SQLAlchemy | The backend extracts text from a PDF or DOCX and sends it to Dify with the job description and scoring rubric (`type=3`). It parses the review into scores by criterion and stores the results in PostgreSQL. |
| Interview planning | Dify Chatflow, SSE, remote HR API | Dify uses the candidate's résumé, the job description, and the review results (`type=4`). The backend streams the draft and saves the plan through the remote HR API. |
| Knowledge base and Q&A | LangChain, embedding API, pgvector, PostgreSQL full-text search, optional Qwen reranking | The backend splits documents into chunks and embeds them. It combines vector and full-text search, optionally reranks the matches, and sends the relevant passages to the model to generate an answer with sources. |
| Exam generation and grading | Dify Chatflow, SQLAlchemy, PostgreSQL | Dify generates questions from knowledge-base content or supplied material (`type=5`) and grades each response against a reference answer (`type=6`). The backend caps each score, totals the results, and saves them. |
| Email intake and notifications | Python `imaplib`, `poplib`, `smtplib`, `asyncio` | The backend retrieves attachments via IMAP or POP3, sends notifications via SMTP, and uses `asyncio` to poll mailboxes configured for automatic retrieval. |
| Accounts, permissions, and dashboard | JWT, bcrypt, FastAPI, SQLAlchemy, Vue, ECharts | The backend stores bcrypt password hashes, issues a JWT at sign-in, and checks permissions on protected API routes. The dashboard uses ECharts to display statistics returned by the API. |

## Run locally

You need Python 3.11, Node.js 20.19+ or 22.12+, npm, and Docker with Compose and Linux container support. The Windows PowerShell commands below start from the repository root.

1. Create a backend virtual environment and generate two independent random values.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
   Copy-Item backend/.env.example backend/.env
   .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32)); print(secrets.token_hex(24))"
   ```

   Put the first output line in `SECRET_KEY` and the second in `DATABASE_PASSWORD` in `backend/.env`. Keep the sample host, user, and database name when using Compose. To use an existing PostgreSQL instance, enable the `vector` extension and configure the connection in `.env`.

2. Start PostgreSQL, set the initial administrator password when prompted, and launch the API. You can rerun the seed script. An existing administrator keeps their password.

   ```powershell
   Set-Location backend
   docker compose up -d --wait postgres
   ..\.venv\Scripts\python.exe scripts/seed_roles.py
   ..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
   ```

   API documentation is available in [Swagger UI](http://127.0.0.1:8000/api/v1/docs). Check the service at [`/api/v1/health`](http://127.0.0.1:8000/api/v1/health).

3. Open another terminal at the repository root and start the frontend. Open the [local workspace](http://127.0.0.1:3000) and sign in as `testuser` with the password you chose.

   ```powershell
   Set-Location frontend
   npm.cmd ci
   npm.cmd run dev
   ```

   On macOS or Linux, use `.venv/bin/python` (`../.venv/bin/python` from `backend`), `cp`, and `npm` for the corresponding steps. Build the frontend for distribution with `npm run build`.

### AI and external services

- Set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` in `backend/.env` to enable model features. For knowledge-base features, set `EMBEDDING_API_KEY`, `EMBEDDING_BASE_URL`, and `EMBEDDING_MODEL`. Match `VECTOR_DIMENSION` to the embedding model's output size.
- The recruiting and exam workflows in the table require a compatible Dify Chatflow. Set `DIFY_BASE_URL` (ending in `/v1`) and `DIFY_API_KEY`. The Chatflow must expose `/chat-messages` and accept the appropriate `inputs.type` from the table above. Use a workflow you have permission to use.
- Some recruiting records rely on a compatible remote HR API, configured through `HR_SERVICE_*` variables. The remote HR API and Dify require separate deployments.

## Evaluation

The fictional cases in `backend/evals` cover agent planning and confirmation, Dify-generated content, and RAG retrieval and Q&A. Configure the relevant services and run the commands below from `backend`. Keep the model, configuration, and cases consistent when comparing runs.

```powershell
..\.venv\Scripts\python.exe scripts/run_agent_evals.py --repeat-runs 1
..\.venv\Scripts\python.exe scripts/run_dify_evals.py --repeat-runs 1
..\.venv\Scripts\python.exe scripts/run_rag_evals.py --repeat-runs 1
```

Before running the RAG evaluation, upload the [sample policy](examples/fictional-equipment-policy.md) to your knowledge base and wait for indexing. Replace the UUIDs in the [RAG case](backend/evals/rag_cases/cases.json) with your local user and knowledge-base IDs. After signing in through Swagger, find them with `GET /api/v1/auth/me` and `GET /api/v1/knowledge-base/`.

Historical reports in the source package recorded 15 of 16 passing cases for the agent, 6 of 8 for Dify, and 3 of 3 for RAG. Those figures come from earlier cases and environments. Run the fictional cases separately. Detailed reports are saved locally.

One résumé screening case was classified as job description generation in all three runs. The report shows that each request returned successfully and the intent check failed each time. To investigate, compare the classifier's input and output, trace the intent used by the router, and retest with similar screening requests after making a fix.

## Provenance and licensing

This portfolio edition of an existing HR Agent learning project adds local setup, fictional demo data, and bilingual documentation. The original backend README mentions MIT, and the source archives omit a full license file. Confirm the source, redistribution rights, and attribution requirements for the code and related materials before publishing.
