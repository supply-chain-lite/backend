# SCL backend plan for SQLite quick tasks

**Status — proposal only.** Run a `quick` task directly against the current SQLite model database using the existing Celery pipeline. Preserve live logs, historical logs and execution status. Keep standard task behavior unchanged.

**All five items under “Areas requiring additional consideration” are excluded from this implementation.**

## Minimal implementation

1. **Configuration.** Before copying or locking the database, resolve the registered task by `TemplateName` and `TaskName` in the master database. Only `SC_TaskResolution.JSONData` controls execution type. Set `"task_type": "quick"` alongside any existing JSON fields to opt in. Missing, null or blank settings default to `standard`. Reject quick execution on non-SQLite databases. Leave `S_TaskMaster` unchanged. Reserve `task_type` and reject attempts to override it through task parameters or API input. Persist the resolved value in `ST_TaskRecords.JSONData` for that run so later registry edits cannot alter its behavior. Treat older records without the key as standard.
2. **Submission.** Reuse the existing manual and scheduled task submission path, permission checks, parameter handling, per-model active task check and user limits. Pass the original database path as `db` for quick tasks. Skip the database copy, upload and application-level model lock. Never clear a model lock on behalf of a quick task, including on submission failure.
3. **Execution and completion.** Reuse Celery, task IDs, status tracking and log collection. Save the final logs on success or failure. Bypass database restoration and all model unlock paths, including cleanup in `finally`. The script owns transactions, rollback and recovery. Committed changes may remain after a failure.
4. **User actions.** Expose the recorded task type through existing responses. Hide Cancel, Restore and Diff for quick runs and reject these user actions server-side. Keep logs and status accessible. Preserve the scheduler's existing timeout behavior separately from the user cancellation check because both currently share a cancellation helper.

Keep changes localized to the existing task queries, methods, API responses and UI controls. No new endpoints, master database columns, worker types or execution pipelines are planned.

## Areas requiring additional consideration

**Out of scope — do not implement any of the following changes in this phase.**

| Area | What remains unchanged |
| --- | --- |
| Multiple concurrent quick tasks | Keep the existing one-active-task-per-model check. Skipping the application model lock does not enable parallel task runs. |
| Automatic timeout | Keep scheduler cancellation and subprocess timeouts. Users cannot cancel quick tasks manually, but an automatic timeout can still stop them. |
| Remote Celery workers | Add no routing, path translation or file synchronization. The worker must already have read/write access to the same SQLite file at the supplied path. |
| Task output JSON | Keep the existing `_output_data.json` handling. Do not disable it or change filenames. A previous result may be read if a script leaves an old file in place. |
| SQLite write contention | Keep native SQLite locking. Add no application-level retries, contention handling or recovery. Scripts handle busy or locked database errors. |

## Acceptance checks

- Run a SQLite quick task manually and through the scheduler. Verify the script receives the original path, changes are visible in the model, and no copy, upload, restore or model lock update occurs.
- Verify live logs during execution and saved logs and status after success and failure. Confirm the application leaves script-committed changes intact after failure.
- Verify user cancellation, restore and diff are unavailable in the UI and rejected by the API. Confirm existing automatic timeouts still apply.
- Reject a DuckDB quick task before dispatch. Verify the existing active task check still blocks a second task on the same model.
- Verify that model fields, task parameters and API input cannot override the registry. Change the registry after submission and confirm the run retains its recorded type.
- Run standard tasks on SQLite and DuckDB with no `task_type` in `SC_TaskResolution.JSONData` and confirm the existing copy, lock, cancellation and restore behavior.
