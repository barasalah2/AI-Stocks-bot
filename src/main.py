import os
import pandas as pd
from datetime import datetime, timedelta
from data_ingestion import fetch_historical_data_yfinance, fetch_news_headlines, fetch_trending_tickers
from analysis import calculate_technical_indicators, get_sentiment

def run_market_scan(ticker, silent=False):
    if not silent: print(f"Scanning {ticker}...")
    
    # 1. Fetch Data
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d')
    
    df = fetch_historical_data_yfinance(ticker, start_date, end_date)
    
    if df is None or df.empty:
        return None

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    # 2. Calculate Indicators
    processed_df = calculate_technical_indicators(df.copy())
    if processed_df is None or processed_df.empty:
        return None
        
    latest_data = processed_df.iloc[-1]
    
    # 3. Fetch News & Sentiment
    headlines = fetch_news_headlines(ticker)
    sentiment_score = 0
    if headlines:
        sentiment_score = get_sentiment(headlines)

    # 4. Strategy Logic (Heuristic)
    signal = "NEUTRAL"
    confidence = 0
    
    # Simple Scoring
    if latest_data['EMA_20'] > latest_data['EMA_50']: confidence += 1 # Bullish Trend
    if latest_data['RSI'] < 30: confidence += 1 # Oversold
    if latest_data['RSI'] > 70: confidence -= 1 # Overbought
    if sentiment_score > 0.2: confidence += 1
    if sentiment_score < -0.2: confidence -= 1

    if confidence >= 2: signal = "BUY"
    elif confidence <= -2: signal = "SELL"
    
    return {
        "ticker": ticker,
        "price": latest_data['Close'],
        "rsi": latest_data['RSI'],
        "sentiment": sentiment_score,
        "signal": signal,
        "confidence": confidence
    }

def screen_market(tickers=None):
    if tickers is None:
        print("Starting Autonomous News Discovery...")
        tickers = fetch_trending_tickers()
        
    print(f"\n{'='*20} SCANNING NEWS TRENDS {'='*20}")
    results = []
    for ticker in tickers:
        try:
            # Check for news volume first
            headlines = fetch_news_headlines(ticker)
            if not headlines:
                continue # Skip stocks with no news coverage
                
            res = run_market_scan(ticker, silent=True)
            if res:
                results.append(res)
        except Exception as e:
            print(f"Error scanning {ticker}: {e}")
            
    # Sort results by confidence (absolute value) and sentiment
    results.sort(key=lambda x: (abs(x['confidence']), abs(x['sentiment'])), reverse=True)
    
    print(f"\n{'*'*10} NEWS-DRIVEN OPPORTUNITIES {'*'*10}")
    print(f"{'TICKER':<10} | {'PRICE':<10} | {'SIGNAL':<10} | {'CONFIDENCE':<10} | {'SENTIMENT':<10}")
    print("-" * 65)
    
    final_output = []
    for res in results:
        # Show all that have any signal or high sentiment
        if res['signal'] != "NEUTRAL" or abs(res['sentiment']) > 0.3:
            print(f"{res['ticker']:<10} | ${res['price']:<9.2f} | {res['signal']:<10} | {res['confidence']:<10} | {res['sentiment']:<10.4f}")
            final_output.append(res)
    
    # Save results to CSV by date
    if final_output:
        os.makedirs('results', exist_ok=True)
        date_str = datetime.now().strftime('%Y-%m-%d')
        file_path = f"results/scan_{date_str}.csv"
        
        df_results = pd.DataFrame(final_output)
        
        # If file exists, append without header; otherwise create new
        if os.path.exists(file_path):
            df_results.to_csv(file_path, mode='a', header=False, index=False)
        else:
            df_results.to_csv(file_path, index=False)
            
        print(f"\n[INFO] Results saved to {file_path}")
    
    print(f"\n{'='*55}\n")

if __name__ == "__main__":
    choice = input("1. Discover Stocks from News\n2. Single Ticker Scan\nEnter choice: ")
    if choice == "1":
        screen_market()
    else:
        ticker_to_scan = input("Enter ticker: ").upper() or "AAPL"
        report = run_market_scan(ticker_to_scan)
        if report:
            print(f"\n--- SCAN RESULT: {ticker_to_scan} ---")
            for k, v in report.items():
                print(f"{k.upper()}: {v}")
