import streamlit as st
import pandas as pd
import plotly.express as px

from utils import (
    load_data,
    calculate_summary,
    account_summary,
    search_transactions,
)

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="BankInsight AI",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# Custom CSS
# --------------------------------------------------

st.markdown(
    """
<style>

.main{
    padding-top:1rem;
}

.stMetric{
    border-radius:10px;
    padding:10px;
}

footer{
    visibility:hidden;
}

</style>
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------
# Title
# --------------------------------------------------

st.title("🏦 BankInsight AI")

st.caption(
    "AI-powered Banking Analytics Dashboard"
)

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.header("Upload Banking Dataset")

st.sidebar.info(
"""
Required CSV columns:

• Date
• Transaction ID
• Customer
• Account Type
• Transaction Type
• Amount
• Balance
• Branch
"""
)

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV",
    type=["csv"],
)

# --------------------------------------------------
# Wait for Upload
# --------------------------------------------------

if uploaded_file is None:

    st.info(
        "Upload a CSV file to begin."
    )

    st.stop()

# --------------------------------------------------
# Safe Data Loading
# --------------------------------------------------

try:

    df = load_data(uploaded_file)

except Exception as e:

    st.error(
        "Unable to load dataset."
    )

    st.exception(e)

    st.stop()

# --------------------------------------------------
# Empty Dataset Check
# --------------------------------------------------

if df.empty:

    st.warning(
        "Dataset contains no valid records."
    )

    st.stop()
  # --------------------------------------------------
# Banking Summary
# --------------------------------------------------

try:

    summary = calculate_summary(df)

except Exception as e:

    st.error(
        "Unable to calculate banking summary."
    )

    st.exception(e)

    st.stop()

st.subheader("📊 Banking Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Transactions",
        f"{summary['Transactions']:,}",
    )

with col2:

    st.metric(
        "Total Amount",
        f"₹{summary['Total Amount']:,.2f}",
    )

with col3:

    st.metric(
        "Average Amount",
        f"₹{summary['Average Amount']:,.2f}",
    )

with col4:

    st.metric(
        "Average Balance",
        f"₹{summary['Average Balance']:,.2f}",
    )

st.divider()

# --------------------------------------------------
# Account Summary
# --------------------------------------------------

try:

    accounts_df = account_summary(df)

except Exception as e:

    st.error(
        "Unable to generate account summary."
    )

    st.exception(e)

    accounts_df = pd.DataFrame(
        columns=[
            "Account Type",
            "Amount",
            "Balance",
        ]
    )

st.subheader("🏦 Account Summary")

st.dataframe(
    accounts_df,
    use_container_width=True,
    hide_index=True,
)

st.divider()

# --------------------------------------------------
# Banking Statistics
# --------------------------------------------------

st.subheader("📈 Banking Statistics")

left, right = st.columns(2)

with left:

    st.write(
        f"**Customers:** {df['Customer'].nunique()}"
    )

    st.write(
        f"**Account Types:** {df['Account Type'].nunique()}"
    )

    st.write(
        f"**Branches:** {df['Branch'].nunique()}"
    )

with right:

    st.write(
        f"**First Transaction:** "
        f"{df['Date'].min().date()}"
    )

    st.write(
        f"**Latest Transaction:** "
        f"{df['Date'].max().date()}"
    )

    st.write(
        f"**Transaction Types:** "
        f"{df['Transaction Type'].nunique()}"
    )

st.divider()
# --------------------------------------------------
# Customer / Transaction Search
# --------------------------------------------------

st.subheader("🔍 Search Transactions")

search_text = st.text_input(
    "Search by Customer or Transaction ID",
    placeholder="Example: Rahul, TXN1001",
)

try:

    filtered_df = search_transactions(
        df,
        search_text,
    ).reset_index(drop=True)

except Exception as e:

    st.error(
        "Unable to search transactions."
    )

    st.exception(e)

    filtered_df = df.copy().reset_index(drop=True)

# --------------------------------------------------
# Transactions Table
# --------------------------------------------------

transactions_df = filtered_df.copy()

st.write(
    f"Showing **{len(transactions_df):,}** transaction(s)."
)

if transactions_df.empty:

    st.warning(
        "No matching transactions found."
    )

else:

    st.dataframe(
        transactions_df,
        use_container_width=True,
        hide_index=True,
    )

# --------------------------------------------------
# Download Transactions
# --------------------------------------------------

try:

    csv = transactions_df.to_csv(
        index=False,
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Transactions CSV",
        data=csv,
        file_name="bank_transactions.csv",
        mime="text/csv",
    )

except Exception as e:

    st.error(
        "Unable to prepare CSV download."
    )

    st.exception(e)

st.divider()

# --------------------------------------------------
# Largest Transactions
# --------------------------------------------------

st.subheader("💰 Largest Transactions")

if not transactions_df.empty:

    largest_transactions = (
        transactions_df.sort_values(
            by="Amount",
            ascending=False,
        )
        .head(10)
    )

    st.dataframe(
        largest_transactions,
        use_container_width=True,
        hide_index=True,
    )

else:

    st.info(
        "No transactions available."
    )

st.divider()

# --------------------------------------------------
# Dataset Preview
# --------------------------------------------------

st.subheader("📄 Dataset Preview")

preview_rows = st.slider(
    "Rows to Preview",
    min_value=5,
    max_value=50,
    value=10,
)

st.dataframe(
    filtered_df.head(preview_rows),
    use_container_width=True,
    hide_index=True,
)

st.divider()
# --------------------------------------------------
# Banking Analytics
# --------------------------------------------------

st.subheader("📊 Banking Analytics")

# --------------------------------------------------
# Amount by Account Type
# --------------------------------------------------

try:

    if not accounts_df.empty:

        fig = px.pie(
            accounts_df,
            names="Account Type",
            values="Amount",
            hole=0.45,
            title="Amount by Account Type",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

except Exception as e:

    st.error(
        "Unable to generate account type chart."
    )

    st.exception(e)

# --------------------------------------------------
# Account Balance Comparison
# --------------------------------------------------

try:

    if not accounts_df.empty:

        fig = px.bar(
            accounts_df,
            x="Account Type",
            y="Balance",
            title="Total Balance by Account Type",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

except Exception as e:

    st.error(
        "Unable to generate balance chart."
    )

    st.exception(e)

# --------------------------------------------------
# Transaction Amount Distribution
# --------------------------------------------------

try:

    fig = px.histogram(
        transactions_df,
        x="Amount",
        nbins=20,
        title="Transaction Amount Distribution",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

except Exception as e:

    st.error(
        "Unable to generate distribution chart."
    )

    st.exception(e)

# --------------------------------------------------
# Transaction Timeline
# --------------------------------------------------

try:

    timeline_df = (
        filtered_df.copy()
        .sort_values("Date")
    )

    fig = px.line(
        timeline_df,
        x="Date",
        y="Amount",
        markers=True,
        title="Transaction Timeline",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

except Exception as e:

    st.error(
        "Unable to generate timeline."
    )

    st.exception(e)

# --------------------------------------------------
# Branch Analysis
# --------------------------------------------------

try:

    branch_df = (
        filtered_df.groupby(
            "Branch",
            as_index=False,
        )["Amount"]
        .sum()
        .sort_values(
            "Amount",
            ascending=False,
        )
    )

    fig = px.bar(
        branch_df,
        x="Branch",
        y="Amount",
        title="Transactions by Branch",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

except Exception as e:

    st.error(
        "Unable to generate branch analysis."
    )

    st.exception(e)

st.divider()
# --------------------------------------------------
# Transaction Insights
# --------------------------------------------------

st.subheader("💳 Transaction Insights")

display_df = transactions_df.reset_index(
    drop=True
)

if display_df.empty:

    st.info(
        "No transactions available."
    )

else:

    selected_index = st.selectbox(
        "Select Transaction",
        options=range(len(display_df)),
        format_func=lambda x:
            f"{display_df.iloc[x]['Transaction ID']} | "
            f"₹{display_df.iloc[x]['Amount']:,.2f}",
    )

    transaction = display_df.iloc[selected_index]

    col1, col2 = st.columns(2)

    with col1:

        st.write("### Transaction Details")

        st.write(
            f"**Transaction ID:** {transaction['Transaction ID']}"
        )

        st.write(
            f"**Customer:** {transaction['Customer']}"
        )

        st.write(
            f"**Account Type:** {transaction['Account Type']}"
        )

        st.write(
            f"**Transaction Type:** {transaction['Transaction Type']}"
        )

        st.write(
            f"**Branch:** {transaction['Branch']}"
        )

    with col2:

        st.write("### Financial Details")

        st.write(
            f"**Amount:** ₹{transaction['Amount']:,.2f}"
        )

        st.write(
            f"**Balance:** ₹{transaction['Balance']:,.2f}"
        )

        st.write(
            f"**Date:** {transaction['Date'].date()}"
        )

        average_amount = display_df[
            "Amount"
        ].mean()

        if transaction["Amount"] >= average_amount * 2:

            st.success(
                "This is a high-value transaction."
            )

        elif transaction["Amount"] >= average_amount:

            st.info(
                "This transaction is above the average amount."
            )

        else:

            st.warning(
                "This transaction is below the average amount."
            )

st.divider()

# --------------------------------------------------
# Highest Value Transactions
# --------------------------------------------------

st.subheader("🏆 Highest Value Transactions")

ranking_df = display_df.sort_values(
    by="Amount",
    ascending=False,
)

st.dataframe(
    ranking_df,
    use_container_width=True,
    hide_index=True,
)

st.divider()
# --------------------------------------------------
# Dataset Health Report
# --------------------------------------------------

st.subheader("🩺 Dataset Health Report")

total_records = len(df)

missing_values = int(df.isna().sum().sum())

duplicate_rows = int(df.duplicated().sum())

health_score = max(
    0,
    100 - (
        missing_values
        + duplicate_rows
    ),
)

health_score = min(
    100,
    health_score,
)

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Records",
        total_records,
    )

    st.metric(
        "Missing Values",
        missing_values,
    )

with col2:

    st.metric(
        "Duplicate Rows",
        duplicate_rows,
    )

    st.metric(
        "Customers",
        df["Customer"].nunique(),
    )

with col3:

    st.metric(
        "Branches",
        df["Branch"].nunique(),
    )

    st.metric(
        "Dataset Quality",
        f"{health_score}%",
    )

st.divider()

# --------------------------------------------------
# Banking Summary
# --------------------------------------------------

st.subheader("📋 Banking Summary")

summary_df = pd.DataFrame(
    {
        "Metric": [
            "Rows",
            "Columns",
            "Customers",
            "Branches",
            "Transactions",
            "Total Amount",
            "Average Amount",
            "Average Balance",
        ],
        "Value": [
            len(df),
            len(df.columns),
            df["Customer"].nunique(),
            df["Branch"].nunique(),
            summary["Transactions"],
            f"₹{summary['Total Amount']:,.2f}",
            f"₹{summary['Average Amount']:,.2f}",
            f"₹{summary['Average Balance']:,.2f}",
        ],
    }
)

st.dataframe(
    summary_df,
    use_container_width=True,
    hide_index=True,
)

st.divider()

# --------------------------------------------------
# Footer
# --------------------------------------------------

st.caption(
    "BankInsight AI • Built with Streamlit, Pandas and Plotly"
)






