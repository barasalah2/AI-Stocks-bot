# AI Stocks Bot

An automated AI-driven trading bot that executes trades based on a hybrid strategy combining predictive Machine Learning (ML), Sentiment Analysis, and Technical Indicators.

## Project Structure
- `src/`: Core source code.
  - `data_ingestion.py`: Scripts to fetch market and news data.
  - `analysis.py`: AI and technical analysis logic.
  - `execution.py`: Trading execution logic.
  - `main.py`: Entry point for the bot.
- `data/`: Local storage for historical and real-time data.
- `models/`: Saved ML models.
- `tests/`: Unit and integration tests.

## Setup
1. Ensure Python 3.10+ is installed.
2. The virtual environment is located in `venv/`. Activate it:
   - Windows: `.\venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt` (if `venv` is not used).
4. Set up your `.env` file with Alpaca API keys:
   ```
   ALPACA_API_KEY=your_key
   ALPACA_SECRET_KEY=your_secret
   ALPACA_BASE_URL=https://paper-api.alpaca.markets
   ```

## Disclaimer
Trading stocks involves significant risk. This bot is for educational and research purposes. Always use Paper Trading mode before risking real capital.
