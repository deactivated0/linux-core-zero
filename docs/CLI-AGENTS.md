# On-demand CLI agents

Run `ai` or `lcz-install NUMBER_OR_NAME`. Use `lcz-install --dry-run NAME` to see the vendor endpoint and launch command without downloading anything.

| Agent | Official source | Method |
| --- | --- | --- |
| Antigravity | https://antigravity.google/docs/getting-started/ | Native installer, agy |
| OpenCode | https://opencode.ai/terminal | Native installer, opencode |
| Kiro | https://kiro.dev/docs/cli/installation/ | Native installer, kiro-cli |
| Copilot | https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli | Native installer, copilot |
| Freebuff | https://docs.freebuff.page/install/ | npm package freebuff |
| Cline | https://docs.cline.bot/cline-cli/overview | npm package cline |
| Kilo | https://kilo.ai/docs/code-with-ai/platforms/cli | Native installer, kilo |
| Codex | https://developers.openai.com/codex/cli | Native installer, codex |
| Claude Code | https://code.claude.com/docs/en/setup | Native installer, claude |
| Qoder | https://docs.qoder.com/cli/installation | Native installer, qoder |
| Letta | https://docs.letta.com/platform/cli | npm package @letta-ai/letta-code |

The current official methods were checked on 2026-12-16. The launchers implement those entry points, not an independently maintained copy of each vendor installer. Native installer content changes upstream. Inspect the downloaded script before running it. Its displayed SHA-256 is a local fingerprint, not an authenticated upstream checksum. npm uses the official registry, and may execute package lifecycle scripts in the unprivileged user's account. Never run these installers as root.

The npm routes download Node.js v24.24.0 for Linux x86_64 only when first needed, verifying the archive against the pinned SHA-256 from https://nodejs.org/dist/v24.24.0/SHASUMS256.txt. The runtime is shared in the seed user's home and is not part of the ISO.

## Headless authentication

Some vendors support device authorization or API keys; others require a browser or local callback. For Codex, try `codex login --device-auth` and follow the displayed instructions on another device. See https://developers.openai.com/codex/auth for details. Do not copy a localhost callback into a phone browser and expect it to reach LCZ. Never publish or log credentials. Use the current official documentation for each provider.

## Limits

No actual agent installation, interactive TTY behavior or authentication was tested on LCZ. Vendor scripts may need further utilities or depend on terminal capabilities not provided by the Linux virtual console. The image is intentionally RAM-only, and downloaded agents and credentials are lost after shutdown unless explicitly saved with persist. Additional agents and runtimes should remain on demand.

Potential future extensions: Gemini CLI, Goose, Aider, Amp, Pi, optional tmux, a network diagnostic command and a device-login guide.

## OpenCode startup

The live kernel enables POSIX file locking for SQLite. The seed account has a private runtime directory and launches OpenCode without root privileges. The LCZ launcher captures stderr in `~/.local/state/lcz/opencode-launch.log` on failure, keeping stack traces out of the menu. OpenCode may still fail for upstream, permission, CPU or terminal reasons.

```sh
opencode --lcz-diagnose
opencode --lcz-log
opencode --lcz-raw
```

Review logs for credentials and private paths before sharing. If a database is owned by another user, inspect the owner and back it up before repairing only the affected files. Avoid running OpenCode as root. The raw mode leaves stderr attached to the terminal for troubleshooting or terminal interfaces that require it. Linux virtual consoles have limited graphics, color and input capabilities.

Existing v0.3.0 ISOs and their pinned netboot payload do not contain these source changes. Rebuild the full ISO to use them. A new netboot release requires a newly signed payload and an updated pinned launcher.
