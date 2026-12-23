# CloudAssist — Intelligent Customer Support Chatbot for WebDuo

A commercial website and retrieval assistant for CodeAlpha Cloud Computing Task 4. Customers can check project requirements before contacting a small studio. Staff can see which topics recur and where the assistant needs improvement.

![WebDuo desktop](docs/home1366.png)

## Problem and objectives

Routine enquiries interrupt project work. A visitor asking about cost should see the same figure in chat and on the pricing page. The objectives are quick, consistent answers, an explicit fallback and measurable feedback without retaining customer text in the database.

## Windows 11 quick start

Extract the ZIP. Open PowerShell in the folder containing main.py. Use Python 3.13 with the Windows launcher. The first installation needs internet access.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:ADMIN_TOKEN = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
$env:ADMIN_TOKEN | Set-Clipboard
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open [WebDuo](http://127.0.0.1:8000/), [full chat](http://127.0.0.1:8000/chat.html) or [analytics](http://127.0.0.1:8000/admin.html). Paste the copied token into analytics and click Load / refresh. Clear your clipboard afterwards. Ctrl+C stops the server. Repeat the token and startup commands in a new shell. Directly opening HTML bypasses the API.

The public studio copy and ₹5,000 example are illustrative. Set STARTER_PRICE and CONTACT to approved public text before starting. Check every answer in training.json. No mail delivery, booking or payment processing is connected. See .env.example for shell variable names. Files named .env are not loaded automatically.

## Architecture and files

```mermaid
flowchart TD
 A[Studio widget] --> B[FastAPI]
 C[Full chat] --> B
 D[JSON patterns] --> E[TF-IDF indexes]
 B --> E
 E --> F{Similarity threshold}
 F -->|Pass| G[Approved response]
 F -->|Low| H[Clarification]
 B --> I[(SQLite events and votes)]
 J[Admin dashboard] --> K[Bearer token check]
 K --> I
```

- web/ contains responsive HTML, CSS, SVG and vanilla JavaScript for the studio, chat and dashboard.
- main.py serves the frontend, validates requests with Pydantic and manages SQLite. model.py fits the model from training.json on startup.
- tests/ contains legacy.json (regression), unseen.json (development), holdout.json (fresh evaluation), pytest, browser and timing checks. evaluate.py scores both question sets.
- docs/ contains screenshots, results, report and submission copy. storage/ is created locally at runtime.
- Dockerfile and render.yaml define the deployment.

Scikit-learn fits two sparse TF-IDF indexes over 260 examples covering 31 topics. Unicode normalization, lowercase conversion and filler removal reduce variation. Character fragments of 3–5 characters tolerate spelling changes. Word unigrams and bigrams retain phrase meaning. Cosine similarities combine at 65% character and 35% word weight. The closest pattern wins at 0.36 or higher. Similarity is not a calibrated probability. “Tell me more” reuses the last known topic within 15 minutes. Such replies have no new similarity score.

## API

All POST bodies are JSON. Generate a random UUID for each conversation. Use the same value for feedback.

| Method and route | Input and response |
| --- | --- |
| GET /health | Database read check, returns status ok |
| GET /api/config | Public price and contact text |
| POST /api/chat | message (1–600 trimmed characters), session (UUID). Returns id, answer, topic, confidence and ms |
| POST /api/feedback | id, session and positive (boolean). Replaces the previous vote for that event |
| GET /api/analytics | Authorization header with Bearer followed by a space and ADMIN_TOKEN. Returns totals, topics, daily and recent |

Invalid bodies return 422. Incorrect event/session pairs return 404. Analytics requires a token of at least 24 characters. Database errors return 503. The dashboard HTML contains no private results. Event records include random identifiers, UTC time, category, similarity, processing time and vote. No raw messages are stored on the server. The last 80 messages remain in browser session storage until cleared or the tab session ends. Clear starts a new conversation and retains aggregate history and events. Dashboard time excludes the insert and network. Confidence excludes contextual follow-ups. A conversation is a distinct session with at least one query.

## Testing and screenshots

Run from the repository root with the virtual environment Python.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe evaluate.py
```

Python 3.13.5 on Linux returned 26 passes, zero failures and one dependency deprecation warning. Original cases passed 22/22. The tuned development set passed 70/70. A fresh holdout scored 66/70 (94.29%) with 7/8 unrelated queries rejected. Mean retrieval was 0.659 ms. A separate loopback HTTP run averaged 2.23 ms. See [report](docs/REPORT.md) for errors and methodology.

[Mobile studio](docs/home390.png) · [Desktop widget](docs/chat1366.png) · [Mobile widget](docs/chat390.png) · [Desktop analytics](docs/admin1366.png) · [Mobile analytics](docs/admin390.png). Dashboard screenshots show automated QA traffic in a separate database. No demo database ships.

## Docker and deployment

With Docker Desktop running and ADMIN_TOKEN set as above, use PowerShell.

```powershell
docker build -t cloudassist .
docker run --rm -p 127.0.0.1:8000:8000 -e ADMIN_TOKEN -v cloudassist-data:/data cloudassist
```

Production command in a POSIX shell with PORT set:

```sh
python -m uvicorn main:app --host 0.0.0.0 --port "$PORT" --no-access-log
```

Use one instance with a writable local DB_PATH. For Docker bind mounts, grant UID 10001 write access to the directory. Back up with SQLite's backup API before upgrades. Docker execution and public deployment are pending.

1. Extract a clean release. Open PowerShell in the folder containing main.py. With Git and GitHub CLI installed and your Git author identity configured, run the following commands. The public repository will include the six QA screenshots. Verify the staged filenames before committing.

   ```powershell
   gh auth login --web --git-protocol https
   git init -b main
   git add .
   git status --short
   git commit -m "Finalize CloudAssist for CodeAlpha Task 4"
   gh repo create CodeAlpha_Chatbot --public --source=. --remote=origin --push
   gh repo view --web
   ```

   Alternatively, use GitHub Desktop. Choose File → Add local repository, select the extracted folder, and choose the option to create a repository there if prompted. Check that main.py is at the root, commit the files and click Publish repository. Clear the private checkbox for a public submission.
2. In Render choose New → Blueprint, connect the repository and select its branch. Review the free Docker service and apply the blueprint. Change the service name if unavailable.
3. In the service environment, retrieve the generated ADMIN_TOKEN privately. Add approved STARTER_PRICE and CONTACT settings and redeploy. Check deployment logs and the HTTPS service URL followed by /health.
4. Ask a question at the root URL, vote, then confirm the new event in /admin.html. Test /chat.html and a phone. Only share the public studio URL.
5. The free configuration loses SQLite changes on restart or redeploy. For durable storage choose a paid service with a persistent disk mounted at /data before collecting real feedback. Confirm write permissions and verify the data survives a restart. See [Render disks](https://render.com/docs/disks) and [Blueprint reference](https://render.com/docs/blueprint-spec).

Before accepting real traffic, configure edge rate limits, TLS, admin access restrictions, token rotation, retention and backups. Keep authorization headers and request bodies out of proxy logs. Single-instance SQLite suits modest traffic. Future work includes external user evaluation, multilingual retrieval, stronger rejection of unrelated text and managed storage for scaling.

## Task 4 coverage

| Requirement | Implementation |
| --- | --- |
| AI chatbot | Weighted TF-IDF retrieval and cosine similarity |
| Instant replies | In-memory indexes and same-origin HTTP, benchmarked locally |
| Commercial training | Editable WebDuo patterns and approved responses |
| Website integration | Floating and full-page chat, keyboard controls, suggestions, timestamps and feedback |
| Optimization and engagement | Regression testing, evaluation, votes, analytics and [human trial checklist](docs/SUBMISSION.md) |

[Submission materials](docs/SUBMISSION.md)
