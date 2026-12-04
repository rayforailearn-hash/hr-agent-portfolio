# HR Agent｜人力資源 AI 助手

[English](README.en.md)

HR Agent 是一個招聘、培訓及知識庫問答的 AI 應用示範。它把職位描述、履歷評估和面試準備接到同一個工作台，讓使用者先檢視 Agent 的計劃與生成內容，再決定下一步。招聘評估應由人員覆核。示範時請使用虛構履歷和文件。

## 系統架構

| 部分 | 實作 |
| --- | --- |
| 前端 | Vue 3、Vite、Element Plus |
| 後端 | FastAPI、SQLAlchemy、Python 3.11 |
| 資料與搜尋 | PostgreSQL 16、pgvector、LangChain |
| AI 整合 | OpenAI 相容的模型 API、Dify Chatflow、可選的重排序 |

[虛構履歷](examples/fictional-resume.txt)和[設備借用政策](examples/fictional-equipment-policy.md)可用於操作示範。

## 功能如何實現

| 功能 | 使用技術 | 運作方式 |
| --- | --- | --- |
| Agent 工作台 | FastAPI、Python 規則、OpenAI 相容的模型 API、SSE | 判斷使用者意圖、找出缺少的資料，再依流程請使用者確認或呼叫工具。前端透過伺服器推送事件（SSE）接收即時進度和生成文字。 |
| 職位描述與評分標準 | Dify Chatflow、HTTPX、遠端 HR API | 透過 Dify 工作流生成職位描述（`type=1`）及評分標準（`type=2`）。招聘紀錄由後端透過遠端 HR API 查詢和儲存。 |
| 履歷評估 | PyPDF2、pdfplumber、python-docx、Dify、SQLAlchemy | 從上傳的 PDF 或 DOCX 擷取文字，連同職位描述及評分標準交給 Dify（`type=3`）。後端把評估結果整理成分項分數並寫入 PostgreSQL。 |
| 面試方案 | Dify Chatflow、SSE、遠端 HR API | 把候選人履歷、職位描述和評估結果交給 Dify（`type=4`），串流呈現方案草稿，再透過遠端 HR API 儲存。 |
| 知識庫與問答 | LangChain、模型嵌入 API、pgvector、PostgreSQL 全文搜尋、可選的 Qwen 重排序 | 文件分段後轉成向量。問答時合併向量搜尋與全文搜尋結果，可再重排，最後把相關片段交給模型生成回答並附上來源。 |
| 出題與閱卷 | Dify Chatflow、SQLAlchemy、PostgreSQL | Dify 可根據知識庫或輸入資料出題（`type=5`），再按標準答案逐題評分（`type=6`）。後端限制每題得分範圍、計算總分並保存結果。 |
| 郵件收發 | Python `imaplib`、`poplib`、`smtplib`、`asyncio` | 透過 IMAP 或 POP3 抓取附件，使用 SMTP 發送通知，並以 `asyncio` 定時檢查已啟用自動抓取的信箱。 |
| 帳號、權限與儀表板 | JWT、bcrypt、FastAPI、SQLAlchemy、Vue、ECharts | 密碼經 bcrypt 雜湊後儲存。登入取得 JWT，受保護的 API 會核對使用者權限。儀表板以 ECharts 呈現 API 回傳的統計資料。 |

## 在本機啟動

需要 Python 3.11、Node.js 20.19+ 或 22.12+、npm，以及可執行 Linux 容器的 Docker 和 Compose。以下使用 Windows PowerShell，從儲存庫根目錄開始。

1. 建立後端虛擬環境，並生成兩個獨立的隨機值。

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
   Copy-Item backend/.env.example backend/.env
   .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32)); print(secrets.token_hex(24))"
   ```

   把第一行輸出填入 `backend/.env` 的 `SECRET_KEY`，第二行填入 `DATABASE_PASSWORD`。使用 Compose 資料庫時，保留範例中的本機主機、帳號及資料庫名稱。若使用既有 PostgreSQL，請在資料庫啟用 `vector` 擴充，並在 `.env` 設定連線。

2. 啟動 PostgreSQL，按提示設定初始管理員密碼，再啟動 API。初始化腳本可重跑，既有管理員的密碼會保留。

   ```powershell
   Set-Location backend
   docker compose up -d --wait postgres
   ..\.venv\Scripts\python.exe scripts/seed_roles.py
   ..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
   ```

   API 文件在 [Swagger UI](http://127.0.0.1:8000/api/v1/docs)，健康檢查在 [`/api/v1/health`](http://127.0.0.1:8000/api/v1/health)。

3. 另開終端機，從根目錄啟動前端。開啟 [本機工作台](http://127.0.0.1:3000)，用 `testuser` 和剛設定的密碼登入。

   ```powershell
   Set-Location frontend
   npm.cmd ci
   npm.cmd run dev
   ```

   在 macOS 或 Linux，使用 `.venv/bin/python`（後端目錄中用 `../.venv/bin/python`）、`cp` 和 `npm` 執行對應步驟。前端的正式建置指令為 `npm run build`。

### AI 與外部服務

- 在 `backend/.env` 填入 `LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL` 以啟用模型功能。知識庫需要嵌入模型。請設定 `EMBEDDING_API_KEY`、`EMBEDDING_BASE_URL`、`EMBEDDING_MODEL`，並讓 `VECTOR_DIMENSION` 與模型的輸出維度一致。
- 上表的招聘與試卷工作流都需要相容的 Dify Chatflow。設定 `DIFY_BASE_URL`（以 `/v1` 結尾）和 `DIFY_API_KEY`。Chatflow 需提供 `/chat-messages`，並接收上表對應的 `inputs.type`。請用你有權使用的工作流。
- 部分招聘紀錄的查詢與儲存依賴相容的遠端 HR API，透過 `HR_SERVICE_*` 設定。遠端 HR API 和 Dify 服務需另外部署。

## 評估

`backend/evals` 提供虛構案例，分別檢查 Agent 的規劃和確認、Dify 生成內容及 RAG 的檢索問答。設定相應服務後，從 `backend` 執行下列命令。請使用相同的模型、設定與測試資料比較重跑結果。

```powershell
..\.venv\Scripts\python.exe scripts/run_agent_evals.py --repeat-runs 1
..\.venv\Scripts\python.exe scripts/run_dify_evals.py --repeat-runs 1
..\.venv\Scripts\python.exe scripts/run_rag_evals.py --repeat-runs 1
```

執行 RAG 評估前，把[示範政策](examples/fictional-equipment-policy.md)上傳至你建立的知識庫並完成索引，再把 [RAG 案例](backend/evals/rag_cases/cases.json)的示範 UUID 換成本機的使用者和知識庫 ID。使用 Swagger 登入後，可透過 `GET /api/v1/auth/me` 和 `GET /api/v1/knowledge-base/` 查詢。

原始資料隨附的歷史報告記錄 Agent 通過 15/16、Dify 通過 6/8、RAG 通過 3/3。這些數字來自先前的案例及環境。目前的虛構案例需要另行執行，生成的詳細報告保存在本機。

其中一個履歷篩選案例連跑三次都被判成「生成職位描述」。報告顯示三次請求均成功回應，失敗的都是意圖檢查。重新測試時，可先比較意圖辨識的輸入與回傳結果，再追查路由使用了哪個意圖，最後用類似的履歷篩選措辭驗證修正。

## 來源與授權

這個作品集版本由既有 HR Agent 學習專案整理而成，新增本機啟動設定、虛構示範資料及雙語說明。原始後端說明提及 MIT，原始封包未附完整授權檔。公開分享前，請先確認原始碼及相關素材的來源、公開權限與署名要求。
