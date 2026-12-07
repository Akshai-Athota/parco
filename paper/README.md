# Final report

Two-column conference-paper format, ICML house style.

```bash
./build.sh          # or: pdflatex main.tex  (twice)
```

Figures in `figs/` are copied from the generators; regenerate them with:

```bash
python ../report/figures.py ../report/_figs
python ../report/figures_deck.py ../report/_figs_deck
python ../poster/figures_v2.py ../poster/_figs_v2
```

then re-copy. Every number in the text and tables comes from
`../report/data.py`, which is the single source shared with the deck and the
posters.

## A note on the style

This does **not** use the official `icml20xx.sty`. That package stamps
"Proceedings of the International Conference on Machine Learning" in the
footer of every page, which would be false for a student research project.
The layout here reproduces ICML's visual conventions -- two columns, Times at
10pt, full-width title and abstract block, numbered bold section headings --
without the proceedings boilerplate. If this is ever submitted somewhere, drop
in that venue's real class file and the body should transfer unchanged.

## References

The bibliography is hand-written rather than BibTeX, and the entries for
2D-Ptr and MACSIM were reconstructed from memory of the citing context rather
than from the papers. **Check authors, venue and year against the originals
before submitting or circulating.**
