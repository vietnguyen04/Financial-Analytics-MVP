import yfinance as yf
import sqlite3
from pathlib import Path

ticker = "AAPL"

# Retrieve company information
company = yf.Ticker(ticker)
info = company.info

company_name = info.get("longName")
sector = info.get("sector")
current_price = info.get("currentPrice")

# Connect to the project database
database_path = Path(__file__).resolve().parent / "financial_data.db"
connection = sqlite3.connect(database_path)
cursor = connection.cursor()

# Create table if it does not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS company_info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT,
    ticker TEXT,
    sector TEXT,
    current_price REAL
)
""")

# Save company information
cursor.execute("""
INSERT INTO company_info
(company_name, ticker, sector, current_price)
VALUES (?, ?, ?, ?)
""", (company_name, ticker, sector, current_price))

connection.commit()
connection.close()

print("Company information saved to database!")
print("Company:", company_name)
print("Ticker:", ticker)
print("Sector:", sector)
print("Current Price:", current_price)