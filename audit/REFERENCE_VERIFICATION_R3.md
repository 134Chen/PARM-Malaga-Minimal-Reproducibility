# R3 reference and dataset-documentation verification

Checked on 22 November 2026. The final bibliography contains 34 cited entries with matching in-text citation keys. The three additions are Enoka and Duchateau (2016), Marotta et al. (2021), and Dimmick et al. (2023); the previously unused `dimmick2023` entry is now cited for its directly relevant validation discussion.

## Scope and source hierarchy

Bibliographic identifiers, titles, listed author order, year, journal/volume/issue and pagination or article identifier were checked against publisher-registered Crossref records, DataCite dataset records, and provider pages. These checks do **not** constitute full-text verification of every scientific claim or proof that every publisher metadata field is error-free.

The DOI records checked for the previous R3 draft and the subsequently added DOI records were checked against publisher/bibliographic records. The new fatigue-related passages were also checked in publisher or PubMed Central full text for claim-to-source fit. DOI-free items were checked separately against dataset cards, Europe PMC/PubMed, or edition-level library metadata. This remains a targeted citation-support check, not a full-text audit of every citation in the manuscript. The current R3 manuscript has 38 cited bibliography entries after adding Uchida et al. (2014) as an explicit source for the male Banister TRIMP coefficient pair.

## Corrections and decisions

- Sheridan dataset DOI: `10.5281/zenodo.14609092`; paper DOI: `10.1371/journal.pone.0319760`. The publisher's recommended citation gives `Viet Cuong D` and `Op De Beéck T`; the manuscript follows that citation rather than silently reversing the names.
- Calvert et al. (1976): author order is Calvert TW, Banister EW, Savage MV, Bach T; DOI `10.1109/TSMC.1976.5409179`.
- Figshare lactate dataset: version 2, DOI `10.6084/m9.figshare.29279702.v2`. The provider explicitly states that LT is calculated by Dmax and that BLAclass is defined relative to LT. The distributed 132-row class check is a separate local empirical consistency check. The protocol publication is Wu, Chen and Sun (2025), DOI `10.3390/pr13092810`.
- Vermote et al. (1997): Crossref spells the final surname `Morcette`; this spelling is retained pending an original-PDF author-name check. This is a metadata-based decision, not a claim that an original-PDF discrepancy has been eliminated.
- Radiative Transfer: edition-level Open Library records identify the 1960 Dover edition and New York publication location.
- Banister and Calvert (1980): Europe PMC/PubMed record PMID 6778623 confirms title, author order, journal, volume 5, issue 3 and pages 170–176.
- Endomondo: provider card confirms the V2 title, 40,186 running workouts, 761 athletes, 500-point maximum, and variable units. The historical access date is retained as a manuscript record, not independently reconstructed from the live card.

## Entry-by-entry metadata trail

| Citation key | Identifier / record | Check |
|---|---|---|
| `bourdon2017` | [10.1123/ijspp.2017-0208](https://doi.org/10.1123/ijspp.2017-0208) | Crossref publisher record retrieved |
| `soligard2016` | [10.1136/bjsports-2016-096581](https://doi.org/10.1136/bjsports-2016-096581) | Crossref publisher record retrieved |
| `impellizzeri2019` | [10.1123/ijspp.2018-0935](https://doi.org/10.1123/ijspp.2018-0935) | Crossref publisher record retrieved |
| `halson2014` | [10.1007/s40279-014-0253-z](https://doi.org/10.1007/s40279-014-0253-z) | Crossref publisher record retrieved |
| `buchheit2014` | [10.3389/fphys.2014.00073](https://doi.org/10.3389/fphys.2014.00073) | Crossref publisher record retrieved |
| `helwig2023` | [10.3390/s23020827](https://doi.org/10.3390/s23020827) | Crossref publisher record retrieved |
| `mason2023` | [10.1007/s40279-022-01760-6](https://doi.org/10.1007/s40279-022-01760-6) | Crossref publisher record retrieved |
| `mcconnochie2025` | [10.1016/j.gaitpost.2024.10.012](https://doi.org/10.1016/j.gaitpost.2024.10.012) | Crossref publisher record retrieved |
| `molina2022` | [10.1007/s40279-021-01639-y](https://doi.org/10.1007/s40279-021-01639-y) | Crossref publisher record retrieved |
| `schimpchen2023` | [10.1055/a-1925-7468](https://doi.org/10.1055/a-1925-7468) | Crossref publisher record retrieved |
| `diprampero2005` | [10.1242/jeb.01700](https://doi.org/10.1242/jeb.01700) | Crossref publisher record retrieved |
| `osgnach2010` | [10.1249/MSS.0b013e3181ae5cfd](https://doi.org/10.1249/MSS.0b013e3181ae5cfd) | Crossref publisher record retrieved |
| `polglaze2019` | [10.1123/ijspp.2018-0661](https://doi.org/10.1123/ijspp.2018-0661) | Crossref publisher record retrieved |
| `ni2019` | [10.1145/3308558.3313643](https://doi.org/10.1145/3308558.3313643) | Crossref publisher record retrieved |
| `enoka2016` | [10.1249/MSS.0000000000000929](https://doi.org/10.1249/MSS.0000000000000929) | Publisher/PubMed Central metadata and taxonomy passage checked |
| `marotta2021` | [10.3390/s21103451](https://doi.org/10.3390/s21103451) | Publisher metadata, protocol description, and RPE limitation passage checked |
| `dimmick2023` | [10.3389/fspor.2023.1283316](https://doi.org/10.3389/fspor.2023.1283316) | Publisher metadata and end-user-utility limitation passage checked |
| `chandrasekhar1960` | [1960 edition records](https://openlibrary.org/works/OL3267043W/editions.json) | Author, title, edition year/publisher/location checked |
| `vermote1997` | [10.1109/36.581987](https://doi.org/10.1109/36.581987) | Crossref publisher record retrieved |
| `kaufman1998` | [10.1029/98JD01644](https://doi.org/10.1029/98JD01644) | Crossref publisher record retrieved |
| `giglio2016` | [10.1016/j.rse.2016.02.054](https://doi.org/10.1016/j.rse.2016.02.054) | Crossref publisher record retrieved |
| `endomondo2026` | [Hugging Face V2 card](https://huggingface.co/datasets/rricc22/endomondo-hr-prediction-v2) | Provider card checked; author/date remain historical manuscript attribution |
| `malaga2021` | [10.13026/7ezk-j442](https://doi.org/10.13026/7ezk-j442) | DataCite/provider record retrieved; publication record where applicable |
| `goldberger2000` | [10.1161/01.CIR.101.23.e215](https://doi.org/10.1161/01.CIR.101.23.e215) | Crossref publisher record retrieved |
| `sheridan2025` | [10.1371/journal.pone.0319760](https://doi.org/10.1371/journal.pone.0319760); [10.5281/zenodo.14609092](https://doi.org/10.5281/zenodo.14609092) | DataCite/provider record retrieved; publication record where applicable |
| `chen2025lactate` | [10.6084/m9.figshare.29279702.v2](https://doi.org/10.6084/m9.figshare.29279702.v2) | DataCite/provider record retrieved; publication record where applicable |
| `wu2025lactate` | [10.3390/pr13092810](https://doi.org/10.3390/pr13092810) | Crossref publisher record retrieved |
| `monod1965` | [10.1080/00140136508930810](https://doi.org/10.1080/00140136508930810) | Crossref publisher record retrieved |
| `morton2006` | [10.1007/s00421-005-0088-2](https://doi.org/10.1007/s00421-005-0088-2) | Crossref publisher record retrieved |
| `vanhatalo2011` | [10.1123/ijspp.6.1.128](https://doi.org/10.1123/ijspp.6.1.128) | Crossref publisher record retrieved |
| `banister1976` | [10.1109/TSMC.1976.5409179](https://doi.org/10.1109/TSMC.1976.5409179) | Crossref publisher record retrieved |
| `banister1980` | [PMID 6778623](https://pubmed.ncbi.nlm.nih.gov/6778623/) | Europe PMC bibliographic record checked |
| `busso2003` | [10.1249/01.mss.0000074465.13621.37](https://doi.org/10.1249/01.mss.0000074465.13621.37) | Crossref publisher record retrieved |
| `clarke2013` | [10.1152/advan.00078.2011](https://doi.org/10.1152/advan.00078.2011) | Crossref publisher record retrieved |
| `uchida2014` | Journal of Sports Science and Medicine, 2014;13(1):59–65 | Full-text Methods explicitly gives the male Banister TRIMP coefficients `0.64` and `1.92` and cites Banister et al. (1975); article title, author order, journal, year, volume, issue and pages checked against the journal PDF |

## Author confirmation still required

Confirm the original-PDF surname for the 6S reference and the historical Endomondo author attribution/access date. Review citation-to-claim support in the final text. Do not describe this metadata audit as a comprehensive full-text reference audit.
