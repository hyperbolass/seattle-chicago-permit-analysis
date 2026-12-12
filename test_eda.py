
"""Small-data tests for the Seattle and Chicago permit EDA."""

import pandas as pd
import data_processing
import eda_analysis


def test_filter_seattle():
    """Keep only new Seattle building permits in 2021-2024."""
    data = pd.DataFrame({
        'permitnum': ['A', 'B', 'C', 'D'],
        'issueddate': [
            '2021-01-01', '2024-12-31', '2023-05-10', '2025-01-01'
        ],
        'permittypemapped': ['Building'] * 4,
        'permittypedesc': ['New', 'New', 'Addition/Alteration', 'New']
    })
    result = data_processing.filter_seattle(data)
    assert len(result) == 2
    assert list(result['permitnum']) == ['A', 'B']


def test_filter_chicago():
    """Keep only new Chicago construction permits in 2021-2024."""
    data = pd.DataFrame({
        'id': ['A', 'B', 'C', 'D'],
        'issue_date': [
            '2021-01-01', '2024-12-31', '2023-05-10', '2025-01-01'
        ],
        'permit_type': [
            'PERMIT - NEW CONSTRUCTION',
            'PERMIT - NEW CONSTRUCTION',
            'PERMIT - SIGNS',
            'PERMIT - NEW CONSTRUCTION'
        ]
    })
    result = data_processing.filter_chicago(data)
    assert len(result) == 2
    assert list(result['id']) == ['A', 'B']


def test_missing_summary():
    """Count missing values and calculate missing percentages."""
    data = pd.DataFrame({
        'applieddate': ['2021-01-01', None, '2021-03-01', '2021-04-01'],
        'issueddate': ['2021-01-02', '2021-02-02', None, '2021-04-02']
    })
    counts, percentages = data_processing.missing_summary(data)
    assert counts['applieddate'] == 1
    assert counts['issueddate'] == 1
    assert percentages['applieddate'] == 25
    assert percentages['issueddate'] == 25


def test_valid_dates():
    """Remove rows without a requested application date."""
    data = pd.DataFrame({
        'id': ['A', 'B', 'C'],
        'applieddate': ['2021-01-01', None, '2021-03-01']
    })
    result = data_processing.valid_dates(data, 'applieddate')
    assert len(result) == 2
    assert list(result['id']) == ['A', 'C']


def test_yearly_count():
    """Count the number of permits in each year."""
    data = pd.DataFrame({
        'issueddate': [
            '2021-01-01', '2021-05-10', '2022-03-01',
            '2022-06-15', '2022-09-20'
        ]
    })
    result = eda_analysis.yearly_count(data, 'issueddate')
    assert result[2021] == 2
    assert result[2022] == 3


def test_monthly_count():
    """Count by year and month without mixing different years."""
    data = pd.DataFrame({
        'issueddate': [
            '2021-01-01', '2021-01-20', '2021-02-01', '2022-01-01'
        ]
    })
    result = eda_analysis.monthly_count(data, 'issueddate')
    assert result[(2021, 1)] == 2
    assert result[(2021, 2)] == 1
    assert result[(2022, 1)] == 1
    assert len(result) == 3


def test_processing_days():
    """Keep valid, nonnegative durations and exclude invalid dates."""
    data = pd.DataFrame({
        'id': ['A', 'B', 'C', 'D'],
        'applied': ['2024-01-01', '2024-02-10', None, 'not-a-date'],
        'issued': ['2024-01-11', '2024-02-01', '2024-03-01', '2024-04-01']
    })
    result = data_processing.processing_days(data, 'applied', 'issued')
    assert list(result['id']) == ['A']
    assert result.iloc[0]['processing_days'] == 10


def test_processing_validity_test():
    """Check the validity statistic and bounded sensitivity medians."""
    seattle = pd.DataFrame({
        'processing_days': [10, 20, 1000]
    })
    chicago = pd.DataFrame({
        'processing_days': [1, 2, 3]
    })
    result = eda_analysis.processing_validity_test(
        seattle, chicago, maximum=730
    )
    assert result['rank_biserial_effect'] == 1
    assert result['seattle_median_days'] == 20
    assert result['chicago_median_days'] == 2
    assert result['seattle_sensitivity_median'] == 15
    assert result['chicago_sensitivity_median'] == 2
    assert result['seattle_sensitivity_size'] == 2
    assert result['chicago_sensitivity_size'] == 3


def test_trim_outliers():
    """Remove processing times above the 99th percentile."""
    data = pd.DataFrame({
        'processing_days': [1] * 99 + [1000]
    })
    result = data_processing.trim_outliers(data)
    assert len(result) == 99
    assert result['processing_days'].max() == 1


def main():
    """Run every test when this module is executed directly."""
    tests = [
        test_filter_seattle,
        test_filter_chicago,
        test_missing_summary,
        test_valid_dates,
        test_yearly_count,
        test_monthly_count,
        test_processing_days,
        test_processing_validity_test,
        test_trim_outliers
    ]
    for test in tests:
        test()
        print(test.__name__ + ' passed')
    print('All tests passed.')


if __name__ == '__main__':
    main()
