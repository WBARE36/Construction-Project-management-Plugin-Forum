# Your first ICPP review

Start with the fictional Cedar Quay Clinic. No sign-in or installation is needed to read this example.

1. Open the [field log](examples/cedar-quay/field.csv). It has four items. An RFI is a request for information. An NCR records work that may not meet a requirement.
2. Find **RFI-17**. The MEP lead owed an answer on 13 June. At the review date of 15 June the row was still open.
3. Find **NCR-03**. Its status says closed. Its evidence cell is empty.
4. Open the [finished review](examples/report.md) and look for **Field actions to review**. Check each ID, date and owner against the log.

## Use the plugin in a chat

**For a first test, choose Field.** You need a host that can run Python and read approved files. If your host cannot do this, you can still read the sample or use the local test below. A ZIP attached to a regular chat does not install a plugin.

If you use **Codex CLI**, paste the following into a terminal, one line at a time.

```sh
codex plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum
codex plugin add icpp-field@icpp
```

If you use **Claude Code**, enter these commands in your Claude Code session.

```text
/plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum
/plugin install icpp-field@icpp
```

Start a fresh session. Give the host access to [field.csv](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/examples/cedar-quay/field.csv). Copy this request.

> Use Field to review field.csv on 15 June 2026. Show late replies and any item closed without evidence. Include the record ID, source row, owner and what to ask next.

Verify that you get **RFI-17** and **NCR-03**. If a tool cannot run, ask which input or permission is missing. Check the [other installation options](docs/install.md) and [required tools](plugins/icpp-field/TOOLS.md). Codex CLI was tested locally. Claude Code still needs a live installation test.

## Run the example on your own computer

With Python 3.10 or later installed, [download the project ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/archive/refs/heads/main.zip), unzip it and open the folder containing `icpp.py`. Open a terminal there and run the command for your system.

| System | Command |
| --- | --- |
| Windows | `py icpp.py demo --format html --out review.html` |
| macOS or Linux | `python3 icpp.py demo --format html --out review.html` |

Open `review.html` to see all six checks together. The demo runs locally and uses the Python standard library.

## Switch to your own project

Use a copy of one register. Follow the [column guide](docs/inputs.md), give a reporting date and use a project folder outside any public repository. Remove sensitive details and confirm your organisation permits the selected AI host. Review every flagged item against the original before taking action.

[Pick another plugin](README.md#choose-a-plugin) · [Find a blank register](templates/README.md) · [Ask about a custom plugin](COLLABORATE.md)
