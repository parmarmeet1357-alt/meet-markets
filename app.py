import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Meet Markets",
    page_icon="📈",
    layout="wide"
)

# HEADER
st.title("📈 MEET MARKETS")
st.subheader("Your Personal Stock Market Dashboard")
st.write("Track Indian stocks and explore market movements.")

st.divider()

# STOCK SEARCH
st.sidebar.title("Stock Search")

stocks = {
    "Reliance Industries": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "Infosys": "INFY.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "State Bank of India": "SBIN.NS",
    "ITC": "ITC.NS",
    "Wipro": "WIPRO.NS",
    "Nifty 50": "^NSEI"
}

company = st.sidebar.selectbox(
    "Choose a company",
    list(stocks.keys())
)

symbol = stocks[company]

custom = st.sidebar.text_input(
    "Or enter a stock symbol",
    placeholder="Example: SBIN.NS"
)

if custom.strip():
    symbol = custom.strip().upper()

period = st.sidebar.selectbox(
    "Chart period",
    ["1mo", "3mo", "6mo", "1y", "2y", "5y"]
)

refresh = st.sidebar.button("Refresh Stock Data")

# FETCH STOCK DATA
@st.cache_data(ttl=60)
def load_data(ticker, selected_period):
    stock = yf.Ticker(ticker)
    return stock.history(
        period=selected_period,
        interval="1d"
    )

try:
    if refresh:
        load_data.clear()

    with st.spinner("Loading stock market data..."):
        data = load_data(symbol, period)

    if data.empty:
        st.warning("No stock data found. Check the symbol.")
        st.stop()

    # PRICE INFORMATION
    latest = float(data["Close"].iloc[-1])

    if len(data) >= 2:
        previous = float(data["Close"].iloc[-2])
    else:
        previous = latest

    change = latest - previous

    percentage = (
        (change / previous) * 100
        if previous else 0
    )

    # DASHBOARD
    st.subheader(company if not custom else symbol)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest Available Price",
        f"₹{latest:,.2f}"
    )

    col2.metric(
        "Price Change",
        f"₹{change:,.2f}",
        f"{percentage:+.2f}%"
    )

    col3.metric(
        "Trading Volume",
        f"{int(data['Volume'].iloc[-1]):,}"
    )

    st.divider()

    # STOCK CHART
    st.subheader("📊 Stock Price Chart")

    chart = go.Figure()

    chart.add_trace(
        go.Scatter(
            x=data.index,
            y=data["Close"],
            mode="lines",
            name="Closing Price",
            line=dict(width=3)
        )
    )

    chart.update_layout(
        template="plotly_dark",
        xaxis_title="Date",
        yaxis_title="Price (INR)",
        hovermode="x unified"
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )

    # HISTORICAL DATA
    st.subheader("📋 Historical Stock Data")

    st.dataframe(
        data.tail(20),
        use_container_width=True
    )

    st.caption(
        "Data provided by Yahoo Finance through yfinance. "
        "Data may be delayed and is not guaranteed to be real-time."
    )

    st.caption(
        "Last retrieved: " +
        datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    )

except Exception as error:
    st.error("Unable to load stock data.")
    st.write(str(error))

st.divider()

st.caption("© Meet Markets | Educational Stock Dashboard")