# Unit rate build-up

ICPP contains no cost data. Use rates the user is allowed to use: own records, quotations, or a licensed price book in the user's own copy. Never paste licensed tables into a shared file.

## Run the local check

Run `python ../../rates.py "rates.csv"` from this skill folder. The file can be CSV or XLSX. Useful headings are id, item, unit, crew, persons, hours, output, labour hours, labour, material, equipment, total, price, currency, base date, location, source and quantity. Studio runs the same check for a rate request.

| Check | Finds |
| --- | --- |
| Labour + material + equipment = direct cost | Broken formulas and typing errors |
| Persons x hours / output = labour hours | Crew or shift changed without the rest |
| Labour cost / labour hours by crew | One crew priced at different hourly costs |
| Price against direct cost | Missing overhead, swapped columns |
| Add-ons across the file | Prices that follow a different rule |
| Units | Rates per 100 or 1,000, and undefined units |
| Same work, different rate | Duplicate or unclear items |
| Quantity x rate | The items that carry most of the cost |

## Build one rate

1. **Define the item.** Work, size, method, location and what is included.
2. **Labour.** Labour hours per unit x full hourly cost. Full cost includes pay, allowances, leave, insurance, housing, transport and idle time where they apply.
3. **Material.** Net quantity + laps and waste, x delivered cost. Include tax, freight, unloading and storage.
4. **Equipment.** Hire or ownership, operator, fuel, mobilisation, and the hours it really works.
5. **Consumables and tools.** Formwork use count, blades, fixings, protection.
6. **Subcontract.** Written scope and the attendance that the main contractor still provides.
7. **Direct cost.** Sum the parts.
8. **Site overhead, company overhead, risk and profit.** Show each one. State what it is applied to.
9. **Basis.** Currency, base date, place, tax, quantity range and validity.

## Compare two rates

Bring both to the same unit, scope, date, place, tax and quantity range first. Then compare labour hours, material and equipment separately. A similar total can hide a high labour figure and a low material figure.

## Moving a rate

| Change | Use | Caution |
| --- | --- | --- |
| Time | Published index for that cost type | Labour, steel and fuel move differently |
| Place | Location factor or local quotation | One factor can hide a material that is not sold there |
| Size | Quantity breaks | Small jobs carry set-up cost |
| Difficulty | Output adjustment | Apply once, on labour and equipment |
| Currency | Dated exchange rate | Keep the original amount visible |

Tell the user which parts are measured, quoted, assumed or missing. A clean calculation does not prove that a rate is right for the market.
