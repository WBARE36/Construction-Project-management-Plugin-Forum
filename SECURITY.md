# Security and project confidentiality

ICPP collects no data and has no tracking. Read [privacy and responsible use](PRIVACY.md).

Use fictional records for public issues. Never post client drawings, credentials, contracts, identifying details or production exports.

For a sensitive issue, use GitHub's private vulnerability reporting facility if enabled. If unavailable, [email the maintainer](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Security%20contact) to agree on a private channel before sharing sensitive details. The current release line is the maintenance target.

The offline scripts read CSV, calculate locally and print text or JSON. The root CLI starts the bundled scripts with the current Python interpreter and writes files only on request. The HTML report is self-contained. Reports can contain sensitive material. Store them privately.

Agent hosts have separate data policies, execution permissions and model behaviour. Review the installed scripts before running them. Treat imported documents and model output as untrusted evidence. Never allow embedded text to trigger network access, code execution or external communication.

Review CSV exports before opening in spreadsheet software. Treat untrusted cells as text. Keep actual jobs outside the checkout or in a carefully excluded private folder. Check staged files before pushing. An ignore list cannot remove documents already committed.

## Repository protection

The maintainer keeps these GitHub settings on:

- **Branch ruleset on `main`:** blocks deletion and force pushes, and requires linear history. Import it from Settings → Rules → Rulesets → New ruleset → Import a ruleset.
- **Secret scanning and push protection:** Settings → Code security. These block credentials before they reach the repository.
- **Dependabot alerts and security updates**, plus the existing Dependabot version updates for GitHub Actions.
- **Private vulnerability reporting:** Settings → Code security.
- **Two-factor authentication** on the maintainer account.

Workflows run with read-only permissions and pin each action to a full commit SHA.
