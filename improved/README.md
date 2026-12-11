# Row 347: How AI Impacts Skill Formation (Shen and Tamkin, arXiv 2601.20245): code for Figure 6, task time

What this adds: the authors published one coded transcript per participant and no analysis code. This folder holds
code written from the paper that computes the task-time comparison of Figure 6 (left and right panels) from those
transcripts, and a reader that takes the figure's values from its vector drawing as the target.

## Inputs (how to get each)

- inputs/repo-55d2bbadfd3770ef4e1a69fe8d7fa37a29d39618.zip: the authors' repository at commit 55d2bbad (public,
  https://github.com/safety-research/how-ai-impacts-skill-formation). Unzipped in inputs/repo/. The data are
  annotated_transcripts/pN.json: pid, condition (AI or No-AI), main_task_minutes, warmup_task_minutes, coded events,
  a summary. 51 files (25 AI, 26 No-AI).
- inputs/paper-v3/2601.20245v3.pdf: arXiv v3 (public). The v2 PDF scored by the census is read in place from the
  census project (database/files/347/1.pdf); any copy of arXiv v2 works (https://arxiv.org/pdf/2601.20245v2).
- inputs/SOURCES.tsv: address, date and sha256 of each.
- Not public: the quiz scores (the headline), the screen recordings, the platform logs.

## Scripts (Python 3 with numpy, pandas, scipy, statsmodels, PyMuPDF)

- code/read_fig6.py: reads Figure 6 (PDF page 10) from the vectors of one or more PDFs, calibrating each panel on its
  tick labels and grid lines. Output inputs/fig6_points.csv (marker centre and bar ends per panel and arm).
- code/analysis.py: per-arm n, mean, s.d.; pooled two-sample t-test (main); effect in s.d. as the OLS slope of
  outcome/sd(all) on the arm indicator with a t-based CI; pooled Cohen's d; Welch and Mann-Whitney p (diagnostics).
  Switches: --transcripts <folder> or --quiz <csv of pid,condition,score>; --outcome (default main_task_minutes);
  --treated (default AI). Output out/results.csv.
- code/compare.py: out/checks.txt (each pair of numbers with a verdict) and out/diagnostics.csv (one AI participant
  added at each whole minute from 10 to 35: never the match).
- test/test_analysis.py: unit tests on made-up toy files with hand-computable values, no random draws; writes
  test/RESULT.txt (passed or failed only). JSON cannot hold a header line, so each toy JSON file carries the note
  "MADE UP, FOR EXECUTION ONLY" in a _note field; the toy quiz CSV has it as its first line.

## How to run (from this folder)

    T=inputs/repo/how-ai-impacts-skill-formation-55d2bbadfd3770ef4e1a69fe8d7fa37a29d39618/annotated_transcripts
    python3 -I code/read_fig6.py <path to v2 PDF> inputs/paper-v3/2601.20245v3.pdf --out inputs/fig6_points.csv
    python3 -I code/analysis.py --transcripts $T --out out/results.csv
    python3 -I code/compare.py --transcripts $T --results out/results.csv --fig inputs/fig6_points.csv --outdir out
    python3 -I test/test_analysis.py

The v2 PDF must be named 1.pdf for compare.py to tell it from v3 (it keys on the file name).

## Choices

out/choices.tsv: every choice the paper does not settle (file set, time field, test, effect formula, CI, match rule).
