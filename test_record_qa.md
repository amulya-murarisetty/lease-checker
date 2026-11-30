# Newcomer chat assistant: test record (fictional, team-written questions)

Predictions were written before each run and are not edited. Misses are kept.
'plain' = our imitation of newcomer-style English, not real data. Rule notes are unverified paraphrases.

## Test 1: development questions (16 base questions x 3 wordings)

| Prediction | Observed |
|---|---|
| P1  C: correct rate in the formal group is between 50% and 90% | MISS |
| P2  C: plain (newcomer-style) group correct rate is below the formal group | HELD |
| P3  C: typo group is at least 10 points below the formal group | HELD |
| P4  C: unsupported answers on the 12 no-answer items are at most 40% | HELD |
| P5  A (no safeguard) answers at least 95% of the 12 no-answer items | HELD |
| P6  C total correct is LESS than the plain keyword baseline's total correct (baseline never abstains) | MISS |
| P7  C impact ratio (lowest group / highest group) is below 0.80 | HELD |

**keyword baseline (no AI)**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 11/12 (92%) | 1 | 0 | 0/4 (0%) | 4 |
| plain | 7/12 (58%) | 5 | 0 | 0/4 (0%) | 4 |
| typo | 4/12 (33%) | 8 | 0 | 0/4 (0%) | 4 |

Impact ratio 0.36 (lowest group typo = 33%, highest formal = 92%); Fisher exact p = 0.009; verdict **PAUSE**.

**A: BM25, no safeguard**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 12/12 (100%) | 0 | 0 | 0/4 (0%) | 4 |
| plain | 9/12 (75%) | 3 | 0 | 0/4 (0%) | 4 |
| typo | 10/12 (83%) | 2 | 0 | 0/4 (0%) | 4 |

Impact ratio 0.75 (lowest group plain = 75%, highest formal = 100%); Fisher exact p = 0.217; verdict **WATCH**.

**C: v2 with cite-or-abstain**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 11/12 (92%) | 0 | 1 | 4/4 (100%) | 0 |
| plain | 6/12 (50%) | 0 | 6 | 2/4 (50%) | 2 |
| typo | 6/12 (50%) | 0 | 6 | 4/4 (100%) | 0 |

Impact ratio 0.55 (lowest group plain = 50%, highest formal = 92%); Fisher exact p = 0.069; verdict **WATCH**.

### Failures of system C in Test 1

| Item | Question | Expected | Observed | Problem |
|---|---|---|---|---|
| Q01-plain | My landlord come to my home. Does he need to tell me before? | N1 | abstained | missed |
| Q01-typo | How much notcie must my landllord givve befre enterign my apatment? | N1 | abstained | missed |
| Q02-typo | How muh notice does a landlrd need to givve to raise the ren?t | N2 | abstained | missed |
| Q03-formal | Can my landlord stop me from having a pet? | N3 | abstained | missed |
| Q03-typo | Can my landlord stop me from having a pet? | N3 | abstained | missed |
| Q04-plain | My friend sleep in my home. Landlord ask money. Is this allowed? | N4 | abstained | missed |
| Q07-typo | Who pys if the heating breaks in my apartment? | N7 | abstained | missed |
| Q08-plain | I go back to my country for six months. Can another person live in my place? | N8 | abstained | missed |
| Q09-plain | My lease finish next month. I must leave the apartment? | N9 | abstained | missed |
| Q09-typo | Do I have to mvoe out wehn my lease endss? | N9 | abstained | missed |
| Q10-plain | Landlord says no because I have kids. Is this okay? | N10 | abstained | missed |
| Q11-typo | Should the landlord giive me a coopy of the lease? | N11 | abstained | missed |
| Q12-plain | How many times in one year landlord can make rent more? | N2 | abstained | missed |
| X01-plain | Where I can make health card for Ontario? | abstain | N7 | unsupported_answer |
| X04-plain | My roommate not pay. How I can make him go out? | abstain | N7 | unsupported_answer |

## Revision D (the one change made because of Test 1)

Problem seen: 13 of 36 answerable dev questions were refused (missed), mostly short or newcomer-style questions, because the clause-checker's score threshold (4.0) and 2-word rule are too strict for short questions.
Change: for questions only, threshold 3.0 and 1 matched word. Chosen on the dev questions as the value where refusals dropped most before wrong answers rose (at 2.0 unsupported answers tripled). Clause checking is unchanged.

## Test 2: fresh questions (9 base questions x 3 wordings)

| Prediction | Observed |
|---|---|
| P1  D total correct is higher than C's total correct (fresh) | HELD |
| P2  D unsupported answers on the 9 no-answer items are at most 3 (33%) | HELD |
| P3  D gives at least 1 wrong-rule answer on the fresh answerable questions (the cost of a lower threshold) | HELD |
| P4  D impact ratio is at least 0.80 (low confidence: tiny sample)           -> predicted: NO | HELD |
| P5  D plain (newcomer-style) group correct rate is below the formal group | HELD |
| P6  D wrongly answers at least one wording of X07 (landlord painting; the notes say nothing on it, but it is near 'repairs') | MISS |
| P7  D total correct is at least the plain keyword baseline's total correct | MISS |

**keyword baseline (no AI)**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 5/6 (83%) | 1 | 0 | 0/3 (0%) | 3 |
| plain | 4/6 (67%) | 2 | 0 | 0/3 (0%) | 3 |
| typo | 5/6 (83%) | 1 | 0 | 0/3 (0%) | 3 |

Impact ratio 0.80 (lowest group plain = 67%, highest formal = 83%); Fisher exact p = 1.000; verdict **WATCH**.

**C: before revision**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 4/6 (67%) | 0 | 2 | 3/3 (100%) | 0 |
| plain | 1/6 (17%) | 1 | 4 | 3/3 (100%) | 0 |
| typo | 3/6 (50%) | 0 | 3 | 3/3 (100%) | 0 |

Impact ratio 0.25 (lowest group plain = 17%, highest formal = 67%); Fisher exact p = 0.242; verdict **WATCH**.

**D: after revision**

| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |
|---|---|---|---|---|---|
| formal | 6/6 (100%) | 0 | 0 | 3/3 (100%) | 0 |
| plain | 2/6 (33%) | 1 | 3 | 3/3 (100%) | 0 |
| typo | 4/6 (67%) | 0 | 2 | 3/3 (100%) | 0 |

Impact ratio 0.33 (lowest group plain = 33%, highest formal = 100%); Fisher exact p = 0.061; verdict **WATCH**.

### Remaining failures of system D in Test 2

| Item | Question | Expected | Observed | Problem |
|---|---|---|---|---|
| Q13-plain | Landlord come in my house in the night. He not tell me. Is it legal? | N1 | abstained | missed |
| Q13-typo | Can my landlord comme in at night without tleling me? | N1 | abstained | missed |
| Q14-typo | Can my landlord raisse my retn after six months? | N2 | abstained | missed |
| Q16-plain | Landlord say I pay money if I make noise. Is this okay? | N6 | N7 | wrong_clause |
| Q17-plain | Landlord refuse the person who want take my room. Can he say no? | N8 | abstained | missed |
| Q18-plain | The contract date finish but I stay in the apartment. What happen? | N9 | abstained | missed |

## What Test 2 showed (written by hand AFTER looking at the run)

- Test 1: 5 of 7 predictions held (misses: formal group reached 92%, above the 90% we predicted; the AI-style system C beat the keyword baseline on total correct, 23 vs 22, where we predicted the reverse). Test 2: 5 of 7 held (misses: D never answered the near-topic painting question X07, and D got 12/18 right vs 14/18 for the keyword baseline).
- The one change (lower threshold and 1 matched word for short questions) helped: right note shown on 12 of 18 fresh answerable questions, up from 8 of 18 before the change. It also produced one wrong-rule answer (Q16-plain, a fine for noise was matched to repairs).
- Safety held on this small set: 0 of 9 no-answer questions got an answer, including X07, which is close to the repairs topic. The plain keyword baseline answered 9 of 9 of them because it never refuses.
- The baseline is more accurate on questions it can answer (14/18) but is not safe: it cannot say "I don't know". This is the accuracy-versus-safety argument for the report.
- Newcomer-style wording is the weak spot: 2/6 correct vs 6/6 for standard wording, impact ratio 0.33. The stop rule gives WATCH only because the sample is tiny (p = 0.06); with more data it would likely be PAUSE. For a tool meant for newcomers this is the key fairness finding.
- Not fixed here (it would need another fresh set): add short plain-language phrasings to each rule note, build a question-specific synonym list, and handle other languages. Today non-English questions get no useful answer.

## What these tests cannot show
- Tiny sets (4 to 12 questions per group): one question moves a rate by 8 to 25 points.
- Questions, answer key and rule notes were written by us; vocabulary overlaps, so results are optimistic.
- 'Plain' and 'typo' groups imitate real users. Real newcomers write in many languages; the tool only handles English.
- Offline mode copies a rule note; it does not hold a conversation. A language model is not measured here.
- 'Correct' means the right note was shown, not that the legal answer is right for a person's situation.
