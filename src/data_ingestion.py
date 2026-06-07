import yfinance as yf
import pandas as pd
import os
from dotenv import load_dotenv
from alpaca_trade_api.rest import REST, TimeFrame

# Load environment variables
load_dotenv()

ALPACA_API_KEY = os.getenv('ALPACA_API_KEY')
ALPACA_SECRET_KEY = os.getenv('ALPACA_SECRET_KEY')
ALPACA_BASE_URL = os.getenv('ALPACA_BASE_URL')

def fetch_historical_data_yfinance(ticker, start_date, end_date):
    """
    Fetches historical price data using yfinance.
    """
    print(f"Fetching data for {ticker} from {start_date} to {end_date}...")
    try:
        data = yf.download(ticker, start=start_date, end=end_date)
        if data.empty:
            print(f"No data found for {ticker}.")
            return None
        return data
    except Exception as e:
        print(f"Error fetching data from yfinance: {e}")
        return None

def fetch_historical_data_alpaca(ticker, start_date, end_date):
    """
    Fetches historical price data using Alpaca API.
    Requires valid API keys.
    """
    if ALPACA_API_KEY == "YOUR_ALPACA_API_KEY_HERE":
        print("Alpaca API keys not set. Please update the .env file.")
        return None
        
    api = REST(ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL)
    
    print(f"Fetching Alpaca data for {ticker}...")
    try:
        # Alpaca uses ISO format for dates
        bars = api.get_bars(ticker, TimeFrame.Day, start_date, end_date).df
        return bars
    except Exception as e:
        print(f"Error fetching data from Alpaca: {e}")
        return None

def fetch_news_headlines(ticker):
    """
    Fetches recent news headlines for a ticker using yfinance.
    """
    print(f"Fetching news headlines for {ticker}...")
    try:
        ticker_obj = yf.Ticker(ticker)
        news = ticker_obj.news
        headlines = []
        for item in news[:5]:
            if 'content' in item and 'title' in item['content']:
                headlines.append(item['content']['title'])
            elif 'title' in item:
                headlines.append(item['title'])
        return headlines
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []

import requests
from bs4 import BeautifulSoup

def fetch_trending_tickers():
    """
    Scrapes live trending and most active tickers from Yahoo Finance.
    This ensures the bot discovers 'booming' stocks autonomously.
    """
    print("Searching for live trending and booming stocks...")
    tickers = set()
    urls = [
        "https://finance.yahoo.com/trending-tickers",
        "https://finance.yahoo.com/most-active"
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    for url in urls:
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                # Find all ticker symbols in the tables
                # In modern Yahoo Finance, tickers are often in <a> tags with data-symbol attribute 
                # or within specific table cells.
                for link in soup.find_all('a', {'data-test': 'quoteLink'}):
                    ticker = link.text.strip()
                    if ticker and len(ticker) <= 5: # Filter out weird long strings
                        tickers.add(ticker)
                
                # Fallback: Look for any text that looks like a ticker in table rows
                for row in soup.find_all('tr'):
                    first_cell = row.find('td')
                    if first_cell:
                        ticker = first_cell.text.strip()
                        if ticker and ticker.isupper() and 1 <= len(ticker) <= 5:
                            tickers.add(ticker)
                            
        except Exception as e:
            print(f"Error scraping {url}: {e}")

    final_list = list(tickers)
    print(f"Discovered {len(final_list)} active/trending stocks.")
    return final_list[:30] # Limit to top 30 to avoid over-scanning

def save_data_to_csv(df, filename):
    """
    Saves the dataframe to a CSV file in the data/ directory.
    """
    if df is not None:
        os.makedirs('data', exist_ok=True)
        path = os.path.join('data', filename)
        df.to_csv(path)
        print(f"Data saved to {path}")

if __name__ == "__main__":
    # Example usage
    ticker = "AAPL"
    data = fetch_historical_data_yfinance(ticker, "2023-01-01", "2024-01-01")
    if data is not None:
        save_data_to_csv(data, f"{ticker}_historical.csv")
