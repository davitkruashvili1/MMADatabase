import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import os

os.environ["PYTHONUTF8"] = "1"

def setup_database():
    conn = sqlite3.connect("mma_database.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fighters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            weight_class TEXT,
            record TEXT,
            next_fight TEXT,
            rank INTEGER
        )
    ''')
    conn.commit()
    conn.close()

def insert_fighter():
    name = name_entry.get().strip()
    rank = rank_entry.get().strip()
    if not name:
        messagebox.showwarning("Warning", "Name is required!")
        return
    
    rank_val = int(rank) if rank.isdigit() else 0
    
    conn = sqlite3.connect("mma_database.db")
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO fighters (name, weight_class, record, next_fight, rank) VALUES (?, ?, ?, ?, ?)', 
                       (name, weight_entry.get().strip(), record_entry.get().strip(), fight_entry.get().strip(), rank_val))
        conn.commit()
        messagebox.showinfo("Success", "Fighter added!")
        clear_entries()
        load_fighters()
    except Exception as e:
        messagebox.showerror("Error", f"Error: {e}")
    finally:
        conn.close()

def update_fighter():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a fighter from the list to update")
        return
    
    fid = tree.item(selected[0])['values'][0]
    name = name_entry.get().strip()
    rank = rank_entry.get().strip()
    weight = weight_entry.get().strip()
    record = record_entry.get().strip()
    fight = fight_entry.get().strip()
    
    rank_val = int(rank) if rank.isdigit() else 0

    conn = sqlite3.connect("mma_database.db")
    conn.execute('''
        UPDATE fighters 
        SET name=?, weight_class=?, record=?, next_fight=?, rank=? 
        WHERE id=?
    ''', (name, weight, record, fight, rank_val, fid))
    conn.commit()
    conn.close()
    
    messagebox.showinfo("Success", "Fighter updated successfully!")
    clear_entries()
    load_fighters()

def load_fighters():
    for item in tree.get_children():
        tree.delete(item)
    conn = sqlite3.connect("mma_database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM fighters ORDER BY rank ASC, id DESC")
    for row in cursor.fetchall():
        display_data = list(row)
        rank = row[5] if row[5] is not None else 0
        if rank == 1:
            display_data[1] = "🏆 " + row[1]
        
        if display_data[5] == 0:
            display_data[5] = "-"
            
        tree.insert("", "end", values=display_data)
    conn.close()

def on_tree_select(event):
    selected = tree.selection()
    if not selected:
        return
    values = tree.item(selected[0])['values']
    
    clear_entries()
    clean_name = str(values[1]).replace("🏆 ", "")
    
    name_entry.insert(0, clean_name)
    weight_entry.insert(0, str(values[2]))
    record_entry.insert(0, str(values[3]))
    fight_entry.insert(0, str(values[4]))
    if str(values[5]) != "-":
        rank_entry.insert(0, str(values[5]))

# --- საძიებო ფუნქციები ---
def search_by_name(event=None):
    search_term = search_entry.get().strip()
    # როცა სახელით ვეძებთ, წონის ფილტრი გავასუფთავოთ (რომ არ აირიოს)
    weight_filter.set('') 
    
    for item in tree.get_children():
        tree.delete(item)
    
    conn = sqlite3.connect("mma_database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM fighters WHERE name LIKE ? ORDER BY rank ASC", ('%' + search_term + '%',))
    for row in cursor.fetchall():
        display_data = list(row)
        rank = row[5] if row[5] is not None else 0
        if rank == 1:
            display_data[1] = "🏆 " + row[1]
        if display_data[5] == 0:
            display_data[5] = "-"
        tree.insert("", "end", values=display_data)
    conn.close()

def filter_by_weight(event=None):
    selected_weight = weight_filter.get()
    # როცა წონით ვფილტრავთ, სახელის ველი გავასუფთავოთ
    search_entry.delete(0, tk.END) 
    
    for item in tree.get_children():
        tree.delete(item)
    
    conn = sqlite3.connect("mma_database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM fighters WHERE weight_class = ? ORDER BY rank ASC", (selected_weight,))
    for row in cursor.fetchall():
        display_data = list(row)
        rank = row[5] if row[5] is not None else 0
        if rank == 1:
            display_data[1] = "🏆 " + row[1]
        if display_data[5] == 0:
            display_data[5] = "-"
        tree.insert("", "end", values=display_data)
    conn.close()

def reset_filters():
    search_entry.delete(0, tk.END)
    weight_filter.set('')
    load_fighters()

def delete_fighter():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a fighter")
        return
    if messagebox.askyesno("Confirm", "Delete this record?"):
        fid = tree.item(selected[0])['values'][0]
        conn = sqlite3.connect("mma_database.db")
        conn.execute("DELETE FROM fighters WHERE id = ?", (fid,))
        conn.commit()
        conn.close()
        clear_entries()
        load_fighters()

def clear_entries():
    name_entry.delete(0, tk.END)
    weight_entry.delete(0, tk.END)
    record_entry.delete(0, tk.END)
    fight_entry.delete(0, tk.END)
    rank_entry.delete(0, tk.END)

# --- GUI Setup ---
window = tk.Tk()
window.title("MMA Fighter Manager")
window.geometry("1000x780")

tk.Label(window, text="MMA Fighter Manager", font=("Arial", 18, "bold")).pack(pady=10)

# Search & Filter Frame (გაერთიანებული)
filter_frame = tk.LabelFrame(window, text=" Search & Filter ", padx=10, pady=10)
filter_frame.pack(fill="x", padx=30, pady=5)

tk.Label(filter_frame, text="Search Name:").pack(side="left")
search_entry = tk.Entry(filter_frame, width=25)
search_entry.pack(side="left", padx=10)
search_entry.bind("<KeyRelease>", search_by_name)

tk.Label(filter_frame, text="Filter Weight:").pack(side="left", padx=(15, 0))
weight_filter = ttk.Combobox(filter_frame, values=["Flyweight", "Bantamweight", "Featherweight", "Lightweight", "Welterweight", "Middleweight", "Light Heavyweight", "Heavyweight"], state="readonly", width=25)
weight_filter.pack(side="left", padx=10)
weight_filter.bind("<<ComboboxSelected>>", filter_by_weight)

tk.Button(filter_frame, text="Reset", command=reset_filters).pack(side="left", padx=10)

# Form
form = tk.LabelFrame(window, text=" Add / Update Fighter ", padx=20, pady=10)
form.pack(fill="x", padx=30, pady=10)

tk.Label(form, text="Name:").grid(row=0, column=0, sticky="w"); name_entry = tk.Entry(form, width=30); name_entry.grid(row=0, column=1, padx=10, pady=5)
tk.Label(form, text="Rank (1-15):").grid(row=0, column=2, sticky="w"); rank_entry = tk.Entry(form, width=10); rank_entry.grid(row=0, column=3, padx=10, pady=5)
tk.Label(form, text="Weight:").grid(row=1, column=0, sticky="w"); weight_entry = tk.Entry(form, width=30); weight_entry.grid(row=1, column=1, padx=10, pady=5)
tk.Label(form, text="Record:").grid(row=2, column=0, sticky="w"); record_entry = tk.Entry(form, width=30); record_entry.grid(row=2, column=1, padx=10, pady=5)
tk.Label(form, text="Next Fight:").grid(row=3, column=0, sticky="w"); fight_entry = tk.Entry(form, width=30); fight_entry.grid(row=3, column=1, padx=10, pady=5)

btns = tk.Frame(form)
btns.grid(row=4, column=0, columnspan=4, pady=10)
tk.Button(btns, text="➕ Add New", command=insert_fighter, bg="#4CAF50", fg="white").pack(side="left", padx=5)
tk.Button(btns, text="💾 Update", command=update_fighter, bg="#2196F3", fg="white").pack(side="left", padx=5)
tk.Button(btns, text="🗑️ Delete", command=delete_fighter, bg="#f44336", fg="white").pack(side="left", padx=5)
tk.Button(btns, text="🧹 Clear", command=clear_entries).pack(side="left", padx=5)

# Table
tree = ttk.Treeview(window, columns=("ID","Name","Class","Record","Next Fight","Rank"), show="headings")
for col in tree["columns"]:
    tree.heading(col, text=col)
    tree.column(col, width=120)
tree.pack(fill="both", expand=True, padx=30, pady=20)
tree.bind("<<TreeviewSelect>>", on_tree_select) 

setup_database()
load_fighters()
window.mainloop()