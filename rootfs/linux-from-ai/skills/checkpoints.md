# Resumable build checkpoints

Use a separate private workspace, e.g. a .lfa directory outside the skill checkout, for profile, hardware-report, lockfile, checkpoint, artifacts, file manifests and logs. Keep secrets and exact disk identifiers local. Save after each stage and after a failure with an atomic write (temporary file then rename on the same filesystem). Follow [checkpoint schema](../schemas/checkpoint.schema.json).

| Stage | Required recorded output |
| :--- | :--- |
| discover | target scope and evidence |
| interview | choices and pending decisions |
| resolve | compatibility matrix and pinned source decisions |
| review | profile and recorded limitations |
| stage | actual artifact inventory, hashes and logs |
| integrity | gate outcomes and blockers |
| deploy | specifically approved operations and actual results (private log) |
| handoff | installed state, recovery path, first-boot status |
| maintain | update plan, new lock, rollback and outcome |

Record stage/status, profile and lock hashes where available, completed steps, pending work, output paths/hashes, failure blockers, timestamp and next action. A checkpoint is never permission to install.

On resume, re-read the profile and lock; recompute hashes, verify sources and staged outputs, check workspace paths and fresh target evidence. If inputs or target changed, invalidate affected downstream stages. Reuse verified artifacts only. Resume safe idempotent work; inspect partial operations before retrying. Reconfirm target and consequential changes with the user before destructive or privileged deployment. Never replay destructive commands or auto-reboot. Mark a checkpoint blocked if an essential dependency, artifact or approval is missing.
