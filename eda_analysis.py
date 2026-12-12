import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
import data_processing


def yearly_count(data, date_column):
    """Return the number of permits issued in each year."""
    data = data.copy()
    dates = pd.to_datetime(data[date_column])
    data['year'] = dates.dt.year
    grouped = data.groupby('year')
    counts = grouped.size()
    return counts


def monthly_count(data, date_column):
    """Return the number of permits issued in each month."""
    data = data.copy()
    dates = pd.to_datetime(data[date_column])
    data['year'] = dates.dt.year
    data['month'] = dates.dt.month
    grouped = data.groupby(['year', 'month'])
    counts = grouped.size()
    return counts


def plot_monthly_counts(seattle_monthly, chicago_monthly):
    """Plot monthly permit counts for Seattle and Chicago."""
    months = range(1, 49)
    plt.figure()
    plt.plot(months, seattle_monthly, label='Seattle')
    plt.plot(months, chicago_monthly, label='Chicago')
    plt.title('Monthly New Construction Permits (2021-2024)')
    plt.xlabel('Month (Jan 2021 = 1)')
    plt.ylabel('Number of Permits')
    plt.legend()
    plt.savefig('monthly_permits.png')
    plt.close()


def merge_population(yearly_counts, population, city):
    """Merge annual permit counts with city population."""
    yearly_table = pd.DataFrame({
        'year': yearly_counts.index,
        'permits': yearly_counts.values,
        'city': city
    })
    merged = yearly_table.merge(population, on='city')
    merged['per_100k'] = (
        merged['permits'] / merged['population'] * 100000
    )
    return merged


def plot_per_100k(seattle_merged, chicago_merged):
    """Plot annual permits per 100,000 residents using merged data."""
    plt.figure()
    plt.plot(
        seattle_merged['year'], seattle_merged['per_100k'],
        label='Seattle'
    )
    plt.plot(
        chicago_merged['year'], chicago_merged['per_100k'],
        label='Chicago'
    )
    plt.title('New Construction Permits per 100,000 Residents')
    plt.xlabel('Year')
    plt.xticks([2021, 2022, 2023, 2024])
    plt.ylabel('Permits per 100,000 Residents')
    plt.legend()
    plt.savefig('permits_per_100k.png')
    plt.close()


def plot_processing_time(data, city, filename):
    """Plot the distribution of processing days."""
    plt.figure()
    plt.hist(data['processing_days'], bins=30)
    plt.title(city + ' Processing Time Distribution')
    plt.xlabel('Processing Time (Days)')
    plt.ylabel('Number of Permits')
    plt.savefig(filename)
    plt.close()


def yearly_validity_summary(data, date_column):
    """Summarize processing times and zero-day records by year."""
    data = data.copy()

    dates = pd.to_datetime(data[date_column])
    data['year'] = dates.dt.year
    data['is_zero'] = data['processing_days'] == 0

    grouped = data.groupby('year')

    summary = pd.DataFrame({
        'count': grouped['processing_days'].count(),
        'median_days': grouped['processing_days'].median(),
        'zero_day_count': grouped['is_zero'].sum()
    })

    summary['zero_day_percent'] = (
        summary['zero_day_count'] / summary['count'] * 100
    )

    return summary


def processing_validity_test(seattle, chicago, maximum=730):
    """Test the processing-time difference and run a sensitivity check."""
    seattle_days = seattle['processing_days'].dropna()
    chicago_days = chicago['processing_days'].dropna()
    test = mannwhitneyu(
        seattle_days, chicago_days, alternative='two-sided'
    )
    effect = (
        2 * float(test.statistic)
        / (len(seattle_days) * len(chicago_days))
        - 1
    )
    seattle_sensitive = seattle_days.loc[seattle_days <= maximum]
    chicago_sensitive = chicago_days.loc[chicago_days <= maximum]
    return pd.Series({
        'test': 'Two-sided Mann-Whitney U',
        'null_hypothesis': (
            'Seattle and Chicago processing-day distributions are the same.'
        ),
        'u_statistic': float(test.statistic),
        'p_value': float(test.pvalue),
        'rank_biserial_effect': effect,
        'seattle_median_days': seattle_days.median(),
        'chicago_median_days': chicago_days.median(),
        'sensitivity_maximum_days': maximum,
        'seattle_sensitivity_median': seattle_sensitive.median(),
        'chicago_sensitivity_median': chicago_sensitive.median(),
        'seattle_sample_size': len(seattle_days),
        'chicago_sample_size': len(chicago_days),
        'seattle_sensitivity_size': len(seattle_sensitive),
        'chicago_sensitivity_size': len(chicago_sensitive)
    })


def main():
    """Read the CSV files, analyze permits, and save results."""
    seattle = pd.read_csv('seattle_permits.csv')
    chicago = pd.read_csv('chicago_permits.csv', dtype={'id': str})
    population = pd.read_csv('population_acs2024.csv')

    seattle_new = data_processing.filter_seattle(seattle)
    chicago_new = data_processing.filter_chicago(chicago)

    seattle_missing_count, seattle_missing_percent = (
        data_processing.missing_summary(seattle_new)
    )
    chicago_missing_count, chicago_missing_percent = (
        data_processing.missing_summary(chicago_new)
    )
    pd.DataFrame({
        'missing_count': seattle_missing_count,
        'missing_percent': seattle_missing_percent
    }).to_csv('seattle_missing_summary.csv')
    pd.DataFrame({
        'missing_count': chicago_missing_count,
        'missing_percent': chicago_missing_percent
    }).to_csv('chicago_missing_summary.csv')

    # Count issued permits by year and by month.
    seattle_yearly = yearly_count(seattle_new, 'issueddate')
    chicago_yearly = yearly_count(chicago_new, 'issue_date')
    seattle_monthly = monthly_count(seattle_new, 'issueddate')
    chicago_monthly = monthly_count(chicago_new, 'issue_date')
    plot_monthly_counts(seattle_monthly, chicago_monthly)

    seattle_merged = merge_population(
        seattle_yearly, population, 'Seattle'
    )
    chicago_merged = merge_population(
        chicago_yearly, population, 'Chicago'
    )
    plot_per_100k(seattle_merged, chicago_merged)
    seattle_merged.to_csv('seattle_yearly_summary.csv', index=False)
    chicago_merged.to_csv('chicago_yearly_summary.csv', index=False)

    seattle_valid = data_processing.valid_dates(
        seattle_new, 'applieddate'
    )
    chicago_valid = data_processing.valid_dates(
        chicago_new, 'application_start_date'
    )
    seattle_processed = data_processing.processing_days(
        seattle_valid, 'applieddate', 'issueddate')
    chicago_processed = data_processing.processing_days(
        chicago_valid, 'application_start_date', 'issue_date'
    )
    seattle_validity = yearly_validity_summary(
        seattle_processed, 'issueddate'
    )
    chicago_validity = yearly_validity_summary(
        chicago_processed, 'issue_date'
    )
    seattle_validity.to_csv('seattle_validity.csv')
    chicago_validity.to_csv('chicago_validity.csv')

    validity_test = processing_validity_test(
        seattle_processed, chicago_processed
    )
    validity_test.to_csv('result_validity.csv', header=['value'])
    print('Result validity')
    print(validity_test)

    # Compare Chicago medians with and without zero-day records.
    chicago_positive = chicago_processed.loc[
        chicago_processed['processing_days'] > 0
    ]
    chicago_positive_summary = yearly_validity_summary(
        chicago_positive, 'issue_date'
    )
    chicago_comparison = pd.DataFrame({
        'original_median': chicago_validity['median_days'],
        'positive_median': chicago_positive_summary['median_days'],
        'zero_day_percent': chicago_validity['zero_day_percent']
    })
    print(chicago_comparison)
    chicago_comparison.to_csv('chicago_comparison.csv')
    seattle_summary = seattle_processed['processing_days'].describe()
    chicago_summary = chicago_processed['processing_days'].describe()
    seattle_summary.to_csv('seattle_processing_summary.csv')
    chicago_summary.to_csv('chicago_processing_summary.csv')
    plot_processing_time(
        seattle_processed, 'Seattle', 'seattle_processing.png'
    )
    plot_processing_time(
        chicago_processed, 'Chicago', 'chicago_processing.png'
    )

    seattle_trimmed = data_processing.trim_outliers(seattle_processed)
    chicago_trimmed = data_processing.trim_outliers(chicago_processed)
    seattle_trimmed['processing_days'].describe().to_csv(
        'seattle_trimmed_summary.csv'
    )
    chicago_trimmed['processing_days'].describe().to_csv(
        'chicago_trimmed_summary.csv'
    )
    plot_processing_time(
        seattle_trimmed, 'Seattle Trimmed', 'seattle_trimmed.png'
    )
    plot_processing_time(
        chicago_trimmed, 'Chicago Trimmed', 'chicago_trimmed.png'
    )


if __name__ == '__main__':
    main()
