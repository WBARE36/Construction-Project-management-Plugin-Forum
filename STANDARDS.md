# ICPP standards gate

Every ICPP workflow confirms the governing standards **before** it reviews anything. The plugin asks for them, records them once per project, and names them in every finding. A rule of thumb is never a substitute for the standard the project is bound by.

## 1. Ask first

At the start of a project, or when a task needs a standard that hasn't been recorded yet, ask the user these questions. Ask only the ones the task needs, at most three at a time, and offer the common choices as options.

| Topic | Ask | Common choices |
| --- | --- | --- |
| Location and authority | Country, city and approving authority | Any |
| Building code | Code family and edition | SBC (Saudi), IBC/IRC, Eurocodes, BS, NBC, local code |
| Work classification | How work is organised and numbered | CSI MasterFormat, Uniformat II, Uniclass, project WBS |
| Measurement | Method used for quantities | Project rules, NRM2, POMI, CESMM4, MasterFormat units |
| Cost data | Source of unit rates | RSMeans (edition and location factor), local price book, contractor rates, tender rates |
| Estimate class | Maturity of the estimate | AACE estimate classes 1 to 5 (RP 18R-97 and 56R-08) |
| Schedule | Planning standard and analysis method | AACE schedule RPs (such as 29R-03 for delay analysis), DCMA 14-point check, contract programme clause |
| Contract | Form and edition | FIDIC (Red, Yellow, Silver) 2017 or 1999, NEC4, JCT, AIA, government contract |
| Specifications | Spec format and testing standards | MasterFormat sections, ASTM, BS EN, ISO, SASO |
| Information management | BIM and document standard | ISO 19650, project BEP, CDE rules |
| Health and safety | Regime and site rules | OSHA, HSE (UK), local labour law, client HSE plan |
| Building services | Design and commissioning basis | ASHRAE, CIBSE, NFPA, SMACNA, IEC, local utility rules |
| Sustainability | Rating scheme and target | Mostadam, LEED, BREEAM, Estidama, none |
| Units, currency and calendar | Reporting basis | SI or imperial, SAR/USD/other, work week and holidays |
| Language | Output language | English, Arabic, other |

## 2. Record it

Save the answers in `project-standards.md` in the working folder, never in the original project files. Read this file at the start of every later task. Ask again only when a needed line is missing or the user changes it.

```markdown
| Topic | Choice | Edition | Clause or section | Source | Confirmed by | Date |
| --- | --- | --- | --- | --- | --- | --- |
| Building code | SBC 201 | 2018 | | User | Project engineer | 2026-06-15 |
| Cost data | RSMeans Building Construction Costs | 2026 | City cost index: user to supply | User licence | Cost manager | 2026-06-15 |
```

## 3. Apply it

- Name the standard, edition and clause or section behind every compliance, quantity, cost or time statement.
- Use only standards the user confirmed. If the governing one is unknown, record a gap and give no compliance verdict.
- Never reproduce text, tables or data from a licensed standard or cost database. Cite it by name, edition and clause. RSMeans, AACE, ASHRAE, NFPA, FIDIC, BS, ASTM and most codes are licensed. Use the user's licensed copy, or an official free source where one exists.
- Never invent a rate, factor, tolerance, test frequency or clause number. Mark it as an assumption with its effect, or as a gap.
- When two standards conflict, report both with their sources. The contract's order of precedence decides, and the responsible person confirms it.
- Life-safety items (structure, fire, electrical, gas, lifting, excavation, work at height) always go to the licensed professional.

## 4. Trade coverage

[TRADES.md](TRADES.md) lists every CSI MasterFormat division, from procurement to process equipment. For each division it gives what to check, which tests and tolerances to confirm, typical defects, the standards to ask about and the ICPP workflows that apply. Use it to make sure no element of the work is skipped.

MasterFormat and Uniformat are published by CSI and CSC, RSMeans by Gordian, and the recommended practices by AACE International. ICPP refers to them by name and number only and is not affiliated with these publishers.
