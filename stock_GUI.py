#stock_GUI.py
# Summary: This module contains the user interface and logic for a graphical user interface version of the stock manager program.

from datetime import datetime
from os import path
from tkinter import *
from tkinter import ttk
from tkinter import messagebox, simpledialog, filedialog
import csv
import stock_data
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortStocks, sortDailyData
import matplotlib.pyplot as plt 
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import requests
import yfinance as yf
import webbrowser

class StockApp:
    def __init__(self):
        self.stock_list = []
        #check for database, create if not exists
        if path.exists("stocks.db") == False:
            stock_data.create_database()

 # This section creates the user interface

        # Create Window
        self.root = Tk()
        self.root.title("(myname) Stock Manager") #Replace with a suitable name for your program


        # Add Menubar
        self.menubar = Menu(self.root)

        # Add File Menu
        file_menu = Menu(self.menubar, tearoff=0)
        file_menu.add_command(label="Load Data", command=self.load)
        file_menu.add_command(label="Save Data", command=self.save)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        self.menubar.add_cascade(label="File", menu=file_menu)

        # Add Web Menu 
        web_menu = Menu(self.menubar, tearoff=0)
        web_menu.add_command(label="Scrape Data from Yahoo! Finance",
                             command=self.scrape_web_data)
        web_menu.add_command(label="Import CSV Web Data",
                             command=self.importCSV_web_data_with_dates)
        self.menubar.add_cascade(label="Web", menu=web_menu)

        # Add Chart Menu
        chart_menu = Menu(self.menubar, tearoff=0)
        chart_menu.add_command(label="Display Chart",
                       command=self.display_chart)
        self.menubar.add_cascade(label="Chart", menu=chart_menu)

        # Add menus to window       
        self.root.config(menu=self.menubar)

        # Add heading information

        

        # Add stock list

        
        
        # Add Tabs


        # Set Up Main Tab
        # Create Notebook for Tabs
        self.tabControl = ttk.Notebook(self.root)
        self.mainTab = ttk.Frame(self.tabControl)
        self.tabControl.add(self.mainTab, text="Main")
        self.tabControl.pack(expand=1, fill="both")

        # --- Add Stock Form ---
        ttk.Label(self.mainTab, text="Add New Stock").grid(row=0, column=0, columnspan=2, pady=10)

        ttk.Label(self.mainTab, text="Symbol:").grid(row=1, column=0, sticky=W)
        self.addSymbolEntry = ttk.Entry(self.mainTab, width=20)
        self.addSymbolEntry.grid(row=1, column=1)

        ttk.Label(self.mainTab, text="Name:").grid(row=2, column=0, sticky=W)
        self.addNameEntry = ttk.Entry(self.mainTab, width=20)
        self.addNameEntry.grid(row=2, column=1)

        ttk.Label(self.mainTab, text="Shares:").grid(row=3, column=0, sticky=W)
        self.addSharesEntry = ttk.Entry(self.mainTab, width=20)
        self.addSharesEntry.grid(row=3, column=1)

        self.addStockButton = ttk.Button(self.mainTab, text="Add Stock", command=self.add_stock)
        self.addStockButton.grid(row=4, column=0, columnspan=2, pady=10)

        # --- Stock List ---
        ttk.Label(self.mainTab, text="Portfolio").grid(row=5, column=0, columnspan=2, pady=10)

        self.stockList = Listbox(self.mainTab, width=30, height=12)
        self.stockList.grid(row=6, column=0, columnspan=2)
        self.stockList.bind("<<ListboxSelect>>", self.update_data)

        # --- History Tab ---
        self.historyTab = ttk.Frame(self.tabControl)
        self.tabControl.add(self.historyTab, text="History")

        # Daily Data List in History Tab
        self.dailyDataList = Text(self.historyTab, width=70, height=20)
        self.dailyDataList.pack(padx=10, pady=10)

        # --- Report Tab ---
        self.reportTab = ttk.Frame(self.tabControl)
        self.tabControl.add(self.reportTab, text="Report")

        # Stock Report Text in Report Tab
        self.stockReport = Text(self.reportTab, width=70, height=20)
        self.stockReport.pack(padx=10, pady=10)

        self.headingLabel = ttk.Label(self.mainTab, text="Select a stock to view history")
        self.headingLabel.grid(row=0, column=2, columnspan=2, padx=10, pady=10)

        ## Call MainLoop
        print("Menus should be visible now")
        self.root.mainloop()

# This section provides the functionality
       
    # Load stocks and history from database.
    def load(self):
        self.stockList.delete(0,END)
        stock_data.load_stock_data(self.stock_list)
        sortStocks(self.stock_list)
        for stock in self.stock_list:
            self.stockList.insert(END,stock.symbol)
        messagebox.showinfo("Load Data","Data Loaded")

    # Save stocks and history to database.
    def save(self):
        stock_data.save_stock_data(self.stock_list)
        messagebox.showinfo("Save Data","Data Saved")

    # Refresh history and report tabs
    def update_data(self, evt):
        self.display_stock_data()

    # Display stock price and volume history.
    def display_stock_data(self):
        try:
            symbol = self.stockList.get(self.stockList.curselection())
        except:
            return  # nothing selected

        for stock in self.stock_list:
            if stock.symbol == symbol:
                self.headingLabel['text'] = f"{stock.name} - {stock.shares} Shares"

                # Clear previous text
                self.dailyDataList.delete("1.0", END)
                self.stockReport.delete("1.0", END)

                # Display history
                self.dailyDataList.insert(END, "- Date -   - Price -   - Volume -\n")
                self.dailyDataList.insert(END, "====================================\n")
                for daily_data in stock.DataList:
                    row = f"{daily_data.date.strftime('%m/%d/%y')}   ${daily_data.close:0,.2f}   {daily_data.volume}\n"
                    self.dailyDataList.insert(END, row)

                # Display simple report (example)
                total_value = stock.shares * stock.DataList[-1].close if stock.DataList else 0
                self.stockReport.insert(END, f"Current Portfolio Value: ${total_value:,.2f}\n")
                self.stockReport.insert(END, f"Number of Daily Records: {len(stock.DataList)}\n")
                break



                    

    
    # Add new stock to track.
    def add_stock(self):
        new_stock = Stock(self.addSymbolEntry.get(),self.addNameEntry.get(),float(str(self.addSharesEntry.get())))
        self.stock_list.append(new_stock)
        self.stockList.insert(END,self.addSymbolEntry.get())
        self.addSymbolEntry.delete(0,END)
        self.addNameEntry.delete(0,END)
        self.addSharesEntry.delete(0,END)

    # Buy shares of stock.
    def buy_shares(self):
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.buy(float(self.updateSharesEntry.get()))
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"
        messagebox.showinfo("Buy Shares","Shares Purchased")
        self.updateSharesEntry.delete(0,END)

    # Sell shares of stock.
    def sell_shares(self):
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.sell(float(self.updateSharesEntry.get()))
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"
        messagebox.showinfo("Sell Shares","Shares Sold")
        self.updateSharesEntry.delete(0,END)

    # Remove stock and all history from being tracked.
    def delete_stock(self):
       pass

    def scrape_web_data(self):
        # Ask for start and end dates
        dateFrom = simpledialog.askstring("Starting Date", "Enter Starting Date (m/d/yy)")
        dateTo = simpledialog.askstring("Ending Date", "Enter Ending Date (m/d/yy)")
        if not dateFrom or not dateTo:
            return  # User cancelled

        # Convert dates from m/d/yy to YYYY-MM-DD for yfinance
        try:
            start_dt = datetime.strptime(dateFrom, "%m/%d/%y").strftime("%Y-%m-%d")
            end_dt = datetime.strptime(dateTo, "%m/%d/%y").strftime("%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Dates must be in m/d/yy format.")
            return

        for stock in self.stock_list:
            symbol = stock.symbol
            print(f"Retrieving {symbol}...")

            # Open Yahoo Finance history page in browser (optional)
            url = f"https://finance.yahoo.com/quote/{symbol}/history"
            webbrowser.open_new_tab(url)

            # Retrieve stock data using yfinance
            try:
                stock_df = yf.download(symbol, start=start_dt, end=end_dt)
            except Exception as e:
                print(f"Error retrieving {symbol}: {e}")
                continue

            if stock_df.empty:
                print(f"No data returned for {symbol}")
                continue

            # Clear existing data
            stock.DataList.clear()

            # Populate DailyData objects
            for idx, row in stock_df.iterrows():
                daily = DailyData(
                    date=datetime.strptime(str(idx.date()), "%Y-%m-%d"),
                    close=float(row['Close']),
                    volume=int(row['Volume'])
                )
                stock.DataList.append(daily)

            print(f"Loaded {len(stock.DataList)} records for {symbol}")

        # Refresh GUI for selected stock
        try:
            current = self.stockList.curselection()
            if current:
                self.stockList.selection_clear(0, END)
                self.stockList.selection_set(current[0])
        except:
            pass

        self.update_data(None)
        print("Web data retrieval complete. The data has been retrieved.")



    def importCSV_web_data(self, dateStart, dateEnd):
        # Validate date format
        try:
            start_dt = datetime.strptime(dateStart, "%m/%d/%y")
            end_dt = datetime.strptime(dateEnd, "%m/%d/%y")
        except ValueError:
            messagebox.showerror("Error", "Dates must be in m/d/yy format.")
            return

        # Check if a stock is selected
        selection = self.stockList.curselection()
        if not selection:
            messagebox.showerror("Error", "Please select a stock first.")
            return

        symbol = self.stockList.get(selection)

        # Find the Stock object in self.stock_list
        stock_obj = None
        for s in self.stock_list:
            if s.symbol == symbol:
                stock_obj = s
                break

        if stock_obj is None:
            messagebox.showerror("Error", f"Stock {symbol} not found in portfolio.")
            return

        # Download stock data from yfinance
        stock_df = yf.download(symbol, start=start_dt, end=end_dt)

        if stock_df.empty:
            messagebox.showerror("Error", f"No data returned for {symbol}.")
            return

        # Save CSV locally (optional)
        local_filename = f"{symbol}_history.csv"
        stock_df.to_csv(local_filename)

        # Clear existing DataList for fresh import
        stock_obj.DataList.clear()

        # Populate DataList with DailyData objects
        for idx, row in stock_df.iterrows():
            daily = DailyData(
                date=datetime.strptime(str(idx.date()), "%Y-%m-%d"),
                close=float(row['Close']),
                volume=int(row['Volume'])
            )
            stock_obj.DataList.append(daily)

        # Refresh History and Report tabs
        self.display_stock_data()

        messagebox.showinfo("Import Complete", f"{symbol} history imported successfully.")



    def importCSV_web_data_with_dates(self):
        # Prompt for start date
        dateStart = simpledialog.askstring(
            "Start Date",
            "Enter Start Date (m/d/yy):",
            parent=self.root
        )
        if not dateStart:
            return

        # Prompt for end date
        dateEnd = simpledialog.askstring(
            "End Date",
            "Enter End Date (m/d/yy):",
            parent=self.root
        )
        if not dateEnd:
            return

        # Now call your import CSV function with these dates
        self.importCSV_web_data(dateStart, dateEnd)

    def handle_importCSV_web_data(self):
        # Ask for start date
        dateStart = simpledialog.askstring(
            "Start Date",
            "Enter start date (m/d/yy):"
        )
        if dateStart is None:
            return  # user cancelled

        if not self.validate_date(dateStart):
            messagebox.showerror("Invalid Date", "Start date format must be YYYY-MM-DD.")
            return

        # Ask for end date (after start date)
        dateEnd = simpledialog.askstring(
            "End Date",
            "Enter end date (m/d/yy):"
        )
        if dateEnd is None:
            return  # user cancelled

        if not self.validate_date(dateEnd):
            messagebox.showerror("Invalid Date", "End date format must be YYYY-MM-DD.")
            return

        # Call your web importer
        self.importCSV_web_data(dateStart, dateEnd)

    def validate_date(self, date_string):
        try:
            datetime.strptime(date_string, "%Y-%m-%d")
            return True
        except ValueError:
            return False


    
    # Display stock price chart.
    def display_chart(self):
        symbol = self.stockList.get(self.stockList.curselection())
        display_stock_chart(self.stock_list,symbol)


def main():
        app = StockApp()
        

if __name__ == "__main__":
    # execute only if run as a script
    main()