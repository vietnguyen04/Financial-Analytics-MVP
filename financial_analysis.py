
import yfinance as yf
import pandas as pd

# Select company
ticker = "AAPL"

# Retrieve annual income statement
company = yf.Ticker(ticker)
income = company.income_stmt

# Extract key financial metrics
revenue = income.loc["Total Revenue"]
gross_profit = income.loc["Gross Profit"]
operating_income = income.loc["Operating Income"]
net_income = income.loc["Net Income"]

# Create financial analysis table
analysis = pd.DataFrame({
    "Revenue": revenue,
    "Gross Profit": gross_profit,
    "Operating Income": operating_income,
    "Net Income": net_income
})

# Remove incomplete financial years
analysis = analysis.dropna(
    subset=["Revenue", "Gross Profit", "Operating Income", "Net Income"]
)

# Calculate year-over-year revenue growth
analysis["Revenue Growth (%)"] = (
    analysis["Revenue"].pct_change(periods=-1) * 100
)

# Calculate profitability margins
analysis["Gross Profit Margin (%)"] = (
    analysis["Gross Profit"] / analysis["Revenue"] * 100
)

analysis["Operating Profit Margin (%)"] = (
    analysis["Operating Income"] / analysis["Revenue"] * 100
)

analysis["Net Profit Margin (%)"] = (
    analysis["Net Income"] / analysis["Revenue"] * 100
)

# Display results
print("\nAPPLE FINANCIAL PERFORMANCE")
print("----------------------------")

print(analysis.round(2).to_string())

