# Changelog

## 0.3.0

- Added a standards gate: every workflow asks for the governing code, CSI MasterFormat or Uniformat, measurement method, cost data (such as RSMeans), AACE estimate class or schedule method and contract form, records the answers and cites them ([STANDARDS.md](STANDARDS.md)).
- Added trade coverage for every MasterFormat division with checks, tests, typical defects and matching workflows ([TRADES.md](TRADES.md)).
- Added the workflow breakdown: a figure, per-plugin diagrams and an interactive map of all 84 workflows by project stage.
- Added search-friendly plugin display names, plugin icons, an animated overview and Times New Roman across the site, reports and marked copies.
- Added one combined plugin, Excel output, marked drawing copies and a local source verifier.
- Connected records using project links, document references and schedule relationships.
- Added Gemini CLI and OpenCode project commands. Retired the original compatibility launcher.

## 0.2.0: Intelligent Construction Project Plugins (ICPP)

- Renamed the marketplace to `icpp` and the six plugins to `icpp-*`. The 84 skill names are unchanged.
- Updated the website, documentation, report labels and package metadata.
- Announced two tools awaiting publication in the [roadmap](ROADMAP.md).

### Moving from 0.1.0

Use the current plugin IDs in the [installation guide](docs/install.md). Disable old installations before replacing them. Existing CSV formats are unchanged.

## 0.1.0: Initial release candidate

- Six independent plugins with 84 construction workflows.
- Standalone checks for decisions, drawings, forecasts, schedule logic, field actions and handover records.
- Offline text, Markdown, HTML and JSON reports with a fictional clinic example.
- Project record catalogue, competency matrix, editable logs and annotated sources.
- Dual marketplace catalogues, portable manifests and reproducible package checks.
- Searchable project site, versioned downloads and a guide to working with the maintainer.
- Worked examples for field records, construction schedules and cost forecasts.

The local installation was exercised with Codex CLI. Claude Code host testing and independent project-team evaluation remain open.
