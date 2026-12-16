# Set up Linux From AI

LFA is an agent skill, not an OS installer binary. You need an agent that can read instructions and, for builds, access an appropriate Linux build environment with the necessary tools and permissions. Installation of the agent itself is outside the skill. Start without root. Do not point the agent at a real disk until you intend to deploy.

## Any capable agent

```sh
git clone https://github.com/deactivated0/linux-from-ai.git
cd linux-from-ai
```

Open the clone with your agent or give it the path. Ask it to read [SKILL.md](../SKILL.md) and the linked resources. Copy the entire directory, not just the main Markdown file. If your agent cannot access files or a shell, use it for planning only and provide sanitized target evidence manually.

## Codex

From your intended project directory:

```sh
mkdir -p .agents/skills
git clone https://github.com/deactivated0/linux-from-ai.git .agents/skills/linux-from-ai
```

Start Codex in the project and invoke the linux-from-ai skill by name (or ask explicitly to read its SKILL.md). See [Codex skills](https://developers.openai.com/codex/skills).

## Claude Code

```sh
mkdir -p .claude/skills
git clone https://github.com/deactivated0/linux-from-ai.git .claude/skills/linux-from-ai
```

Open Claude Code in that project and invoke /linux-from-ai or ask it to use that skill. See [Claude Code skills](https://code.claude.com/docs/en/skills).

## OpenCode

```sh
mkdir -p .opencode/skills
git clone https://github.com/deactivated0/linux-from-ai.git .opencode/skills/linux-from-ai
```

Open OpenCode in the project, ask it to load the linux-from-ai skill, and allow skill access if prompted. See [OpenCode skills](https://opencode.ai/docs/skills/).

## Other agents

Use the tool's native skill directory if it supports the [Agent Skills specification](https://agentskills.io/specification), or explicitly attach/read the entire repository. Do not assume that all agents support automatic skill discovery, tool execution, privilege escalation, or native Linux builds. For limited agents, the usable output is a profile and a plan.

## First request

```text
Use linux-from-ai. First interview me and identify whether you are
running on my actual target hardware. Let me select every layer of the
system, including kernel, init, interface, libc and software model.
Produce a draft profile and a compatibility report. Do not boot or
test an assembled system before installation. Do not modify disks,
existing boot settings or security without my explicit approval.
```

## Updates and permissions

The above paths are project-local; choose a supported user-level directory only if you intentionally want global access. If a destination already exists, inspect it rather than overwriting it. Review changes before updating a clone (for example, use git pull --ff-only from the skill repository); pin a specific reviewed commit for repeatable behavior. Keep build workspace and target root separate from the skill repository. Do not grant unattended root access. Agent interfaces may change; use the linked official guides when integration differs.
