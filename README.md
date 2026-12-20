**# Financial Analytics MVP

## About the Project

I built this project to combine my interests in finance, data analytics, and technology. The goal was to create a simple application that takes publicly available financial data and turns it into useful information about a company's financial performance and valuation.

The application currently uses Apple (AAPL) as its example company, but users can enter other stock tickers to explore different companies.

## What It Does

- Retrieves company information, financial statements, and historical stock prices using Yahoo Finance.
- Calculates revenue growth, profit margins, daily stock returns, and historical volatility.
- Uses a simplified five-year Discounted Cash Flow (DCF) model with adjustable assumptions to estimate enterprise value.
- Presents financial metrics, charts, and analysis in an interactive Streamlit dashboard.
- Uses a SQLite database to save company information, financial statements, and historical stock prices.
- Allows users to download financial analysis, DCF projections, and historical stock data.

## Tools and Technologies

- Python
- SQL and SQLite
- Pandas and NumPy
- Yahoo Finance (yfinance)
- Streamlit and Plotly
- OpenPyXL

## Running the Application

1. Download or clone the repository.
2. Install the required Python packages:

   `pip install -r requirements.txt`

3. Start the dashboard:

   `streamlit run app.py`

4. Open the local URL displayed in the terminal.

## Notes

This project is a personal learning project and is still a simplified version of a financial analytics application. Financial data comes from Yahoo Finance and may not always be complete or up to date. The DCF model uses assumptions that can be adjusted by the user, so its valuation results should be treated as estimates rather than actual market values or investment recommendations.
**
