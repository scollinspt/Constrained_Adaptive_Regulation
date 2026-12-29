# Publication strategy

## Positioning

I plan to present the paper as a formal, falsifiable reconstruction of
Stress-Disequilibrium Theory. The simulations can demonstrate consequences of the
specified models and assumptions; they do not by themselves prove that human
autonomic regulation follows those dynamics.

That distinction is important for both review and interpretation. The paper should
separate:

1. mathematical consequences within the model;
2. hypotheses about physiological and occupational systems; and
3. empirical evidence needed to test those hypotheses.

## Sequence

1. Complete scientific and numerical review of the model.
2. Regenerate and audit every manuscript figure.
3. Produce a stable arXiv preprint version.
4. Target a journal after deciding whether the strongest contribution is
   mathematical, physiological, or occupational-health focused.
5. Prepare a public code release and archival identifier if required by the target
   venue.

PLOS Complex Systems is one possible venue for a broad complex-systems
presentation. A theoretical-biology or systems-physiology venue may be more
appropriate if the final emphasis shifts toward model derivation or physiological
testing. Journal requirements and policies should be checked at submission time
rather than treated as fixed from memory.

## Overleaf and references

I expect to move the final manuscript into Overleaf for collaborative editing,
Zotero-connected bibliography management, and final arXiv preparation. The
intended workflow is:

- keep computational source and figure generation in this repository;
- copy the manuscript and `draft/figures/` into Overleaf at controlled milestones;
- use Zotero to maintain the final `.bib` source;
- return substantive manuscript changes to this repository when appropriate; and
- keep local copyrighted reference material outside version control.

## Submission materials

Before submission I need:

- a manuscript-accurate abstract and author summary;
- a reproducibility statement describing `generate_all_figures.py`;
- a data/code availability statement;
- a verified references list generated through Zotero;
- explicit model assumptions and falsification criteria;
- sensitivity analysis and computational validation;
- conflict, funding, ethics, and contribution statements as applicable; and
- a clean exported source package that does not contain `papers/`.

## Outreach and interpretation

After a preprint is stable, I can use it as the basis for contact with researchers
in complex systems and occupational physiology. Any outreach should use the
preprint as the actual source of record and should characterize the work as a
formal theoretical model with proposed tests, not as a settled proof of SDT.
