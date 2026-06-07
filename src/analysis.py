import pandas as pd
import pandas_ta as ta
import os

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

# Load FinBERT model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")

def get_sentiment(text_list):
    """
    Analyzes sentiment of a list of financial news headlines.
    Returns the average sentiment score (1 for positive, -1 for negative, 0 for neutral).
    """
    if not text_list:
        return 0
        
    inputs = tokenizer(text_list, padding=True, truncation=True, return_tensors='pt')
    
    with torch.no_grad():
        outputs = model(**inputs)
        
    predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
    
    # FinBERT labels: 0 -> positive, 1 -> negative, 2 -> neutral
    # We'll map them to scores: positive: 1, negative: -1, neutral: 0
    pos_scores = predictions[:, 0]
    neg_scores = predictions[:, 1]
    
    # Calculate weighted average sentiment
    sentiment_score = (pos_scores.sum() - neg_scores.sum()) / len(text_list)
    
    return sentiment_score.item()

def calculate_technical_indicators(df):

    """
    Calculates technical indicators for the given dataframe.
    """
    if df is None or df.empty:
        return None
        
    print("Calculating technical indicators...")
    
    # Ensure numeric types
    for col in ['Close', 'High', 'Low', 'Open', 'Volume']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    df.dropna(subset=['Close'], inplace=True)
    
    # Calculate RSI
    df['RSI'] = ta.rsi(df['Close'], length=14)
    
    # Calculate EMA
    df['EMA_20'] = ta.ema(df['Close'], length=20)
    df['EMA_50'] = ta.ema(df['Close'], length=50)
    
    # Calculate MACD
    macd = ta.macd(df['Close'])
    if macd is not None:
        df = pd.concat([df, macd], axis=1)
        
    # Calculate Bollinger Bands
    bbands = ta.bbands(df['Close'], length=20, std=2)
    if bbands is not None:
        df = pd.concat([df, bbands], axis=1)
        
    df.dropna(inplace=True)
    return df

def load_and_clean_data(filepath):
    """
    Loads yfinance CSV and cleans the multi-row header structure.
    """
    # Read with skip-rows to bypass the Ticker/Date multi-header mess from yfinance
    df = pd.read_csv(filepath, skiprows=2)
    
    # yfinance output often looks like: [Date, Price, Close, High, Low, Open, Volume]
    # But based on inspection: [Date, Close, High, Low, Open, Volume] (Date is index 0)
    df.columns = ['Date', 'Close', 'High', 'Low', 'Open', 'Volume']
    df['Date'] = pd.to_datetime(df['Date'])
    df.set_index('Date', inplace=True)
    
    return df

if __name__ == "__main__":
    # Test Sentiment Analysis
    headlines = [
        "Apple reports record-breaking quarterly revenue.",
        "Concerns grow over slowing iPhone demand in China.",
        "Analysts upgrade Apple stock to 'Strong Buy' ahead of product launch."
    ]
    print(f"Testing sentiment for headlines: {headlines}")
    sentiment_score = get_sentiment(headlines)
    print(f"Average Sentiment Score: {sentiment_score:.4f} (-1 to 1)")

    data_path = "data/AAPL_historical.csv"
    if os.path.exists(data_path):
        df = load_and_clean_data(data_path)
        processed_df = calculate_technical_indicators(df)
        if processed_df is not None:
            print("Successfully calculated indicators.")
            print(processed_df.tail())
            processed_df.to_csv("data/AAPL_processed.csv")
    else:
        print(f"Data file {data_path} not found.")
