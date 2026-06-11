import streamlit as pd_stream  
import pandas as pd
import numpy as np
import datetime
import plotly.express as px

@pd_stream.cache_data
def generate_ecommerce_data():
    np.random.seed(42)
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Pune', 'Chennai', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Lucknow']
    categories = ['Electronics', 'Clothing', 'Home Decor', 'Beauty Products', 'Sports Wear']
    payment_methods = ['UPI', 'Credit Card', 'Debit Card', 'Net Banking', 'Cash']
    start_date = datetime.date(2026, 1, 1)
    
    data = {
        'Order_ID': [f"ORD{1000 + i}" for i in range(500)],
        'Date': [start_date + datetime.timedelta(days=int(np.random.randint(0, 150))) for i in range(500)],
        'City': [np.random.choice(cities) for i in range(500)],
        'Category': [np.random.choice(categories) for i in range(500)],
        'Sales': [round(float(np.random.uniform(500, 15000)), 2) for i in range(500)],
        'Quantity': [int(np.random.randint(1, 6)) for i in range(500)],
        'Payment_Mode': [np.random.choice(payment_methods) for i in range(500)]
    }
    df = pd.DataFrame(data)
    df['Profit'] = round(df['Sales'] * np.random.uniform(0.1, 0.3, len(df)), 2)
    return df

raw_df = generate_ecommerce_data()

pd_stream.set_page_config(page_title="E-Commerce Sales Analytics", layout="wide")
pd_stream.title("🛍️ Corporate E-Commerce Sales Performance Dashboard")
pd_stream.markdown("---")

pd_stream.sidebar.header("🎯 Executive Filter Panel")
min_date = raw_df['Date'].min()
max_date = raw_df['Date'].max()
start_filter, end_filter = pd_stream.sidebar.date_input("Select Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)

selected_cities = pd_stream.sidebar.multiselect("Select Cities", options=sorted(raw_df['City'].unique()), default=sorted(raw_df['City'].unique()))
selected_categories = pd_stream.sidebar.multiselect("Select Product Categories", options=sorted(raw_df['Category'].unique()), default=sorted(raw_df['Category'].unique()))

filtered_df = raw_df[(raw_df['Date'] >= start_filter) & (raw_df['Date'] <= end_filter) & (raw_df['City'].isin(selected_cities)) & (raw_df['Category'].isin(selected_categories))]

total_sales = filtered_df['Sales'].sum()
total_profit = filtered_df['Profit'].sum()
total_orders = len(filtered_df)
avg_order_val = total_sales / total_orders if total_orders > 0 else 0

kpi_col1, kpi_col2, kpi_col3, kpi_col4 = pd_stream.columns(4)
kpi_col1.metric("Total Revenue", f"₹{total_sales:,.2f}")
kpi_col2.metric("Total Profit", f"₹{total_profit:,.2f}")
kpi_col3.metric("Total Orders Placed", f"{total_orders}")
kpi_col4.metric("Avg Order Value (AOV)", f"₹{avg_order_val:,.2f}")
pd_stream.markdown("---")

chart_row1_col1, chart_row1_col2 = pd_stream.columns(2)
chart_row2_col1, chart_row2_col2 = pd_stream.columns(2)

sales_trend = filtered_df.groupby('Date')['Sales'].sum().reset_index()
fig1 = px.line(sales_trend, x='Date', y='Sales', title="Daily Revenue Trends", markers=True)
chart_row1_col1.plotly_chart(fig1, use_container_width=True)

cat_sales = filtered_df.groupby('Category')['Sales'].sum().reset_index().sort_values(by='Sales', ascending=False)
fig2 = px.bar(cat_sales, x='Category', y='Sales', title="Revenue by Product Category", color='Category')
chart_row1_col2.plotly_chart(fig2, use_container_width=True)

city_sales = filtered_df.groupby('City')['Sales'].sum().reset_index().sort_values(by='Sales', ascending=True)
fig3 = px.bar(city_sales, x='Sales', y='City', orientation='h', title="Sales Performance across 10 Cities", color='Sales')
chart_row2_col1.plotly_chart(fig3, use_container_width=True)

fig4 = px.scatter(filtered_df, x='Sales', y='Profit', color='Category', size='Quantity', title="Sales vs. Profit Margin Core Analysis")
chart_row2_col2.plotly_chart(fig4, use_container_width=True)

payment_distribution = filtered_df.groupby('Payment_Mode')['Order_ID'].count().reset_index()
fig5 = px.pie(payment_distribution, values='Order_ID', names='Payment_Mode', hole=0.4, title="Transaction Volume by Payment Method")
pd_stream.plotly_chart(fig5, use_container_width=True)

pd_stream.markdown("### 🔍 Filtered Records Sandbox View")
pd_stream.dataframe(filtered_df, use_container_width=True)