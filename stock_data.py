# stock_data.py
# Summary: This module contains the functions used by both console and GUI programs to manage stock data.


import sqlite3
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import re
import pandas as pd
import os
import csv
import time
import warnings
from datetime import datetime
from utilities import clear_screen
from utilities import sortDailyData
from stock_class import Stock, DailyData

# Create the SQLite database
def create_database():
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    createStockTableCmd = """CREATE TABLE IF NOT EXISTS stocks (
                            symbol TEXT NOT NULL PRIMARY KEY,
                            name TEXT,
                            shares REAL
                        );"""
    createDailyDataTableCmd = """CREATE TABLE IF NOT EXISTS dailyData (
                                symbol TEXT NOT NULL,
                                date TEXT NOT NULL,
                                price REAL NOT NULL,
                                volume REAL NOT NULL,
                                PRIMARY KEY (symbol, date)
                        );"""   
    cur.execute(createStockTableCmd)
    cur.execute(createDailyDataTableCmd)

# Save stocks and daily data into database
def save_stock_data(stock_list):
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    insertStockCmd = """INSERT INTO stocks
                            (symbol, name, shares)
                            VALUES
                            (?, ?, ?); """
    insertDailyDataCmd = """INSERT INTO dailyData
                                    (symbol, date, price, volume)
                                    VALUES
                                    (?, ?, ?, ?);"""
    for stock in stock_list:
        insertValues = (stock.symbol, stock.name, stock.shares)
        try:
            cur.execute(insertStockCmd, insertValues)
            cur.execute("COMMIT;")
        except:
            pass
        for daily_data in stock.DataList: 
            insertValues = (stock.symbol,daily_data.date.strftime("%m/%d/%y"),daily_data.close,daily_data.volume)
            try:
                cur.execute(insertDailyDataCmd, insertValues)
                cur.execute("COMMIT;")
            except:
                pass
    
# Load stocks and daily data from database
def load_stock_data(stock_list):
    stock_list.clear()
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    stockCur = conn.cursor()
    stockSelectCmd = """SELECT symbol, name, shares
                    FROM stocks; """
    stockCur.execute(stockSelectCmd)
    stockRows = stockCur.fetchall()
    for row in stockRows:
        new_stock = Stock(row[0],row[1],row[2])
        dailyDataCur = conn.cursor()
        dailyDataCmd = """SELECT date, price, volume
                        FROM dailyData
                        WHERE symbol=?; """
        selectValue = (new_stock.symbol)
        dailyDataCur.execute(dailyDataCmd,(selectValue,))
        dailyDataRows = dailyDataCur.fetchall()
        for dailyRow in dailyDataRows:
            daily_data = DailyData(datetime.strptime(dailyRow[0],"%m/%d/%y"),float(dailyRow[1]),float(dailyRow[2]))
            new_stock.add_data(daily_data)
        stock_list.append(new_stock)
    sortDailyData(stock_list)


def retrieve_stock_web(dateStart, dateEnd, stock_list):
    # Convert m/d/yy → datetime
    try:
        start_dt = datetime.strptime(dateStart, "%m/%d/%y")
        end_dt = datetime.strptime(dateEnd, "%m/%d/%y")
    except:
        raise ValueError("Dates must be in m/d/yy format.")

    period1 = int(start_dt.timestamp())
    period2 = int(end_dt.timestamp())

    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=chrome_options)

    for stock in stock_list:
        print(f"Retrieving {stock.symbol}...")

        url = (
            f"https://finance.yahoo.com/quote/{stock.symbol}/history?"
            f"period1={period1}&period2={period2}"
            f"&interval=1d&filter=history&frequency=1d"
        )

        driver.get(url)
        time.sleep(5)  # give JS time to load

        soup = BeautifulSoup(driver.page_source, "html.parser")

        #More robust table lookup (don’t rely on class name)
        table = soup.find("table")
        if not table:
            print(f"Could not retrieve data for {stock.symbol}")
            continue

        rows = table.find("tbody").find_all("tr")
        records_loaded = 0

        for row in rows:
            cols = row.find_all("td")

            # Skip non-price rows (dividends, splits)
            if len(cols) < 6:
                continue

            try:
                date_text = cols[0].text.strip()

                # Skip dividend rows explicitly
                if "Dividend" in date_text or "Split" in date_text:
                    continue

                date = datetime.strptime(date_text, "%b %d, %Y")
                close_price = float(cols[4].text.replace(",", ""))
                volume = int(cols[6].text.replace(",", ""))

                stock.add_data(DailyData(date, close_price, volume))
                records_loaded += 1

            except Exception:
                continue

        print(f"Loaded {records_loaded} records for {stock.symbol}")

    sortDailyData(stock_list)
    driver.quit()
    print("Web data retrieval complete.")

def retrieve_stock_web_console(dateStart, dateEnd, stock_list):
    """
    Retrieve stock history from Yahoo! Finance with Chrome browser visible.
    Designed for use with stock_console.py so the browser pops up.
    """
    try:
        start_dt = datetime.strptime(dateStart, "%m/%d/%y")
        end_dt = datetime.strptime(dateEnd, "%m/%d/%y")
    except:
        raise ValueError("Dates must be in m/d/yy format.")

    period1 = int(start_dt.timestamp())
    period2 = int(end_dt.timestamp())

    # Chrome options WITHOUT headless (browser must be visible)
    chrome_options = Options()
    chrome_options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(options=chrome_options)

    for stock in stock_list:
        print(f"\nRetrieving {stock.symbol}...")

        url = (
            f"https://finance.yahoo.com/quote/{stock.symbol}/history?"
            f"period1={period1}&period2={period2}"
            f"&interval=1d&filter=history&frequency=1d"
        )

        driver.get(url)
        time.sleep(5)  # allow page to fully load

        soup = BeautifulSoup(driver.page_source, "html.parser")

        table = soup.find("table")
        if not table:
            print(f"Could not load Yahoo data table for {stock.symbol}")
            continue

        rows = table.find("tbody").find_all("tr")
        records_loaded = 0

        for row in rows:
            cols = row.find_all("td")
            if len(cols) < 6:
                continue

            try:
                date_text = cols[0].text.strip()

                # Skip dividends / splits
                if "Dividend" in date_text or "Split" in date_text:
                    continue

                date = datetime.strptime(date_text, "%b %d, %Y")
                close_price = float(cols[4].text.replace(",", ""))
                volume = int(cols[6].text.replace(",", ""))

                stock.add_data(DailyData(date, close_price, volume))
                records_loaded += 1

            except Exception:
                continue

        print(f"Loaded {records_loaded} records for {stock.symbol}")

    sortDailyData(stock_list)
    driver.quit()
    print("\nWeb data retrieval complete!")


def import_stock_web_csv(stock_list, symbol, filename):
    stock_obj = next((s for s in stock_list if s.symbol == symbol), None)
    if stock_obj is None:
        print(f"Stock {symbol} not found in stock_list.")
        return

    try:
        with open(filename, "r") as f:
            reader = csv.reader(f)
            header = next(reader)  # skip header

            for row in reader:
                # Skip empty or malformed rows
                if not row or len(row) < 7:
                    continue

                date_str = row[0]
                close_price = row[4]      # Close
                volume = row[6]           # Volume

                try:
                    daily_data = DailyData(
                        datetime.strptime(date_str, "%Y-%m-%d"),
                        float(close_price),
                        float(volume)
                    )
                    stock_obj.DataList.append(daily_data)
                except ValueError as e:
                    print(f"Skipping row {row}: {e}")
    except FileNotFoundError:
        print(f"File {filename} not found.")


def main():
    clear_screen()
    print("This module will handle data storage and retrieval.")

if __name__ == "__main__":
    # execute only if run as a stand-alone script
    main()