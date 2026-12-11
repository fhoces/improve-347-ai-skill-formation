# Improvement report: How AI Impacts Skill Formation

| | |
|---|---|
| Study | How AI Impacts Skill Formation |
| Authors | Judy Hanwen Shen and Alex Tamkin, 2026 |
| Version used | arXiv 2601.20245, version 2 (scored), with version 3 (Figure 6 identical) |
| Census score before | 4 of 7: code not published (the annotated transcripts published); scored on the task-time result of Figure 6 |
| Census score after | 5 of 7: the chain runs on the authors' files and misses the printed p-value; marks "our code", "the authors' processed data (the transcripts)", "one AI participant not in the published files", "figure values read from the vector drawing" |
| Date | 11 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 4.70 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The study is an experiment on whether using AI while learning a new programming library affects skill. The result
scored here (Figure 6) is that AI did not significantly change the time to finish the task (p = 0.391). The authors
published the participants' annotated transcripts but no analysis code. This repository computes the comparison from
those files. The group means come out at 23.16 and 24.69 minutes against the figure's 23.00 and 24.69, but the p-value
is 0.444 against the printed 0.391. The study moves from 4 to 5 of 7.

## 2. What the authors published
The annotated transcripts. See `original/README.md`.

## 3. What was improved
Code that computes the group means, the pooled two-sample t-test (as pre-registered) and the effect in standard
deviations (`analysis.py`); a script that reads the plotted values from the vector drawing of Figure 6
(`read_fig6.py`); the comparison (`compare.py`).

## 4. How it was checked

| Check | Ours | Paper |
|---|---|---|
| Participants with AI | 25 | 26 |
| Participants without AI | 26 | 26 |
| Mean minutes, with AI | 23.160 | 23.000 |
| Mean minutes, without AI | 24.692 | 24.692 |
| **t-test p-value** | **0.444** | **0.391** |
| Effect in standard deviations | 0.217 | 0.241 |

The miss comes from one participant with AI who is not in the published files: the figure's mean implies one more AI
participant at 19 minutes, and with that value added the p-value becomes 0.391 and the effect 0.241 (a diagnostic,
never used as the match). The census project's lead ruled that the printed number decides where the 4 percent band is
weak, as here, where "no effect" would also pass it; so the study is recorded at 5. Tests on small made-up files with
hand-computable values pass. The census project ran everything again from a separate copy: every output identical.

## 5. What it does not do
It does not reach the printed p-value without the missing participant. The study's headline, the quiz score, needs
per-participant quiz totals, which are not published; `analysis.py --quiz` runs on such a file.

## 6. Choices the paper does not state
All in `improved/out/choices.tsv`. The main ones: the authors' current file set (51 transcripts); the task time as the
transcripts' main task minutes; the effect in standard deviations as a regression on the arm, scaled by the whole
sample's standard deviation (the figure's quiz marker fits this, not the pooled d printed elsewhere).

## 7. How to get the data
See the README.

## 8. How to run it
See `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/inputs/fig6_points.csv`: the
values read from Figure 6. `improved/out/`: our results, checks and choices. `improved/test/`: the tests.
