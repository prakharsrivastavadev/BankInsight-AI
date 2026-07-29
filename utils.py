import pandas as pd
import numpy as np

REQUIRED_COLUMNS = [
    "Date",
    "Transaction ID",
    "Customer",
    "Account Type",
    "Transaction Type",
    "Amount",
    "Balance",
    "Branch",
]


def load_data(uploaded_file):
    """
    Safely load and validate banking transaction data.
    """

    if uploaded_file is None:
        raise ValueError("No CSV file uploaded.")

    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        raise ValueError(f"Unable to read CSV: {e}")

    if df.empty:
        raise ValueError("Uploaded CSV is empty.")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing)
        )

    df = df.copy()

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce",
    )

    numeric_columns = [
        "Amount",
        "Balance",
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce",
        )

    text_columns = [
        "Transaction ID",
        "Customer",
        "Account Type",
        "Transaction Type",
        "Branch",
    ]

    for col in text_columns:
        df[col] = (
            df[col]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

    df = df.dropna(
        subset=[
            "Date",
            "Amount",
            "Balance",
        ]
    )

    df = df.reset_index(drop=True)

    return df


def calculate_summary(df):
    """
    Banking dashboard summary.
    """

    if df.empty:
        return {
            "Transactions": 0,
            "Total Amount": 0.0,
            "Average Amount": 0.0,
            "Average Balance": 0.0,
        }

    return {
        "Transactions": len(df),
        "Total Amount": float(df["Amount"].sum()),
        "Average Amount": float(df["Amount"].mean()),
        "Average Balance": float(df["Balance"].mean()),
    }


def account_summary(df):
    """
    Summary grouped by account type.
    """

    if df.empty:
        return pd.DataFrame(
            columns=[
                "Account Type",
                "Amount",
                "Balance",
            ]
        )

    temp = df.copy()

    return (
        temp.groupby(
            "Account Type",
            as_index=False,
        )[
            [
                "Amount",
                "Balance",
            ]
        ]
        .sum()
        .sort_values(
            "Amount",
            ascending=False,
        )
    )


def search_transactions(df, keyword):
    """
    Search customer or transaction ID.
    """

    if df.empty:
        return df

    if keyword is None:
        return df

    keyword = str(keyword).strip()

    if keyword == "":
        return df

    return df[
        df["Customer"].str.contains(
            keyword,
            case=False,
            regex=False,
            na=False,
        )
        |
        df["Transaction ID"].str.contains(
            keyword,
            case=False,
            regex=False,
            na=False,
        )
  ]
