"""
Simple Dashboard for Quant Novice - Minimal version
"""
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Page config
st.set_page_config(page_title="Quant Novice", layout="wide")

# Title
st.title("📈 Quant Novice - Simple Dashboard")
st.markdown("*Beginner-friendly stock analysis*")

# Sidebar
st.sidebar.header("Controls")
ticker = st.sidebar.text_input("Stock Ticker", "SPY")
period = st.sidebar.selectbox("Time Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"])

# Load data
@st.cache_data
def load_data(ticker, period):
    data = yf.download(ticker, period=period)
    return data

if st.sidebar.button("Analyze") or ticker:
    with st.spinner(f"Loading {ticker} data..."):
        data = load_data(ticker, period)
        
        if data.empty:
            st.error(f"No data found for {ticker}")
        else:
            # Basic info - FIXED: iloc not iLoc
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Current Price", f"${data['Close'].iloc[-1]:.2f}")
            with col2:
                change = data['Close'].iloc[-1] - data['Close'].iloc[0]
                pct_change = (change / data['Close'].iloc[0]) * 100
                st.metric("Total Change", f"${change:.2f}", f"{pct_change:.2f}%")
            with col3:
                st.metric("Volume", f"{data['Volume'].iloc[-1]:,}")
            with col4:
                st.metric("Days", len(data))
            
            # Price chart
            st.subheader(f"{ticker} Price Chart")
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=data.index,
                y=data['Close'],
                mode='lines',
                name='Price',
                line=dict(color='blue', width=2)
            ))
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Price ($)",
                template="plotly_white"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Data table
            st.subheader("Recent Data")
            st.dataframe(data.tail(10), use_container_width=True)
            
            # Simple statistics
            st.subheader("Statistics")
            stats = pd.DataFrame({
                'Statistic': ['Mean', 'Std Dev', 'Min', 'Max', '25%', '50%', '75%'],
                'Price': [
                    data['Close'].mean(),
                    data['Close'].std(),
                    data['Close'].min(),
                    data['Close'].max(),
                    data['Close'].quantile(0.25),
                    data['Close'].quantile(0.50),
                    data['Close'].quantile(0.75)
                ]
            })
            st.dataframe(stats, use_container_width=True)

# Instructions
with st.expander("ℹ️ How to use"):
    st.markdown("""
    1. Enter a stock ticker (e.g., AAPL, TSLA, SPY)
    2. Select time period
    3. Click 'Analyze' or press Enter
    4. View charts and statistics
    
    **Popular tickers to try:**
    - SPY (S&P 500 ETF)
    - AAPL (Apple)
    - TSLA (Tesla)
    - MSFT (Microsoft)
    - GOOGL (Google)
    """)

# Footer
st.markdown("---")
st.caption("For educational purposes only. Not financial advice.")
