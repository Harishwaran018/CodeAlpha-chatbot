# CloudAssist — CodeAlpha Cloud Computing Task 4

## Purpose and design

WebDuo customers ask about costs, schedules and domain ownership before commissioning a website. A shared FastAPI service gives both chat interfaces the same reviewed answers and records topic-level usage. A random conversation identifier links follow-ups for 15 minutes. SQLite stores interaction metadata and feedback. Message text stays in the browser session after processing. The server uses a bearer token for analytics.

## Model and evaluation

At startup the service fits word and character TF-IDF indexes to 260 phrases across 31 topics. For example, a visitor can ask about a hosting provider, then request more detail. Weighted cosine similarity selects an answer. Low scores trigger a clarification. See the [architecture and API](../README.md).

The initial model passed 22 legacy checks and 67 of 70 development questions. It missed a hosting typo, confused switching providers with hosting, and matched a rice recipe to pricing. The release corrects close spellings of unfamiliar words of six or more characters, increases the minimum similarity from 0.30 to 0.36 and adds eight commercial phrases. Contact requests now include speaking to a person. Hosting and domain answers clarify unconfirmed fees and existing domain use.

| Dataset | Correct | Purpose |
| --- | ---: | --- |
| Original examples | 22/22 | Regression |
| Previously evaluated questions | 70/70 | Tuned development set |
| Fresh questions | 66/70 (94.29%) | Held out until the changes were complete |

The fresh set contains two questions per topic and eight unrelated prompts. The model classified 59/62 in-domain prompts correctly and rejected 7/8 unrelated prompts. Four errors illustrate how the most distinctive word can dominate the user's intent.

| Question | Expected | Retrieved |
| --- | --- | --- |
| Give me a quote for a small business | Pricing | Services |
| Hosting versus domain name | Comparison | Domain |
| Could you move my site to another server? | Migration | Hosting |
| Which dog breed is friendly? | Fallback | Mobile |

These developer-written English questions measure topic selection. They cannot establish customer satisfaction. Collect consented test queries before further tuning and reserve fresh questions for future releases.

## Verification

- Linux, Python 3.13.5. All 26 pytest cases passed. Starlette reported one deprecation warning for its HTTP test client. The user verified the prior build on Windows. Final changes were tested on Linux.
- Chromium at 1366×850 and 390×844. Verified the studio page, narrow navigation, chat launcher, suggestions, positive vote, minimize, expand, history, keyboard submission, clear and authenticated analytics. The screenshots show automated traffic only. The token field was cleared before capture.
- Tested missing, incorrect, unset and valid admin credentials, feedback ownership, vote replacement, counts and exclusion of raw text from analytics. Confirmed that 74 test events and two automated positive votes survived a process restart on the same local database.
- Mean holdout retrieval took 0.659 ms. A separate benchmark with 70 sequential localhost HTTP requests averaged 2.23 ms, maximum 6.06 ms. Cloud performance and concurrent load remain unmeasured.
- Validated render.yaml against the [Render schema](https://render.com/schema/render.yaml.json). Reviewed the Docker build context, user permissions, dependencies and health check. Ran the exact Docker CMD outside Docker on port 8091 and checked /health. Container execution and live deployment are pending.

[Model output](results.txt) · [HTTP timings](latency.txt) · [pytest log](tests.txt)

## Reproduction

Use the README setup. For browser testing, install playwright with the virtual environment Python, then run python -m playwright install chromium. Run from the repository root with a disposable DB_PATH, ADMIN_TOKEN and the server on port 8091. In another terminal with the same token, run python tests/browser.py and python tests/benchmark.py. The browser script overwrites six screenshots in docs/. Both scripts create database records. Never point them at live customer data.

## Engagement

Automated checks verified the feedback controls and analytics. A participant trial is pending. Use the [checklist](SUBMISSION.md) to record task completion, time to a useful answer and helpfulness. Report the percentage of responses receiving votes alongside the positive share of votes.

## Release review

pip-audit reported no known vulnerabilities in the installed Python 3.13 environment at review time. Manual review and a credential-pattern scan of the staged files found no embedded credentials. The package excludes local storage, active environment files, virtual environments and caches. Maintain HTTPS, restrict administrator access and use request limits before accepting public traffic.
