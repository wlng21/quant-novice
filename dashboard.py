"""
Winda's Quant Dashboard - Ultra Reliable Version
"""
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# Page config - minimal
st.set_page_config(
    page_title="Winda's Quant Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("📈 Winda's Quant Dashboard")
st.markdown("### Your First Deployed Python App! 🎉")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Simple ticker input
    ticker = st.text_input(
        "Stock Ticker",
        value="SPY",
        help="Examples: SPY, AAPL, TSLA, MSFT"
    )
    
    # Simple period selector
    period = st.selectbox(
        "Time Period",
        ["1mo", "3mo", "6mo", "1y", "2y"],
        index=2
    )
    
    # Chart type
    chart_type = st.radio(
        "Chart Type",
        ["Line Chart", "Area Chart", "Candlestick"],
        index=0
    )
    
    st.markdown("---")
    st.markdown("**Built with:**")
    st.markdown("- Python 🐍")
    st.markdown("- Streamlit ⚡")
    st.markdown("- yFinance 📊")
    st.markdown("- Plotly 📈")

# Main content
if ticker:
    # Show loading
    with st.spinner(f"Loading {ticker} data..."):
        try:
            # Load data
            data = yf.download(ticker, period=period, progress=False)
            
            if data.empty:
                st.error(f"❌ No data found for {ticker}")
            else:
                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                
                current_price = float(data['Close'].iloc[-1])
                change = float(data['Close'].iloc[-1] - data['Close'].iloc[0])
                change_pct = (change / data['Close'].iloc[0]) * 100
                
                with col1:
                    st.metric("Current Price", f"${current_price:.2f}")
                with col2:
                    arrow = "📈" if change > 0 else "📉"
                    st.metric(f"{arrow} Change", f"${change:.2f}", f"{change_pct:.2f}%")
                with col3:
                    st.metric("High", f"${data['High'].max():.2f}")
                with col4:
                    st.metric("Low", f"${data['Low'].min():.2f}")
                
                # OPTION 1: Streamlit's built-in chart (most reliable)
                st.subheader("📊 Price History (Streamlit Native)")
                st.line_chart(data['Close'])
                
                # OPTION 2: Try Plotly if available
                try:
                    st.subheader("📈 Interactive Chart (Plotly)")
                    
                    if chart_type == "Line Chart":
                        fig = go.Figure(
                            data=go.Scatter(
                                x=data.index,
                                y=data['Close'],
                                mode='lines',
                                line=dict(color='blue', width=2),
                                name='Price'
                            )
                        )
                    elif chart_type == "Area Chart":
                        fig = go.Figure(
                            data=go.Scatter(
                                x=data.index,
                                y=data['Close'],
                                mode='lines',
                                fill='tozeroy',
                                line=dict(color='green', width=2),
                                name='Price'
                            )
                        )
                    else:  # Candlestick
                        fig = go.Figure(
                            data=go.Candlestick(
                                x=data.index,
                                open=data['Open'],
                                high=data['High'],
                                low=data['Low'],
                                close=data['Close'],
                                name='OHLC'
                            )
                        )
                    
                    fig.update_layout(
                        title=f"{ticker} - {period}",
                        xaxis_title="Date",
                        yaxis_title="Price ($)",
                        height=500,
                        template="plotly_white",
                        showlegend=False
                    )
                    
                    # Display Plotly chart
                    st.plotly_chart(fig, use_container_width=True)
                    
                except Exception as e:
                    st.info("Plotly chart unavailable. Using Streamlit charts instead.")
                    # Show additional Streamlit charts
                    st.area_chart(data['Close'])
                
                # Data table
                with st.expander("📋 View Raw Data"):
                    st.dataframe(data.tail(20), use_container_width=True)
                
                # Statistics
                with st.expander("📊 Statistics"):
                    stats = pd.DataFrame({
                        'Statistic': ['Mean', 'Median', 'Std Dev', 'Min', 'Max', '25%', '75%'],
                        'Price ($)': [
                            f"${data['Close'].mean():.2f}",
                            f"${data['Close'].median():.2f}",
                            f"${data['Close'].std():.2f}",
                            f"${data['Close'].min():.2f}",
                            f"${data['Close'].max():.2f}",
                            f"${data['Close'].quantile(0.25):.2f}",
                            f"${data['Close'].quantile(0.75):.2f}"
                        ]
                    })
                    st.table(stats)
                
                # Success message
                st.success(f"✅ Successfully loaded {len(data)} days of {ticker} data!")
                
        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.info("Try a different ticker or refresh the page.")

# About section
st.markdown("---")
st.markdown("### 🎓 About This Project")
st.markdown("""
This is my **first deployed Python application**! I built it to:
- Learn quantitative analysis
- Practice Python coding  
- Create something visual and useful
- Win a friendly bet with a friend 😉

**Tech Stack:**
- **Frontend**: Streamlit
- **Data**: Yahoo Finance API
- **Charts**: Plotly & Streamlit
- **Hosting**: Streamlit Cloud

**Next Steps:**
1. Add prediction features
2. Compare multiple stocks
3. Add news sentiment
4. Create trading simulations
""")

# Footer
st.markdown("---")
st.markdown(
    '<div style="text-align: center; color: #666; font-size: 0.9em;">'
    '<p>✨ <strong>Winda\'s First Deployed App</strong> ✨</p>'
    f'<p>Deployed on {datetime.now().strftime("%Y-%m-%d")} | Not financial advice</p>'
    '</div>',
    unsafe_allow_html=True
)
