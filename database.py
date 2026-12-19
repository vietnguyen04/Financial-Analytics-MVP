
import sqlite3
from pathlib import Path


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

DATABASE_PATH = (
    Path(__file__).resolve().parent / "financial_data.db"
)


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

def initialize_database():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    # Company information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            ticker TEXT PRIMARY KEY,
            company_name TEXT,
            sector TEXT,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Annual financial statements and ratios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS financial_statements (
            ticker TEXT,
            fiscal_date TEXT,
            revenue REAL,
            gross_profit REAL,
            operating_income REAL,
            net_income REAL,
            revenue_growth REAL,
            gross_profit_margin REAL,
            operating_profit_margin REAL,
            net_profit_margin REAL,
            PRIMARY KEY (ticker, fiscal_date)
        )
    """)

    # Historical stock prices
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_prices (
            ticker TEXT,
            price_date TEXT,
            closing_price REAL,
            daily_return REAL,
            cumulative_return REAL,
            PRIMARY KEY (ticker, price_date)
        )
    """)

    connection.commit()
    connection.close()

    print("Database initialized successfully!")
    print("Tables created:")
    print("- companies")
    print("- financial_statements")
    print("- stock_prices")


# ==================================================
# SAVE COMPANY INFORMATION
# ==================================================

def save_company_info(ticker, company_name, sector):

    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("""
        INSERT INTO companies (
            ticker,
            company_name,
            sector,
            updated_at
        )
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)

        ON CONFLICT(ticker)
        DO UPDATE SET
            company_name = excluded.company_name,
            sector = excluded.sector,
            updated_at = CURRENT_TIMESTAMP
    """, (ticker, company_name, sector))

    connection.commit()
    connection.close()


# ==================================================
# SAVE FINANCIAL STATEMENTS
# ==================================================

def save_financial_analysis(ticker, analysis):

    connection = sqlite3.connect(DATABASE_PATH)

    records = []

    for fiscal_date, row in analysis.iterrows():

        records.append((
            ticker,
            str(fiscal_date)[:10],
            float(row["Revenue"]),
            float(row["Gross Profit"]),
            float(row["Operating Income"]),
            float(row["Net Income"]),
            None if row["Revenue Growth (%)"] != row["Revenue Growth (%)"]
            else float(row["Revenue Growth (%)"]),
            float(row["Gross Profit Margin (%)"]),
            float(row["Operating Profit Margin (%)"]),
            float(row["Net Profit Margin (%)"])
        ))

    connection.executemany("""
        INSERT OR REPLACE INTO financial_statements (
            ticker,
            fiscal_date,
            revenue,
            gross_profit,
            operating_income,
            net_income,
            revenue_growth,
            gross_profit_margin,
            operating_profit_margin,
            net_profit_margin
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, records)

    connection.commit()
    connection.close()


# ==================================================
# SAVE HISTORICAL STOCK PRICES
# ==================================================

def save_stock_history(ticker, stock_data):

    connection = sqlite3.connect(DATABASE_PATH)

    records = []

    for price_date, row in stock_data.iterrows():

        daily_return = row["Daily Return (%)"]
        cumulative_return = row["Cumulative Return (%)"]

        records.append((
            ticker,
            str(price_date)[:10],
            float(row["Closing Price"]),
            None if daily_return != daily_return
            else float(daily_return),
            float(cumulative_return)
        ))

    connection.executemany("""
        INSERT OR REPLACE INTO stock_prices (
            ticker,
            price_date,
            closing_price,
            daily_return,
            cumulative_return
        )
        VALUES (?, ?, ?, ?, ?)
    """, records)

    connection.commit()
    connection.close()


# ==================================================
# DATABASE TEST
# ==================================================

if __name__ == "__main__":

    initialize_database()
