import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime

class MuzamilCashBook:
    def __init__(self, root):
        self.root = root
        self.root.title("Muzamil Cash Book")
        self.root.geometry("480x750")
        self.root.configure(bg="#F5F7FA")
        
        # Database Initialization
        self.conn = sqlite3.connect("muzamil_cashbook.db")
        self.cursor = self.conn.cursor()
        self.setup_database()
        
        self.current_book_id = None
        self.current_book_name = ""
        
        # UI Styling Configuration
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TButton", font=("Arial", 10, "bold"), background="#2A4FB7", foreground="white")
        self.style.configure("In.TButton", font=("Arial", 11, "bold"), background="#4CAF50", foreground="white")
        self.style.configure("Out.TButton", font=("Arial", 11, "bold"), background="#F44336", foreground="white")
        
        # Start at Dashboard View
        self.show_dashboard_view()

    def setup_database(self):
        # Create books table
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS books (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                name TEXT NOT NULL UNIQUE)''')
        # Create entries table
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS entries (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                book_id INTEGER,
                                type TEXT NOT NULL,
                                amount REAL NOT NULL,
                                remark TEXT,
                                date TEXT,
                                FOREIGN KEY(book_id) REFERENCES books(id) ON DELETE CASCADE)''')
        self.conn.commit()

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # --- VIEW 1: DASHBOARD (List of Books) ---
    def show_dashboard_view(self):
        self.clear_screen()
        self.current_book_id = None
        
        # Header matching video layout
        header = tk.Frame(self.root, bg="#2A4FB7", height=60)
        header.pack(fill="x")
        header_label = tk.Label(header, text="Muzamil Cash Book", font=("Arial", 16, "bold"), fg="white", bg="#2A4FB7")
        header_label.pack(side="left", padx=20, pady=15)
        
        # Scrollable Frame Area for Books List
        canvas = tk.Canvas(self.root, bg="#F5F7FA", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#F5F7FA")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=460)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        # Fetch Books from Database and Calculate Totals
        books = self.cursor.execute("SELECT id, name FROM books").fetchall()
        
        if not books:
            empty_lbl = tk.Label(scrollable_frame, text="No books found.\nClick below to create your first book!", 
                                 font=("Arial", 12), fg="gray", bg="#F5F7FA", justify="center")
            empty_lbl.pack(pady=100)
        
        for book_id, name in books:
            # Calculate book specific balance
            entries = self.cursor.execute("SELECT type, amount FROM entries WHERE book_id=?", (book_id,)).fetchall()
            net_balance = 0
            for etype, amt in entries:
                if etype == "Cash In":
                    net_balance += amt
                else:
                    net_balance -= amt
                    
            # Book Card Row UI
            card = tk.Frame(scrollable_frame, bg="white", highlightbackground="#E0E0E0", highlightthickness=1, bd=0)
            card.pack(fill="x", pady=5, ipady=10, padx=5)
            
            # Click card items to switch books
            card.bind("<Button-1>", lambda event, b_id=book_id, b_name=name: self.open_book(b_id, b_name))
            
            lbl_name = tk.Label(card, text=name, font=("Arial", 12, "bold"), bg="white", fg="#333333")
            lbl_name.pack(side="left", padx=15)
            lbl_name.bind("<Button-1>", lambda event, b_id=book_id, b_name=name: self.open_book(b_id, b_name))
            
            # Match the video color rules for dynamic cash balancing numbers
            bal_color = "#4CAF50" if net_balance >= 0 else "#F44336"
            lbl_bal = tk.Label(card, text=f"{net_balance:,.2f}", font=("Arial", 12, "bold"), bg="white", fg=bal_color)
            lbl_bal.pack(side="right", padx=15)
            lbl_bal.bind("<Button-1>", lambda event, b_id=book_id, b_name=name: self.open_book(b_id, b_name))
            
        # Action Bar to generate new ledger profiles
        footer = tk.Frame(self.root, bg="#F5F7FA")
        footer.pack(fill="x", side="bottom", pady=15)
        btn_add_book = ttk.Button(footer, text="+ ADD NEW BOOK", style="TButton", command=self.add_new_book_dialog)
        btn_add_book.pack(ipady=8, ipadx=20)

    def add_new_book_dialog(self):
        book_name = simpledialog.askstring("Add New Book", "Enter Book Name:")
        if book_name and book_name.strip() != "":
            try:
                self.cursor.execute("INSERT INTO books (name) VALUES (?)", (book_name.strip(),))
                self.conn.commit()
                self.show_dashboard_view()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "A book profile with that name already exists!")

    def open_book(self, book_id, book_name):
        self.current_book_id = book_id
        self.current_book_name = book_name
        self.show_book_ledger_view()

    # --- VIEW 2: DETAILED BOOK LEDGER ---
    def show_book_ledger_view(self):
        self.clear_screen()
        
        # Navigation Header
        header = tk.Frame(self.root, bg="#2A4FB7", height=60)
        header.pack(fill="x")
        
        btn_back = tk.Button(header, text="←", font=("Arial", 14, "bold"), fg="white", bg="#2A4FB7", bd=0, 
                             activebackground="#2A4FB7", activeforeground="lightgray", command=self.show_dashboard_view)
        btn_back.pack(side="left", padx=10, pady=10)
        
        header_title = tk.Label(header, text=self.current_book_name, font=("Arial", 14, "bold"), fg="white", bg="#2A4FB7")
        header_title.pack(side="left", padx=5, pady=10)
        
        # Calculate current real-time metric numbers
        self.cursor.execute("SELECT type, amount FROM entries WHERE book_id=?", (self.current_book_id,))
        entries_data = self.cursor.fetchall()
        
        total_in = sum(amt for etype, amt in entries_data if etype == "Cash In")
        total_out = sum(amt for etype, amt in entries_data if etype == "Cash Out")
        net_balance = total_in - total_out
        
        # Financial Summary Cards Container Frame
        summary_frame = tk.Frame(self.root, bg="white", highlightbackground="#E0E0E0", highlightthickness=1)
        summary_frame.pack(fill="x", padx=15, pady=15, ipady=10)
        
        bal_color = "#4CAF50" if net_balance >= 0 else "#F44336"
        tk.Label(summary_frame, text="Net Balance", font=("Arial", 11), fg="gray", bg="white").grid(row=0, column=0, sticky="w", padx=15, pady=2)
        tk.Label(summary_frame, text=f"{net_balance:,.2f}", font=("Arial", 16, "bold"), fg=bal_color, bg="white").grid(row=0, column=1, sticky="e", padx=15, pady=2)
        
        tk.Label(summary_frame, text="Total In (+)", font=("Arial", 11), fg="gray", bg="white").grid(row=1, column=0, sticky="w", padx=15, pady=2)
        tk.Label(summary_frame, text=f"{total_in:,.2f}", font=("Arial", 12, "bold"), fg="#4CAF50", bg="white").grid(row=1, column=1, sticky="e", padx=15, pady=2)
        
        tk.Label(summary_frame, text="Total Out (-)", font=("Arial", 11), fg="gray", bg="white").grid(row=2, column=0, sticky="w", padx=15, pady=2)
        tk.Label(summary_frame, text=f"{total_out:,.2f}", font=("Arial", 12, "bold"), fg="#F44336", bg="white").grid(row=2, column=1, sticky="e", padx=15, pady=2)
        
        summary_frame.grid_columnconfigure(1, weight=1)

        # Transactions List Area (Scrollable)
        canvas = tk.Canvas(self.root, bg="#F5F7FA", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        tx_frame = tk.Frame(canvas, bg="#F5F7FA")
        
        tx_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=tx_frame, anchor="nw", width=460)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10)
        scrollbar.pack(side="right", fill="y")
        
        # Load ledger data
        self.cursor.execute("SELECT id, type, amount, remark, date FROM entries WHERE book_id=? ORDER BY id DESC", (self.current_book_id,))
        entries = self.cursor.fetchall()
        
        for tx_id, tx_type, amt, remark, tx_date in entries:
            tx_card = tk.Frame(tx_frame, bg="white", highlightbackground="#E0E0E0", highlightthickness=1)
            tx_card.pack(fill="x", pady=4, ipady=6, padx=5)
            
            # Metadata Text Details
            lbl_remark = tk.Label(tx_card, text=remark, font=("Arial", 11, "bold"), bg="white", fg="#333333")
            lbl_remark.pack(anchor="w", padx=10)
            
            lbl_meta = tk.Label(tx_card, text=f"{tx_date} • Entry by You", font=("Arial", 9), fg="gray", bg="white")
            lbl_meta.pack(anchor="w", padx=10)
            
            # Calculations alignment right side
            amt_prefix = "+" if tx_type == "Cash In" else "-"
            amt_color = "#4CAF50" if tx_type == "Cash In" else "#F44336"
            
            right_container = tk.Frame(tx_card, bg="white")
            right_container.pack(side="right", anchor="e", padx=10, pady=0)
            right_container.place(relx=1.0, rely=0.5, anchor="e", x=-10)
            
            lbl_amt = tk.Label(right_container, text=f"{amt_prefix}{amt:,.2f}", font=("Arial", 11, "bold"), fg=amt_color, bg="white")
            lbl_amt.pack(side="top", anchor="e")
            
            btn_del = tk.Button(right_container, text="Delete Entry", font=("Arial", 8), fg="gray", bg="white", bd=0, 
                                activeforeground="red", command=lambda t_id=tx_id: self.delete_entry(t_id))
            btn_del.pack(side="bottom", anchor="e")

        # Bottom ledger controls matching Cash In / Cash Out buttons
        footer_actions = tk.Frame(self.root, bg="#F5F7FA")
        footer_actions.pack(fill="x", side="bottom", pady=15, padx=15)
        
        btn_cash_in = tk.Button(footer_actions, text="+$ CASH IN", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"),
                                bd=0, height=2, command=lambda: self.open_transaction_input("Cash In"))
        btn_cash_in.pack(side="left", fill="x", expand=True, padx=5)
        
        btn_cash_out = tk.Button(footer_actions, text="-$ CASH OUT", bg="#F44336", fg="white", font=("Arial", 12, "bold"),
                                 bd=0, height=2, command=lambda: self.open_transaction_input("Cash Out"))
        btn_cash_out.pack(side="right", fill="x", expand=True, padx=5)

    # --- VIEW 3: TRANSACTION ENTRY POPUP MODAL ---
    def open_transaction_input(self, tx_type):
        input_win = tk.Toplevel(self.root)
        input_win.title(f"Muzamil Cash Book - New {tx_type}")
        input_win.geometry("380x300")
        input_win.configure(bg="white")
        input_win.transient(self.root)
        input_win.grab_set()
        
        tk.Label(input_win, text=f"New {tx_type} Entry", font=("Arial", 14, "bold"), bg="white", 
                 fg="#4CAF50" if tx_type == "Cash In" else "#F44336").pack(pady=15)
        
        # User Form Fields
        tk.Label(input_win, text="Amount:", font=("Arial", 10, "bold"), bg="white").pack(anchor="w", padx=30)
        ent_amount = ttk.Entry(input_win, font=("Arial", 12))
        ent_amount.pack(fill="x", padx=30, pady=5)
        ent_amount.focus_set()
        
        tk.Label(input_win, text="Remark (Item or Name):", font=("Arial", 10, "bold"), bg="white").pack(anchor="w", padx=30)
        ent_remark = ttk.Entry(input_win, font=("Arial", 12))
        ent_remark.pack(fill="x", padx=30, pady=5)
        
        def save_transaction():
            amt_str = ent_amount.get()
            remark = ent_remark.get().strip() or "Unremarked"
            date_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
            
            try:
                amount = float(amt_str)
                if amount <= 0: raise ValueError
                
                self.cursor.execute("INSERT INTO entries (book_id, type, amount, remark, date) VALUES (?, ?, ?, ?, ?)",
                                    (self.current_book_id, tx_type, amount, remark, date_str))
                self.conn.commit()
                input_win.destroy()
                self.show_book_ledger_view()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid positive numerical layout.", parent=input_win)

        btn_save = tk.Button(input_win, text="SAVE ENTRY", font=("Arial", 11, "bold"), bd=0,
                             bg="#2A4FB7", fg="white", height=2, command=save_transaction)
        btn_save.pack(fill="x", padx=30, pady=25)

    def delete_entry(self, entry_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this ledger record?"):
            self.cursor.execute("DELETE FROM entries WHERE id=?", (entry_id,))
            self.conn.commit()
            self.show_book_ledger_view()

if __name__ == "__main__":
    root = tk.Tk()
    app = MuzamilCashBook(root)
    root.mainloop()
