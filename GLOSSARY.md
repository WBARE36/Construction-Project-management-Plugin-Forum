# What the words mean

The AI reads this page before it interprets project data. Project files use the same word for different things, and different words for the same thing. A wrong reading gives a confident wrong answer.

## How the AI must use this page

1. **Name before code.** Turn each code into its name. Write "Level 2 Slab (1.3.2)", never only "1.3.2".
2. **Say what kind of thing it is.** Decide if a row is a WBS part, an activity, a cost item, a document or a decision before using its numbers.
3. **Keep the levels apart.** Never add a parent and its children, or a summary and its details.
4. **Carry the basis.** Keep the unit, date, currency, revision and source with every value.
5. **Follow the project's own meaning.** If its definitions differ, use them and record that in `project-standards.md`.
6. **Ask when two meanings fit.** Give the two readings and ask one short question. Do not guess.
7. **Explain once in plain words.** The first time a term matters, add its meaning in one short line for the user.

## One wall, seen six ways

| View | Question it answers | Fictional example |
| --- | --- | --- |
| Drawing | Where is it and what shape? | A-103, grid B, Level 1 |
| Specification | How good must it be? | Section 04 20 00, unit masonry |
| WBS part | Which part of the project owns it? | 1.3.2 Level 1 Walls |
| Activity | When is it built, and after what? | A1230 Build Level 1 block walls, 6 days |
| Cost item | What does one unit cost? | 200 mm block wall, per m2 |
| BOQ line | How much is measured and paid? | 320 m2 at the agreed rate |

These are linked, but they are not equal. One WBS part holds many activities. One activity can use many cost items. One cost item can appear in many activities.

## Breaking down the project

| Term | Plain meaning | Do not confuse with |
| --- | --- | --- |
| **WBS**, work breakdown structure | The tree that divides the whole scope into parts. Each part has a name and a code. | A list of tasks. The WBS says what is delivered, not when. |
| **WBS code** | The address of a part in the tree. In 1.3.2, part 2 sits inside 1.3. | A MasterFormat number or a cost code |
| **WBS name** | What the part is, such as Level 1 Walls. | An activity name |
| **Work package** | The lowest WBS part that one party plans, prices and controls. | A tender package, which may hold many |
| **Activity** | One piece of work with an ID, name, duration, dates and links. It sits inside a WBS part. | A WBS part or a cost item |
| **Milestone** | A moment with no duration, such as access given. | A short activity |
| **OBS** | The tree of people and companies responsible. | The WBS |
| **CBS** | The tree used to collect cost. | The BOQ |
| **Activity code** | A label for sorting, such as area, trade or phase. | The activity ID |
| **MasterFormat** | A numbering system for kinds of work and specification sections. | Location, sequence or WBS |

## Time

| Term | Plain meaning | Do not confuse with |
| --- | --- | --- |
| **Data date** | Progress is recorded up to this date. Later work is forecast. | The print date |
| **Baseline** | The agreed plan kept for comparison. | The latest update |
| **Original, remaining duration** | Working time planned at first, and working time still needed. | Calendar days |
| **Calendar** | Working days, hours and holidays for an activity. | The project duration |
| **FS, SS, FF, SF** | Finish to start, start to start, finish to finish, start to finish. | The order on the page |
| **Lag, lead** | Waiting time on a link. A lead is a negative lag. | Float |
| **Total float** | Working time an activity can slip before it moves the finish or a fixed date. | Spare time that belongs to one party |
| **Free float** | Slip possible before the next activity moves. | Total float |
| **Critical path** | The linked work that sets the finish. | The most important or most costly work |
| **Constraint** | A date placed on an activity by a person. | A link |
| **Level of effort** | Support work that stretches with other work. It never drives the finish. | A long task |
| **Physical % complete** | Measured work done. | Time spent or money spent |
| **Lookahead** | The next few weeks in detail, checked for readiness. | The baseline |

## Cost and quantity

| Term | Plain meaning | Do not confuse with |
| --- | --- | --- |
| **Quantity takeoff** | Measuring work from drawings. | The BOQ, which is the agreed list |
| **BOQ** | The list of measured items used to price and pay. | The estimate |
| **Unit** | What one rate buys. Some units mean 100 or 1,000. | A count of pieces |
| **Bank, loose, compacted** | Soil in the ground, in the truck and after rolling. The volumes differ. | One m3 for all three |
| **Crew** | The workers and machines that work together. | One worker |
| **Daily output** | Units one crew finishes in one working day. | Output per worker |
| **Labour hours per unit** | Persons x hours a day / daily output. | Crew hours |
| **Direct or bare cost** | Labour, material and equipment. | Price |
| **Overhead and profit** | Company and site running costs, and margin. | Contingency |
| **Price** | Direct cost plus overhead, profit and stated risk. | Cost |
| **Contingency** | Money held for named uncertainty. | Missing scope |
| **Location factor, base date** | Where and when a rate was true. | Escalation still to come |
| **Assembly** | Several cost items priced as one built element. | A single item |
| **Budget, commitment, incurred, forecast** | Approved money, money promised, money spent, and expected final cost. | Each other |
| **Retention** | Part of each payment held until release conditions are met. | A penalty |

## Documents and decisions

| Term | Plain meaning | Do not confuse with |
| --- | --- | --- |
| **Revision** | The version of one sheet or document. | Its issue purpose |
| **Issue purpose or status** | What the document may be used for, such as tender or construction. | Approval of the design |
| **Addendum** | A change to the tender documents before bids close. | A contract change |
| **RFI** | A question that needs a design or contract answer. | An instruction to change work |
| **Submittal** | Proof sent for review, such as a shop drawing or sample. | Permission to change the contract |
| **Change or variation** | An authorised change to scope, time or price. | A request or a quotation |
| **Early warning** | Notice of something that may cause trouble. | A claim |
| **NCR** | A record of work that does not meet a requirement. | A punch list item |
| **ITP** | The list of inspections, tests and hold points. | An inspection result |
| **Hold point** | Work must stop until the named person releases it. | A witness point |
| **Punch or snag list** | Small items left before final acceptance. | Major incomplete work |
| **Taking over, practical or substantial completion** | The contract point when the owner can use the work. | Final completion |
| **Defects period** | Time to return and correct defects. | Legal liability for structure |

## People

| Term | Plain meaning |
| --- | --- |
| **Owner, employer, client** | The party that needs and pays for the project. Use the contract's word. |
| **Engineer, architect, project manager** | Roles defined by the contract. Their authority differs in each form. |
| **Main contractor, subcontractor** | The party to the main contract, and a party working under it. |

Words in a signed contract may have a special meaning, often shown with a capital letter. The contract's definition always wins.
