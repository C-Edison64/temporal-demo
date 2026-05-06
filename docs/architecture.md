# Architecture

## Component Diagram

```mermaid
flowchart LR
    Operator["Demo operator / interviewer"]
    UI["FastAPI Web UI<br/>http://127.0.0.1:8000"]
    API["FastAPI API<br/>/api/leads<br/>/api/leads/{id}<br/>/api/leads/{id}/signals"]
    Client["Temporal Python Client"]
    Server["Temporal Dev Server<br/>localhost:7233"]
    Web["Temporal Web<br/>http://localhost:8233"]
    Worker["Python Worker<br/>Task queue: lead-concierge"]
    Workflow["LeadQualificationWorkflow<br/>durable orchestration state"]
    Activities["Activities<br/>enrich, score, recommend,<br/>route, follow up"]
    Logs["Worker logs<br/>retry attempts and activity output"]

    Operator --> UI
    Operator --> Web
    UI --> API
    API --> Client
    Client --> Server
    Server --> Workflow
    Server --> Web
    Server <--> Worker
    Worker --> Workflow
    Worker --> Activities
    Activities --> Logs
```

## Workflow Sequence

```mermaid
sequenceDiagram
    participant User as Demo UI
    participant API as FastAPI
    participant Temporal as Temporal Server
    participant Worker as Python Worker
    participant Workflow as Lead Workflow
    participant Activity as Activities

    User->>API: Submit lead
    API->>Temporal: Start workflow
    Temporal->>Worker: Workflow task
    Worker->>Workflow: Run orchestration
    Workflow->>Activity: Enrich lead
    Activity-->>Workflow: Fail attempt 1
    Activity-->>Workflow: Fail attempt 2
    Activity-->>Workflow: Succeed attempt 3
    Workflow->>Activity: Score lead
    Activity-->>Workflow: Score + reasons
    Workflow->>Activity: Recommend resources
    Activity-->>Workflow: Resource list
    Workflow->>Activity: Route lead
    Activity-->>Workflow: Owner + next action
    User->>API: Query status
    API->>Temporal: Workflow Query
    Temporal-->>API: Current state
    API-->>User: Score, route, resources
    User->>API: Signal booked_meeting
    API->>Temporal: Workflow Signal
    Temporal->>Worker: Workflow task
    Worker->>Workflow: Process signal
    Workflow->>Activity: Re-score and route
    Workflow-->>Temporal: Complete as qualified
```

## Design Choices

- Temporal owns long-running process state; FastAPI only starts, queries, and signals workflows.
- Activities isolate side effects and failure-prone dependencies.
- The retry demo lives in `enrich_lead`, which fails on attempts 1 and 2 when `force_flaky_enrichment` is enabled.
- Signals model human and product events without holding an HTTP request open.
- Queries let the UI show live workflow state without duplicating process state in a separate database.
- The current demo uses mock activities; production versions would call CRM, product analytics, email, Slack, or Salesforce.
