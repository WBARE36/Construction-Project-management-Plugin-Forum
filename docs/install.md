# Installation

Use the [standalone demo](../README.md) without an agent, or use one or more skills through a compatible host. The six plugins are independent. None requires an MCP server.

## Install from GitHub

For the Field plugin, run the two commands for your host. Review the [source](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum) before enabling a plugin. If a team policy restricts external marketplaces, consult your administrator.

**Codex CLI**

```sh
codex plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum
codex plugin add pourframe-field@pourframe
```

**Claude Code session**

```text
/plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum
/plugin install pourframe-field@pourframe
```

This is a community marketplace. You can also clone the repository and register a local copy using the instructions below.

## Codex

From the repository root, register the local checkout. Pick only the install commands you want.

```sh
codex plugin marketplace add .
codex plugin add pourframe-lead@pourframe
codex plugin add pourframe-design@pourframe
codex plugin add pourframe-commercial@pourframe
codex plugin add pourframe-controls@pourframe
codex plugin add pourframe-field@pourframe
codex plugin add pourframe-handover@pourframe
codex plugin list --marketplace pourframe
```

These commands were checked with Codex CLI 0.172.0-alpha.2 in an isolated profile. If your CLI lacks a command, check `codex plugin --help` and your desktop plugin directory. The [OpenAI marketplace](../.agents/plugins/marketplace.json) also supports repository-based discovery. Start a fresh session after installation.

## Claude Code

From the same checkout, validate and install the example plugin. Replace `field` with another plugin suffix to add it.

```sh
claude plugin validate .
claude plugin marketplace add .
claude plugin install pourframe-field@pourframe
```

Open a fresh session. Try `/pourframe-field:field-queue` with a file and a review date. The [Claude marketplace](../.claude-plugin/marketplace.json) follows the published format. Native Claude installation remains to be tested by a maintainer with Claude Code.

## Other hosts

Every plugin includes a root Agent Plugins 1.0 manifest and standard `skills/<name>/SKILL.md` folders. When a host accepts one skill at a time, copy its entire folder including references, examples and scripts. Keep the plugin’s LICENSE and NOTICE.md alongside any redistributed copy. Check the host's documented import route. An entire repository ZIP is a source checkout, not a single-plugin upload.

## Permissions and test

Read the skill before running it. The Python checks read CSV and emit JSON. Host file execution, PDF splitting, IFC reading, rendering and image generation depend on separately available tools and explicit permission. Without those tools, use a manual evidence review or a proposed plan.

The bundled scripts can be run from a plugin folder even without an agent. For example, from [the Field plugin](../plugins/pourframe-field/) use the following command.

```sh
python skills/field-queue/scripts/check.py skills/field-queue/examples/field.csv --as-of 2026-06-15
```

Expect two review items, RFI-17 and NCR-03. Use synthetic inputs first. Check the exact installed version when updating from a cached marketplace.

## Format references

- [OpenAI plugin packaging](https://developers.openai.com/codex/plugins/build/)
- [Claude Code marketplace guide](https://code.claude.com/docs/en/plugin-marketplaces)
- [Agent Skills specification](https://agentskills.io/specification)
- [Agent Plugins](https://agent-plugins.org/)
