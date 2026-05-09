# Interview Demo Script

Use this as a 5-7 minute walkthrough for the Temporal Lead Concierge demo.

## Core Message

This demo models a real PLG motion for Temporal: a developer raises their hand, the system enriches and scores the lead, recommends technical resources, waits for human or product signals, and routes the next action. Temporal is the right fit because this process is long-running, failure-prone, and human-dependent.

One sentence version:

> I used Temporal to model developer qualification as durable application code instead of spreading state across cron jobs, queues, database flags, and manual follow-up tasks.

## Before The Interview

Start the local stack:

```powershell
.\scripts\start_demo.ps1
```

Open two browser tabs:

- Demo UI: http://127.0.0.1:8000
- Temporal Web: http://localhost:8233

Keep a terminal available for logs:

```powershell
Get-Content logs\worker.err.log -Tail 40
```

## Run Of Show

### 0:00-0:45 - Frame The Problem

Say:

> I built this around Temporal's own PLG motion. A developer's journey from first interest to qualified opportunity is not a simple request-response flow. It includes external systems, transient failures, product usage signals, human delays, follow-ups, and routing decisions.

Point out:

- The lead intake form represents signup, Ask an Expert, or product-qualified interest.
- The workflow represents the end-to-end developer qualification process.
- The UI is intentionally simple because the product value is in the orchestration.

### 0:45-1:30 - Show The Architecture

Open [docs/architecture.md](docs/architecture.md).

Say:

> FastAPI starts workflows and queries status, but Temporal owns the business process state. The worker executes activities like enrichment, scoring, resource recommendation, and routing. Temporal Web gives us visibility into what happened and why.

Call out:

- API starts a workflow with `POST /api/leads`.
- UI reads state through a Workflow Query.
- Human/product events arrive as Workflow Signals.
- Activities are retried by Temporal, not by hand-written retry loops.

### 1:30-2:30 - Start A Lead Workflow

In the demo UI, use the default lead or set:

- Urgency: `high`
- API activity: `3`
- Cloud interest: checked
- Flaky enrichment retry demo: checked

Click **Start Workflow**.

Say:

> This starts one durable workflow for one developer lead. The workflow ID is stable, so I can inspect it, query it, signal it, and recover it even if the worker restarts.

Expected result:

- Status moves to `waiting`.
- Stage moves to `waiting_for_signal`.
- Score appears.
- Route appears, usually `Technical BDR`.
- The Temporal Web link appears.

### 2:30-3:30 - Show Retry Behavior

Open the worker log:

```powershell
Get-Content logs\worker.err.log -Tail 40
```

Point to the enrichment attempts.

Say:

> The enrichment activity intentionally fails twice to simulate a flaky CRM or enrichment provider. I did not build a retry loop in the API. Temporal retries the Activity according to policy, preserves workflow state, and continues when the activity succeeds.

Then open the workflow in Temporal Web.

Say:

> Temporal gives us the operational audit trail: workflow started, activities scheduled, timers created, signal received, and workflow completed. That visibility is part of the product value.

### 3:30-4:30 - Explain Scoring And Resources

In the UI, show:

- Score
- Route
- Recommended resources
- Raw state JSON

Say:

> The scoring is deliberately simple, but it mirrors the role: product usage, tutorial completion, API activity, Cloud interest, team size, urgency, and human signals all influence qualification. The system recommends useful technical resources before it pushes for a sales handoff.

Business interpretation:

- Low signal: nurture or DevRel.
- Medium signal: Technical BDR follow-up.
- High signal: AE plus Solutions Architect.

### 4:30-5:45 - Send A Human/Product Signal

Click **Booked Meeting**.

Expected result:

- Status becomes `qualified`.
- Score increases.
- Route changes to `Account Executive + Solutions Architect`.
- Temporal Web shows a signal and workflow completion.

Say:

> This is the human-in-the-loop part. The workflow can wait without an open web request or a custom polling job. A signal updates the durable workflow, then the same workflow code recomputes score, resources, and routing.

Alternative signals to show:

- **Tutorial Completed**: stronger product intent.
- **Cloud Signup**: stronger commercial intent.
- **Not Fit**: routes to nurture and closes the qualification loop.

### 5:45-6:45 - Tie Back To Temporal

Say:

> The important part is not that this is a lead form. The important part is that the business process is durable code. Temporal handles retries, timers, signals, state, and visibility. That lets a technical GTM motion stay reliable without gluing together queues, cron jobs, and ad hoc database state machines.

Tie to the role:

- You understand the developer journey.
- You can speak concretely about Workflows, Activities, Signals, Queries, retries, and timers.
- You can connect the technical value to PLG qualification, sales routing, and customer experience.

### 6:45-7:00 - Close

Say:

> If I had more time, I would add real integrations: CRM enrichment, product analytics, email sequencing, and Slack or Salesforce routing. The Temporal model would stay the same; the mock activities would become production activities.

## Backup API Demo

If the browser UI has an issue, run this from PowerShell:

```powershell
$body = @{
  name = "Avery Developer"
  email = "avery@example.dev"
  company = "Example Systems"
  role = "Platform Engineer"
  use_case = "Replace fragile queue retries with durable Python workflows"
  urgency = "high"
  team_size = 12
  cloud_interest = $true
  tutorial_completed = $false
  api_activity_count = 3
  force_flaky_enrichment = $true
  follow_up_delay_seconds = 20
} | ConvertTo-Json

$created = Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/api/leads `
  -ContentType "application/json" `
  -Body $body

$created
```

Query state:

```powershell
Invoke-RestMethod `
  -Method Get `
  -Uri "http://127.0.0.1:8000/api/leads/$($created.lead_id)" |
  ConvertTo-Json -Depth 10
```

Send a signal:

```powershell
$signal = @{
  signal_type = "booked_meeting"
  notes = "Developer booked discovery call from demo."
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:8000/api/leads/$($created.lead_id)/signals" `
  -ContentType "application/json" `
  -Body $signal
```

## Strong Interview Answers

**Why Temporal instead of a queue?**

A queue can dispatch work, but it does not naturally model a long-running business process with durable state, timers, retries, human signals, and queryable status. Temporal gives me the orchestration layer and history.

**What belongs in a Workflow versus an Activity?**

Workflow code owns deterministic orchestration: what happens next, when to wait, how state changes. Activities do side effects: enrichment, scoring services, email, CRM updates, and routing calls.

**What failure did you model?**

The enrichment activity fails twice and then succeeds. Temporal retries it from policy, so the process survives a flaky dependency without losing state.

**How does this map to the role?**

The role is about helping developers evaluate Temporal while qualifying real product intent. This demo shows both: I can explain the developer-facing technology and translate product signals into a GTM workflow.

## Optional Learning Demo: Worker Restart

Use this for your own practice. Do not make it part of the core live demo unless the interview has extra time.

1. Start a lead with `follow_up_delay_seconds` set to `60`.
2. Wait until the UI shows `waiting_for_signal`.
3. Stop the Worker:

   ```powershell
   .\scripts\stop_worker.ps1
   ```

4. Click **Booked Meeting**. The Signal is accepted by Temporal, but the UI may not update until a Worker is online.
5. Restart the Worker:

   ```powershell
   .\scripts\restart_worker.ps1
   ```

6. Refresh the lead state.

Say:

> This is the durable execution value in miniature. The Worker can disappear, but the Workflow history and pending Signal remain in Temporal. When the Worker returns, the process resumes without a custom recovery job.
