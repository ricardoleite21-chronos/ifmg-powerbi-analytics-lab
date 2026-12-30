# Data provenance and limitations

## Geography
Source: `paises.csv` supplied in the IFMG virtual classroom. 252 source rows, 24 fields, 249 non-empty sub-region codes. The project keeps only grouped counts for continent, region, intermediate region and landlocked developing-country flag; it does not distribute the original course file. Values are a teaching snapshot and should not be treated as a current geopolitical registry.

## Central de Fatos
Source: classroom edition of `central_de_fatos.csv` (4,921 unique URLs, four sources, 13 columns). The public full research collection described by Couto et al. (2021) contains 11,647 records from six sources. This project uses the classroom subset only. The original source file is not distributed; in particular, titles, article text, author names, URLs and media links are omitted. The public aggregate contains source, category, check count and count of non-empty video links. A video link indicates presence, not accuracy or verification of the video itself.

Citation: Couto et al., *Central de Fatos* (2021), [Zenodo record](https://doi.org/10.5281/zenodo.5191798), dataset CC BY 4.0. Attribution applies to the derived fact-checking aggregates; no claim of rights over third-party article text is made.

## Financial Sample
Source: `Financial Sample.xlsx` from the classroom and Microsoft's [Financial Sample tutorial dataset](https://go.microsoft.com/fwlink/?LinkID=521962). The Excel table has 700 source records. Cleaned data excludes 93 Montana observations, standardises segments, rounds units to whole numbers, normalises the None discount label to Not applicable and renames Month Name. Financial amounts use four-decimal precision before aggregation. Groups retain country, product, segment, discount, year and month; 598 aggregate rows represent 607 source transactions. The original Excel workbook is not distributed.

## Governance
Public data files contain analytical facts and counts only. The three models represent independent domains. Raw inputs, institutional course material, credentials and complete original certificate should remain outside the repository. Archive provenance is recorded by SHA-256 in `source_manifest.json`.
