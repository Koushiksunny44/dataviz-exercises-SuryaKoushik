# pages/products.py — Diagnose: "Which products make and lose money?"
# Squiggle level 2: one level DOWN from the overview — from the whole company
# to product categories and sub-categories
import streamlit as st
import plotly.express as px
from utils import load_data

df = load_data()
period = f"{df['order_year'].min()}–{df['order_year'].max()}"
sub = (df.groupby(['category', 'sub_category'], as_index=False)[['sales', 'profit']].sum()
         .assign(margin=lambda d: d['profit'] / d['sales'])
         .sort_values('profit'))
sub['result'] = sub['profit'].lt(0).map({True: 'Loss', False: 'Profit'})
losers = sub[sub['result'] == 'Loss']

st.title('Which products make and lose money?')
st.caption(f'All Superstore orders, {period}.')

# KPI band — the page's question in three numbers
c1, c2, c3 = st.columns(3)
c1.metric('Loss-making sub-categories', f'{len(losers)} of {len(sub)}',
          border=True, height='stretch')
c2.metric('Profit lost on them', f"${-losers['profit'].sum():,.0f}",
          border=True, height='stretch')
# delta must START with '-' for Streamlit to draw a down arrow ('$-17,725' reads as up)
c3.metric('Biggest loss', losers.iloc[0]['sub_category'],
          f"-${-losers.iloc[0]['profit']:,.0f}", delta_color='orange',
          border=True, height='stretch')

tab_sub, tab_region = st.tabs(['Sub-categories', 'Category × region'])

with tab_sub:
    fig = px.bar(sub, x='profit', y='sub_category', orientation='h', color='result',
                 color_discrete_map={'Profit': '#2E75B6', 'Loss': '#E07B39'},
                 category_orders={'sub_category': sub['sub_category'].tolist()},  # sorted by profit
                 custom_data=['category', 'sales', 'margin'],
                 labels={'profit': 'Profit', 'sub_category': ''},
                 title=f'Profit by sub-category, {period}',
                 template='plotly_white', height=560)
    fig.update_traces(marker_line_width=0,
                      hovertemplate='%{y} (%{customdata[0]}): profit %{x:$,.0f} on sales '
                                    '%{customdata[1]:$,.0f}, margin %{customdata[2]:.1%}'
                                    '<extra></extra>')
    fig.update_layout(showlegend=False, title_x=0, bargap=0.25,
                      margin={'l': 10, 'r': 10, 't': 60, 'b': 10})
    fig.update_xaxes(title=None, tickformat='$,.0f',
                     zeroline=True, zerolinecolor='slategrey', zerolinewidth=1.5)  # break-even
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, width='stretch')

with tab_region:
    totals = df.groupby(['category', 'region'])[['sales', 'profit']].sum()
    margin = (totals['profit'] / totals['sales']).unstack('region')   # category x region

    # BBD DIVERGING continuous scale centred on zero: orange = loss, white = break-even,
    # blue = profit (CVD-safe, unlike a red-green scale)
    fig = px.imshow(margin, text_auto='.1%', aspect='auto',
                    color_continuous_scale=['#E07B39', 'white', '#2E75B6'],
                    color_continuous_midpoint=0,
                    labels={'x': '', 'y': '', 'color': 'Margin'},
                    title=f'Profit margin by category and region, {period}',
                    template='plotly_white')
    fig.update_traces(hovertemplate='%{y} in %{x}: %{z:.1%} margin<extra></extra>',
                      textfont_size=14, xgap=3, ygap=3)       # white gaps separate the cells
    fig.update_layout(height=360, title_x=0,
                      coloraxis_colorbar={'tickformat': '.0%', 'thickness': 12, 'title': None},
                      margin={'l': 10, 'r': 10, 't': 90, 'b': 10})
    fig.update_xaxes(side='top', showgrid=False)   # column labels read first, like a table
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, width='stretch')
