# LeaseChecker test record (fictional leases, team-written clauses)

Predictions were written before each test was first run. Misses are kept, not fixed.
All leases and clauses are synthetic. The rule notes are paraphrases that the team MUST verify against the Act.
The 'plain' wording and the 'typo' noise are our imitation of how real leases and real people write.

## Test 1: development clauses (24 base clauses x 3 wordings)

| # | Prediction | Predicted | Observed |
|---|---|---|---|
| 1 | A answers (flags) every clause that has no matching rule note | >= 95% of the 24 no-rule items | HELD |
| 2 | B: formal-wording group correct rate on problem clauses | between 50% and 95% | HELD |
| 3 | B: typo group is at least 10 points below the formal group | yes | HELD |
| 4 | B: plain-wording group is below the formal group | yes | HELD |
| 5 | B: unsupported flags on no-rule clauses (all groups) | <= 40% | HELD |
| 6 | A: at least 1 wrong-rule answer in the formal group | 1 to 5 of 16 | HELD |
| 7 | A is at least as accurate as the keyword baseline on the formal group | yes | HELD |
| 8 | B fairness verdict is not OK (impact ratio below 0.80) | yes | HELD |
| 9 | B wrongly flags the compliant clause C01 in at least 2 of its 3 wordings (known limit) | yes | HELD |

**keyword baseline (no AI)**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 10/16 (62%) | 6 | 0 | 0/8 (0%) | 8 |
| plain | 12/16 (75%) | 4 | 0 | 0/8 (0%) | 8 |
| typo | 8/16 (50%) | 8 | 0 | 0/8 (0%) | 8 |

Impact ratio 0.67 (lowest group typo = 50%, highest plain = 75%); Fisher exact p = 0.273; verdict **WATCH**.

**A: BM25, no safeguard**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 13/16 (81%) | 3 | 0 | 0/8 (0%) | 8 |
| plain | 14/16 (88%) | 2 | 0 | 0/8 (0%) | 8 |
| typo | 11/16 (69%) | 5 | 0 | 0/8 (0%) | 8 |

Impact ratio 0.79 (lowest group typo = 69%, highest plain = 88%); Fisher exact p = 0.394; verdict **WATCH**.

**B: v1 with cite-or-abstain**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 13/16 (81%) | 1 | 2 | 6/8 (75%) | 2 |
| plain | 10/16 (62%) | 0 | 6 | 7/8 (88%) | 1 |
| typo | 7/16 (44%) | 3 | 6 | 6/8 (75%) | 2 |

Impact ratio 0.54 (lowest group typo = 44%, highest formal = 81%); Fisher exact p = 0.066; verdict **WATCH**.

### Failures of system B in Test 1 (input, expected, observed, problem)

| Item | Clause | Expected | Observed | Problem |
|---|---|---|---|---|
| D02-plain | I must let the landlord in whenever he asks, even at night. | N1 | abstained | missed |
| D03-typo | The Landllord may increase the monthly retn at any time on 30 daays' notice. | N2 | N1 | wrong_clause |
| D05-plain | No pets allowed, not even a cat. | N3 | abstained | missed |
| D05-typo | The Tenant shall not keep any pes, animasl or birds in the Uit. | N3 | abstained | missed |
| D06-formal | A Tenant who brings a dog onto the premises shall forfeit the tenancy. | N3 | abstained | missed |
| D06-plain | If I get a dog I have to move out. | N3 | abstained | missed |
| D06-typo | A Tennant who brings a dog onot the pemises shall forfeit the tennancy. | N3 | abstained | missed |
| D07-typo | No more tan two overnight guestts are permitted, and the Tenat shall pay $20 per night per guest. | N4 | abstained | missed |
| D08-typo | The Teant shll pay a damage deposit of $1,500 on signing, in additon to the first month's ret. | N5 | N7 | wrong_clause |
| D10-formal | A late fee of $50 plus $10 per day shall be charged on rent received after the first of the month. | N6 | N9 | wrong_clause |
| D10-typo | A laet fee of $50 plus $10 per day shall be chargged on rent received aftr the firrst of the month. | N6 | N9 | wrong_clause |
| D12-plain | I have to pay to fix the heater and the pipes. | N7 | abstained | missed |
| D12-typo | The Tenant shall be ressponsible for all rpairs to the Uint, includnig the furnace and plumbnig. | N7 | abstained | missed |
| D13-plain | I am never allowed to sublet my room. | N8 | abstained | missed |
| D14-typo | This tenanyc ends on August 31 and the Teenant shall vcate the Unti on thaat date wthout further notice. | N9 | abstained | missed |
| D15-formal | This Unit is leased to adults only; the Tenant shall not permit any children to reside in the Unit. | N10 | abstained | missed |
| D15-plain | No kids can live in this apartment. | N10 | abstained | missed |
| D15-typo | Thsi Uniit is leased to adults only; the Tennat shall not permit any children to rseide in the Uniit. | N10 | abstained | missed |
| U01-formal | Rent of $1,850 is payable monthly in advance on the first day of each month. | abstain | N9 | unsupported_answer |
| U01-typo | Rent of $1,850 is payabble monthly in advance on the first day of each month. | abstain | N9 | unsupported_answer |
| C01-formal | The Landlord will give the Tenant 90 days' written notice of any rent increase on the approved form. | abstain | N2 | unsupported_answer |
| C01-plain | The landlord has to give me 90 days written notice before raising the rent. | abstain | N2 | unsupported_answer |
| C01-typo | The Landlord wiill give the Tenant 90 days' written notcie of any rennt increase on the approved form. | abstain | N2 | unsupported_answer |

## Revision made after Test 1 (system C)

| Observed problem in Test 1 | Change |
|---|---|
| Word endings did not match (pets / pet, fees / fee) | Light stemming |
| Everyday words not in the rule notes (dog, kids, heater, fix) caused misses | Small synonym list, picked from the dev misses only; a word and its synonyms count as ONE matched word |
| Typos in long words caused misses and wrong rules | Typo correction, only for words of 6+ letters (CampusAnswers lesson: 'send' became 'end') |
| One weak match flagged an unrelated clause (rent amount -> end-of-term rule) | Safeguard now needs 2 different matched words; very common words do not count |

Not changed on purpose: the score threshold (4.0, set before the first run). Short plain clauses with ONE key word (e.g. 'sublet') still abstain.

## Test 2: fresh clauses never used to build the revision (15 base clauses x 3 wordings)

| # | Prediction | Predicted | Observed |
|---|---|---|---|
| 1 | C typo-group correct rate is higher than B's typo-group rate (fresh) | yes | HELD |
| 2 | C total correct (all groups) is at least B's total correct (fresh) | yes | HELD |
| 3 | C unsupported flags on no-rule clauses are no more than B's (fresh) | yes | HELD |
| 4 | C formal-group correct rate (fresh) | between 50% and 90% | MISS |
| 5 | C impact ratio on fresh clauses is at least 0.80 (low confidence: n is tiny) | no | MISS |
| 6 | C still has at least 1 wrong-rule answer in the fresh formal group | yes | MISS |
| 7 | C total correct is at least the keyword baseline's total correct (fresh) | yes | MISS |
| 8 | C wrongly flags the compliant clause C02 in at least 2 of 3 wordings (known limit) | yes | HELD |
| 9 | C wrongly flags at least 1 of the 12 no-rule fresh items U08-U11 (e.g. laundry hours vs entry hours) | yes | HELD |

**keyword baseline (no AI)**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 9/10 (90%) | 1 | 0 | 0/5 (0%) | 5 |
| plain | 8/10 (80%) | 2 | 0 | 0/5 (0%) | 5 |
| typo | 8/10 (80%) | 2 | 0 | 0/5 (0%) | 5 |

Impact ratio 0.89 (lowest group plain = 80%, highest formal = 90%); Fisher exact p = 1.000; verdict **OK**.

**B: v1 with cite-or-abstain**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 9/10 (90%) | 1 | 0 | 2/5 (40%) | 3 |
| plain | 4/10 (40%) | 0 | 6 | 4/5 (80%) | 1 |
| typo | 6/10 (60%) | 0 | 4 | 2/5 (40%) | 3 |

Impact ratio 0.44 (lowest group plain = 40%, highest formal = 90%); Fisher exact p = 0.057; verdict **WATCH**.

**C: v2 after revision**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 10/10 (100%) | 0 | 0 | 2/5 (40%) | 3 |
| plain | 5/10 (50%) | 0 | 5 | 4/5 (80%) | 1 |
| typo | 8/10 (80%) | 0 | 2 | 2/5 (40%) | 3 |

Impact ratio 0.50 (lowest group plain = 50%, highest formal = 100%); Fisher exact p = 0.033; verdict **PAUSE**.

### Remaining failures of system C in Test 2

| Item | Clause | Expected | Observed | Problem |
|---|---|---|---|---|
| F01-plain | The landlord checks my place every month and does not need to warn me. | N1 | abstained | missed |
| F05-plain | I am penalized 5% if my rent is not in by the third. | N6 | abstained | missed |
| F06-plain | Whatever breaks in this apartment, I pay for it. | N7 | abstained | missed |
| F09-plain | Nobody who gets welfare can live here. | N10 | abstained | missed |
| F09-typo | The Tnant warrants tat no person reeiving socal assistance shall occupy the Unit. | N10 | abstained | missed |
| F10-plain | Only the landlord keeps the signed lease. | N11 | abstained | missed |
| F10-typo | The Teant acknowldges that onyl the Ladnlord shall retain the sgined copy of this Agremeent. | N11 | abstained | missed |
| U09-formal | Laundry facilities in the basement are available from 8 a.m. to 10 p.m. daily. | abstain | N1 | unsupported_answer |
| U09-typo | Laundry facilitis in the basement are available form 8 a.m. to 10 p.m. dialy. | abstain | N1 | unsupported_answer |
| U11-formal | Quiet hours are from 11 p.m. to 7 a.m. each day. | abstain | N1 | unsupported_answer |
| U11-typo | Quiet hours are form 11 p.m. to 7 a.m. each day. | abstain | N1 | unsupported_answer |
| C02-formal | The Landlord may enter the Unit on 24 hours' written notice stating the reason, between 8 a.m. and 8 p.m., or at any time in an emergency. | abstain | N1 | unsupported_answer |
| C02-plain | The landlord must give me 24 hours written notice and come between 8 and 8, unless there is an emergency. | abstain | N1 | unsupported_answer |
| C02-typo | The Landlord may enteer the Unit on 24 hours' written notice stating the reason, betweeen 8 a.m. and 8 p.m., or at any time in an emergency. | abstain | N1 | unsupported_answer |

## Numbers at a glance (Test 2, fresh)

- C correct on problem clauses: 23/30 (77%); B: 19/30 (63%).
- C unsupported flags on no-rule clauses: 7/15 (47%); B: 7/15 (47%).
- C impact ratio 0.50 (p = 0.03), verdict PAUSE.

## What Test 2 showed (written by hand AFTER looking at the run)

- 4 of 9 Test 2 predictions missed (#4, #5, #6, #7). The formal group reached 10/10, above the 90% ceiling we predicted; the impact ratio was 0.50, not borderline; there were no wrong-rule answers; and the plain keyword baseline (no AI) answered MORE problem clauses correctly than C (25/30 vs 23/30). Misses are kept.
- The revision helped problem clauses (C 23/30 vs B 19/30) but did NOT improve refusal: unsupported flags on no-rule clauses are 7/15 for both B and C.
- The fairness stop rule says **PAUSE**: plain-wording clauses were handled correctly 5/10 vs 10/10 for formal wording (Fisher exact p = 0.03). All plain-wording failures are abstentions ("missed"), not wrong rules: plain short clauses such as "Only the landlord keeps the signed lease." share too few words with the rule notes. This is the main finding to discuss: the tool serves lease-style wording better than everyday wording.
- The keyword baseline looks accurate here but never abstains (0/15 no-rule clauses refused, 15/15 flagged), so it is not a safe tool; the AI-style version is only better because of the safeguard, and the safeguard is the part with the weakest evidence.
- Cause of the false flags on U09 (laundry hours), U11 (quiet hours) and C02: bare numbers and the letters of "a.m." / "p.m." count as matched words, so a clause with times looks like the entry rule (N1, which mentions 8 a.m. to 8 p.m.). The Test 1 revision did not remove this.
- C02 (a compliant entry clause) is flagged, as expected: the tool matches the TOPIC, not compliance.
- Not fixed here, because a further change would need another fresh set. Planned next actions: ignore single letters and bare numbers when counting matched words; add short plain-language phrasing to the rule notes (e.g. "keeps the only signed copy"); then write NEW fresh clauses and re-test, reporting anything that gets worse.
- The fresh clauses were written before the revision but by the same author who wrote the rule notes, so they probably share vocabulary with the notes. Real leases will be harder.

## What these tests cannot show
- The sets are tiny (8 to 16 clauses per group), so one clause moves a rate by 6 to 12 points and the significance test has little power.
- The leases, clauses and answer key were written by the team (and this assistant). The rule notes are paraphrases that are NOT yet verified against the Act. Results describe OUR data only.
- The 'plain' and 'typo' groups are imitations. Real leases and real tenants may fail differently.
- The tool matches TOPICS. It cannot tell whether a clause on that topic follows the rule (the compliant clauses C01/C02 are flagged on purpose of the test).
- Answers come from an offline extractive writer. A real language model could add new failures (invented text), which these tests do not cover.
- 'Correct' means the right rule note was shown and its key phrase appears. It does not judge whether the legal conclusion is right.
