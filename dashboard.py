"""
Winda's Quant Dashboard - Debug Version
"""
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import sys

# Page config
st.set_page_config(
    page_title="Winda's Quant Dashboard",
    page_icon="📈",
    layout="wide"
)

# Debug info in sidebar
with st.sidebar:
    st.markdown("### 🐛 Debug Info")
    debug_mode = st.checkbox("Show Debug Info", value=False)
    
# Title
st.title("📈 Winda's Quant Dashboard")
st.markdown("*Built for learning and friendly competition!* 🎯")

# Sidebar controls
with st.sidebar:
    st.header("⚙️ Controls")
    ticker = st.text_input("Stock Ticker", "SPY")
    period = st.selectbox("Time Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)

# Load data
@st.cache_data
def load_data(ticker, period):
    try:
        data = yf.download(ticker, period=period, progress=False)
        return data
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

# Main app
if ticker:
    with st.spinner(f"Loading {ticker} data..."):
        data = load_data(ticker, period)
        
        if data.empty:
            st.error("❌ No data loaded. Please check the ticker symbol.")
        else:
            # Show basic info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Current Price", f"${data['Close'].iloc[-1]:.2f}")
            with col2:
                change_pct = ((data['Close'].iloc[-1] - data['Close'].iloc[0]) / data['Close'].iloc[0]) * 100
                st.metric("Total Change", f"{change_pct:.2f}%")
            with col3:
                st.metric("Days", len(data))
            
            # METHOD 1: Try Streamlit's native chart first (always works)
            st.subheader("📈 Price Chart (Streamlit Native)")
            try:
                st.line_chart(data['Close'])
                st.success("✅ Streamlit chart loaded successfully!")
            except Exception as e:
                st.error(f"Streamlit chart error: {e}")
            
            # METHOD 2: Try Plotly chart
            st.subheader("📊 Price Chart (Plotly Interactive)")
            try:
                # Create a simple Plotly figure
                fig = go.Figure(
                    data=go.Scatter(
                        x=data.index,
                        y=data['Close'],
                        mode='lines',
                        name='Price',
                        line=dict(color='blue')
                    )
                )
                
                fig.update_layout(
                    title=f"{ticker} Price History",
                    xaxis_title="Date",
                    yaxis_title="Price ($)",
                    height=500,
                    template="plotly_white"
                )
                
                # Try to display the chart
                st.plotly_chart(fig, use_container_width=True)
                st.success("✅ Plotly chart loaded successfully!")
                
            except Exception as e:
                st.error(f"Plotly chart error: {e}")
                st.info("💡 Try installing: pip install kaleido")
            
            # Show raw data for debugging
            if debug_mode:
                with st.expander("🔍 Debug Data"):
                    st.write("Data shape:", data.shape)
                    st.write("Data columns:", list(data.columns))
                    st.write("First few rows:", data.head())
                    st.write("Last few rows:", data.tail())
                    
                    # Check for NaN values
                    st.write("NaN values in Close:", data['Close'].isna().sum())
                    
                    # Data types
                    st.write("Data types:", data.dtypes)
                    
                    # Python and package versions
                    st.write("Python version:", sys.version)
                    st.write("Streamlit version:", st.__version__)
                    try:
                        st.write("Plotly version:", go.__version__)
                    except:
                        st.write("Plotly version: Unknown")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>✨ <strong>Winda's Quant Dashboard</strong> ✨</p>
    <p>Successfully deployed! | Not financial advice</p>
</div>
""", unsafe_allow_html=True)
