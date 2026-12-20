
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
import numpy as np
import sqlite3
import io

from pathlib import Path
from openpyxl.styles import Font, PatternFill, Alignment

from database import (
    initialize_database,
    save_company_info,
    save_financial_analysis,
    save_stock_history,
    DATABASE_PATH
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Financial Analytics Platform",
    page_icon="📊",
    layout="wide"
)


# ==================================================
# VISUAL THEME
# ==================================================

px.defaults.template = "plotly_dark"

st.markdown("""
<style>
    :root {
        --bg: #0b1220;
        --panel: #111c2e;
        --panel-soft: #162338;
        --border: rgba(148, 163, 184, 0.16);
        --text: #e8eef8;
        --muted: #91a0b8;
        --accent: #54a6ff;
    }

    .stApp {
        background:
            radial-gradient(circle at 15% 0%, rgba(37, 99, 235, 0.12), transparent 28%),
            linear-gradient(180deg, #0b1220 0%, #0d1728 100%);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(11, 18, 32, 0.88);
    }

    [data-testid="stSidebar"] {
        background: #0a1322;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label {
        color: #c5d1e3;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: #f3f7ff !important;
        letter-spacing: -0.025em;
    }

    h2 {
        padding-top: 0.35rem;
        margin-bottom: 0.7rem;
    }

    h3 {
        font-size: 1.08rem !important;
    }

    p, li, label, .stCaption {
        color: #aebbd0;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #15243a, #101b2d);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 18px 20px;
        min-height: 112px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.16);
    }

    [data-testid="stMetricLabel"] {
        color: #9eacc2 !important;
        font-size: 0.82rem !important;
    }

    [data-testid="stMetricValue"] {
        color: #f4f8ff !important;
        font-size: 1.7rem !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricDelta"] {
        font-size: 0.78rem !important;
    }

    div[data-testid="stPlotlyChart"] {
        background: rgba(17, 28, 46, 0.72);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 10px 10px 2px 10px;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }

    .stButton > button, .stDownloadButton > button {
        border-radius: 9px;
        border: 1px solid rgba(84, 166, 255, 0.5);
        background: linear-gradient(135deg, #1d66bd, #174c91);
        color: white;
        font-weight: 600;
        padding: 0.55rem 1rem;
    }

    .stButton > button:hover, .stDownloadButton > button:hover {
        border-color: #83bdff;
        color: white;
        background: linear-gradient(135deg, #287bd8, #1b5aa8);
    }

    [data-testid="stSelectbox"] > div,
    [data-testid="stTextInput"] > div,
    [data-testid="stNumberInput"] > div {
        border-radius: 9px;
    }

    hr {
        border-color: rgba(148, 163, 184, 0.15);
        margin: 1.8rem 0;
    }

    .hero {
        background: linear-gradient(115deg, rgba(24, 49, 82, 0.96), rgba(15, 29, 49, 0.96));
        border: 1px solid rgba(84, 166, 255, 0.24);
        border-radius: 18px;
        padding: 25px 28px;
        margin: 0.2rem 0 1.5rem 0;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.2);
    }

    .hero-eyebrow {
        color: #7ebaff;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        font-size: 0.72rem;
        font-weight: 700;
        margin-bottom: 8px;
    }

    .hero-title {
        color: #f4f8ff;
        font-size: 1.9rem;
        font-weight: 750;
        letter-spacing: -0.04em;
        margin: 0;
        line-height: 1.2;
    }

    .hero-subtitle {
        color: #aebed4;
        font-size: 0.95rem;
        margin-top: 9px;
        margin-bottom: 0;
    }

    .section-kicker {
        color: #6fb2ff;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        font-size: 0.68rem;
        font-weight: 700;
        margin-bottom: -0.35rem;
    }

    @media (max-width: 700px) {
        .block-container {
            padding-top: 1rem;
        }
        .hero {
            padding: 20px;
        }
        .hero-title {
            font-size: 1.5rem;
        }
    }
</style>
""", unsafe_allow_html=True)

initialize_database()

st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Equity research workspace</div>
    <div class="hero-title">Financial Analytics Platform</div>
    <p class="hero-subtitle">
        Company performance · Market analytics · Financial ratios · DCF valuation
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.header("Company Selection")

ticker = st.sidebar.text_input(
    "Enter Stock Ticker",
    value="AAPL"
).strip().upper()

st.sidebar.caption("Example: AAPL, MSFT, GOOGL, AMZN")


# ==================================================
# FINANCIAL DATA RETRIEVAL
# ==================================================

@st.cache_data(ttl=3600)
def get_financial_data(ticker):

    company = yf.Ticker(ticker)

    info = company.info
    income = company.income_stmt

    if income is None or income.empty:
        raise ValueError("Yahoo Finance returned an empty income statement.")

    def get_statement_row(statement, possible_names):

        for name in possible_names:

            if name in statement.index:
                return statement.loc[name]

        raise ValueError(
            f"Could not find any of {possible_names}. "
            f"Available fields: {list(statement.index)}"
        )

    analysis = pd.DataFrame({

        "Revenue": get_statement_row(
            income,
            ["Total Revenue", "Operating Revenue", "Revenue"]
        ),

        "Gross Profit": get_statement_row(
            income,
            ["Gross Profit"]
        ),

        "Operating Income": get_statement_row(
            income,
            ["Operating Income", "Operating Income Loss"]
        ),

        "Net Income": get_statement_row(
            income,
            ["Net Income", "Net Income Common Stockholders"]
        )

    })

    analysis = analysis.apply(
        pd.to_numeric,
        errors="coerce"
    )

    analysis = analysis.dropna(
        subset=[
            "Revenue",
            "Gross Profit",
            "Operating Income",
            "Net Income"
        ]
    )

    analysis = analysis.sort_index(ascending=False)

    if analysis.empty:
        raise ValueError("No complete annual financial records found.")

    analysis["Revenue Growth (%)"] = (
        analysis["Revenue"].pct_change(periods=-1) * 100
    )

    analysis["Gross Profit Margin (%)"] = (
        analysis["Gross Profit"] / analysis["Revenue"] * 100
    )

    analysis["Operating Profit Margin (%)"] = (
        analysis["Operating Income"] / analysis["Revenue"] * 100
    )

    analysis["Net Profit Margin (%)"] = (
        analysis["Net Income"] / analysis["Revenue"] * 100
    )

    return info, analysis


# ==================================================
# HISTORICAL STOCK PRICE DATA
# ==================================================

@st.cache_data(ttl=1800)
def get_stock_history(ticker, period):

    history = yf.download(
        ticker,
        period=period,
        interval="1d",
        auto_adjust=True,
        progress=False
    )

    if history is None or history.empty:
        raise ValueError("No historical stock-price data was returned.")

    if isinstance(history.columns, pd.MultiIndex):

        if "Close" in history.columns.get_level_values(0):
            close_prices = history["Close"]

        elif "Close" in history.columns.get_level_values(-1):
            close_prices = history.xs(
                "Close",
                axis=1,
                level=-1
            )

        else:
            raise ValueError("Closing prices were not found.")

        if isinstance(close_prices, pd.DataFrame):
            close_prices = close_prices.iloc[:, 0]

    else:

        if "Close" not in history.columns:
            raise ValueError("Closing prices were not found.")

        close_prices = history["Close"]

    close_prices = pd.to_numeric(
        close_prices,
        errors="coerce"
    ).dropna()

    close_prices = close_prices.sort_index()

    if len(close_prices) < 2:
        raise ValueError("Not enough historical prices to calculate returns.")

    stock_data = pd.DataFrame({
        "Closing Price": close_prices
    })

    stock_data["Daily Return (%)"] = (
        stock_data["Closing Price"].pct_change() * 100
    )

    stock_data["Cumulative Return (%)"] = (
        stock_data["Closing Price"] /
        stock_data["Closing Price"].iloc[0] - 1
    ) * 100

    return stock_data


# ==================================================
# DATABASE RECORD COUNTS
# ==================================================

def get_database_counts(ticker):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    counts = {}

    tables = {
        "Companies": "companies",
        "Financial Statements": "financial_statements",
        "Historical Prices": "stock_prices"
    }

    for label, table in tables.items():

        cursor.execute(
            f"SELECT COUNT(*) FROM {table} WHERE ticker = ?",
            (ticker,)
        )

        counts[label] = cursor.fetchone()[0]

    connection.close()

    return counts


# ==================================================
# MAIN DASHBOARD
# ==================================================

try:

    with st.spinner("Retrieving financial data..."):

        info, analysis = get_financial_data(ticker)

    company_name = info.get("longName", ticker)
    sector = info.get("sector", "Not available")

    current_price = info.get("currentPrice")

    if current_price is None:
        current_price = info.get("regularMarketPrice")

    latest = analysis.iloc[0]

    # --------------------------------------------------
    # SAVE COMPANY AND FINANCIAL DATA
    # --------------------------------------------------

    save_company_info(
        ticker,
        company_name,
        sector
    )

    save_financial_analysis(
        ticker,
        analysis
    )

    # --------------------------------------------------
    # COMPANY OVERVIEW
    # --------------------------------------------------

    st.header(f"{company_name} ({ticker})")

    st.subheader("Company Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Current Stock Price",
        f"${current_price:,.2f}"
        if current_price is not None else "N/A"
    )

    col2.metric(
        "Latest Annual Revenue",
        f"${latest['Revenue'] / 1e9:,.2f}B"
    )

    col3.metric(
        "Operating Margin",
        f"{latest['Operating Profit Margin (%)']:.2f}%"
    )

    col4.metric(
        "Net Profit Margin",
        f"{latest['Net Profit Margin (%)']:.2f}%"
    )

    st.write(f"**Sector:** {sector}")

    st.divider()

    # --------------------------------------------------
    # HISTORICAL STOCK PRICE ANALYSIS
    # --------------------------------------------------

    st.header("Historical Stock Price Analysis")

    period_options = {
        "1 Month": "1mo",
        "3 Months": "3mo",
        "6 Months": "6mo",
        "1 Year": "1y",
        "5 Years": "5y"
    }

    selected_period = st.selectbox(
        "Select Historical Period",
        options=list(period_options.keys()),
        index=3
    )

    selected_yf_period = period_options[selected_period]

    try:

        with st.spinner("Loading historical stock prices..."):

            stock_data = get_stock_history(
                ticker,
                selected_yf_period
            )

        # Save historical data to SQLite
        save_stock_history(
            ticker,
            stock_data
        )

        first_price = stock_data["Closing Price"].iloc[0]
        last_price = stock_data["Closing Price"].iloc[-1]

        total_return = (
            (last_price / first_price) - 1
        ) * 100

        daily_returns = stock_data["Daily Return (%)"].dropna()

        annualized_volatility = (
            daily_returns.std() * np.sqrt(252)
        )

        average_daily_return = daily_returns.mean()

        stock_col1, stock_col2, stock_col3, stock_col4 = (
            st.columns(4)
        )

        stock_col1.metric(
            "Latest Closing Price",
            f"${last_price:,.2f}"
        )

        stock_col2.metric(
            "Total Period Return",
            f"{total_return:.2f}%"
        )

        stock_col3.metric(
            "Annualized Volatility",
            f"{annualized_volatility:.2f}%"
        )

        stock_col4.metric(
            "Average Daily Return",
            f"{average_daily_return:.3f}%"
        )

        price_chart = px.line(
            stock_data,
            x=stock_data.index,
            y="Closing Price",
            title=f"{ticker} Historical Stock Price"
        )

        price_chart.update_layout(
            xaxis_title="Date",
            yaxis_title="Adjusted Closing Price ($)",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#c8d5e8"),
            title_font=dict(size=17, color="#f3f7ff"),
            margin=dict(l=20, r=20, t=55, b=20),
            hovermode="x unified"
        )

        st.plotly_chart(
            price_chart,
            width="stretch"
        )

        return_chart = px.line(
            stock_data,
            x=stock_data.index,
            y="Cumulative Return (%)",
            title=f"{ticker} Cumulative Stock Return"
        )

        return_chart.update_layout(
            xaxis_title="Date",
            yaxis_title="Cumulative Return (%)",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#c8d5e8"),
            title_font=dict(size=17, color="#f3f7ff"),
            margin=dict(l=20, r=20, t=55, b=20),
            hovermode="x unified"
        )

        st.plotly_chart(
            return_chart,
            width="stretch"
        )

        st.caption(
            "Prices use Yahoo Finance auto-adjusted closing data. "
            "Returns reflect price changes in adjusted prices. "
            "Volatility is annualized using 252 trading days."
        )

        with st.expander("View Historical Stock Data"):

            stock_display = stock_data.copy()
            stock_display.index.name = "Date"

            st.dataframe(
                stock_display.round(4),
                width="stretch"
            )

    except Exception as stock_error:

        stock_data = pd.DataFrame()

        st.warning(
            f"Unable to load historical stock data: {stock_error}"
        )

    st.divider()

    # --------------------------------------------------
    # FINANCIAL PERFORMANCE
    # --------------------------------------------------

    st.header("Financial Performance")

    chart_data = analysis.sort_index().copy()
    chart_data.index = pd.to_datetime(chart_data.index)

    revenue_chart = px.bar(
        chart_data,
        x=chart_data.index,
        y="Revenue",
        title="Annual Revenue",
        labels={
            "x": "Fiscal Year",
            "Revenue": "Revenue ($)"
        }
    )

    revenue_chart.update_layout(
        xaxis_title="Fiscal Year",
        yaxis_title="Revenue ($)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c8d5e8"),
        title_font=dict(size=17, color="#f3f7ff"),
        margin=dict(l=20, r=20, t=55, b=20)
    )

    st.plotly_chart(
        revenue_chart,
        width="stretch"
    )

    margin_columns = [
        "Gross Profit Margin (%)",
        "Operating Profit Margin (%)",
        "Net Profit Margin (%)"
    ]

    margin_chart = px.line(
        chart_data,
        x=chart_data.index,
        y=margin_columns,
        markers=True,
        title="Profitability Margins Over Time"
    )

    margin_chart.update_layout(
        xaxis_title="Fiscal Year",
        yaxis_title="Margin (%)",
        legend_title="Financial Metric",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c8d5e8"),
        title_font=dict(size=17, color="#f3f7ff"),
        margin=dict(l=20, r=20, t=55, b=20),
        hovermode="x unified"
    )

    st.plotly_chart(
        margin_chart,
        width="stretch"
    )

    # --------------------------------------------------
    # FINANCIAL RATIO TABLE
    # --------------------------------------------------

    st.subheader("Financial Ratio Analysis")

    display_analysis = analysis.copy()

    display_analysis.index = pd.to_datetime(
        display_analysis.index
    ).year

    display_analysis.index.name = "Fiscal Year"

    st.dataframe(
        display_analysis.round(2),
        width="stretch"
    )

    # --------------------------------------------------
    # AUTOMATED FINANCIAL INSIGHTS
    # --------------------------------------------------

    st.divider()

    st.header("Automated Financial Insights")

    if len(analysis) >= 2:

        previous = analysis.iloc[1]

        revenue_growth = latest["Revenue Growth (%)"]

        gross_change = (
            latest["Gross Profit Margin (%)"]
            - previous["Gross Profit Margin (%)"]
        )

        operating_change = (
            latest["Operating Profit Margin (%)"]
            - previous["Operating Profit Margin (%)"]
        )

        net_change = (
            latest["Net Profit Margin (%)"]
            - previous["Net Profit Margin (%)"]
        )

        insight_col1, insight_col2 = st.columns(2)

        with insight_col1:

            st.subheader("Revenue Growth")

            if pd.notna(revenue_growth):

                if revenue_growth > 0:
                    st.success(
                        f"Revenue increased by {revenue_growth:.2f}% "
                        "compared with the previous fiscal year."
                    )

                elif revenue_growth < 0:
                    st.warning(
                        f"Revenue decreased by {abs(revenue_growth):.2f}% "
                        "compared with the previous fiscal year."
                    )

                else:
                    st.info("Revenue remained unchanged.")

            else:
                st.info("Revenue growth data is unavailable.")

            st.subheader("Gross Profitability")

            if gross_change > 0:
                st.success(
                    f"Gross margin improved by {gross_change:.2f} "
                    "percentage points."
                )

            elif gross_change < 0:
                st.warning(
                    f"Gross margin declined by {abs(gross_change):.2f} "
                    "percentage points."
                )

            else:
                st.info("Gross margin remained unchanged.")

        with insight_col2:

            st.subheader("Operating Performance")

            if operating_change > 0:
                st.success(
                    f"Operating margin improved by "
                    f"{operating_change:.2f} percentage points."
                )

            elif operating_change < 0:
                st.warning(
                    f"Operating margin declined by "
                    f"{abs(operating_change):.2f} percentage points."
                )

            else:
                st.info("Operating margin remained unchanged.")

            st.subheader("Net Profitability")

            if net_change > 0:
                st.success(
                    f"Net margin improved by "
                    f"{net_change:.2f} percentage points."
                )

            elif net_change < 0:
                st.warning(
                    f"Net margin declined by "
                    f"{abs(net_change):.2f} percentage points."
                )

            else:
                st.info("Net margin remained unchanged.")

    else:

        st.info(
            "At least two years of financial data are required "
            "to generate year-over-year insights."
        )

    st.caption(
        "These insights describe historical financial performance. "
        "They are not forecasts or investment recommendations."
    )

    # --------------------------------------------------
    # DCF VALUATION
    # --------------------------------------------------

    st.divider()

    st.header("Discounted Cash Flow (DCF) Valuation")

    st.write(
        "Adjust the assumptions to estimate enterprise value "
        "using a simplified five-year DCF model."
    )

    dcf_col1, dcf_col2 = st.columns(2)

    with dcf_col1:

        revenue_growth_assumption = st.number_input(
            "Annual Revenue Growth (%)",
            min_value=-50.0,
            max_value=100.0,
            value=8.0,
            step=1.0
        )

        fcf_margin = st.number_input(
            "Free Cash Flow Margin (%)",
            min_value=0.0,
            max_value=100.0,
            value=25.0,
            step=1.0
        )

    with dcf_col2:

        wacc = st.number_input(
            "Weighted Average Cost of Capital (WACC) (%)",
            min_value=0.1,
            max_value=50.0,
            value=10.0,
            step=0.5
        )

        terminal_growth = st.number_input(
            "Terminal Growth Rate (%)",
            min_value=0.0,
            max_value=20.0,
            value=3.0,
            step=0.5
        )

    if wacc <= terminal_growth:

        st.error(
            "WACC must be greater than the terminal growth rate."
        )

    else:

        growth_rate = revenue_growth_assumption / 100
        fcf_rate = fcf_margin / 100
        wacc_rate = wacc / 100
        terminal_rate = terminal_growth / 100

        base_revenue = latest["Revenue"]

        forecast = []

        for year in range(1, 6):

            projected_revenue = (
                base_revenue * (1 + growth_rate) ** year
            )

            projected_fcf = projected_revenue * fcf_rate

            present_value = (
                projected_fcf / (1 + wacc_rate) ** year
            )

            forecast.append({
                "Year": year,
                "Projected Revenue": projected_revenue,
                "Free Cash Flow": projected_fcf,
                "Present Value": present_value
            })

        dcf = pd.DataFrame(forecast)

        terminal_value = (
            dcf.iloc[-1]["Free Cash Flow"]
            * (1 + terminal_rate)
            / (wacc_rate - terminal_rate)
        )

        pv_terminal_value = (
            terminal_value / (1 + wacc_rate) ** 5
        )

        pv_forecast = dcf["Present Value"].sum()

        enterprise_value = pv_forecast + pv_terminal_value

        result1, result2, result3 = st.columns(3)

        result1.metric(
            "PV of Forecast FCF",
            f"${pv_forecast / 1e9:,.2f}B"
        )

        result2.metric(
            "PV of Terminal Value",
            f"${pv_terminal_value / 1e9:,.2f}B"
        )

        result3.metric(
            "Estimated Enterprise Value",
            f"${enterprise_value / 1e9:,.2f}B"
        )

        st.subheader("Five-Year DCF Forecast")

        st.dataframe(
            dcf.round(2),
            width="stretch"
        )

        terminal_share = (
            pv_terminal_value / enterprise_value * 100
            if enterprise_value else 0
        )

        st.write(
            f"Terminal value represents {terminal_share:.2f}% "
            "of estimated enterprise value."
        )

        st.caption(
            "Illustrative model only. Assumptions are user inputs, "
            "not verified forecasts. Enterprise value is not "
            "equity value or a target share price."
        )

        # --------------------------------------------------
        # EXCEL EXPORT
        # --------------------------------------------------

        st.divider()

        st.header("Export Financial Analysis")

        excel_buffer = io.BytesIO()

        excel_analysis = analysis.copy()

        excel_analysis.index = pd.to_datetime(
            excel_analysis.index
        ).year

        excel_analysis.index.name = "Fiscal Year"

        excel_analysis = excel_analysis.reset_index()

        excel_assumptions = pd.DataFrame({
            "Assumption": [
                "Annual Revenue Growth",
                "Free Cash Flow Margin",
                "Weighted Average Cost of Capital",
                "Terminal Growth Rate",
                "Terminal Value",
                "Present Value of Terminal Value",
                "Present Value of Forecast FCF",
                "Estimated Enterprise Value"
            ],
            "Value": [
                growth_rate,
                fcf_rate,
                wacc_rate,
                terminal_rate,
                terminal_value,
                pv_terminal_value,
                pv_forecast,
                enterprise_value
            ]
        })

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            excel_analysis.to_excel(
                writer,
                sheet_name="Financial Analysis",
                index=False
            )

            dcf.to_excel(
                writer,
                sheet_name="DCF Valuation",
                index=False
            )

            excel_assumptions.to_excel(
                writer,
                sheet_name="DCF Assumptions",
                index=False
            )

            if not stock_data.empty:

                excel_stock = stock_data.copy()

                excel_stock.index.name = "Date"

                excel_stock.reset_index().to_excel(
                    writer,
                    sheet_name="Historical Stock Data",
                    index=False
                )

            for ws in writer.sheets.values():

                ws.freeze_panes = "A2"
                ws.auto_filter.ref = ws.dimensions
                ws.sheet_view.showGridLines = False

                for cell in ws[1]:

                    cell.font = Font(
                        bold=True,
                        color="FFFFFF"
                    )

                    cell.fill = PatternFill(
                        start_color="1F4E78",
                        end_color="1F4E78",
                        fill_type="solid"
                    )

                    cell.alignment = Alignment(
                        horizontal="center",
                        vertical="center"
                    )

                ws.row_dimensions[1].height = 25

            ws = writer.sheets["Financial Analysis"]

            widths = {
                "A": 14,
                "B": 20,
                "C": 20,
                "D": 22,
                "E": 20,
                "F": 20,
                "G": 23,
                "H": 25,
                "I": 22
            }

            for column, width in widths.items():
                ws.column_dimensions[column].width = width

            for row in range(2, ws.max_row + 1):

                for col in range(2, 6):
                    ws.cell(row, col).number_format = '$#,##0.00'

                for col in range(6, 10):
                    ws.cell(row, col).number_format = '0.00"%"'

            ws = writer.sheets["DCF Valuation"]

            for column in ["A", "B", "C", "D"]:
                ws.column_dimensions[column].width = 24

            for row in range(2, ws.max_row + 1):

                for col in range(2, 5):
                    ws.cell(row, col).number_format = '$#,##0.00'

            ws = writer.sheets["DCF Assumptions"]

            ws.column_dimensions["A"].width = 42
            ws.column_dimensions["B"].width = 24

            for row in range(2, 6):
                ws.cell(row, 2).number_format = "0.00%"

            for row in range(6, 10):
                ws.cell(row, 2).number_format = "$#,##0.00"

            if "Historical Stock Data" in writer.sheets:

                ws = writer.sheets["Historical Stock Data"]

                ws.column_dimensions["A"].width = 22

                for col in range(2, ws.max_column + 1):
                    ws.column_dimensions[
                        ws.cell(1, col).column_letter
                    ].width = 25

                for row in range(2, ws.max_row + 1):

                    ws.cell(row, 2).number_format = "$#,##0.00"
                    ws.cell(row, 3).number_format = '0.0000"%"'
                    ws.cell(row, 4).number_format = '0.0000"%"'

        excel_buffer.seek(0)

        st.download_button(
            label="Download Financial Analysis (Excel)",
            data=excel_buffer,
            file_name=f"{ticker}_Financial_Analysis.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

    # --------------------------------------------------
    # DATABASE STATUS
    # --------------------------------------------------

    st.divider()

    st.header("SQLite Database Status")

    counts = get_database_counts(ticker)

    db_col1, db_col2, db_col3 = st.columns(3)

    db_col1.metric(
        "Companies Stored",
        counts["Companies"]
    )

    db_col2.metric(
        "Financial Records Stored",
        counts["Financial Statements"]
    )

    db_col3.metric(
        "Historical Price Records",
        counts["Historical Prices"]
    )

    st.caption(
        f"Database location: {DATABASE_PATH}"
    )


except Exception as error:

    st.error(
        f"Unable to retrieve financial data for {ticker}. "
        "Check the ticker symbol or try again later."
    )

    st.caption(f"Technical details: {error}")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Data source: Yahoo Finance via yfinance. "
    "Data may be delayed, incomplete, or revised. "
    "Verify financial figures against official company filings."
)
