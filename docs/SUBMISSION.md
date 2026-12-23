# CodeAlpha Task 4 submission kit

## GitHub description

CloudAssist for WebDuo | FastAPI customer support chatbot with scikit-learn TF-IDF retrieval, SQLite feedback, protected analytics and Docker deployment configuration.

## Two-minute demonstration script

**0:00–0:15** Show the studio homepage. “I built CloudAssist for CodeAlpha’s cloud computing internship. It helps a small web studio answer recurring questions about services and pricing without sending customer messages to a paid AI service.”

**0:15–0:35** Open CloudAssist and select Pricing. “This is an illustrative price. The site and chatbot read the same configuration. I can change it without editing both interfaces.” Type “How long until launch?” and point out the reply.

**0:35–0:55** Expand chat. “The conversation stays in this tab. I’ll ask about hosting and type ‘tell me more’ to demonstrate short-term context.” Give one helpful vote. Ask “What is the weather?” and show the fallback.

**0:55–1:15** Show training.json and model.py. “There are 260 examples across 31 topics. The model compares word and character patterns using cosine similarity. It retrieves a reviewed answer when the score reaches the threshold.”

**1:15–1:35** Switch to a previously authenticated analytics page and refresh. Keep the token hidden. “These totals come from SQLite. We can see common topics, processing times, unknown queries and votes. The server stores event metadata without retaining the message text.”

**1:35–2:00** Show evaluation output and render.yaml. “The model classified 66 out of 70 separate questions correctly. It confused a provider switch with general hosting. I’d collect more migration examples before retesting. The repository includes Docker and Render configuration. This demonstration runs locally.”

## LinkedIn announcement

I built CloudAssist for WebDuo as part of my Cloud Computing internship with @CodeAlpha.

The assistant retrieves reviewed answers for 31 customer support topics. FastAPI serves the website and model, while SQLite records feedback without saving customer messages.

One lesson came from a simple question about moving a site to another server. My model recognised hosting but missed the migration request. It scored 66/70 (94.29%) on a developer-written evaluation set, and those four misses gave me useful examples for the next round of testing.

I also prepared Docker and Render configuration and tested the chat on desktop and mobile browser layouts.

#CodeAlpha #CloudComputing #FastAPI #MachineLearning

Add the verified GitHub repository URL here before posting. Select the official CodeAlpha page from LinkedIn’s mention menu and attach the recording.

## Real-user engagement checklist — pending

- [ ] Invite at least five volunteers with consent. Use fictitious enquiries and a separate database.
- [ ] Ask each to find pricing, ask about hosting, recover from an unknown question and rate a reply without coaching.
- [ ] Observe whether they find expand, minimize and clear. Include phone and keyboard users.
- [ ] Record task completion, turns, time to useful answer, fallback count and a 1–5 helpfulness rating under anonymous participant numbers.
- [ ] Summarise completion percentages, median time and recurring issues. Review incorrect matches and repeat after changes.

## Submission checklist

- [ ] Confirm studio copy and demo labels. Run tests and review the four holdout errors.
- [ ] Push CodeAlpha_Chatbot to GitHub. Verify README images and remove any local files, secrets or tokens.
- [ ] Record the demonstration with private information hidden. Verify audio and link permissions.
- [ ] If deploying, confirm HTTPS health, chat, feedback and persistence before sharing the URL.
- [ ] Add the verified repository and video links to the LinkedIn draft. Select the actual CodeAlpha page tag.
- [ ] Check internship portal instructions, submit required links and save confirmation.


## CodeAlpha instructions

The internship sheet requires two or three tasks. CloudAssist counts as Task 4. Include another completed task, such as DataGuard, before filing the submission. Confirm you have shared your internship status and tagged CodeAlpha. Check the published video and GitHub link from a signed-out window. Submit through the official form shared in your internship WhatsApp group. Keep the confirmation. The five Task 4 bullets do not require a public deployment URL.
