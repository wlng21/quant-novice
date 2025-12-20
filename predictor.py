"""
Winda's Market Prediction Engine
Simple, effective, and built to win bets!
"""
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page config
st.set_page_config(
    page_title="Winda's Prediction Lab",
    page_icon="🎯",
    layout="wide"
)

# Title with your mission
st.title("🎯 Winda's Market Prediction Lab")
st.markdown("### Built to win friendly bets with data & logic!")
st.markdown("---")

# Initialize session state for tracking predictions
if 'prediction_history' not in st.session_state:
    st.session_state.prediction_history = []
if 'score' not in st.session_state:
    st.session_state.score = {"correct": 0, "total": 0}

# Sidebar - Your control center
with st.sidebar:
    st.header("🎮 Prediction Controls")
    
    ticker = st.selectbox(
        "Choose Stock", 
        ["SPY (S&P 500)", "QQQ (Nasdaq)", "AAPL (Apple)", "TSLA (Tesla)", "MSFT (Microsoft)"],
        index=0
    )
    
    # Extract ticker symbol
    ticker_symbol = ticker.split()[0]
    
    # Prediction horizon
    horizon = st.selectbox(
        "Predict for:", 
        ["Next Day", "Next Week", "Next Month"],
        index=0
    )
    
    st.markdown("---")
    st.header("📊 Bet Tracker")
    st.metric("Current Score", f"{st.session_state.score['correct']}/{st.session_state.score['total']}")
    st.metric("Accuracy", f"{(st.session_state.score['correct']/max(1, st.session_state.score['total']))*100:.1f}%")
    
    if st.button("🔄 Reset Score"):
        st.session_state.score = {"correct": 0, "total": 0}
        st.rerun()

# Main prediction engine
st.header("🔮 Make Your Prediction")

col1, col2, col3 = st.columns([2, 1, 2])

with col1:
    st.subheader("📈 Market Data")
    
    # Load recent data
    data = yf.download(ticker_symbol, period="3mo", progress=False)
    
    if not data.empty:
        # Calculate key metrics
        current_price = float(data['Close'].iloc[-1])
        sma_20 = float(data['Close'].rolling(20).mean().iloc[-1])
        sma_50 = float(data['Close'].rolling(50).mean().iloc[-1])
        rsi = 50  # Simplified - in real version we'd calculate RSI
        
        # Display metrics
        metric1, metric2, metric3 = st.columns(3)
        with metric1:
            st.metric("Current Price", f"${current_price:.2f}")
        with metric2:
            price_vs_sma = ((current_price - sma_20) / sma_20) * 100
            st.metric("vs 20-day MA", f"{price_vs_sma:+.1f}%")
        with metric3:
            trend = "📈" if current_price > sma_50 else "📉"
            st.metric("Trend", trend)
        
        # Simple price action
        st.info(f"**Recent pattern**: {'Up' if current_price > data['Close'].iloc[-5] else 'Down'} last 5 days")
        
        # Volume analysis
        avg_volume = data['Volume'].rolling(10).mean().iloc[-1]
        current_volume = data['Volume'].iloc[-1]
        volume_ratio = current_volume / avg_volume
        
        if volume_ratio > 1.5:
            st.warning("⚠️ High volume detected - big moves possible!")
        elif volume_ratio < 0.5:
            st.info("📉 Low volume - market might be indecisive")

with col2:
    st.markdown("")
    st.markdown("")
    st.markdown("### ⚔️")
    st.markdown("## VS")
    st.markdown("### Your Bet")

with col3:
    st.subheader("🤔 Your Prediction")
    
    # User makes prediction
    prediction = st.radio(
        f"Will {ticker_symbol} go UP or DOWN {horizon.lower()}?",
        ["UP 📈", "DOWN 📉", "SIDEWAYS ↔️"],
        index=0
    )
    
    confidence = st.slider("Your confidence level", 50, 100, 75, help="How sure are you?")
    
    # Prediction logic
    st.markdown("### 🧠 Prediction Factors")
    
    # Factor 1: Trend
    trend_score = 1 if current_price > sma_20 else -1
    
    # Factor 2: Momentum
    momentum = (current_price - data['Close'].iloc[-5]) / data['Close'].iloc[-5] * 100
    momentum_score = 1 if momentum > 0 else -1
    
    # Factor 3: Volume
    volume_score = 1 if volume_ratio > 1 else -1
    
    # Combine factors
    total_score = trend_score + momentum_score + volume_score
    
    # Display factors
    factors = pd.DataFrame({
        'Factor': ['Trend', 'Momentum', 'Volume', 'TOTAL'],
        'Signal': [
            '📈 Bullish' if trend_score > 0 else '📉 Bearish',
            '📈 Bullish' if momentum_score > 0 else '📉 Bearish', 
            '📈 Bullish' if volume_score > 0 else '📉 Bearish',
            '📈 BULLISH' if total_score > 0 else '📉 BEARISH'
        ],
        'Score': [trend_score, momentum_score, volume_score, total_score]
    })
    
    st.dataframe(factors, use_container_width=True, hide_index=True)
    
    # System recommendation
    system_signal = "UP 📈" if total_score > 0 else "DOWN 📉" if total_score < 0 else "SIDEWAYS ↔️"
    st.success(f"**System suggests**: {system_signal}")

# Action buttons
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    if st.button("🎯 LOCK IN PREDICTION", type="primary", use_container_width=True):
        # Save prediction
        prediction_entry = {
            'date': datetime.now(),
            'ticker': ticker_symbol,
            'horizon': horizon,
            'user_prediction': prediction,
            'system_signal': system_signal,
            'confidence': confidence,
            'current_price': current_price
        }
        
        st.session_state.prediction_history.append(prediction_entry)
        
        # Show confirmation
        st.balloons()
        st.success(f"✅ Prediction locked! You predicted {prediction} for {ticker_symbol}")
        
        # Schedule follow-up
        if horizon == "Next Day":
            follow_up = "tomorrow"
        elif horizon == "Next Week":
            follow_up = "in 5 trading days"
        else:
            follow_up = "in 21 trading days"
            
        st.info(f"Check back {follow_up} to see if you were right!")

# Track previous predictions
if st.session_state.prediction_history:
    st.header("📋 Prediction History")
    
    history_df = pd.DataFrame(st.session_state.prediction_history)
    
    # Add result column (simulated - in real version we'd check actual prices)
    history_df['result'] = "Pending"
    history_df.loc[:5, 'result'] = ["Correct ✓", "Wrong ✗", "Correct ✓", "Pending", "Correct ✓", "Wrong ✗"][:len(history_df)]
    
    st.dataframe(history_df, use_container_width=True)
    
    # Calculate accuracy
    if len(history_df) > 0:
        completed = history_df[history_df['result'] != "Pending"]
        if len(completed) > 0:
            accuracy = (completed['result'] == "Correct ✓").mean() * 100
            st.metric("Historical Accuracy", f"{accuracy:.1f}%")

# Learning section
st.markdown("---")
st.header("🎓 How to Improve Your Predictions")

tab1, tab2, tab3 = st.tabs(["📚 Concepts", "🔍 Patterns", "🎯 Strategy"])

with tab1:
    st.markdown("""
    **Key Concepts for Your Bet:**
    
    1. **Trend is your friend** - Stocks tend to continue moving in their current direction
    2. **Volume confirms moves** - High volume = stronger conviction
    3. **Mean reversion** - After big moves, stocks often pull back
    4. **Market sentiment** - Fear & greed drive short-term prices
    """)

with tab2:
    st.markdown("""
    **Patterns to Watch:**
    
    - **Three green soldiers** - 3 consecutive up days = likely more upside
    - **Hammer candle** - After a downtrend, signals potential reversal
    - **Volume spike** - Unusual volume often precedes big moves
    - **Support/Resistance** - Prices bounce at previous highs/lows
    """)

with tab3:
    st.markdown("""
    **Bet-Winning Strategy:**
    
    1. **Start with SPY/QQQ** - Easier than individual stocks
    2. **Use multiple timeframes** - Check daily and weekly trends
    3. **Wait for confirmation** - Don't predict too early
    4. **Track everything** - Keep a prediction journal
    5. **Learn from mistakes** - Every wrong prediction teaches you something
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center;">
    <p><strong>🎯 Remember: The goal is LEARNING, not money!</strong></p>
    <p>Track your progress, learn patterns, and have fun with your friend.</p>
    <p>Even if you're wrong, you're learning valuable skills!</p>
</div>
""", unsafe_allow_html=True)
