# arXiv Preprint Package

Self-contained LaTeX preprint package for:

- **Title:** Does One Claim's Tone Change Which Other Errors an AI Reviewer Catches?
- **Author:** Obaida Albitar (Independent Researcher, `mr.obaida.albitar@gmail.com`)
- **Date:** December 2026

## Contents

- `main.tex` — Self-contained `article`-class LaTeX manuscript (pure 7-bit ASCII, relative internal paths only).
- `references.bib` — Complete BibTeX bibliography for all seven cited works (pure 7-bit ASCII).
- `figures/primary-family-contrasts.pdf` — Vector Figure 1 copied from the replication results.
- `main.bbl` — Pre-compiled BibTeX bibliography required for arXiv AutoTeX (generated during build).
- `main.pdf` — Compiled preprint PDF (generated during build).

## Building the PDF

All commands below should be run from inside `submission/arxiv/`.

### Using Tectonic (`0.17.0`)

Use `--keep-logs --keep-intermediates` so `main.log` and `main.bbl` are retained for inspection and arXiv packaging:

```sh
tectonic -X compile --keep-logs --keep-intermediates main.tex
```

If `tectonic` is not on `PATH` in this workspace, invoke the installed binary directly:

```sh
"$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/tectonic/tectonic" \
  -X compile --keep-logs --keep-intermediates main.tex
```

### Using Standard TeX Live (`pdflatex` + `bibtex` or `latexmk`)

```sh
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Or with `latexmk`:

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

## Creating the arXiv AutoTeX Upload Tarball

arXiv's `AutoTeX` system runs `pdflatex` without invoking `bibtex`, so the submission archive **must** include the pre-compiled `main.bbl` alongside `main.tex`, `references.bib`, and `figures/primary-family-contrasts.pdf`, and **exclude** intermediate build artifacts (`.aux`, `.log`, `.out`, `.blg`), compiled `main.pdf`, and `README.md`.

First confirm `main.bbl` is present and up to date (all 7 `\bibitem` entries), then create the tarball:

```sh
tar -czf arxiv-submission.tar.gz \
  main.tex \
  main.bbl \
  references.bib \
  figures/primary-family-contrasts.pdf
```

Verify the archive contents contain only those four files:

```sh
tar -tzf arxiv-submission.tar.gz
```
