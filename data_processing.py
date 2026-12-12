"""
Name: Gates Wu
Section: AF
Course: CSE 163
This module cleans and processes building permit data from Seattle and
Chicago. It filters new construction permits, checks missing values,
calculates processing times, and removes extreme values for
sensitivity analysis.
"""

import pandas as pd


def filter_seattle(data):
    """Keep Seattle new-building permits issued from 2021 through 2024."""
    seattle_filter = (
        (data['issueddate'] >= '2021-01-01') &
        (data['issueddate'] < '2025-01-01') &
        (data['permittypemapped'] == 'Building') &
        (data['permittypedesc'] == 'New')
    )
    return data.loc[seattle_filter]


def filter_chicago(data):
    """Keep Chicago new-construction permits issued in 2021-2024."""
    chicago_filter = (
        (data['issue_date'] >= '2021-01-01') &
        (data['issue_date'] < '2025-01-01') &
        (data['permit_type'] == 'PERMIT - NEW CONSTRUCTION')
    )
    return data.loc[chicago_filter]


def missing_summary(data):
    """Return the missing-value count and percentage for each column."""
    missing = data.isnull()
    missing_count = missing.sum()
    missing_rate = missing.mean()
    missing_percent = missing_rate * 100
    return missing_count, missing_percent


def valid_dates(data, date_column):
    """Keep rows where the specified application date is not missing."""
    valid_mask = data[date_column].notnull()
    return data.loc[valid_mask]


def processing_days(data, applied_column, issued_column):
    """Calculate valid application-to-issue durations in days."""
    data = data.copy()
    applied = pd.to_datetime(data[applied_column], errors='coerce')
    issued = pd.to_datetime(data[issued_column], errors='coerce')
    difference = issued - applied
    data['processing_days'] = difference.dt.days
    valid = (
        data['processing_days'].notnull() &
        (data['processing_days'] >= 0)
    )
    return data.loc[valid]


def trim_outliers(data):
    """Remove processing times above the 99th percentile."""
    threshold = data['processing_days'].quantile(0.99)
    trimmed = data.loc[data['processing_days'] <= threshold]
    return trimmed
