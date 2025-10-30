import pandas as pd
import streamlit as st
import seaborn as sns
import matplotlib.pyplot as plt
import gdown

def set_graph_parameters():
    # General configurations
    sns.set_theme()
    plt.rcParams['figure.figsize'] = (8, 6) # Figure size
    plt.rcParams['axes.titlesize'] = 12 # Title size
    plt.rcParams['axes.labelsize'] = 10 # Label size
    plt.rcParams['xtick.labelsize'] = 10 # X-axis tick size
    plt.rcParams['ytick.labelsize'] = 10 # Y-axis tick size
    plt.rcParams['legend.fontsize'] = 10
    plt.rcParams['axes.titleweight'] = 'bold'  # Bold title


    return None

def filter_df(df):
    st.sidebar.header("Global Filters")
    filtered_df = df.copy()

    # Date filter
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    df['order_purchase_year_month'] = df['order_purchase_timestamp'].dt.to_period('M').astype(str)

    year_month_options = sorted(df['order_purchase_year_month'].unique(), reverse=True)
    selected_year_month = st.sidebar.multiselect("Select period (Year-Month)", options=year_month_options, default=year_month_options[:12])
    filtered_df = df[df['order_purchase_year_month'].isin(selected_year_month)]

    # Order status filter
    status_list = filtered_df['order_status'].unique().tolist()
    selected_status = st.sidebar.multiselect("Select order status", options=status_list, default=status_list)
    filtered_df = filtered_df[filtered_df['order_status'].isin(selected_status)]

    # State filter
    states = sorted(list(filtered_df['customer_state'].unique()))
    selected_state = st.sidebar.multiselect("Select a state", options=states, default=states)
    filtered_df = filtered_df[filtered_df['customer_state'].isin(selected_state)]

    # Filter customers and sellers dataframes
    customers_df_filter = df[df['customer_state'].isin(selected_state)]
    sellers_df_filter = df[df['seller_state'].isin(selected_state)]

    return filtered_df, customers_df_filter, sellers_df_filter

def big_numbers(c_df, s_df):
    # Big numbers
    st.subheader('General Indicators')

    total_sales = c_df['total_price'].sum() if 'total_price' in c_df.columns else 0
    total_customers = c_df['customer_unique_id'].nunique() if 'customer_unique_id' in c_df.columns else 0
    total_sellers = s_df['seller_id'].nunique() if 'seller_id' in s_df.columns else 0

    # Define 3 columns
    col1, col2, col3 = st.columns(3)
    col1.metric('Total Sales', f"${total_sales:,.2f}")
    col2.metric('Unique Customers', f"{total_customers:,.0f}")
    col3.metric('Unique Sellers', f"{total_sellers:,.0f}")
    return None

def general_views(c_df, s_df):
    # General Views
    st.subheader('Sales Overview by State')
    col1, col2, col3 = st.columns(3)

    state_sales = c_df[['customer_state','total_price']].groupby('customer_state').sum().reset_index()
    fig1, ax1 = plt.subplots()
    sns.barplot(data=state_sales, x='customer_state', y='total_price', ax=ax1)
    ax1.set_title('Total Sales by State')
    plt.xlabel('State')
    plt.ylabel('Sales ($)')
    col1.pyplot(fig1)

    state_customers = c_df[['customer_state','customer_unique_id']].groupby('customer_state').nunique().reset_index()
    fig2, ax2 = plt.subplots()
    sns.barplot(data=state_customers, x='customer_state', y='customer_unique_id', ax=ax2)
    ax2.set_title('Total Customers by State')
    plt.xlabel('States')
    plt.ylabel('Customers')
    col2.pyplot(fig2)

    state_sellers = s_df[['seller_state','seller_id']].groupby('seller_state').nunique().reset_index()
    fig3, ax3 = plt.subplots()
    sns.barplot(data=state_sellers, x='seller_state', y='seller_id', ax=ax3)
    ax3.set_title('Total Sellers by State')
    plt.xlabel('States')
    plt.ylabel('Unique Sellers')
    col3.pyplot(fig3)

    return None

def temporal_views(c_df, s_df):
    st.subheader("Temporal Views by State")
    # Filtering data by selected state
    temporal_sales = c_df[['order_purchase_year_month','total_price']].groupby('order_purchase_year_month').sum().reset_index()
    temporal_customers = c_df[['order_purchase_year_month','customer_unique_id']].groupby('order_purchase_year_month').nunique().reset_index()
    temporal_sellers = s_df[['order_purchase_year_month','seller_id']].groupby('order_purchase_year_month').nunique().reset_index()

    col1, col2, col3 = st.columns(3)
    fig1, ax1 = plt.subplots()
    sns.lineplot(data = temporal_sales, x = 'order_purchase_year_month', y = 'total_price', ax=ax1)
    ax1.set_title(f'Sales in $ per month')
    plt.xlabel('Year-Month')
    plt.ylabel('Sales ($)')
    plt.xticks(rotation = 60)
    col1.pyplot(fig1)

    fig2, ax2 = plt.subplots()
    sns.lineplot(data = temporal_customers, x = 'order_purchase_year_month', y = 'customer_unique_id', ax=ax2)
    ax2.set_title(f'Unique customers per month')
    plt.xlabel('Year-Month')
    plt.ylabel('Unique customers')
    plt.xticks(rotation = 60)
    col2.pyplot(fig2)

    fig3, ax3 = plt.subplots()
    sns.lineplot(data = temporal_sellers, x = 'order_purchase_year_month', y = 'seller_id', ax=ax3)
    ax3.set_title(f'Unique sellers per month')
    plt.xlabel('Year-Month')
    plt.ylabel('Unique sellers')
    plt.xticks(rotation = 60)
    col3.pyplot(fig3)

    return None

def revenue(df):
    st.subheader("Revenue and Average Ticket")
    col1, col2 = st.columns(2)
    # Revenue evolution over time
    revenue_data = filtered_df.groupby('order_purchase_year_month')['total_price'].sum().reset_index()
    fig, ax = plt.subplots()
    sns.lineplot(data=revenue_data, x='order_purchase_year_month', y='total_price', ax=ax)
    ax.set_title('Revenue Evolution Over Time')
    ax.set_xlabel('Month')
    ax.set_ylabel('Revenue in $')
    plt.xticks(rotation=45)
    col1.pyplot(fig)

    # Average ticket evolution over time
    average_ticket = filtered_df.groupby('order_purchase_year_month').agg(
        total_price=('total_price', 'sum'),
        order_count=('order_id', 'nunique')).reset_index()
    average_ticket['average_ticket'] = average_ticket['total_price'] / average_ticket['order_count']

    fig, ax = plt.subplots()
    sns.lineplot(data=average_ticket, x='order_purchase_year_month', y='average_ticket', ax=ax)
    ax.set_title('Average Ticket Evolution Over Time')
    ax.set_xlabel('Month')
    ax.set_ylabel('Average Ticket in $')
    plt.xticks(rotation=45)
    col2.pyplot(fig)

    return None

def delayed_orders(df):
    st.subheader("Delayed Orders Analysis")
    col1, col2 = st.columns(2)
    # Percentage of delayed orders
    filtered_df['order_delivered_customer_date'] = pd.to_datetime(filtered_df['order_delivered_customer_date'])
    filtered_df['order_estimated_delivery_date'] = pd.to_datetime(filtered_df['order_estimated_delivery_date'])
    filtered_df['delayed_order'] = (filtered_df['order_delivered_customer_date'] > filtered_df['order_estimated_delivery_date'])
    filtered_df['year_month'] = filtered_df['order_purchase_timestamp'].dt.to_period('M').astype(str)

    # Calculating the percentage of delayed orders per month
    delay_per_month = filtered_df.groupby('year_month').agg(total_orders=('order_id', 'count'),delayed_orders=('delayed_order', 'sum')).reset_index()
    delay_per_month['delay_percentage'] = (delay_per_month['delayed_orders'] / delay_per_month['total_orders']) * 100

    fig, ax = plt.subplots()
    sns.lineplot(data=delay_per_month, x='year_month', y='delay_percentage', color="Green", ax=ax)
    ax.set_title('% Delayed Orders Over Time')
    ax.set_xlabel('Month')
    ax.set_ylabel('Delay Percentage (%)')
    ax.tick_params(axis='x', rotation=45)
    col1.pyplot(fig)

    # Which states or cities have more delivery delay problems
    filtered_df['delivery_delay'] = (filtered_df['order_delivered_customer_date'] > filtered_df['order_estimated_delivery_date'])
    delays_per_state = filtered_df[filtered_df['delivery_delay']].groupby('customer_state').size().reset_index(name='delay_qty')

    fig, ax = plt.subplots()
    sns.barplot(data=delays_per_state.sort_values(by='delay_qty', ascending=False), x='customer_state', y='delay_qty', palette="Greens_r", ax=ax)
    ax.set_title('States with Most Delivery Delay Problems')
    ax.set_xlabel('State')
    ax.set_ylabel('Delay Quantity')
    plt.xticks(rotation=45)
    col2.pyplot(fig)

    return None

def categories(df):
    st.subheader("Category Analysis")
    col1, col2 = st.columns(2)

    # Top selling categories
    top_categories = filtered_df[['product_category_name','price']].groupby(['product_category_name']).sum().reset_index()
    top_categories = top_categories.sort_values(by='price', ascending=False).head(10)
    fig, ax = plt.subplots()
    sns.barplot(data=top_categories, x='price', y='product_category_name', palette="Blues_r", ax=ax)
    ax.set_title('Top 10 Best-Selling Categories')
    ax.set_xlabel('Revenue in $')
    ax.set_ylabel('Category')
    col1.pyplot(fig)

    # Average ticket per category
    average_ticket_cat = df.groupby('product_category_name').agg(
        total_price=('total_price', 'sum'),
        order_count=('order_id', 'nunique')).reset_index()
    average_ticket_cat['average_ticket'] = average_ticket_cat['total_price'] / average_ticket_cat['order_count']
    average_ticket_cat = average_ticket_cat.sort_values(by='average_ticket', ascending=False).head(10)

    # Create bar chart
    fig, ax = plt.subplots(figsize=(8,7.5))
    sns.barplot(data=average_ticket_cat, x='average_ticket', y='product_category_name', palette="Blues_r", ax=ax)
    ax.set_title("Top 10 Categories by Average Ticket")
    ax.set_xlabel("Average Ticket ($)")
    ax.set_ylabel("Category")
    col2.pyplot(fig)

    return None

def customers(df):
    st.subheader("Customer Analysis")
    col1, col2 = st.columns(2)
    # How many customers are recurring and how many buy only once
    customer_freq = filtered_df.groupby('customer_unique_id').size().reset_index(name='purchase_qty')
    customer_freq['customer_type'] = customer_freq['purchase_qty'].apply(lambda x: 'Recurring' if x > 1 else 'One-time')

    fig, ax = plt.subplots()
    sns.countplot(data=customer_freq, x='customer_type', palette="Purples_r", ax=ax)
    ax.set_title('Distribution of Recurring vs. One-time Customers')
    ax.set_xlabel("Customer Type")
    ax.set_ylabel("Quantity")
    col1.pyplot(fig)

    return None

set_graph_parameters()

file_id = "1Eur0vKnnXoJA-I35HJa7nGwrX4yMCWfE"
url = f"https://drive.google.com/uc?id={file_id}"
csv_path = "order_items_cleaned.csv"
gdown.download(url, csv_path, quiet=False)

order_items_df = pd.read_csv(csv_path)

st.set_page_config(page_title='Performance Analysis', layout='wide')

# Create tabs to organize the dashboard
tab1, tab2 = st.tabs(["Regional Analysis", "Advanced Analytics"])
 # Tab 1 - General View
with tab1:
    # Title
    st.title('Sales Analysis Dashboard by State')

    # Side Bar and filtering
    filtered_df, customers_df_filter, sellers_df_filter = filter_df(order_items_df)

     # Big numbers
    big_numbers(customers_df_filter, sellers_df_filter)

    # General Views
    general_views(customers_df_filter, sellers_df_filter)

    # Temporal views
    temporal_views(customers_df_filter, sellers_df_filter)

# Tab 2 - Advanced Analytics
with tab2:
    st.title('Strategic Insights')
    st.subheader("Advanced Analytics on Revenue and Customers")
    revenue(filtered_df)
    delayed_orders(filtered_df)
    categories(filtered_df)
    customers(filtered_df)
