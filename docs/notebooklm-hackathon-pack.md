# NotebookLM Hackathon Pack

This document is a ready-to-use pack for Google NotebookLM.

It is based on the current Kombee hackathon MVP implemented in this repository.
It is designed to help you generate:
- a deep project explanation
- a strong hackathon presentation
- a demo voiceover script
- a viva / judge Q&A preparation set

## 1. What This Project Actually Is

The project is not just a chatbot.

The hackathon requirement is to build Kombee's internal AI backbone first, and then prove that the backbone works through a real application.

This repository therefore has two connected deliverables:
- `Phase 1 MVP`: Kombee AI Backbone Control Room
- `Restaurant MVP`: Restaurant Inventory Planner for a Zepto-style quick-commerce use case

The final MVP is the combination of both.

## 2. Current Source-of-Truth Files

When using NotebookLM, upload these files first because they reflect the current runtime implementation.

### Highest priority sources
- `README.md`
- `backbone/orchestrator.py`
- `restaurant/service.py`
- `restaurant/api.py`
- `src/project/api/server.py`
- `src/project/api/routes/logs.py`
- `app/templates/index.html`
- `app/templates/restaurant.html`
- `scripts/create_restaurant_schema.py`
- `scripts/generate_restaurant_data.py`
- `DATABASE_GUIDE.md`

### Useful supporting files
- `docs/phase1-architecture.md`
- `docs/restaurant-architecture.md`
- `.env.example`
- `food_menu.pdf`

## 3. Important Conflict Rule For NotebookLM

If any document conflicts with the runtime code, use this priority order:

1. `README.md`
2. `backbone/orchestrator.py`
3. `restaurant/service.py`
4. `restaurant/api.py`
5. `src/project/api/server.py`
6. `src/project/api/routes/logs.py`
7. UI templates in `app/templates/`
8. older docs in `docs/`

Important example:
- If any older document mentions `SQLite` or a `/seed` endpoint, treat that as outdated.
- The current runtime project uses `PostgreSQL` for restaurant data.
- The current restaurant endpoints are:
  - `GET /api/v1/restaurant/status`
  - `GET /api/v1/restaurant/users`
  - `POST /api/v1/restaurant/plan`
  - `POST /api/v1/restaurant/plan/upload`

## 4. Project Facts NotebookLM Must Keep Correct

Use these facts exactly:

- Project title: `Kombee AI Backbone and Restaurant Inventory Planner`
- Problem statement: build Kombee's reusable AI backbone and prove it using a restaurant inventory planning assistant
- MVP has two parts:
  - Phase 1 backbone
  - Restaurant planning assistant
- Backend stack:
  - `Python`
  - `FastAPI`
  - `LangChain`
  - `Google Gemini`
  - `FAISS`
  - `PostgreSQL`
- Phase 1 backbone includes:
  - classification
  - routing
  - complexity scoring
  - cost decision
  - risk validation
  - optional context building
  - model execution
  - validation guardrails
  - retry loop
  - response formatting
  - observability logging
- Model task types:
  - `reasoning`
  - `coding`
  - `lightweight`
- Gemini API keys can be provided as comma-separated values for immediate fallback if one key fails
- If Gemini is unavailable, the backbone can fall back to mock mode
- Restaurant planner includes:
  - menu upload from `PDF` or `TXT`
  - menu text composer
  - visual menu builder UI
  - dish extraction
  - recipe-to-ingredient mapping
  - stock and order-history retrieval from PostgreSQL
  - requirement prediction
  - final reorder cart
- Restaurant dataset is vegetarian-only
- Restaurant output is aligned with the hackathon table:
  - `Ingredient`
  - `Available Stock`
  - `Predicted Required Quantity`
  - `Recommended Order Quantity`
- Shared log endpoint:
  - `GET /api/v1/logs?source=backbone|restaurant|all`
- Log files:
  - `logs/kombee-execution.log`
  - `logs/restaurant-execution.log`
- UI pages:
  - `/` for Phase 1 backbone
  - `/restaurant` for the restaurant planner

## 5. Master NotebookLM Prompt

Paste the following prompt into NotebookLM after uploading the project sources.

```text
You are my senior hackathon technical narrator, system explainer, and demo strategist.

I am giving you the source files for my Kombee hackathon project.
Your job is to deeply understand the current implementation and generate a clear, accurate, high-quality explanation that I can use for:
1. my hackathon demo video,
2. my technical presentation,
3. my judge Q&A,
4. my viva-style explanation,
5. my README / project summary refinement.

Important source-of-truth rule:
If any uploaded document conflicts with runtime code, prioritize these files in this exact order:
1. README.md
2. backbone/orchestrator.py
3. restaurant/service.py
4. restaurant/api.py
5. src/project/api/server.py
6. src/project/api/routes/logs.py
7. app/templates/index.html
8. app/templates/restaurant.html
9. older architecture docs

Important correction rule:
If any source mentions SQLite or a seed endpoint, treat that as older documentation. The current runtime implementation is PostgreSQL-backed and uses these restaurant endpoints:
- GET /api/v1/restaurant/status
- GET /api/v1/restaurant/users
- POST /api/v1/restaurant/plan
- POST /api/v1/restaurant/plan/upload

Project framing you must preserve:
This project is not just a chatbot. It is a two-part MVP:
- Phase 1: Kombee AI Backbone Control Room
- Restaurant MVP: Restaurant Inventory Planner
The backbone is the main product. The restaurant planner is the proof-of-value application built on top of it.

I want you to explain the project from scratch, deeply, but clearly.
Assume the audience may begin as semi-technical, then gradually go technical.
Do not give shallow generic AI explanations.
Use the actual implementation, actual modules, actual routes, actual UI behavior, and actual logs design from the uploaded files.
Do not invent features that are not present.

Your output must contain the following sections in order:

SECTION 1: One-paragraph project summary
- Explain the project in simple language
- State the business problem and the hackathon context
- State why the backbone matters more than just building a single chatbot

SECTION 2: Problem statement breakdown
- Explain what the hackathon is really asking for
- Explain why the project has two layers: platform + use case
- Explain what counts as the MVP in this repo

SECTION 3: End-to-end architecture
- Explain the full architecture from request entry to final response
- Separate Phase 1 backbone from the restaurant planner
- Explain how the restaurant planner depends on or benefits from the backbone
- Mention the key modules and their roles

SECTION 4: Phase 1 backbone deep explanation
- Explain classification, routing, complexity scoring, cost policy, risk validation, context building, execution, validation, retries, formatting, and observability
- Explain how multi-model thinking is shown even though Gemini is the active provider
- Explain Gemini API key failover and fallback behavior
- Explain how structured logs are generated and what they contain
- Explain the shared logs endpoint and why it is useful

SECTION 5: Restaurant planner deep explanation
- Explain menu ingestion from text and PDF/TXT upload
- Explain dish extraction
- Explain recipe-to-ingredient mapping
- Explain FAISS / retrieval usage
- Explain PostgreSQL usage for users, products, orders, and order history
- Explain how predicted quantity is calculated using baseline recipe demand, recent history, reuse multiplier, and seasonal factor
- Explain how final recommended order quantity is derived
- Explain the final output table in business terms

SECTION 6: UI walkthrough
- Explain the Phase 1 dashboard UI and what each visible area is for
- Explain the restaurant UI and what each visible area is for
- Include the logs tab in both UIs
- Explain how the UI design supports demo clarity and observability

SECTION 7: Database explanation
- Explain why PostgreSQL is used
- Explain the main table groups conceptually: users, products, orders, order details
- Explain why the dataset scale matters for the hackathon
- Mention the vegetarian-only dataset rule in this project
- Explain the data generation scripts and why they are necessary

SECTION 8: Demo flow I should present to judges
- Give a step-by-step demo flow using the actual UI pages
- Start from Phase 1, then move to the restaurant planner
- Include where to show logs, payloads, and final order cart
- Make the demo feel polished and intentional

SECTION 9: Hackathon requirement mapping
- Explicitly map the project to these hackathon needs:
  - what is the topic
  - what is the MVP
  - which tools are used
  - what the flow is
  - what should be submitted
- Keep this aligned to the project implementation

SECTION 10: Strengths of this implementation
- Explain why this project is strong for judging
- Focus on architecture, reuse, visibility, UI clarity, logging, and practical value

SECTION 11: Limitations and future improvements
- Explain current limitations honestly
- Explain what would be the next logical improvements after the hackathon

SECTION 12: Likely judge questions and ideal answers
- Generate at least 15 likely technical and product questions
- Answer them crisply but confidently
- Focus on architecture, database design, model routing, observability, and prediction logic

SECTION 13: Two speaking scripts
- Script A: a 2-minute pitch version
- Script B: a 10-minute deep explanation version
- Make Script B sound natural for a hackathon demo video and technical presentation

Very important style instructions:
- Be accurate to the uploaded sources
- Be specific, not generic
- Use the real names of routes, modules, and UI sections where helpful
- Explain everything from scratch
- Keep the explanation strong enough for judges, not just classmates
- Make the output sound like a senior engineer explaining a real product
```

## 6. Shorter NotebookLM Prompt For Quick Use

Use this when you only want a presentation or summary quickly.

```text
Using the uploaded Kombee project sources, explain my hackathon project deeply from scratch.

Focus on these points:
- what the hackathon problem is really asking
- why this project has two parts: AI backbone + restaurant planner
- what the MVP is
- how Phase 1 works technically
- how the restaurant planner works technically
- how PostgreSQL, FAISS, Gemini, LangChain, and FastAPI are used
- how the two UIs work
- how the log system works for both backbone and restaurant flows
- how I should present this to judges in a strong way

Important:
- prioritize README.md and runtime code over older docs if there is any conflict
- current runtime uses PostgreSQL, not SQLite
- use the real routes and the real UI behavior from the uploaded code
- do not invent features

Then produce:
1. one-page project summary,
2. 10-slide presentation outline,
3. 10-minute explanation script,
4. 15 likely judge questions with answers.
```

## 7. Deep Hackathon Explanation Script

Use this directly as your spoken explanation script.

### Opening

Good morning judges.

Our project is called `Kombee AI Backbone and Restaurant Inventory Planner`.
The main idea behind our solution is that we did not build only one isolated chatbot.
Instead, we first built a reusable AI backbone that Kombee can use as an internal AI infrastructure layer, and then we proved that this backbone works using a practical restaurant inventory planning use case.

So the project has two connected parts.
The first part is `Phase 1`, which is the `Kombee AI Backbone Control Room`.
The second part is the `Restaurant Inventory Planner`, which acts as a real business workflow on top of that backbone.

That is important because the hackathon problem statement is really about building Kombee's internal AI engine first, and not just a UI with an LLM attached.

### What Problem We Solved

The business problem is that Kombee wants a reusable AI foundation that can receive different types of requests, route them intelligently, validate outputs, log usage, and remain observable and reliable.

To demonstrate that this backbone is useful, we implemented a restaurant planning assistant for a Zepto-style quick-commerce scenario.
In this workflow, a restaurant operator needs to decide what ingredients to reorder based on a menu, current stock, and purchase history.

So the project solves two problems at the same time.
First, it solves the infrastructure problem by building the backbone.
Second, it solves the application problem by using that backbone in a practical planning workflow.

### What Counts As The MVP

For this hackathon, our MVP is not only the planner and not only the backbone.
The MVP is the combination of both.

The first mandatory part is the AI backbone.
It must classify tasks, route them to the right model path, validate the output, retry if needed, and log the full execution.

The second mandatory part is the restaurant assistant.
It must accept a restaurant menu, extract dishes, map dishes to ingredients, check inventory and history from the database, predict required quantities, and return a structured reorder table.

Our final output is aligned to the hackathon expectation:
`Ingredient | Available Stock | Predicted Required Quantity | Recommended Order Quantity`.

### Phase 1 Backbone From Scratch

Now I will explain the backbone from scratch.

The backbone starts when a request enters the system through the FastAPI API.
In the current project, the main orchestration request goes to `POST /api/v1/orchestrate`.

Inside the backbone, the first step is `classification`.
We classify the request into one of three task types:
- reasoning
- coding
- lightweight

This matters because not every task should go through the same model behavior or route.
A coding task needs a more strict structured generation path, while a lightweight task can take a faster and cheaper path.

After classification, we calculate `complexity`.
This tells us whether the task is low, medium, or high complexity.
That decision then feeds into the `cost policy`.
The cost policy decides whether the request is allowed to take a premium route.

Next, we run `risk validation`.
This is important because even if a task is complex, we do not want unsafe or risky prompts to automatically take an aggressive route.
So risk validation acts like a gate before route selection.

Then comes `context building`.
The backbone is built to be RAG-ready.
If retrieval is enabled, context snippets can be attached before execution.
That makes the backbone reusable beyond this one demo use case.

After that, the `model router` selects the execution plan.
Even though Gemini is the active model family in our current implementation, the routing layer is designed around task-type-based slots.
That means the code already reflects multi-model thinking, which is part of the hackathon requirement.
In other words, the architecture is designed so reasoning, coding, and lightweight requests can be routed differently, even if today the live provider is Gemini.

Then we reach the `execution layer`.
This is where the LLM call happens.
A useful reliability feature here is that Gemini API keys can be provided as comma-separated keys.
If one key fails, the system immediately falls through to the next key.
This improves availability without waiting or polling.

Once a response comes back, we do not trust it blindly.
We run the `validation guardrail layer`.
This checks things like:
- non-empty output
- JSON validity when JSON is requested
- simple hallucination or tool-call guardrails
- output shape expectations

If validation fails, the backbone enters the `self-healing retry loop`.
Instead of retrying the exact same prompt, it appends corrective feedback describing what failed and asks the model to fix only those issues.
This makes retries purposeful, not random.

Finally, the response is formatted and returned through the `response formatter`.
At the same time, observability data is written into the log system.

### Backbone Observability And Logs

Observability is one of the strongest parts of this project.

We log execution data in structured `.log` files.
For the backbone, the main log file is `logs/kombee-execution.log`.

The logs capture things like:
- request start
- request completion
- retry attempts
- success or failure state
- provider used
- model used
- token usage
- estimated cost
- fallback usage
- validation results
- prompt and response previews

This is useful not only for debugging, but also for explaining the execution path during the demo.

We also implemented a shared logs API endpoint:
`GET /api/v1/logs?source=backbone|restaurant|all`.
That means the frontend can visualize logs from Phase 1 and the restaurant planner through a common interface.

### Phase 1 UI Walkthrough

On the root page, which is `/`, we expose the `Kombee AI Backbone Control Room`.
This is the Phase 1 dashboard.

The UI is organized so the user can understand the backbone visually.
We show the prompt workspace, route status, task type, selected model route, retry count, provider, total tokens, finish reason, and recent execution history.

The page also contains tabs for:
- Response
- Trace
- Payload
- Logs

This is very important for a hackathon demo because the judges can see not only the final answer, but also how the system made the decision.
That improves transparency and proves that the backbone is real, not hardcoded.

### Restaurant Planner From Scratch

Now I will explain the second part, the restaurant planner.

The planner exists at `/restaurant`.
Its job is to take a restaurant menu and convert it into an actionable reorder cart.

The restaurant planner begins by loading live operational data from PostgreSQL.
This includes restaurant users, products, orders, and order details.
So instead of using a tiny static demo object, the planner uses a proper relational database layer.

Then the user can provide the menu in two ways:
- by pasting menu text
- by uploading a PDF or TXT menu

We also added a visual `Menu Studio` so the operator can build the menu interactively by selecting dishes and serving volumes.
That makes the UI stronger for the demo and easier to understand for judges.

Once the menu is available, we perform `menu ingestion`.
This step extracts the raw text, parses the dishes, and estimates serving counts.
For example, if the menu says `Paneer Butter Masala x 18`, the planner extracts both the dish name and the quantity.

After dish extraction, we map each dish to its ingredients using a recipe catalog.
This gives us a recipe baseline demand for each ingredient.
For example, a menu with paneer curry, naan, and biryani becomes an ingredient requirement list including paneer, flour, rice, oil, spices, and so on.

Then we use a FAISS-backed knowledge store for menu context and retrieval.
This is the RAG-supporting layer for the restaurant workflow.
It stores and retrieves menu-related snippets that can support explanation or reasoning.

Next, the planner queries PostgreSQL for live stock and historical order behavior.
This is the key bridge between the menu and the operational data.

### How Prediction Works

The prediction logic is intentionally practical and explainable.
It combines several factors.

First, we compute `recipe baseline demand` from the dishes and serving counts.
That tells us the minimum ingredient requirement if we only trust the current menu.

Second, we calculate `recent 30-day usage` from order history.
This tells us how much of an ingredient is being consumed in recent operations.

Third, we calculate a `same-month seasonal history`.
This captures month-based behavior so the forecast can reflect seasonal effects.

Fourth, we apply an `ingredient reuse multiplier`.
If the same ingredient appears across multiple dishes, its importance and likely usage rise.

Fifth, we apply a `seasonal factor`.
This allows ingredients to be weighted differently depending on the time period.

From these values, we produce `predicted required quantity`.
Then we compare that with `available stock`.

The final business rule is simple and practical:
`Recommended Order Quantity = max(Predicted Required Quantity - Available Stock, 0)`

That ensures we only return ingredients that actually need replenishment.

### Restaurant Output

The final output is a structured order cart.
The main table shows:
- Ingredient
- Available Stock
- Predicted Required Quantity
- Recommended Order Quantity

This output matches the hackathon expectation and is also easy for a restaurant operator to act on immediately.

### Restaurant UI Walkthrough

The restaurant page is designed for a demo-friendly experience.

At the top, we show database pulse information, so the user can see that PostgreSQL is connected and that the dataset is real.
We expose counts for users, products, orders, and recent activity.

Then we show the planner workspace.
The user can choose a restaurant user, set a planning window, enable or disable AI summary, upload a menu, or compose the menu through the visual builder.

The menu builder helps because it turns the demo from a plain text box into an interactive operational control surface.

On the results side, we show:
- the final order cart
- an ops summary
- menu signals and extracted dishes
- logs
- raw payload

This makes the planner useful both as a product and as a judging demo.

### Restaurant Logging

The restaurant planner has its own structured log file:
`logs/restaurant-execution.log`.

These logs capture the restaurant planning lifecycle, including:
- plan started
- plan completed
- plan failed
- request id
- planning window
- user id
- menu preview
- summary fields

And because we built a common logs endpoint, both the backbone and the restaurant planner can expose logs in the frontend using the same endpoint family.

### Why PostgreSQL Matters

The hackathon requires meaningful data scale.
That is why PostgreSQL is important here.

We use Python scripts to create the schema and generate the data.
The key scripts are:
- `scripts/create_restaurant_schema.py`
- `scripts/generate_restaurant_data.py`

The target scale is aligned with the hackathon requirement:
- 10 users
- 50,000 products
- 2,000 orders per user
- around 20,000 orders total
- 5 to 15 items per order

That scale matters because it makes the planner credible.
It shows that the project is designed around realistic operational volume instead of a toy dataset.

### Demo Flow I Would Show To Judges

Now I will describe the demo flow I would present.

First, I open the root dashboard at `/`.
I explain that this is the backbone, not just a chatbot UI.
I show the task workspace, routing insight cards, trace tab, payload tab, and logs tab.

Then I enter a sample request, such as an architecture or validation request.
I run it and show:
- detected task type
- model route
- retry count
- provider and token usage
- observability data
- execution logs

This proves the backbone can receive a task, classify it, execute it, validate it, and log it.

Next, I move to `/restaurant`.
I show the database pulse panel so the judges can see that PostgreSQL is connected.
Then I either upload `food_menu.pdf` or use the visual menu builder.

After that, I run the planner.
I explain the execution stages:
- validate PostgreSQL
- ingest menu
- pull stock and history
- forecast demand
- assemble cart

Then I show the final result tabs:
- `Cart` for the final ingredient reorder table
- `Summary` for the operational summary
- `Signals` for extracted dishes and retrieval context
- `Logs` for restaurant execution logs
- `Payload` for the raw structured API response

This sequence demonstrates both the platform and the application.

### What We Used

The stack used in this project is:
- Python
- FastAPI
- LangChain
- Google Gemini
- FAISS
- PostgreSQL
- Jinja-based frontend templates with shared CSS and JavaScript

We also support comma-separated Gemini API keys for failover and structured execution logging for observability.

### Why This Project Is Strong For The Hackathon

This implementation is strong because it does not stop at generating answers.
It focuses on reusable architecture, practical workflow, observability, and business value.

The backbone shows real engineering depth:
- routing
- validation
- retries
- cost and risk decisions
- structured logs

The restaurant planner shows real business value:
- actual database integration
- menu-to-ingredient transformation
- forecasting logic
- clean operational output

And the two parts are connected in a meaningful way rather than existing as unrelated demos.

### Honest Limitations

The current system is still an MVP.
There are some areas that can be improved further.

For example:
- the prediction model is rule-based and explainable, but not a full machine learning forecasting pipeline
- multi-model routing is architecturally represented, but Gemini remains the active live provider path
- RAG is present and useful, but can be expanded with richer retrieval strategies
- the project is focused on the hackathon scope rather than full production hardening

These are reasonable limitations for the hackathon stage, and the architecture is already prepared for future expansion.

### Closing

To conclude, our project solves the Kombee hackathon in the intended way.
We built the AI backbone first, then validated that backbone using a realistic restaurant inventory planning workflow.

So this is not just a menu chatbot.
It is a reusable AI platform plus a practical demonstration of how that platform can power operational decision-making.

That is the full value of our MVP.

## 8. Short Demo Voiceover Script

Use this if you need a faster recording.

### 60 to 90 second version

Hello judges, this project is `Kombee AI Backbone and Restaurant Inventory Planner`.
The main idea is that we first built a reusable AI backbone for Kombee, and then demonstrated that backbone using a restaurant inventory planning workflow.

On the Phase 1 dashboard, the backbone receives a request, classifies it into reasoning, coding, or lightweight, selects the model route, validates the response, retries if needed, and logs the full execution.
We also expose trace, payload, and logs so the routing logic is visible.

On the restaurant page, the user can upload a menu or build it visually, and the system extracts dishes, maps them to ingredients, checks PostgreSQL stock and order history, predicts required quantities, and returns the final ingredient reorder cart.

We also implemented shared logs for both the backbone and restaurant flows, so the judges can inspect actual runtime behavior.
This gives us both a reusable AI architecture and a practical business use case in one MVP.

## 9. Likely Judge Questions With Short Answers

### Q1. Why did you build two parts instead of one chatbot?
Because the hackathon is really asking for Kombee's internal AI backbone first. The restaurant planner is the proof-of-value use case on top of that backbone.

### Q2. What is the actual MVP here?
The MVP is the combination of the orchestration backbone and the restaurant planner working end-to-end.

### Q3. How is this multi-model if Gemini is the live provider?
The routing architecture is task-type-based and provider-agnostic. Reasoning, coding, and lightweight slots are separated, and the code leaves clear extension points for additional providers.

### Q4. Why use PostgreSQL?
Because the use case depends on structured operational data such as users, products, orders, and order details. PostgreSQL makes the planner credible and aligned with the hackathon dataset requirement.

### Q5. Why use FAISS?
We need retrieval support for menu knowledge and RAG readiness. FAISS gives a fast local vector store that works well for the hackathon MVP.

### Q6. How do you handle API failure?
Gemini API keys are supported as comma-separated values. If one key fails, the execution layer immediately falls through to the next one. If all fail, the backbone can enter mock fallback mode.

### Q7. How do you make outputs reliable?
We validate outputs after model execution. If validation fails, the backbone retries with corrective feedback. We also log all attempts.

### Q8. How is the recommended order quantity calculated?
We compare predicted required quantity against available stock and order only the shortage amount.

### Q9. Is the prediction model explainable?
Yes. It is based on recipe baseline demand, recent 30-day history, same-month seasonal history, ingredient reuse, and seasonal weighting.

### Q10. Why is observability important?
Because a reusable AI backbone should not be a black box. Logs, payloads, traces, and execution metadata make the system debuggable and demoable.

### Q11. Are the restaurant logs separate from backbone logs?
Yes. We log backbone events and restaurant planning events separately, but expose them through a shared logs endpoint and frontend pattern.

### Q12. Is your dataset vegetarian-only?
Yes. The current restaurant dataset and recipe catalog are intentionally vegetarian-only.

### Q13. What if the restaurant has enough stock already?
Then the ingredient is excluded from the reorder list because the recommended order quantity becomes zero.

### Q14. How does the planner connect to the backbone?
The restaurant planner can optionally generate an AI summary through the backbone, so the use case remains connected to the platform layer.

### Q15. What would you improve after the hackathon?
I would expand multi-provider routing, add richer retrieval and forecasting, strengthen deployment hardening, and move more runtime logic fully into the canonical `src/project` package.

## 10. Best Delivery Strategy For The Hackathon

When presenting, follow this order:

1. Start with the business framing.
Explain that the goal was to build Kombee's AI backbone, not just a chatbot.

2. Show Phase 1 first.
This proves the platform layer exists.

3. Then show the restaurant planner.
This proves business value.

4. Show logs in both UIs.
This proves observability and engineering maturity.

5. End with the final ingredient cart.
This gives the judges a clean, business-facing outcome.

6. Close by mapping the project back to the hackathon requirements:
- topic
- MVP
- tools
- flow
- submission readiness

## 11. Final One-Line Positioning

Use this line if you want a strong closing statement:

`We built Kombee's reusable AI backbone first, and then proved its real business value through a PostgreSQL-backed restaurant inventory planning assistant with retrieval, forecasting, and full observability.`
