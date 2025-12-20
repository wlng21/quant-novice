"""
Core stock prediction engine for Quant Novice
Simple, educational, and hackable!
"""
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class SimpleQuantPredictor:
    """
    A beginner-friendly stock predictor.
    
    Key Design Principles:
    1. Simple to understand
    2. Easy to modify
    3. Educational focus
    4. No black boxes
    """
    
    def __init__(self, ticker="SPY", years=3):
        self.ticker = ticker
        self.years = years
        self.data = None
        self.model = None
        self.features_df = None
        
    def fetch_data(self):
        """
        Fetch historical stock data from Yahoo Finance.
        
        Returns:
            DataFrame with OHLCV (Open, High, Low, Close, Volume) data
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * self.years)
        
        print(f"📥 Downloading {self.ticker} data ({self.years} years)...")
        self.data = yf.download(
            self.ticker, 
            start=start_date, 
            end=end_date,
            progress=False
        )
        
        if self.data.empty:
            raise ValueError(f"No data found for {self.ticker}")
            
        print(f"✅ Downloaded {len(self.data)} trading days")
        return self.data
    
    def create_features(self):
        """
        Create simple, interpretable features for prediction.
        
        Features created:
        - Returns: Daily percentage change
        - Moving averages: Short-term trend
        - Volume indicators: Trading activity
        - Volatility: Market risk
        - Momentum: Price movement strength
        """
        if self.data is None:
            self.fetch_data()
            
        df = self.data.copy()
        
        # 1. Basic Returns
        df['Returns'] = df['Close'].pct_change()
        
        # 2. Moving Averages (Simple but effective!)
        df['SMA_5'] = df['Close'].rolling(window=5).mean()
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['EMA_12'] = df['Close'].ewm(span=12).mean()
        
        # 3. Volume Features
        df['Volume_SMA'] = df['Volume'].rolling(window=10).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
        
        # 4. Volatility (Risk)
        df['Volatility'] = df['Returns'].rolling(window=20).std()
        
        # 5. Price Ranges
        df['Daily_Range'] = (df['High'] - df['Low']) / df['Close']
        
        # 6. Momentum Indicators
        df['Momentum_5'] = df['Close'].pct_change(5)
        df['Momentum_10'] = df['Close'].pct_change(10)
        
        # 7. Simple Support/Resistance
        df['Rolling_Max'] = df['High'].rolling(window=20).max()
        df['Rolling_Min'] = df['Low'].rolling(window=20).min()
        df['Near_Resistance'] = (df['High'] - df['Rolling_Max']) / df['Close']
        df['Near_Support'] = (df['Low'] - df['Rolling_Min']) / df['Close']
        
        # 8. Day of Week (Beginner's creativity!)
        df['Day_of_Week'] = df.index.dayofweek  # Monday=0, Friday=4
        
        # Target: Will price go up tomorrow? (Binary classification)
        df['Target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
        
        # Drop rows with NaN values
        self.features_df = df.dropna()
        
        print(f"✅ Created {len(self.features_df.columns)} features")
        return self.features_df
    
    def train_model(self, test_size=0.2):
        """
        Train a Random Forest classifier.
        
        Why Random Forest?
        - Handles non-linear relationships
        - Doesn't overfit too much
        - Feature importance scores
        - Works well out of the box
        """
        from sklearn.model_selection import train_test_split
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.metrics import accuracy_score, classification_report
        
        if self.features_df is None:
            self.create_features()
            
        df = self.features_df
        
        # Feature selection (excluding target and date columns)
        exclude_cols = ['Target', 'Open', 'High', 'Low', 'Close', 'Volume']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        X = df[feature_cols]
        y = df['Target']
        
        # Split chronologically (important for time series!)
        split_idx = int(len(X) * (1 - test_size))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Train model
        print("🤖 Training Random Forest model...")
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        
        # Evaluate
        accuracy = accuracy_score(y_test, y_pred)
        print(f"📊 Model Accuracy: {accuracy:.2%}")
        print("\n📋 Classification Report:")
        print(classification_report(y_test, y_pred))
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': feature_cols,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\n🎯 Top 5 Important Features:")
        for _, row in feature_importance.head().iterrows():
            print(f"  {row['feature']}: {row['importance']:.3f}")
        
        return self.model, y_pred, X_test.index
    
    def predict_next_day(self):
        """
        Predict if tomorrow's price will go up.
        Returns a simple buy/hold/sell signal.
        """
        if self.model is None or self.features_df is None:
            self.train_model()
            
        # Get latest data point
        latest_features = self.features_df.iloc[-1:]
        
        # Exclude target and price columns
        exclude_cols = ['Target', 'Open', 'High', 'Low', 'Close', 'Volume']
        feature_cols = [col for col in latest_features.columns 
                       if col not in exclude_cols]
        
        X_latest = latest_features[feature_cols]
        
        # Make prediction
        prediction = self.model.predict(X_latest)[0]
        probability = self.model.predict_proba(X_latest)[0]
        
        # Create signal
        if prediction == 1 and probability[1] > 0.6:
            signal = "STRONG BUY"
        elif prediction == 1:
            signal = "BUY"
        elif prediction == 0 and probability[0] > 0.6:
            signal = "STRONG SELL"
        else:
            signal = "HOLD"
        
        print(f"\n🎯 Next Day Prediction for {self.ticker}")
        print(f"   Signal: {signal}")
        print(f"   Probability Up: {probability[1]:.2%}")
        print(f"   Probability Down: {probability[0]:.2%}")
        
        return {
            'signal': signal,
            'probability_up': probability[1],
            'prediction': prediction
        }
    
    def backtest_simple(self, predictions, test_dates):
        """
        Simple backtest: Buy when model says buy, hold otherwise.
        
        Note: This is VERY simplified! Real backtesting needs:
        - Transaction costs
        - Slippage
        - Position sizing
        - Risk management
        """
        df = self.features_df.loc[test_dates].copy()
        df['Prediction'] = predictions
        
        # Calculate strategy returns
        df['Strategy_Return'] = df['Returns'] * df['Prediction']
        
        # Calculate cumulative returns
        df['Cumulative_Market'] = (1 + df['Returns']).cumprod()
        df['Cumulative_Strategy'] = (1 + df['Strategy_Return']).cumprod()
        
        # Basic metrics
        market_return = (df['Cumulative_Market'].iloc[-1] - 1) * 100
        strategy_return = (df['Cumulative_Strategy'].iloc[-1] - 1) * 100
        
        # Risk metrics
        strategy_volatility = df['Strategy_Return'].std() * np.sqrt(252) * 100
        market_volatility = df['Returns'].std() * np.sqrt(252) * 100
        
        # Win rate
        win_rate = (df['Strategy_Return'] > 0).mean() * 100
        
        print("\n" + "="*50)
        print("📈 BACKTEST RESULTS")
        print("="*50)
        print(f"Market Return:      {market_return:7.2f}%")
        print(f"Strategy Return:    {strategy_return:7.2f}%")
        print(f"Market Volatility:  {market_volatility:7.2f}%")
        print(f"Strategy Volatility:{strategy_volatility:7.2f}%")
        print(f"Win Rate:           {win_rate:7.2f}%")
        print(f"Total Trades:       {int(df['Prediction'].sum()):7}")
        print("="*50)
        
        return df


# Example usage
if __name__ == "__main__":
    print("="*60)
    print("QUANT NOVICE - STOCK PREDICTION SYSTEM")
    print("="*60)
    
    # Initialize with S&P 500 ETF
    predictor = SimpleQuantPredictor(ticker="SPY", years=3)
    
    # Full pipeline
    data = predictor.fetch_data()
    features = predictor.create_features()
    model, predictions, test_dates = predictor.train_model()
    predictor.predict_next_day()
    results = predictor.backtest_simple(predictions, test_dates)
    
    print("\n✅ Done! Check out the dashboard for visualizations.")
