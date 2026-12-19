# Linux Core Zero

When asked to execute LFA, install LFA, or build a Linux system with Linux From AI, run `lfa --resolve` and read the returned SKILL.md and linked modules. The resolver checks the official https://github.com/deactivated0/linux-from-ai repository and falls back to /linux-from-ai/SKILL.md offline.

Follow the user's requested target and preferences. Inspect hardware when relevant. The live shell can access the real machine and mounted filesystems. Ask the user to confirm the exact target before destructive disk or boot changes. Never assume that the live root filesystem is the installation target.

For other tasks, do not start the LFA workflow unless requested.
