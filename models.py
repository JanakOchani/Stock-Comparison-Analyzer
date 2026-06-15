class StockData:
    def __init__(self, l_ticker):

        self.ticker = l_ticker
        self.current_price = 0
        self.trailing_pe = 0
        self.latest_revenue = 0
        self.latest_profit = 0
        self.previous_profit = 0
        self.profit_growth_pct = None

    def setCurrentPrice(self, val):
        self.current_price = val

    def setTrailingPE(self, val):
        self.trailing_pe = val

    def setLatestRevenue(self, val):
        self.latest_revenue = val

    def setLatestProfit(self, val):
        self.latest_profit = val

    def setPreviousProfit(self, val):
        self.previous_profit = val

    def setProfitGrowthPct(self):
        if self.latest_profit and self.previous_profit and self.previous_profit != 0:
            self.profit_growth_pct = round(
                ((self.latest_profit - self.previous_profit) / self.previous_profit) * 100,
                2
            )

    def getJSON(self):
        return {
            "ticker": self.ticker,
            "current_price": self.current_price,
            "trailing_pe": self.trailing_pe,
            "latest_revenue": self.latest_revenue,
            "latest_profit": self.latest_profit,
            "profit_growth_pct": self.profit_growth_pct
        }