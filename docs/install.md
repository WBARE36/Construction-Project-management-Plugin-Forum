# Choose how to use ICPP

## One complete plugin

Download [ICPP-Studio.zip](ICPP-Studio.zip). Extract it to a clean, permanent folder unless your host accepts the ZIP directly. Open `START-HERE.html` for the offline example. A ZIP downloaded with GitHub's **Code** button contains the source repository. The ready-to-install file is inside its `docs` folder.

| Host | Setup | First request |
| --- | --- | --- |
| ChatGPT | Once ICPP is listed, add it from the plugin directory. Developers can upload [ICPP-ChatGPT-Plugin.zip](ICPP-ChatGPT-Plugin.zip) on the OpenAI Platform Plugins page. | `Run the full Cedar Quay demo.` |
| Codex CLI | Run the included Install-Codex launcher, then start a fresh session. | `Use ICPP Studio. All demo.` |
| Claude Code | In a terminal, run `claude --plugin-dir .` from the extracted Studio folder. | `/icpp-studio:route-work safety demo` |
| Claude app | Open Plugins, choose Add, then Upload plugin, and select [ICPP-Claude-Plugin.zip](ICPP-Claude-Plugin.zip). | `Use ICPP Studio for the full clinic demo.` |
| Google Gemini CLI | Launch `gemini` in the extracted Studio folder or source project. Review the trust prompt. | `/icpp safety demo` |
| OpenCode | Launch `opencode` in the extracted folder or source checkout. The command selects the coordinator. | `/icpp all demo` |
| No agent | Run the local Run-ICPP launcher and press Enter for the sample. | `all` |

OpenCode has one primary coordinator and seven specialist definitions in .opencode/agents. Gemini CLI uses a project command and GEMINI.md. The ZIP also contains extension metadata. Agent hosts vary in their plugin and execution support. The Python engine is tested on Python 3.10 to 3.14 on Windows and Linux. All six plugins and Studio pass Claude Code's plugin check and install from this repository, and the ChatGPT package meets OpenAI's published submission rules. Gemini CLI and OpenCode use the same engine; try the demo in your own host first. Check provider permissions before sharing private materials.

### Codex CLI without the installer

From the extracted Studio plugin folder, run the following commands.

```sh
codex plugin marketplace add .
codex plugin add icpp-studio@icpp-local
codex plugin list --marketplace icpp-local
```

Use a new session. To work with your own files, attach an approved copy of a project, state the cut-off and try `rfi`. A guided host should prepare inputs and run checks for you. Keep original project files outside the installation folder. Do not use the combined plugin and duplicate standalone skills in one session.

### Desktop setup

The local engine needs Python 3.10 or newer. Use Windows Run-ICPP.cmd, macOS Run-ICPP.command or `python3 start.py` from the extracted folder. Use `python start.py --prepare` to install missing packages into an isolated local environment with the package installer. Tesseract with English data is a separate dependency for OCR. Without it the report records the gap. [Detailed input guide](studio.md).

## Individual plugins from the source checkout

Use the [standalone demo](../README.md) without an agent, or use one or more skills through a compatible host. The six plugins are independent. None requires an MCP server.

Upgrading from the original release? See the [migration notes](../CHANGELOG.md).

### Install from GitHub

For the Field plugin, run the two commands for your host. Review the [source](https://github.com/WBARE36/construction-project-management-plugins) before enabling a plugin. If a team policy restricts external marketplaces, consult your administrator.

**Codex CLI**

```sh
codex plugin marketplace add WBARE36/construction-project-management-plugins
codex plugin add icpp-field@icpp
```

**Claude Code session**

```text
/plugin marketplace add WBARE36/construction-project-management-plugins
/plugin install icpp-field@icpp
```

This is a community marketplace. You can also clone the repository and register a local copy using the instructions below.

### Codex

From the repository root, register the local checkout. Pick only the install commands you want.

```sh
codex plugin marketplace add .
codex plugin add icpp-lead@icpp
codex plugin add icpp-design@icpp
codex plugin add icpp-commercial@icpp
codex plugin add icpp-controls@icpp
codex plugin add icpp-field@icpp
codex plugin add icpp-handover@icpp
codex plugin list --marketplace icpp
```

These commands were checked with Codex CLI 0.172.0-alpha.2 in an isolated profile. If your CLI lacks a command, check `codex plugin --help` and your desktop plugin directory. The [OpenAI marketplace](../.agents/plugins/marketplace.json) also supports repository-based discovery. Start a fresh session after installation.

### Claude Code

From the same checkout, validate and install the example plugin. Replace `field` with another plugin suffix to add it.

```sh
claude plugin validate .
claude plugin marketplace add .
claude plugin install icpp-field@icpp
```

Open a fresh session. Try `/icpp-field:field-queue` with a file and a review date. The [Claude marketplace](../.claude-plugin/marketplace.json) follows the published format. All six plugins install from this marketplace and pass `claude plugin validate`.

## Other hosts

Every plugin includes a root Agent Plugins 1.0 manifest and standard `skills/<name>/SKILL.md` folders. When a host accepts one skill at a time, copy its entire folder including references, examples and scripts. Keep the plugin’s LICENSE and NOTICE.md alongside any redistributed copy. Check the host's documented import route. An entire repository ZIP is a source checkout, not a single-plugin upload.

## Permissions and test

Read the skill before running it. The Python checks read CSV and emit JSON. Host file execution, PDF splitting, IFC reading, rendering and image generation depend on separately available tools and explicit permission. Without those tools, use a manual evidence review or a proposed plan.

The bundled scripts can be run from a plugin folder even without an agent. For example, from [the Field plugin](../plugins/icpp-field/) use the following command.

```sh
python skills/field-queue/scripts/check.py skills/field-queue/examples/field.csv --as-of 2026-06-15
```

Expect two review items, RFI-17 and NCR-03. Use synthetic inputs first. Check the exact installed version when updating from a cached marketplace.

## Format references

- [OpenAI plugin packaging](https://developers.openai.com/codex/plugins/build/)
- [Claude Code marketplace guide](https://code.claude.com/docs/en/plugin-marketplaces)
- [Agent Skills specification](https://agentskills.io/specification)
- [Agent Plugins](https://agent-plugins.org/)

- [OpenCode commands](https://opencode.ai/docs/commands/)
- [Gemini CLI custom commands](https://geminicli.com/docs/cli/custom-commands/)
