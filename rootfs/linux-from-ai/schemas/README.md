# Schemas

JSON Schema Draft 2020-12, format version 1. Each schema defines the shape of an agent-produced artifact. User-selected components use free-form strings so LFA does not restrict users to a fixed software catalog. Null represents an undecided or unavailable value where allowed.

| Schema | Purpose |
| :--- | :--- |
| [Profile](profile.schema.json) | Workload, kernel, userspace, security, interface and unresolved choices |
| [Hardware report](hardware-report.schema.json) | Target-scoped evidence, driver, firmware and dependency decisions |
| [Lockfile](lockfile.schema.json) | Exact source versions, SHA-256, trust and output records |
| [Checkpoint](checkpoint.schema.json) | Phase, progress, verified artifact references and resume requirements |

Read [workflow](../docs/workflow.md) for semantic checks outside JSON Schema. No schema is an installation authorization. Schema validation is not a build, boot, security or compatibility test.
