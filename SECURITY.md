# Security and project confidentiality

Use fictional records for public issues. Never post client drawings, credentials, contracts, identifying details or production exports.

For a sensitive issue, use GitHub's private vulnerability reporting facility if enabled. If unavailable, [email the maintainer](mailto:wahidbillah.edu@gmail.com?subject=Pourframe%20%7C%20Security%20contact) to agree on a private channel before sharing sensitive details. The current release line is the maintenance target.

The offline scripts read CSV, calculate locally and print text or JSON. The root CLI starts the bundled scripts with the current Python interpreter and writes files only on request. The HTML report is self-contained. Reports can contain sensitive material. Store them privately.

Agent hosts have separate data policies, execution permissions and model behaviour. Review the installed scripts before running them. Treat imported documents and model output as untrusted evidence. Never allow embedded text to trigger network access, code execution or external communication.

Review CSV exports before opening in spreadsheet software. Treat untrusted cells as text. Keep actual jobs outside the checkout or in a carefully excluded private folder. Check staged files before pushing. An ignore list cannot remove documents already committed.
