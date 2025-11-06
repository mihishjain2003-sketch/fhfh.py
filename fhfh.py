# nifty50_app.py

import streamlit as st
import pandas as pd
import requests

# ✅ Page setup
st.set_page_config(page_title="Nifty 50 Live Dashboard", layout="wide")

# ✅ Auto refresh every 30 seconds
st.experimental_rerun  # Just ensures Streamlit knows the function exists
st_autorefresh = st.experimental_memo  # this line not needed; removing confusion
from streamlit_autorefresh import st_autorefresh

# This refreshes the app every 30 seconds (30 * 1000 milliseconds)
st_autorefresh(interval=30 * 1000, key="niftyrefresh")

# ✅ Title
st.title("📊 NIFTY 50 – Live Updating Dashboard")

@st.cache_data(ttl=60)
def get_nifty50_data():
    """Fetch NIFTY 50 stock data from NSE API"""
    url = "https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%2050"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nseindia.com/",
    }

    session = requests.Session()
    response = session.get(url, headers=headers, timeout=10)
    data = response.json()

    stocks = data["data"]
    df = pd.DataFrame(stocks)[
        [
            "symbol",
            "open",
            "dayHigh",
            "dayLow",
            "lastPrice",
            "previousClose",
            "change",
            "pChange",
            "totalTradedVolume",
            "totalTradedValue",
            "yearHigh",
            "yearLow",
            "perChange365d",
            "perChange30d",
        ]
    ]
    return df

try:
    df = get_nifty50_data()
    st.success("✅ Live Nifty 50 data fetched successfully!")

    # Summary
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Stocks", len(df))
    col2.metric("Gainers", len(df[df['change'] > 0]))
    col3.metric("Losers", len(df[df['change'] < 0]))

    # Search
    search = st.text_input("🔍 Search Stock Symbol:", "")
    if search:
        df = df[df["symbol"].str.contains(search.upper(), na=False)]

    # Sort
    sort_col = st.selectbox("Sort by:", ["symbol", "pChange", "lastPrice", "totalTradedVolume"], index=1)
    df = df.sort_values(by=sort_col, ascending=False)

    # Table
    st.dataframe(df, use_container_width=True)

    # Charts
    st.subheader("📈 Top 10 Gainers / Losers")
    col1, col2 = st.columns(2)

    with col1:
        top_gainers = df.nlargest(10, "pChange")[["symbol", "pChange"]]
        st.bar_chart(top_gainers.set_index("symbol"))

    with col2:
        top_losers = df.nsmallest(10, "pChange")[["symbol", "pChange"]]
        st.bar_chart(top_losers.set_index("symbol"))

except Exception as e:
    st.error(f"⚠️ Failed to fetch data. Error: {e}")
    st.info("Try again later or check your internet connection.")
