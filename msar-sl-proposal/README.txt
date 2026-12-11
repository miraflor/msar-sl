Multivariate Spatial Autoregressive Filtering for Structure Learning - thesis proposal (LaTeX source)

Files
  msar_sl_thesis_proposal.tex   main file (title, abstract, contents; includes the sections)
  sections/                     one file per section and appendix
  refs.bib                      references (BibTeX)
  msar_sl_thesis_proposal.bbl   the formatted bibliography, so the document also compiles without BibTeX
  checks/                       Python scripts that check Appendices B and C and compute the values quoted in Appendices A and D

Compile with pdfLaTeX (standard packages only: amsmath, amsthm, booktabs, tabularx, longtable, enumitem, tikz, natbib, hyperref, caption, placeins, microtype, lmodern, appendix, needspace):
  pdflatex msar_sl_thesis_proposal.tex
  bibtex   msar_sl_thesis_proposal
  pdflatex msar_sl_thesis_proposal.tex
  pdflatex msar_sl_thesis_proposal.tex

Checks (need numpy and scipy). Run them from inside checks/:
  python3 appendix_checks.py     # formulas of Appendices B and C against exact covariance matrices; the ring example;
                                 # the partial correlations of A and C given B in M_Y quoted in Table 7; kappa and
                                 # n_eff on the 30 x 30 grid, with a simulation (about a minute)
  python3 illustrative_sim.py    # the illustrative simulation of Appendix D (Table 7); seconds
Their outputs are saved beside them as *_output.txt.
