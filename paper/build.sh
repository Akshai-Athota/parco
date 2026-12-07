#!/bin/bash
# Build the report. Two passes so cross-references resolve.
set -e
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode main.tex > build1.log
pdflatex -interaction=nonstopmode main.tex > build2.log
echo "wrote main.pdf"
grep -c Overfull build2.log | xargs -I{} echo "overfull boxes: {}"
grep -cE "LaTeX Warning: (Reference|Citation).*undefined" build2.log \
  | xargs -I{} echo "undefined refs: {}"
