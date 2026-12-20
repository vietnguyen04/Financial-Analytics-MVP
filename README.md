# Financial Analytics MVP

![Dashboard Overview](screenshots/dashboard-overview.png)

![DCF Valuation](screenshots/dcf-valuation.png)

![Financial Insights](screenshots/financial-insights.png)
## About the Project

I developed this project to explore how financial data and analytics can be used to better understand a company's financial performance and valuation. The goal was to build an interactive application that brings together financial statement analysis, historical market data, and valuation modeling in one place.

The application currently uses Apple (AAPL) as an example, but users can enter other stock tickers to analyze different companies.

## What the Application Does

The application retrieves company information, financial statements, and historical stock prices through Yahoo Finance. Using Python, it analyzes financial performance through metrics such as revenue growth, profit margins, daily stock returns, and historical volatility.

I also incorporated a five-year Discounted Cash Flow (DCF) model that allows users to adjust key assumptions, including revenue growth, free cash flow margin, WACC, and terminal growth. These assumptions are used to project future cash flows and estimate enterprise value.

The results are presented through an interactive Streamlit dashboard with financial metrics, visualizations, and automated insights. SQLite is used to store retrieved financial data, while Excel export functionality allows users to download the analysis and projections for further review.

## Tools & Technologies

- **Programming:** Python
- **Data Analysis:** Pandas, NumPy
- **Financial Data:** Yahoo Finance (yfinance)
- **Dashboard & Visualization:** Streamlit, Plotly
- **Database:** SQL, SQLite
- **Reporting:** OpenPyXL

## Running the Application

Clone the repository:

```bash
git clone https://github.com/vietnguyen04/Financial-Analytics-MVP.git
cd Financial-Analytics-MVP
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
streamlit run app.py
```

Open the local URL provided in the terminal to access the dashboard.

## Notes & Limitations

This project is a simplified financial analytics application developed to apply financial analysis and programming concepts in a practical setting. Financial data is sourced from Yahoo Finance and may be incomplete, delayed, or subject to revision.

The DCF model uses adjustable assumptions, so its outputs represent estimates rather than actual market valuations or investment recommendations.
