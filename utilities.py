#Helper Functions

import matplotlib.pyplot as plt

from os import system, name

# Function to Clear the Screen
def clear_screen():
    if name == "nt": # User is running Windows
        _ = system('cls')
    else: # User is running Linux or Mac
        _ = system('clear')

# Function to sort the stock list (alphabetical)
def sortStocks(stock_list):
    ## Sort the stock list
    pass


# Function to sort the daily stock data (oldest to newest) for all stocks
def sortDailyData(stock_list):
    for stock in stock_list:
        stock.DataList.sort(key=lambda x: x.date)

# Function to create stock chart
def display_stock_chart(stock_list, symbol):
    stock = None
    for s in stock_list:
        if s.symbol == symbol:
            stock = s
            break

    if not stock:
        print("Stock not found.")
        return

    if not stock.DataList:
        print("No data available to chart.")
        return

    dates = [d.date for d in stock.DataList]
    closes = [d.close for d in stock.DataList]

    plt.figure(figsize=(10,5))
    plt.plot(dates, closes)
    plt.title(f"Price History for {stock.symbol}")
    plt.xlabel("Date")
    plt.ylabel("Close Price ($)")
    plt.grid(True)
    plt.tight_layout()
    plt.show()