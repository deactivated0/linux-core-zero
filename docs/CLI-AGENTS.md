# On-demand CLI agents

Run `ai` to choose an agent. Use `lcz-install --dry-run NAME` to inspect its source and launch command without downloading anything.

| Agent | Source | Launch |
| --- | --- | --- |
| Antigravity | https://antigravity.google/cli/install.sh | `agy` |
| OpenCode | https://opencode.ai/v2/install | `opencode` |
| Kiro | https://cli.kiro.dev/install | `kiro-cli` |
| Copilot | https://gh.io/copilot-install | `copilot` |
| FreeBuff | https://docs.freebuff.page/install/ | `freebuff` |
| Cline | https://docs.cline.bot/cline-cli/overview | `cline` |
| Kilo | https://kilo.ai/cli/install | `kilo` |
| Codex | https://chatgpt.com/codex/install.sh | `codex` |
| Claude Code | https://claude.ai/install.sh | `claude` |
| Qoder | https://qoder.com/install | `qoder` |
| Letta | https://docs.letta.com/platform/cli | `letta` |

Install with `install-NAME` or `lcz-install NAME`. The picker installs only the selected tool. Vendor installers change over time. Native scripts are downloaded over HTTPS and can be reviewed before execution. Their displayed hash is a local fingerprint, not an authenticated vendor checksum. npm packages can execute lifecycle scripts.

## Access and authentication

The agent runs as the invoking user. TTY1 is root and can access the live system and mounted disks. TTY2 is unprivileged. LCZ launches Codex with `--sandbox danger-full-access` and Claude Code with Bash sandboxing disabled. Vendor approvals and managed restrictions remain in effect. Other agents use their own permissions. No LCZ setting can remove a sandbox imposed by an external host.

Root execution carries system-wide risk. Review downloaded scripts and confirm the exact target before disk or boot changes. Some vendors prohibit particular root modes. Prefer device authorization where available. For Codex try `codex login --device-auth`. LCZ has no browser.

FreeBuff, Cline and Letta use the pinned x86_64 Node.js runtime. Native installers on ARM64 depend on upstream support. i686 and ARMv7 can use the bundled LFA skill, but these agent installers do not support them. Agent execution and login are unverified on physical hardware.

## OpenCode diagnostics

Interactive launches leave stderr attached to the terminal. If startup fails, use

~~~sh
opencode --lcz-diagnose
opencode service status
opencode --lcz-log
opencode --lcz-raw
~~~

OpenCode v2 uses a background service. Its native log is under `~/.local/share/opencode/log/`. Review logs for credentials before sharing. OpenCode x86_64 requires SSE4.2 and POPCNT, with an AVX2 build selected where supported. Older CPUs may not run it. See [OpenCode requirements](https://opencode.ai/docs/) and [troubleshooting](https://opencode.ai/docs/troubleshooting/).
