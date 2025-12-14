# stock_console.py
# Summary: This module contains the user interface and logic for a console-based version of the stock manager program.

from datetime import datetime, timedelta
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortDailyData
from os import path
import stock_data
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time
import requests
import pandas as pd
import requests
from io import StringIO
import time
import stock_data  # your module to import CSV into Stock objects
import yfinance as yf
import webbrowser

# Main Menu
def main_menu(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Stock Analyzer ---")
        print("1 - Manage Stocks (Add, Update, Delete, List)")
        print("2 - Show Report")
        print("3 - Show Chart")
        print("4 - Manage Data (Save, Load, Retrieve)")
        print("0 - Exit Program")
        option = input("Enter Menu Option: ")
        while option not in ["1","2","3","4","0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Stock Analyzer ---")
            print("1 - Manage Stocks (Add, Update, Delete, List)")
            print("2 - Add Daily Stock Data (Date, Price, Volume)")
            print("3 - Show Report")
            print("4 - Show Chart")
            print("5 - Manage Data (Save, Load, Retrieve)")
            print("0 - Exit Program")
            option = input("Enter Menu Option: ")
        if option == "1":
            manage_stocks(stock_list)
        elif option == "2":
            display_report(stock_list)
        elif option == "3":
            display_chart(stock_list)
        elif option == "4":
            manage_data(stock_list)
        else:
            clear_screen()
            print("Goodbye")


# Manage Stocks
def manage_stocks(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Stocks ---")
        print("1 - Add Stock")
        print("2 - Update Shares")
        print("3 - Delete Stock")
        print("4 - List Stocks")
        print("0 - Exit Manage Stocks")
        option = input("Enter Menu Option: ")
        while option not in ["1","2","3","4","0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("1 - Add Stock")
            print("2 - Update Shares")
            print("3 - Delete Stock")
            print("4 - List Stocks")
            print("0 - Exit Manage Stocks")
            option = input("Enter Menu Option: ")
        if option == "1":
            add_stock(stock_list)
        elif option == "2":
            update_shares(stock_list)
        elif option == "3":
            delete_stock(stock_list)
        elif option == "4":
            list_stocks(stock_list)
        else:
            print("Returning to Main Menu")

# Add new stock to track
def add_stock(stock_list):
    symbol = input("Enter Stock Symbol: ").upper()
    name = input("Enter Stock Name: ")
    shares = float(input("Enter Number of Shares: "))
    new_stock = Stock(symbol, name, shares)
    stock_list.append(new_stock)
    print(f"{symbol} added to portfolio.")
    input("Press Enter to Continue")

# Buy or Sell Shares Menu
def update_shares(stock_list):
    option = ""
    while option != "0":
        pass  # Placeholder for future implementation

# Buy Stocks (add to shares)
def buy_stock(stock_list):
    clear_screen()
    print("Buy Shares ---")
    print("Stock List: [", end="")
    pass  # Placeholder for future implementation

# Sell Stocks (subtract from shares)
def sell_stock(stock_list):
    clear_screen()
    pass  # Placeholder for future implementation

# Remove stock and all daily data
def delete_stock(stock_list):
    clear_screen()
    pass  # Placeholder for future implementation

# List stocks being tracked
def list_stocks(stock_list):
    clear_screen()
    print("List of Stocks ---\n")
    if len(stock_list) == 0:
        print("No stocks in your portfolio.")
        input("\nPress Enter to continue...")
        return
    print(f"{'Symbol':<10}{'Name':<25}{'Shares':<10}")
    print("-" * 45)
    for stock in stock_list:
        print(f"{stock.symbol:<10}{stock.name:<25}{stock.shares:<10}")
    input("\nPress Enter to continue...")


# Display Report for All Stocks (showing only Close and Volume)
def display_report(stock_list):
    clear_screen()
    print("Stock Report ---\n")
    if len(stock_list) == 0:
        print("No stocks in portfolio.")
        input("Press Enter to continue...")
        return
    for stock in stock_list:
        print(f"--- {stock.symbol} ({stock.name}) ---")
        print(f"Shares: {stock.shares}")
        print("Date        Close     Volume")  # updated header
        if len(stock.DataList) == 0:
            print("  No history found.\n")
            continue
        for day in stock.DataList:
            date_str = day.date.strftime("%Y-%m-%d")
            print(f"{date_str:<12}{day.close:8.2f} {int(day.volume):10}")
        print("")  # blank line between stocks
    input("Press Enter to continue...")


# Display Stock Chart
def display_chart(stock_list):
    clear_screen()
    print("Create Stock Chart")
    print("Stock List:")
    for i, stock in enumerate(stock_list):
        print(f"{i+1}. {stock.symbol}")
    
    try:
        choice = int(input("Select stock number: "))
        if choice < 1 or choice > len(stock_list):
            raise ValueError
    except ValueError:
        print("Invalid choice.")
        input("Press Enter to continue...")
        return

    stock = stock_list[choice - 1]
    # Pass as a list
    display_stock_chart([stock], stock.symbol)
    print("Chart displayed.")
    input("Press Enter to continue...")



# Manage Data Menu
def manage_data(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Data ---")
        print("1 - Save Data to Database")
        print("2 - Load Data from Database")
        print("3 - Retrieve Stock Data from Web")
        print("4 - Import CSV Stock History")
        print("0 - Return to Main Menu")
        option = input("Enter Menu Option: ")
        if option == "1":
            stock_data.save_stock_data(stock_list)
            print("Data saved.")
            input("Press Enter to continue...")
        elif option == "2":
            stock_data.load_stock_data(stock_list)
            print("Data loaded.")
            input("Press Enter to continue...")
        elif option == "3":
            retrieve_from_web(stock_list)
            input("Press Enter to continue...")
        elif option == "4":
            import_csv(stock_list)
        elif option == "0":
            return
        else:
            print("Invalid option.")

def retrieve_from_web(stock_list):
    if len(stock_list) == 0:
        print("No stocks in your portfolio to retrieve.")
        input("Press Enter to continue...")
        return

    print("Retrieving Stock Data from Yahoo! Finance")

    # Input dates
    dateStart = input("Enter start date (m/d/yy): ")
    dateEnd = input("Enter end date (m/d/yy): ")

    # Convert to yfinance-compatible YYYY-MM-DD format
    try:
        start_dt = datetime.strptime(dateStart, "%m/%d/%y").strftime("%Y-%m-%d")
        end_dt = datetime.strptime(dateEnd, "%m/%d/%y").strftime("%Y-%m-%d")
    except ValueError:
        print("Invalid date format. Use m/d/yy.")
        input("Press Enter to continue...")
        return

    for stock in stock_list:
        print(f"\nRetrieving {stock.symbol}...")

        # Optional: open Yahoo Finance page in browser
        url = f"https://finance.yahoo.com/quote/{stock.symbol}/history"
        webbrowser.open_new_tab(url)

        # Download historical data via yfinance
        try:
            df = yf.download(stock.symbol, start=start_dt, end=end_dt, progress=False)
        except Exception as e:
            print(f"Failed to download {stock.symbol}: {e}")
            continue

        if df.empty:
            print(f"No data returned for {stock.symbol}")
            continue

        # Clear existing daily data
        stock.DataList.clear()

        # Populate DailyData
        for idx, row in df.iterrows():
            daily = DailyData(
                date=idx.to_pydatetime(),
                close=float(row['Close']),
                volume=int(row['Volume'])
            )
            stock.DataList.append(daily)

        print(f"Loaded {len(stock.DataList)} records for {stock.symbol}")

    print("\nWeb data retrieval complete.")
    input("Press Enter to continue...")


def import_csv(stock_list):
    clear_screen()
    print("Import Stock Data using Yahoo Finance (via yfinance)")

    symbol = input("Enter Stock Symbol: ").upper()

    stock = next((s for s in stock_list if s.symbol == symbol), None)
    if not stock:
        print(f"Stock {symbol} not found in portfolio. Please add it first.")
        input("Press Enter to continue...")
        return

    start_date = input("Enter start date (m/d/yy): ")
    end_date = input("Enter end date (m/d/yy): ")

    try:
        start_dt = datetime.strptime(start_date, "%m/%d/%y")
        end_dt = datetime.strptime(end_date, "%m/%d/%y")
        end_dt += timedelta(days=1)

    except ValueError:
        print("Invalid date format. Use m/d/yy.")
        input("Press Enter to continue...")
        return

    # Download data
    try:
        df = yf.download(
            symbol,
            start=start_dt,
            end=end_dt,
            progress=False,
            auto_adjust=False
        )
    except Exception as e:
        print("Failed to download data:", e)
        input("Press Enter to continue...")
        return

    if df.empty:
        print(f"No data found for {symbol}.")
        input("Press Enter to continue...")
        return

    # Generate CSV
    csv_filename = f"{symbol}_history.csv"
    df.to_csv(csv_filename)

    # Clear existing data
    stock.DataList.clear()

    # Populate DailyData from dataframe
    for date, row in df.iterrows():
        close_val = row["Close"]
        vol_val = row["Volume"]

        # Handle Series vs scalar
        if isinstance(close_val, pd.Series):
            close_val = close_val.iloc[0]
        if isinstance(vol_val, pd.Series):
            vol_val = vol_val.iloc[0]

        if pd.isna(close_val) or pd.isna(vol_val):
            continue

        daily = DailyData(
            date=date.to_pydatetime(),
            close=float(close_val),
            volume=int(vol_val)
        )
        stock.add_data(daily)


    sortDailyData(stock_list)

    print(f"CSV file created: {csv_filename}")
    print(f"{len(stock.DataList)} records imported for {symbol}.")
    input("Press Enter to continue...")



# Begin program
def main():
    # Check for database, create if not exists
    if not path.exists("stocks.db"):
        stock_data.create_database()
    stock_list = []
    main_menu(stock_list)

# Program Starts Here
if __name__ == "__main__":
    main()
