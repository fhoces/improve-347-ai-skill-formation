# Improvement of "How AI Impacts Skill Formation" (Shen and Tamkin)

arXiv 2601.20245.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 11 December 2026. It holds code, our outputs and the values we read from the paper's Figure 6; it
holds no copy of the authors' files.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published annotated transcripts and no analysis code | (their repository is linked, not copied) |
| `improved/` | Python code that computes the task-time comparison of Figure 6 (group means, the t-test, the effect in standard deviations) from the authors' transcripts, reads the figure's values from its vector drawing, and compares; our outputs; the list of choices; tests | the census project |

## How to get the data

Download the authors' repository at commit 55d2bbadfd37 (address and hash in `improved/inputs/SOURCES.tsv`) and the
arXiv PDFs (versions 2 and 3) into `improved/inputs/`. The commands are in `improved/README.md`.

## Running

Python 3 with numpy, pandas and scipy. The census project ran the chain and the tests again from a separate copy: every
output came out byte-identical.
