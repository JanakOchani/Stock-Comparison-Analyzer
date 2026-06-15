from fastapi import FastAPI
import pandas as pd
import psycopg2

from stock_service import StockService
stockComparator = FastAPI()


@stockComparator.get("/")
def root():
    return {"Hello": "Stock Comparator API"}

@stockComparator.post("/compare-stocks")
def compareStocks():

    try:
        print("Reading CSV file.")
        df = pd.read_csv("input_stocks.csv")
        tickers = df['ticker'].tolist()[:2]
        print(f"Tickers found: {tickers}")
        stockService = StockService()
        analyzedStocks = []

        for ticker in tickers:
            stock = stockService.getStockData(ticker)
            analyzedStocks.append(stock)

        comparison = stockService.createComparisonReport(analyzedStocks)

        print(f"Stock comparison completed. {comparison}")


    except Exception as error:
        print(f"Error inside compareStocks API: {error}")
        return {"error": str(error)}


@stockComparator.get("/stock-reports")
def getStockReports():
    try:
        connection = psycopg2.connect(
            host='localhost',
            port='5432',
            database='stock_fundamentals',
            user='postgres',
            password='postgres'
        )

        cursor = connection.cursor()
        query = """
        SELECT

            ticker,
            AVG(trailing_pe) as avg_pe,
            MAX(current_price) as highest_price,
            SUM(latest_profit) as total_profit
        FROM stock_comparison
        WHERE analysis_date > '2025-06-01'
        GROUP BY ticker;
        """

        cursor.execute(query)
        rows = cursor.fetchall()
        results = []

        for row in rows:
            results.append({
                "ticker": row[0],
                "average_pe": row[1],
                "highest_price": row[2],
                "total_profit": row[3]
            })

        cursor.close()
        connection.close()

        print("Fetched stock reports successfully.")
        return results

    except Exception as error:
        print(f"Error fetching reports: {error}")
        return {"error": str(error)}