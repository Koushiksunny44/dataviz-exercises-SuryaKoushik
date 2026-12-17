# utils.py — shared by every page: one cached loader + one KPI definition
import pandas as pd
import streamlit as st
from pathlib import Path

# px.choropleth(locationmode='USA-states') needs two-letter codes, the file has
# full state names.
STATE_CODES = {
    'Alabama': 'AL', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA',
    'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
    'District of Columbia': 'DC', 'Florida': 'FL', 'Georgia': 'GA', 'Idaho': 'ID',
    'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS',
    'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
    'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN',
    'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE',
    'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ',
    'New Mexico': 'NM', 'New York': 'NY', 'North Carolina': 'NC',
    'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK', 'Oregon': 'OR',
    'Pennsylvania': 'PA', 'Rhode Island': 'RI', 'South Carolina': 'SC',
    'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT',
    'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA',
    'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY',
}



# load + prepare ONCE: every page calls load_data(), Streamlit runs it once and
# serves the cached result to every page and every rerun
#
@st.cache_data
def load_data():
    path = Path(__file__).resolve().parent.parent / 'data' / 'superstore.csv'
    df = pd.read_csv(path, encoding='cp1252',                 # file is not UTF-8
                     parse_dates=['Order Date', 'Ship Date'],
                     date_format='%m/%d/%Y',                   # US dates: month first
                     dtype={'Postal Code': str})
    
    # centralised data cleaning
    df.columns = df.columns.str.lower().str.replace(r'[ -]', '_', regex=True)
    return df.assign(
        postal_code=df['postal_code'].str.zfill(5),            # 5408 -> '05408'
        order_year=df['order_date'].dt.year,
        order_month=df['order_date'].dt.to_period('M').dt.to_timestamp(),
        state_code=df['state'].map(STATE_CODES),
    )


# metric definitions written ONCE --  margin is total profit / total sales for any group

def kpis(df):
    sales, profit = df['sales'].sum(), df['profit'].sum()
    return {'sales': sales, 'profit': profit, 'margin': profit / sales,
            'orders': df['order_id'].nunique()}









