import sqlite3
from pathlib import Path

database_path = Path(__file__).resolve().parent / "financial_data.db"

connection = sqlite3.connect(database_path)
cursor = connection.cursor()

print("\nCOMPANIES")
print("--------------------")

cursor.execute("""
SELECT ticker, company_name, sector
FROM companies
""")

for row in cursor.fetchall():
    print(row)

print("\nFINANCIAL STATEMENTS")
print("--------------------")

cursor.execute("""
SELECT ticker, fiscal_date, revenue, net_income
FROM financial_statements
ORDER BY fiscal_date DESC
""")

for row in cursor.fetchall():
    print(row)

print("\nSTOCK PRICE SUMMARY")
print("--------------------")

cursor.execute("""
SELECT
    ticker,
    COUNT(*) AS trading_days,
    MIN(closing_price),
    MAX(closing_price),
    AVG(closing_price)
FROM stock_prices
GROUP BY ticker
""")

for row in cursor.fetchall():
    print(row)

connection.close()