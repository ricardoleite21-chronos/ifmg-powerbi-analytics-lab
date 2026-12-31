![IFMG Power BI Analytics Lab](assets/header.svg)

[![Power BI](https://img.shields.io/badge/Power%20BI-PBIP-F2C811?logo=powerbi&logoColor=black)](powerbi/IFMG_Analytics.pbip)
![Power Query](https://img.shields.io/badge/Power%20Query-M-217346)
![DAX](https://img.shields.io/badge/DAX-measures-4472C4)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
[![Quality CI](https://github.com/ricardoleite21-chronos/ifmg-powerbi-analytics-lab/actions/workflows/quality.yml/badge.svg)](https://github.com/ricardoleite21-chronos/ifmg-powerbi-analytics-lab/actions/workflows/quality.yml)
![Python coverage target](https://img.shields.io/badge/Python%20coverage%20target-100%25-2E7D32)
[![IFMG course](https://img.shields.io/badge/IFMG-40h%20course-00806A)](certificates/IFMG_PowerBI_Public_Copy.pdf)

# IFMG Power BI Analytics Lab

**From raw datasets to validated, decision-ready insights.**

A practical portfolio project based on the 40-hour continuing education course *Análise e Visualização de Dados com Power BI*, delivered by Instituto Federal de Minas Gerais (IFMG). It consolidates three independent analytical domains in a version-controlled Power BI project and adds reproducible data preparation, metric reconciliation and automated structural tests.

[Português](README.pt-BR.md) · [Course mapping](docs/COURSE_MAP.md) · [Data provenance](docs/DATA_PROVENANCE.md) · [Certificate (protected copy)](certificates/IFMG_PowerBI_Public_Copy.pdf)

## Analytical scope

| Domain | Source population | Included in the analytical model | Decisions supported |
|---|---:|---:|---|
| Geography | 252 country/territory entries | 249 with a sub-region code | Compare geographic groupings and development flags |
| Fact-checking | 4,921 fact-checks, four sources | 19 source–category groups | Measure coverage and the availability of video links |
| Financial performance | 700 sales sample records | 607 transactions, 598 aggregate rows | Compare sales, profit and margin by country, product, segment and year |

The datasets represent separate concepts and are intentionally **not joined**. The model uses independent tables and explicit measures; a selection within one analytical domain should not be interpreted as a filter on an unrelated domain.

## Architecture

```mermaid
flowchart LR
  A[Original course files] --> B[Python preparation and privacy filtering]
  B --> C[Versioned aggregate CSVs]
  C --> D[Offline validation]
  C --> E[PBIP generator]
  E --> F[Power Query M]
  F --> G[Semantic model / DAX]
  G --> H[Three report pages]
  H -. Optional .-> I[Power BI Service]
```

Each committed CSV is embedded byte-for-byte in a Power Query partition, making the report refresh portable without a machine-specific path, credentials or a remote data source. A separate preparation script regenerates shareable aggregates from authorised local originals; raw course files and news text are not distributed.

## Portfolio results

- **249** geographic entries with a sub-region code.
- **4,921** fact-checks, including **996** with a non-empty video link (20.24%).
- **US$103,335,548.38** in sales and **US$14,778,947.38** in profit, after excluding Montana as specified in the financial exercise.
- **14.30%** profit margin; Paseo is the highest-profit product.

![Financial analysis preview](assets/financial-preview.png)

*The image is a static chart portfolio preview derived from the source data, not a rendered Power BI capture. The editable PBIP contains an Azure Maps visual and differs from the static preview.*

## Quick start

1. Download/clone the repository. Open [powerbi/IFMG_Analytics.pbip](powerbi/IFMG_Analytics.pbip) using a current version of Power BI Desktop for Windows (enable project/PBIR support if prompted).
2. Select **Refresh** and review Geography, Fact-checking and Financial performance.
3. Use **Save As** to create a local PBIX file if required. Azure Maps needs connectivity and may be governed by tenant settings.
4. For reproducible local data and model checks:

```bash
python src/validate.py
python -m pip install -r requirements-ci.txt
python -m pytest -q -W error tests
python src/build_report.py
```

The report generator and metric reconciliation use Python's standard library only; the automated tests also exercise Excel preparation using openpyxl. To regenerate aggregates from the original course files, install the optional Excel reader and provide your own authorised file paths:

```bash
python -m pip install -r requirements-prepare.txt
python src/prepare.py --countries /path/to/paises.csv --fact-checks /path/to/central_de_fatos.csv --finance "/path/to/Financial Sample.xlsx"
python src/build_report.py
python -m pytest -q -W error tests
```

The preparation step deliberately fails on missing/duplicate private URLs before creating the fact-check aggregates. Inputs should be the same editions documented in [data provenance](docs/DATA_PROVENANCE.md); different editions naturally produce different totals.

## Skills demonstrated

Business Intelligence · Data Analysis · Data Visualisation · ETL · Power Query (M) · DAX · Semantic Modelling · Data Quality · Report Design · Power BI Service · Data Privacy · Python · GitHub Actions

## Validation and deployment status

- 24 local tests passed, exercising source preparation using synthetic fixtures, exact reconciliation, embedded dataset equality, reproducible PBIP generation, visual field references and layout bounds. All 147 executable Python statements were covered locally.
- The 28 schema-bearing PBIP/PBIR artifacts were checked against their published Microsoft JSON schemas locally; no validation errors were found.
- The GitHub Actions workflow enforces 100% Python statement coverage, exact reproducibility, dependency auditing and static security checks on Linux and Windows; see the live CI badge above for the remote result.
- Desktop runtime rendering, refresh and PBIX export were **not tested** in the Linux authoring environment. Optional publishing to Power BI Service is documented, not performed. See [deployment guide](docs/DEPLOYMENT.md).
- Public certificate is a flattened, redacted evidence copy, not an official verification copy or a Microsoft professional certification.

## Author

Ricardo Oliveira Junqueira Leite · Data Engineering, Business Intelligence & DataOps  
[GitHub](https://github.com/ricardoleite21-chronos) · [LinkedIn](https://www.linkedin.com/in/ricardo-oliveira-junqueira-leite-7b0a639a/)

This is an independent educational portfolio artefact, not an official IFMG or Microsoft product. Third-party data and course materials retain their respective rights; see [data provenance](docs/DATA_PROVENANCE.md).
