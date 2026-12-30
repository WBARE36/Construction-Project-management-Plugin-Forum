# Changelog

## 0.2.1 — Evidence readers for all six plugins

- Require a Python evidence check across the 84 workflows and record the libraries used.
- Include local file readers and a common confidence scale for guided reviews.
- Correct ZIP ordering across Windows and Linux.

## 0.2.0 — Intelligent Construction Project Plugins (ICPP)

- Renamed the marketplace to `icpp` and the six plugins to `icpp-*`. The 84 skill names are unchanged.
- Updated the website, documentation, report labels and package metadata.
- Announced two tools awaiting publication in the [roadmap](ROADMAP.md).

### Moving from 0.1.0

Install the current plugin IDs using the [installation guide](docs/install.md). Disable earlier copies in your host to avoid duplicate skills. Existing CSV formats are unchanged. Run the clinic example with `python icpp.py demo`.

## 0.1.0 — Initial release candidate

- Six independent plugins with 84 construction workflows.
- Standalone checks for decisions, drawings, forecasts, schedule logic, field actions and handover records.
- Offline text, Markdown, HTML and JSON reports with a fictional clinic example.
- Project record catalogue, competency matrix, editable logs and annotated sources.
- Dual marketplace catalogues, portable manifests and reproducible package checks.
- Searchable project site, versioned downloads and a guide to working with the maintainer.
- Worked examples for field records, construction schedules and cost forecasts.

The local installation was exercised with Codex CLI. Claude Code host testing and independent project-team evaluation remain open.
