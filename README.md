# seattle-chicago-permit-analysis
An analysis of building permit issuance and processing times in Seattle and Chicago (2021–2024).
## Project Overview

This project compares new-construction permit issuance and processing times in Seattle and Chicago from 2021 to 2024.

## Research Objectives

- Compare annual and monthly new-construction permit issuance trends.
- Compare permit issuance rates per 100,000 residents.
- Explore differences in application-to-issuance processing times.
- Examine how outliers and zero-day records affect the results.

## Datasets

The project uses Seattle and Chicago building permit data and 2024 ACS population estimates. Dataset sources are documented in `sources.csv`.

## Project Files

- `data_processing.py`: Data filtering, cleaning, date processing, and outlier removal.
- `eda_analysis.py`: Statistical summaries, population merging, and visualizations.
- `test_eda.py`: Tests for data-processing and analysis functions.
- `seattle_permits.csv`, `chicago_permits.csv`, and `population_acs2024.csv`: Input datasets stored in the repository root.
- `sources.csv`: Source information for the three input datasets.
- `figures/`: EDA visualizations.

## Running the Project

The project requires Python, pandas, matplotlib, and SciPy.

Install the dependencies if they are not already available:

```bash
python3 -m pip install pandas matplotlib scipy flake8
```

Run the analysis:

```bash
python3 eda_analysis.py
```

Run the tests:

```bash
python3 test_eda.py
```

Check code quality:

```bash
flake8 data_processing.py eda_analysis.py test_eda.py
```

## Result Validity

The analysis uses a two-sided Mann-Whitney U test because processing times
are strongly skewed. The null hypothesis is that the Seattle and Chicago
processing-day distributions are the same. For these data, the test gives
`p < 0.001` and a rank-biserial effect of about `0.768`; the recorded median
is 251 days for Seattle and 13 days for Chicago. Restricting both datasets to
nonnegative durations no longer than 730 days changes Seattle's median to
229.5 days and leaves Chicago's median at 13 days, so the direction of the
descriptive difference remains the same. Running the analysis writes the full
test and sensitivity results to `result_validity.csv`.

## Limitations

Processing-time definitions may differ between Seattle and Chicago. In
addition, Chicago contains many zero-day processing records, which affect the
interpretation of annual median processing times. Permits may not be fully
independent when several records belong to the same development, and the
source records are not a random sample. The statistical result therefore
describes these recorded distributions and should not be treated as proof
that one city processes permits more efficiently.
