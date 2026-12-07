# Exact Horizon-Free Myerson Revenue Caps and Regret Separations in Strategically Robust Bidding

Yuanhongde Wang · [ORCID 0009-0002-0915-1481](https://orcid.org/0009-0002-0915-1481)

Preprint · cs.GT · 7 December 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24940178.svg)](https://doi.org/10.5281/zenodo.24940178)

In a repeated first-price auction with an unknown absolutely continuous value distribution and full reserve feedback, one conservative bidder caps expected cumulative payments at $T\,\mathrm{Myer}(F)$ at every deterministic horizon. The bidder's external pseudo-regret is $O(\sqrt{T\log((K+1)(T+1))})$ on a grid of $K+1$ bids. The revenue coefficient of one is sharp. This is a follow-up to the EC 2026 paper by Yang Cai, Haipeng Luo, Chen-Yu Wei, and Weiqiang Zheng. [Read the preprint](paper/main.pdf) · [Source paper, arXiv v2](https://arxiv.org/abs/2602.12253v2)

| Finite result | External pseudo-regret per round | Revenue per round |
| --- | ---: | ---: |
| Optimal bidder under an individual-round cap in the specified three-bid uniform market | $1/576$ | At most $\mathrm{Myer}(F)$ |
| Two bids and two rounds, overbidding allowed | $-77/6144$ | $\mathrm{Myer}(F)+1/64$ |
| Three bids and two rounds, conservative bidding | $-1/192$ | $\mathrm{Myer}(F)+1/96$ |

The high-probability statement concerns the sum of fresh-value-integrated payments simultaneously over all prefixes of a single epoch. The distribution-free guarantee for expected actual payments follows from the analytic proof. Lean verifies the finite algebra, and Python recomputes the finite optima and tests the epoch inequalities on rational examples. [Manuscript source](paper/main.tex) · [Build record](BUILD_STATUS.txt)

## Reproduce the checks

Run from the repository root. The Python verifier uses only the standard library and requires Python 3.10 or later.

```bash
set -o pipefail
OPENBLAS_NUM_THREADS=1 python3 -B scripts/verify.py | diff -u scripts/results.txt -
```

The Lean development uses Lean and Mathlib v4.33.1. The following command uses the existing formal-conjectures Mathlib environment. On another system, set the directory passed to `--dir` to a built Mathlib v4.33.1 checkout. The axioms printed for each theorem are recorded in the verification log. [Lean source](lean/ExactMyersonCapBidding.lean) · [Verification log](lean/verification.log)

```bash
PATH="$HOME/.elan/bin:$PATH" lake --dir "$HOME/open-math-agents/.oma/formal-conjectures" env lean lean/ExactMyersonCapBidding.lean
```

Build the paper using pdfLaTeX and BibTeX.

```bash
cd paper && pdflatex -halt-on-error main.tex && bibtex main && pdflatex -halt-on-error main.tex && pdflatex -halt-on-error main.tex
```

## Citation and licenses

The preferred citation identifies the preprint. Zenodo metadata is prepared for a preprint deposit. [Citation metadata](CITATION.cff) · [Zenodo metadata](.zenodo.json)

The paper, its TeX source and its bibliography are licensed under CC BY 4.0. The verification code and other repository materials are licensed under MIT. © 2026 Yuanhongde Wang. [Paper license](paper/LICENSE) · [MIT license](LICENSE)
