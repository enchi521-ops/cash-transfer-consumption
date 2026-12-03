"""Paths, industry lists, figure style, file reading and holiday bundles shared by the notebooks."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent   # project root (one level above src/)
PROCESSED = ROOT / 'data/processed'
TABLES = ROOT / 'data/tables'                   # tables exported by each notebook for the reports
FIGURES = ROOT / 'reports/figures'              # figures saved by the notebooks for the reports

# The 11 industries common to both countries
# (row order in figures: 3 eligible, 3 ineligible, other, 3 goods, online)
COMMON = ['Restaurants', 'Supermarkets', 'Convenience stores',
          'Department stores', 'Hypermarkets', 'Non-store retail',
          'Fuel', 'Clothing', 'Electronics & telecom', 'Pharmacy & cosmetics', 'Online total']
# Industries used for the gap: 3 coupon-eligible vs 3 coupon-ineligible store types
H1 = ['Restaurants', 'Supermarkets', 'Convenience stores', 'Department stores', 'Hypermarkets', 'Non-store retail']
PAYOUT = ['1st', '2nd', 'payout']    # payout window (Korea rounds 1 and 2, Taiwan payout)
AFTER = ['payout_late', 'after']     # after the payout window

# Report figure style: greyscale + Times New Roman (see reports/report_format.txt)
INK, DARK, MID, LIGHT = '#000000', '#404040', '#8c8c8c', '#d9d9d9'
COUNTRY = {'KR': DARK, 'TW': MID}                  # colour of each country in figures
MARKER = {'KR': 'o', 'TW': 's'}                    # marker of each country in figures
FIG_STYLE = {
    'font.family': 'Times New Roman',
    'font.size': 10,
    'axes.titlesize': 10,
    'axes.titleweight': 'bold',
    'axes.linewidth': 0.8,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.frameon': False,
    'figure.dpi': 110,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
}


def set_figure_style():
    """Apply the report figure style to matplotlib and create the figure and table folders."""
    import matplotlib.pyplot as plt
    plt.rcParams.update(FIG_STYLE)
    FIGURES.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)


def save_tables(file_name, tables):
    """Save the tables of one notebook as sheets of one Excel workbook in data/tables/.

    Input: file_name = workbook name (e.g. '04_eda.xlsx'), tables = {sheet name: DataFrame}
    The reports read their tables from these sheets, so every number in a report comes from a notebook.
    """
    TABLES.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(TABLES / file_name) as writer:
        for sheet, table in tables.items():
            table.to_excel(writer, sheet_name=sheet)
    return TABLES / file_name


def read_processed(file_name):
    """Read a monthly CSV from data/processed/ (kr_monthly, tw_monthly, panel_common).

    code is read as text so that leading zeros are kept; date is parsed as a date.
    """
    return pd.read_csv(PROCESSED / file_name, encoding='utf-8-sig', dtype={'code': str}, parse_dates=['date'])


def holiday_bundle(df):
    """Return the holiday-bundle number (month) of each row.

    Lunar New Year (January or February) and Korean Chuseok (September or October) move between
    months from year to year, so the two months are treated as one bundle.
    Ordinary months keep their own number; February -> 1, Korean October -> 9.

    Input: a table with date and country columns
    Output: a Series of the same length as df (values 1-12, int64)
    """
    month = df['date'].dt.month
    bundle = month.copy()
    bundle[month == 2] = 1
    bundle[(df['country'] == 'KR') & (month == 10)] = 9
    return bundle.astype('int64')   # dt.month is int32; match the saved files (int64)


def add_yoy_holiday(panel):
    """Return a new table with the holiday-adjusted year-on-year change yoy_holiday (%) (same as 04, Section 2).

    The two holiday months (January-February, and September-October in Korea) are compared with the same
    bundle a year earlier using their two-month total, and both months get the same value.
    A two-month bundle with only one month available (e.g. at the end of the data) is left empty.

    Input: a table with country, common_ids, date and value columns (one series = 1 country + 1 industry)
    Output: the table sorted by country, industry and date, with a yoy_holiday column added
    """
    panel = panel.sort_values(['country', 'common_ids', 'date']).reset_index(drop=True)
    month = panel['date'].dt.month
    keys = [panel['country'], panel['common_ids'], panel['date'].dt.year, holiday_bundle(panel)]
    bundle_value = panel.groupby(keys)['value'].transform('sum')
    bundle_n = panel.groupby(keys)['value'].transform('size')

    in_pair = month.isin([1, 2]) | ((panel['country'] == 'KR') & month.isin([9, 10]))
    bundle_value[in_pair & (bundle_n < 2)] = None

    series = [panel['country'], panel['common_ids']]
    panel['yoy_holiday'] = bundle_value.groupby(series).pct_change(12, fill_method=None) * 100
    return panel
