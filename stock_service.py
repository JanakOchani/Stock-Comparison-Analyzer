import yfinance as yf
import pandas as pd
from models import StockData
from database import Database


class StockService:
    def __init__(self):
        print("StockService object created.")

    def getStockData(self, ticker):
        try:
            ticker = ticker.upper()
            print(f"Fetching stock data for {ticker}")
            stock = yf.Ticker(ticker)
            info = stock.info
            financials = stock.financials
            current_price = info.get('currentPrice') or info.get('regularMarketPrice')

            trailing_pe = info.get('trailingPE')
            latest_revenue = (
                financials.loc['Total Revenue'].iloc[0]
                if 'Total Revenue' in financials.index
                else None
            )

            latest_profit = (
                financials.loc['Net Income'].iloc[0]
                if 'Net Income' in financials.index
                else None
            )

            previous_profit = (
                financials.loc['Net Income'].iloc[1]
                if len(financials.columns) > 1
                else None
            )

            analyzedStock = StockData(ticker)
            analyzedStock.setCurrentPrice(current_price)
            analyzedStock.setTrailingPE(trailing_pe)
            analyzedStock.setLatestRevenue(latest_revenue)
            analyzedStock.setLatestProfit(latest_profit)
            analyzedStock.setPreviousProfit(previous_profit)
            analyzedStock.setProfitGrowthPct()
            self.storeStock(analyzedStock)
            return analyzedStock

        except Exception as error:
            print(f"Error while fetching stock data: {error}")

    def storeStock(self, stock):
        create_table_query = """
        CREATE TABLE IF NOT EXISTS stock_comparison (
            id SERIAL PRIMARY KEY,
            ticker VARCHAR(20),
            analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            current_price DECIMAL(12,2),
            trailing_pe DECIMAL(10,2),
            latest_revenue BIGINT,
            latest_profit BIGINT,
            profit_growth_pct DECIMAL(10,2)

        );
        """

        db = Database()
        db.execute_query(create_table_query)

        insert_query = f"""
        INSERT INTO stock_comparison(
            ticker,
            current_price,
            trailing_pe,
            latest_revenue,
            latest_profit,
            profit_growth_pct
        )
        VALUES(

            '{stock.ticker}',
            {stock.current_price},
            {stock.trailing_pe},
            {stock.latest_revenue},
            {stock.latest_profit},
            {stock.profit_growth_pct}

        );
        """
        db.execute_query(insert_query)

    def createComparisonReport(self, stockObjects):
        try:
            stock_list = []
            for stock in stockObjects:
                stock_list.append({
                    "ticker": stock.ticker,
                    "current_price": stock.current_price,
                    "trailing_pe": stock.trailing_pe,
                    "latest_profit": stock.latest_profit
                })
            df = pd.DataFrame(stock_list)

            summary = df.groupby('ticker').agg({
                'current_price': 'mean',
                'trailing_pe': 'mean',
                'latest_profit': 'sum'
            }).round(2)

            summary.to_csv("reports/comparison_summary.csv")
            print("CSV report created successfully.")

            return summary.reset_index().to_dict(orient="records")

        except Exception as error:
            print(f"Error creating report: {error}")