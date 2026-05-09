# Review Notes

## Plugin Impact

The newly visible plugins do not change the core demo architecture.

- A Temporal-specific callable plugin was not exposed in this Codex session.
- GitHub remains useful for commits, repo inspection, and later CI checks.
- Figma or Canva could help create a polished visual leave-behind, but the current Mermaid diagram is better for a technical repo walkthrough.
- Vercel is not a fit for the local Temporal stack because the demo depends on a Worker and Temporal server, not just a stateless web app.
- Supabase is not needed yet; adding a database would distract from Temporal as the source of process state.
- Node REPL could be useful later for browser/UI checks, but it does not change the Temporal implementation.

## Review Conclusion

The demo should stay focused on the real Temporal primitives:

- Workflow: long-running lead qualification.
- Activities: enrichment, scoring, recommendations, routing, and follow-up.
- Retry Policy: flaky enrichment succeeds after retries.
- Timer: follow-up waiting window.
- Signal: human/product event moves the Workflow forward.
- Query: UI reads current Workflow state.
- Temporal Web: execution history and operational visibility.

The best improvement was not to add another integration. The best improvement was to make the project stronger as a learning tool, because the interview demo needs to teach the underlying Temporal mental model as clearly as it presents the product.

## Changes Made From Review

- Added [Temporal learning guide](learning-guide.md).
- Added `scripts/check_demo.ps1` for quick local status checks.
- Added `scripts/stop_worker.ps1` and `scripts/restart_worker.ps1` for practicing durable recovery.
- Made the Worker retry its Temporal connection during startup, which makes cold local starts less brittle.
- Added an optional worker restart section to [DEMO_SCRIPT.md](../DEMO_SCRIPT.md).

## Deliberate Non-Changes

- Did not add Supabase/Postgres persistence. For this demo, Temporal should remain the process-state system.
- Did not deploy to Vercel. A hosted stateless UI would not demonstrate the Worker/Temporal runtime clearly.
- Did not replace Mermaid diagrams with Canva/Figma assets. GitHub-rendered diagrams are more transparent for a technical interviewer.
- Did not add CRM/email/Slack integrations yet. Mock Activities keep the focus on the orchestration pattern.

## Next Useful Improvements

1. Add a screenshot or short GIF of Temporal Web showing the retry and Signal history.
2. Add a small `docs/without-temporal.md` pseudocode comparison if you want a deeper teaching artifact.
3. Add GitHub Actions for `ruff` and `pytest`.
4. Add a one-page visual leave-behind after the technical story is stable.
