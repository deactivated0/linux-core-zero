# Starter profiles

All five JSON profiles are **draft plans**. They demonstrate configurable choices with no fixed distro defaults, exact versions, detected devices, or installation authorizations. Copy a profile into a private build workspace and have the agent complete it with you. Replace any illustrative choice with your preferred compatible component.

| Profile | Illustrative direction |
| :--- | :--- |
| [Minimal](minimal.json) | Tinyconfig-based kernel, Dinit, BusyBox, Btrfs, tracked native software |
| [Gaming](gaming.json) | Candidate external performance kernel, Wayland, compatible 32-bit runtime |
| [Desktop](desktop.json) | Source kernel, OpenRC, GNU userspace and user-selected Wayland environment |
| [Server](server.json) | Longterm kernel, s6, GNU tools, headless services |
| [Embedded](embedded.json) | ARM64 candidate, board-aware kernel, BusyBox init and minimal userspace |

For a package manager choice, replace the illustrative manager text with the exact selected compatible stack. For embedded hardware, confirm target architecture and board boot chain before resolving anything. The [profile schema](../schemas/profile.schema.json) supports custom component names; validation checks structure, not compatibility. See the [workflow](../docs/workflow.md).
