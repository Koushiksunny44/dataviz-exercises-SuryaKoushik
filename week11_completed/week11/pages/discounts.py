# Diagnose: are discounts linked with lower profit margins?
import streamlit as st
from utils import load_data

df = load_data()
period = f"{df['order_year'].min()}–{df['order_year'].max()}"

discounted = df[df['discount'] > 0]
full_price = df[df['discount'] == 0]

share = discounted['sales'].sum() / df['sales'].sum()
discount_margin = discounted['profit'].sum() / discounted['sales'].sum()
full_margin = full_price['profit'].sum() / full_price['sales'].sum()
gap_pts = (discount_margin - full_margin) * 100
loss_lines = df['profit'].lt(0).sum()

st.title('How do discounts affect profit?')
st.caption(f'All Superstore order lines, {period}.')

c1, c2, c3 = st.columns(3)
c1.metric('Sales sold at a discount', f'{share:.1%}', border=True)
c2.metric('Discounted profit margin', f'{discount_margin:.1%}',
          f'{gap_pts:+.1f} pts vs full price',
          delta_color='orange' if gap_pts < 0 else 'blue', border=True)
c3.metric('Loss-making order lines', f'{loss_lines:,}', border=True)
