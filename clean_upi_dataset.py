from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).parent
INPUT_FILE = BASE_DIR / "upi_transactions_2024.csv"
OUTPUT_FILE = BASE_DIR / "cleaned_upi_transactions_2024.csv"


def clean_upi_data():
    df = pd.read_csv(INPUT_FILE)

    df.columns = [col.strip() for col in df.columns]

    text_columns = [
        "transaction id",
        "transaction type",
        "merchant_category",
        "transaction_status",
        "sender_age_group",
        "receiver_age_group",
        "sender_state",
        "sender_bank",
        "receiver_bank",
        "device_type",
        "network_type",
        "day_of_week",
    ]

    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["amount (INR)"] = pd.to_numeric(df["amount (INR)"], errors="coerce")
    df["fraud_flag"] = pd.to_numeric(df["fraud_flag"], errors="coerce")

    df = df.dropna(subset=["transaction id", "timestamp", "amount (INR)"])
    df = df[df["amount (INR)"] > 0]
    df = df.drop_duplicates(subset=["transaction id"])

    df["transaction type"] = df["transaction type"].str.upper()
    df["merchant_category"] = df["merchant_category"].str.title()
    df["transaction_status"] = df["transaction_status"].str.upper()
    df["sender_state"] = df["sender_state"].str.title()
    df["network_type"] = df["network_type"].str.upper()

    bank_names = {
        "SBI": "SBI",
        "HDFC": "HDFC",
        "ICICI": "ICICI",
        "PNB": "PNB",
        "AXIS": "Axis",
        "KOTAK": "Kotak",
        "INDUSIND": "IndusInd",
        "YES BANK": "Yes Bank",
    }
    df["sender_bank"] = df["sender_bank"].str.upper().replace(bank_names)
    df["receiver_bank"] = df["receiver_bank"].str.upper().replace(bank_names)

    device_names = {
        "ANDROID": "Android",
        "IOS": "iOS",
        "WEB": "Web",
    }
    df["device_type"] = df["device_type"].str.upper().replace(device_names)

    df["fraud_flag"] = df["fraud_flag"].fillna(0).astype(int)
    df["hour_of_day"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.day_name()
    df["is_weekend"] = (df["timestamp"].dt.dayofweek >= 5).astype(int)

    df = df.sort_values("timestamp").reset_index(drop=True)

    df.to_csv(OUTPUT_FILE, index=False)

    print("Cleaned dataset saved to:", OUTPUT_FILE)
    print("Rows:", len(df))
    print("Columns:", len(df.columns))


if __name__ == "__main__":
    clean_upi_data()
