
import yfinance as yf
import pandas as pd

# Company selection
ticker = "AAPL"
company = yf.Ticker(ticker)

# Retrieve latest annual revenue
income = company.income_stmt
latest_revenue = income.loc["Total Revenue"].dropna().iloc[0]

# DCF assumptions (illustrative)
revenue_growth = 0.08
free_cash_flow_margin = 0.25
wacc = 0.10
terminal_growth = 0.03
forecast_years = 5

# Project future free cash flows
forecast = []

for year in range(1, forecast_years + 1):
    projected_revenue = latest_revenue * (1 + revenue_growth) ** year
    free_cash_flow = projected_revenue * free_cash_flow_margin
    present_value = free_cash_flow / (1 + wacc) ** year

    forecast.append({
        "Year": year,
        "Projected Revenue": projected_revenue,
        "Free Cash Flow": free_cash_flow,
        "Present Value": present_value
    })

# Convert forecast into a DataFrame
df = pd.DataFrame(forecast)

# Calculate terminal value
year_5_fcf = df.iloc[-1]["Free Cash Flow"]

terminal_value = (
    year_5_fcf * (1 + terminal_growth)
    / (wacc - terminal_growth)
)

present_terminal_value = (
    terminal_value / (1 + wacc) ** forecast_years
)

# Calculate enterprise value
enterprise_value = (
    df["Present Value"].sum() + present_terminal_value
)

# Display results
print("\nAPPLE DISCOUNTED CASH FLOW VALUATION")
print("-----------------------------------")

print(df.round(2).to_string(index=False))

print("\nDCF ASSUMPTIONS")
print("Revenue Growth:", f"{revenue_growth:.1%}")
print("FCF Margin:", f"{free_cash_flow_margin:.1%}")
print("WACC:", f"{wacc:.1%}")
print("Terminal Growth:", f"{terminal_growth:.1%}")

print("\nVALUATION RESULTS")
print("Terminal Value: $", round(terminal_value, 2))
print("Present Value of Terminal Value: $", round(present_terminal_value, 2))
print("Estimated Enterprise Value: $", round(enterprise_value, 2))
