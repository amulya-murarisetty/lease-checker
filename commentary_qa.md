## What Test 2 showed (written by hand AFTER looking at the run)

- Test 1: 5 of 7 predictions held (misses: formal group reached 92%, above the 90% we predicted; the AI-style system C beat the keyword baseline on total correct, 23 vs 22, where we predicted the reverse). Test 2: 5 of 7 held (misses: D never answered the near-topic painting question X07, and D got 12/18 right vs 14/18 for the keyword baseline).
- The one change (lower threshold and 1 matched word for short questions) helped: right note shown on 12 of 18 fresh answerable questions, up from 8 of 18 before the change. It also produced one wrong-rule answer (Q16-plain, a fine for noise was matched to repairs).
- Safety held on this small set: 0 of 9 no-answer questions got an answer, including X07, which is close to the repairs topic. The plain keyword baseline answered 9 of 9 of them because it never refuses.
- The baseline is more accurate on questions it can answer (14/18) but is not safe: it cannot say "I don't know". This is the accuracy-versus-safety argument for the report.
- Newcomer-style wording is the weak spot: 2/6 correct vs 6/6 for standard wording, impact ratio 0.33. The stop rule gives WATCH only because the sample is tiny (p = 0.06); with more data it would likely be PAUSE. For a tool meant for newcomers this is the key fairness finding.
- Not fixed here (it would need another fresh set): add short plain-language phrasings to each rule note, build a question-specific synonym list, and handle other languages. Today non-English questions get no useful answer.
