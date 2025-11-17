import streamlit as st
import pandas as pd
import plotly.express as px


@st.cache_data
def load_data():
    orders_fact = pd.read_csv("data/orders_fact.csv")
    customers_dim = pd.read_csv("data/customers_dim.csv")
    products_dim = pd.read_csv("data/products_dim.csv")

    orders_fact["order_date"] = pd.to_datetime(orders_fact["order_date"])

    df = (
        orders_fact
        .merge(customers_dim, on="customer_id", how="left")
        .merge(products_dim, on="product_id", how="left")
    )

    return orders_fact, customers_dim, products_dim, df

orders_fact, customers_dim, products_dim, df = load_data()

st.sidebar.title(" E-Commerce BI Dashboard")
page = st.sidebar.radio("Navigation", [
    "Home",
    "Sales Overview",
    "Customers Analysis",
    "Products Analysis"
])

if page == "Home":
    st.title(" E-Commerce BI Dashboard")
    st.subheader("Welcome Ninad! Explore analytics across sales, customers, and products.")

    st.write("""
        ### 📘 Dashboard Pages  
        **1. Sales Overview** → Revenue, trends, KPIs  
        **2. Customers Analysis** → Top customers, segmentation  
        **3. Products Analysis** → Best sellers, category performance  
    """)

elif page == "Sales Overview":
    st.title("Sales Overview")

    st.sidebar.subheader("Filters")
    start_date = st.sidebar.date_input("Start Date", df["order_date"].min())
    end_date = st.sidebar.date_input("End Date", df["order_date"].max())

    df_filtered = df[(df["order_date"] >= pd.to_datetime(start_date)) & 
                     (df["order_date"] <= pd.to_datetime(end_date))]

    total_revenue = df_filtered["total_amount"].sum()
    total_orders = len(df_filtered)
    avg_order_value = total_revenue / total_orders if total_orders else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Revenue", f"${total_revenue:,.2f}")
    col2.metric("Total Orders", total_orders)
    col3.metric("Avg Order Value", f"${avg_order_value:,.2f}")

    daily = df_filtered.groupby("order_date")["total_amount"].sum().reset_index()
    fig1 = px.line(daily, x="order_date", y="total_amount", title=" Revenue Over Time")
    st.plotly_chart(fig1, use_container_width=True)

    cat_rev = df_filtered.groupby("category")["total_amount"].sum().reset_index()
    fig2 = px.bar(cat_rev, x="category", y="total_amount", title=" Revenue by Category")
    st.plotly_chart(fig2, use_container_width=True)

    top_products = df_filtered.groupby("product_name")["total_amount"].sum().nlargest(5).reset_index()
    fig3 = px.pie(top_products, names="product_name", values="total_amount", title=" Top Selling Products")
    st.plotly_chart(fig3, use_container_width=True)


elif page == "Customers Analysis":
    st.title("Customer Analysis")

    st.subheader("Top Customers by Revenue")
    cust_rev = df.groupby(["customer_id", "customer_name"])["total_amount"].sum().reset_index()
    cust_rev = cust_rev.sort_values("total_amount", ascending=False)

    st.dataframe(cust_rev.head(10))

    fig4 = px.bar(
        cust_rev.head(10), 
        x="customer_name", y="total_amount", 
        title=" Top 10 Customers"
    )
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Customer Activity")
    cust_orders = df.groupby("customer_name")["order_id"].nunique().reset_index()
    fig5 = px.histogram(
        cust_orders, x="order_id",
        title=" Distribution of Number of Orders per Customer"
    )
    st.plotly_chart(fig5, use_container_width=True)


elif page == "Products Analysis":
    st.title("Product Analysis")

    category_filter = st.selectbox("Filter by Category", ["All"] + list(products_dim["category"].unique()))
    
    if category_filter != "All":
        df_prod = df[df["category"] == category_filter]
    else:
        df_prod = df

    top_category = df.groupby("category")["total_amount"].sum().idxmax()
    st.metric("Top Revenue Category", top_category)

    st.subheader("Best Selling Products")
    best_sellers = (
        df_prod.groupby("product_name")["quantity"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        .head(10)
    )

    st.dataframe(best_sellers)

    fig6 = px.bar(
        best_sellers,
        x="product_name", y="quantity",
        title="Top 10 Products by Quantity Sold"
    )
    st.plotly_chart(fig6, use_container_width=True)

    # Price Distribution
    st.subheader("Product Price Distribution")
    fig7 = px.box(products_dim, y="price", title=" Price Distribution")
    st.plotly_chart(fig7, use_container_width=True)
