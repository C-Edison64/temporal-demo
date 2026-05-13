# Temporal Learning Guide

This project is meant to do two jobs:

1. Teach the core Temporal mental model.
2. Give you a short proof point for a technical GTM interview.

Use this guide when studying the code. Use [DEMO_SCRIPT.md](../DEMO_SCRIPT.md) when practicing the live walkthrough.

## Fast Study Plan

If you only have a few hours, do not add features. Study in this order:

1. **Event History**: learn to read what happened in Temporal Web.
2. **Determinism**: know what is safe in Workflow code and what belongs in Activities.
3. **Activities and retries**: understand why flaky work belongs outside the Workflow.
4. **Timers and Worker failure**: understand durable waiting.
5. **Testing**: know what the project currently tests and what proper Workflow tests would add.
6. **Production**: be able to describe what changes for Temporal Cloud and real integrations.

For the interview, keep the live demo to about 90 seconds:

1. Show `app/workflows.py`.
2. Point to Workflow, Activities, retry policy, Timer, Signal, and Query.
3. Open Temporal Web and point to retries, Timer, Signal, and completion in Event History.
4. Stop demoing and answer questions from the code.

## What Temporal Changes

Without Temporal, this developer lead journey would usually be spread across several pieces:

- An API handler that writes lead state to a database.
- A queue for enrichment/scoring jobs.
- Retry logic around each external call.
- Cron jobs for follow-ups.
- Database status flags to remember what happened.
- Webhook handlers for human or product events.
- Custom admin tooling to understand why something failed.

With Temporal, the long-running process is represented as one Workflow. The process can wait, retry, receive signals, and expose state without keeping an HTTP request open or inventing a custom state machine.

The key phrase to remember:

> Temporal turns a long-running business process into durable application code.

## Concept Map

| Temporal concept | Where it appears | What to learn |
| --- | --- | --- |
| Workflow | `app/workflows.py` | Durable orchestration: the lead journey is modeled as code. |
| Activity | `app/activities.py` | Side effects and failure-prone work live outside Workflow code. |
| Retry Policy | `RETRY_POLICY` in `app/workflows.py` | Temporal retries Activities instead of making the API own retry loops. |
| Timer | `workflow.wait_condition(..., timeout=...)` | The Workflow can wait for human/product events without holding a process open. |
| Signal | `record_signal` in `app/workflows.py` | External events mutate Workflow state and move the process forward. |
| Query | `get_state` in `app/workflows.py` | The UI can inspect live Workflow state without duplicating process state. |
| Worker | `app/worker.py` | Workers poll the task queue and execute Workflow/Activity code. |
| Temporal Web | http://localhost:8233 | Visibility into execution history, retries, timers, and signals. |

## Course Topic Map

The Temporal 102 Python course is organized around these broad topics. Use the table to decide how to study with this repo.

| Course topic | How this repo helps | Study priority |
| --- | --- | --- |
| Understanding Key Concepts in Temporal | `app/api.py`, `app/worker.py`, `app/workflows.py`, `app/activities.py` show Client, Worker, Task Queue, Workflow, and Activities. | Know cold |
| Improving Your Temporal Application Code | Workflow IDs, task queue naming, dataclass inputs, Activity boundaries, logging, and result access are all visible. | Know cold |
| Using Timers in a Workflow Definition | Follow-up waiting uses `workflow.wait_condition(..., timeout=...)`. | Know cold |
| Understanding Event History | Temporal Web shows Activity scheduling, retries, Timer, Signal, and completion. | Know cold |
| Understanding Workflow Determinism | The Workflow mostly orchestrates; side effects are in Activities. The repo demonstrates the pattern but not replay failures. | Know cold conceptually |
| Testing Your Temporal Application Code | Current tests cover scoring/routing only. Be ready to say the next improvement is Workflow tests with mocked Activities. | Know the gap |
| Debugging Workflow Execution | Worker logs plus Temporal Web show why enrichment failed and retried. | Know cold |
| Deploying Your Application to Production | Local-only demo. Be ready to discuss Temporal Cloud, multiple Workers, secrets, observability, and compatible Workflow changes. | Know conceptually |

## Follow The Code Path

1. The browser submits a lead to `POST /api/leads`.
2. `app/api.py` creates a `LeadInput` and starts `LeadQualificationWorkflow`.
3. `LeadQualificationWorkflow.run` stores state and calls `enrich_lead`.
4. `enrich_lead` fails twice when `force_flaky_enrichment` is enabled.
5. Temporal retries the Activity according to `RETRY_POLICY`.
6. The Workflow calls scoring, resource recommendation, and routing Activities.
7. The Workflow waits for a Signal using `workflow.wait_condition`.
8. The UI calls `GET /api/leads/{lead_id}`, which sends a Workflow Query.
9. Clicking a signal button calls `POST /api/leads/{lead_id}/signals`.
10. The Workflow processes the Signal, re-scores the lead, and completes or routes it.

## What To Watch In Temporal Web

Open http://localhost:8233 and select the latest `lead-*` Workflow.

Look for:

- `WorkflowExecutionStarted`: one durable execution per lead.
- `ActivityTaskScheduled`, `ActivityTaskStarted`, `ActivityTaskCompleted`: work delegated to the Worker.
- Activity retry attempts in the Activity details and worker logs.
- `TimerStarted`: the Workflow waiting for a follow-up window.
- `WorkflowExecutionSignaled`: a human/product event entered the process.
- `WorkflowExecutionCompleted`: the Workflow finished with a final state.

If an interviewer asks what Event History is:

> Event History is Temporal's durable record of every important Workflow state transition. On replay, Temporal uses that history to reconstruct Workflow state and continue execution.

## Determinism Cheat Sheet

Workflow code must replay the same way from the same Event History.

Safe in Workflow code:

- Branching on Workflow state.
- Scheduling Activities.
- Starting Timers.
- Waiting for Signals.
- Returning deterministic values derived from Workflow inputs/history.

Keep out of Workflow code:

- Network calls.
- Database writes.
- Random numbers.
- Direct wall-clock reads.
- File I/O.
- Any side effect you would not want repeated during replay.

In this repo:

- `app/workflows.py` decides what should happen next.
- `app/activities.py` does failure-prone work and simulated side effects.
- `workflow.now()` is used instead of normal Python wall-clock time.

Interview answer:

> Workflow code should be deterministic because Temporal may replay it to rebuild state. Side effects and nondeterministic work belong in Activities.

## Practice Experiments

### 1. Flaky Dependency

Leave **Flaky enrichment retry demo** checked and start a lead.

Observe:

- The UI still progresses.
- Worker logs show two failed enrichment attempts and one successful attempt.
- The API never implements its own retry loop.

### 2. Human-In-The-Loop

Start a lead and click **Booked Meeting**.

Observe:

- The Workflow receives a Signal.
- Score increases.
- Route changes to `Account Executive + Solutions Architect`.
- The Workflow completes as `qualified`.

### 3. Timer-Based Follow-Up

Start a lead and do not click a signal.

Observe:

- The Workflow waits.
- A follow-up Activity fires after the configured delay.
- After the follow-up windows are exhausted, the lead moves to nurture.

### 4. Worker Restart Durability

This is a practice-only demo because it is slower and riskier live.

1. Start a lead with a longer follow-up delay, such as `60`.
2. Wait until the UI shows `waiting_for_signal`.
3. Stop the Worker:

   ```powershell
   .\scripts\stop_worker.ps1
   ```

4. Click **Booked Meeting** in the UI. The server accepts the Signal, but the UI may not update while the Worker is down because Queries require a Worker.
5. Restart the Worker:

   ```powershell
   .\scripts\restart_worker.ps1
   ```

6. Refresh/query the lead.

Observe:

- The process resumes from the Workflow history.
- The Signal is processed after the Worker comes back.
- You did not write a recovery job.

## Testing Gap To Understand

The repo currently has focused unit tests for lead scoring and routing in `tests/test_scoring.py`. That proves business rules, but it is not the same as full Temporal Workflow testing.

If asked what to improve next, say:

> I would add Workflow tests using Temporal's Python testing utilities, mock the Activities, start the Workflow in a test environment, send Signals, advance time for Timers, and assert the final Workflow state.

What those tests would validate:

- The Workflow schedules the expected Activities.
- A Signal changes routing from Technical BDR to AE plus Solutions Architect.
- Timer follow-up behavior works without waiting in real time.
- Activity failures are retried according to policy.

## Production Checklist

If asked how this changes in production, focus on these points:

- Use Temporal Cloud or a managed/self-hosted Temporal cluster instead of the local dev server.
- Run multiple Workers on the same Task Queue for reliability and throughput.
- Replace mock Activities with real CRM, product analytics, email, Slack, or Salesforce calls.
- Store secrets outside code and pass configuration through the environment.
- Add metrics, logs, alerts, and dashboards around Worker health and Activity failures.
- Keep Workflow changes backward-compatible because old Workflow histories may replay against new code.
- Use deployment/versioning practices before changing Workflow control flow in a breaking way.

## How To Explain The Difference

Use this contrast in the interview:

> Without Temporal, I would need to build my own state machine, queue consumers, retry policy, timer scheduler, recovery logic, and audit trail. With Temporal, those concerns are part of the platform, so the application code can focus on the business process.

Then point to the repo:

- `app/workflows.py` is the business process.
- `app/activities.py` is where unreliable external work belongs.
- Temporal Web is the audit trail.
- The UI is just a thin surface over a durable workflow.

## What To Know Cold

Be able to answer these without notes:

- What is a Workflow?
- What is an Activity?
- What does a Worker do?
- What is a Task Queue?
- What is Event History?
- Why does Workflow determinism matter?
- Why do side effects belong in Activities?
- What happens when an Activity fails?
- What happens when a Worker is down while a Timer is waiting?
- How would you test this Workflow?
- What would change in production?

## Official Docs To Read Next

- Python SDK guide: https://docs.temporal.io/develop/python
- Error handling and Activity retries: https://docs.temporal.io/develop/python/best-practices/error-handling
- Signals and Queries: https://docs.temporal.io/develop/python/workflows/message-passing
- Timers: https://docs.temporal.io/develop/python/workflows/timers
