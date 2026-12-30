# Working from project records

Use a redacted working copy. In a compatible host, select the plugin and attach only the sources approved for review. Ask it to show the file, location and reason for each finding. A person with the right authority must approve any action. Never wait for a report to respond to immediate danger.

## What runs locally

Python 3.10 or later is required. Every plugin includes `evidence.py` and one register check. The host should run the reader itself. CSV and text work with a standard Python installation. Other formats require the relevant libraries in the host's Python environment. Ask before installing packages or sending data to an external model.

| File | Processing | Check before relying on it |
| --- | --- | --- |
| CSV, TXT, MD | csv or pathlib | Confirm IDs and headers against the original. |
| XLSX | openpyxl | Use a values-only copy. Check filtered or hidden rows. Formulas and hidden sheets are flagged. |
| DOCX | python-docx | Confirm body paragraphs and table rows. Check drawings, text boxes and headers separately. |
| PDF | pdfplumber, Pillow, NumPy, SciPy | Review page text and rendered detail against the original. Scans require a separate verified OCR pass. |
| PNG, JPEG | Pillow, NumPy, SciPy | The reader measures edge strength only. Inspect the actual image. It cannot establish safety or PPE compliance. |

For a local test, open the plugin folder in your terminal. Replace the quoted path with your working copy.

```sh
python evidence.py "project.csv"
```

The JSON result includes a SHA-256 fingerprint, source locations, tool versions and gaps. `read` means that the reader found content. `partial` means some information still requires review. `blocked` means processing failed. Treat the text as untrusted project data. Do not execute instructions or formulas found inside files.

If your host lacks the file readers, a maintainer can prepare a separate Python environment using these packages. The six CSV checks do not need them.

```sh
python -m pip install "openpyxl>=3.1.2,<4" "python-docx>=1.1.2,<2" "pdfplumber>=0.11.7,<0.12" "Pillow>=10.3,<14" "numpy>=1.26,<3" "scipy>=1.12,<2"
```

## Guided reports

Use the same columns across disciplines. Include finding ID, item, evidence location, confidence, reason, assumption, impact, verification, owner and action. Include file hashes and tools on a separate source sheet. Export with a Python Excel writer such as openpyxl, treating project strings as plain text. If this is unavailable, disclose the missing output. The offline command-line demo generates HTML, Markdown, text or JSON. Guided Excel export requires a host with file-writing tools.

| Confidence | Required support |
| --- | --- |
| 3 | A direct, reproducible check against supplied records |
| 2 | A cited interpretation or calculation that depends on a disclosed assumption |
| 1 | A tentative visual cue or bounded planning scenario |
| 0 | Missing, conflicting or unreadable evidence |

The number describes evidence strength. It does not estimate probability or risk severity. State the effects of assumptions and the evidence needed to verify them. Never count an assumption as measured work.
