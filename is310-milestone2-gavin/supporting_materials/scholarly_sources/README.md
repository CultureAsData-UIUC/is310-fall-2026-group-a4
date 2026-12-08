# Scholarly sources (Stage 8)

Sources found by Claude (AI) on 2026-12-07 and chosen by Gavin. Gavin downloaded the files in this folder.
The notes say exactly what was checked: bibliographic details against the journal or a university repository, and,
where a PDF is here, the passages quoted below were read in the full text.

| File | What it is |
|---|---|
| `campbell_maloney_2022_accepted_manuscript.pdf` | Authors' accepted manuscript (not the journal layout; page numbers are manuscript pages) |
| `toda_et_al_2021_arxiv_v1.pdf` | arXiv version 1 (March 2021) of the article later published in PLOS ONE (2022) |
| `gebru_et_al_2021.bib` | Citation entry only (the article is free on arXiv: 1803.09010) |

**Do not commit the PDFs to the public repository** (they are kept out by `.gitignore`): the manuscript and the arXiv
preprint are shared under their own terms. Cite the published versions in the essay.

## 1. Campbell & Maloney (2022): FIFA ratings as constructed representations

Campbell, P. I., & Maloney, M. (2022). 'White digital footballers can't jump': (Re)constructions of race in FIFA 20.
*Soccer & Society, 23*(8), 894–908. https://doi.org/10.1080/14660970.2022.2109805

- **What it says (read in the accepted manuscript):** analyses FIFA 20's top-100 player attribute data (88 outfield
  players: 6 aggregate attributes and 29 sub-attributes each). Calls the attribute system a "socially constructed
  statistical framework" (manuscript p. 6) and says the dataset "is not socially/culturally neutral" (p. 7). Footnote 2
  (p. 6) describes EA's process: 25 EA producers, 400 outside data contributors and over 6,000 volunteer data
  reviewers/talent scouts. Its main finding is that attribute scores of Black and White players aligned with the
  "natural athlete" stereotype. EA disputed the study in the press.
- **Connects to:** ratings are cultural representations made by people, not neutral measurements; supports treating
  "above"/"below" as differences between two representations rather than errors in EA's numbers.
- **Access:** Taylor & Francis; accepted manuscript on Coventry University's repository (pureportal.coventry.ac.uk).
- **Note for the essay:** cite it for how ratings are made (people, a data network, design choices) and for "not
  neutral"; the race finding is the paper's main point, so do not stretch it beyond that. Manuscript page numbers differ
  from the journal's (894-908); cite the journal article and avoid manuscript page numbers, or say "accepted manuscript".

## 2. Gebru et al. (2021): dataset documentation

Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H., & Crawford, K. (2021).
Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92. https://doi.org/10.1145/3458723

- **What it says (abstract; full text not in this folder):** there is no standard way to document datasets; proposes that every dataset come with a
  datasheet describing its motivation, composition, collection process and recommended uses.
- **Connects to:** the audit's provenance finding: the Kaggle FC 26 file came with almost no documentation, so its date
  had to be reconstructed; the project's own provenance files, method decisions and review logs act as that missing
  documentation.
- **Access:** open (arXiv:1803.09010).

## 3. Toda et al. (2022): why defending is hard to measure

Toda, K., Teranishi, M., Kushiro, K., & Fujii, K. (2022). Evaluation of soccer team defense based on prediction models
of ball recovery and being attacked: A pilot study. *PLOS ONE, 17*(1), e0263051. https://doi.org/10.1371/journal.pone.0263051

- **What it says (read in arXiv v1):** "defense in team sports is generally difficult to be evaluated because of the lack
  of statistical data" (abstract); defensive tactics are hard to evaluate "because of the limited amount of available
  statistics" (introduction); methods based on actions near the ball make it "difficult to evaluate players at greater
  distances from the ball" (introduction). The same abstract sentence appears in the published version.
- **Connects to:** FPL had no defensive stats before 2025-26, and EA's defending rating showed no relationship with
  tackles + interceptions (rho = -0.11); supports reading the defender results as a limit of the stat, not a verdict on EA.
- **Access:** open (PLOS ONE).

## Gavin's choice (2026-12-07)

Uses sources 1-3 above. Espeland & Stevens (1998), "Commensuration as a social process", *Annual Review of Sociology*
24: 313-343, was also suggested but not used because it is paywalled and could not be read in full.
