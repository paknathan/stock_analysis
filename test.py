from tkinter import *

def dummy():
    print("Menu clicked!")

root = Tk()
root.title("Test Menu")

menubar = Menu(root)

file_menu = Menu(menubar, tearoff=0)
file_menu.add_command(label="Load", command=dummy)
file_menu.add_command(label="Save", command=dummy)
menubar.add_cascade(label="File", menu=file_menu)

web_menu = Menu(menubar, tearoff=0)
web_menu.add_command(label="Scrape Data", command=dummy)
menubar.add_cascade(label="Web", menu=web_menu)

chart_menu = Menu(menubar, tearoff=0)
chart_menu.add_command(label="Display Chart", command=dummy)
menubar.add_cascade(label="Chart", menu=chart_menu)

root.config(menu=menubar)
root.geometry("300x200")
root.mainloop()
