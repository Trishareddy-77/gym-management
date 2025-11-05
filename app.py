import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error

DB_CONFIG = dict(
    host="localhost",
    user="root",
    password="",
    database="student_db"
)

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        messagebox.showerror("Connection Error", f"Could not connect to database:\n{e}")
        return None

def ensure_table():
    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255),
                email VARCHAR(255),
                password VARCHAR(255)
            )
        """)
        conn.commit()
    except Error as e:
        messagebox.showerror("DB Error", f"Error creating table:\n{e}")
    finally:
        cur.close()
        conn.close()

class App:
    def __init__(self, root):
        self.root = root
        root.title("Student Manager")
        root.geometry("700x450")
        self.build_ui()
        ensure_table()
        self.fetch_records()

    def build_ui(self):
        frm = ttk.Frame(self.root, padding=10)
        frm.pack(fill="both", expand=True)

        # Inputs
        lbl_name = ttk.Label(frm, text="Name:")
        lbl_name.grid(row=0, column=0, sticky="w")
        self.ent_name = ttk.Entry(frm, width=30)
        self.ent_name.grid(row=0, column=1, sticky="w")

        lbl_email = ttk.Label(frm, text="Email:")
        lbl_email.grid(row=1, column=0, sticky="w")
        self.ent_email = ttk.Entry(frm, width=30)
        self.ent_email.grid(row=1, column=1, sticky="w")

        lbl_pwd = ttk.Label(frm, text="Password:")
        lbl_pwd.grid(row=2, column=0, sticky="w")
        self.ent_pwd = ttk.Entry(frm, width=30, show="*")
        self.ent_pwd.grid(row=2, column=1, sticky="w")

        # Buttons
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky="w")
        ttk.Button(btn_frame, text="Insert", command=self.insert_record).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Fetch", command=self.fetch_records).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_record).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_record).grid(row=0, column=3, padx=5)

        # Treeview
        cols = ("id", "name", "email", "password")
        self.tree = ttk.Treeview(frm, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c.title())
            self.tree.column(c, width=150 if c != "id" else 60, anchor="w")
        self.tree.grid(row=4, column=0, columnspan=2, sticky="nsew")

        # Scrollbar
        vsb = ttk.Scrollbar(frm, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)
        vsb.grid(row=4, column=2, sticky="ns")

        frm.rowconfigure(4, weight=1)
        frm.columnconfigure(1, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def insert_record(self):
        name = self.ent_name.get().strip()
        email = self.ent_email.get().strip()
        pwd = self.ent_pwd.get().strip()
        if not name or not email or not pwd:
            messagebox.showwarning("Validation", "All fields are required.")
            return
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO students (name, email, password) VALUES (%s, %s, %s)", (name, email, pwd))
            conn.commit()
            messagebox.showinfo("Success", "Record inserted.")
            self.clear_inputs()
            self.fetch_records()
        except Error as e:
            messagebox.showerror("DB Error", f"Insert failed:\n{e}")
        finally:
            cur.close()
            conn.close()

    def fetch_records(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute("SELECT id, name, email, password FROM students")
            for row in cur.fetchall():
                self.tree.insert("", "end", values=row)
        except Error as e:
            messagebox.showerror("DB Error", f"Fetch failed:\n{e}")
        finally:
            cur.close()
            conn.close()

    def on_tree_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        # id,name,email,password
        self.selected_id = vals[0]
        self.ent_name.delete(0, tk.END)
        self.ent_name.insert(0, vals[1])
        self.ent_email.delete(0, tk.END)
        self.ent_email.insert(0, vals[2])
        self.ent_pwd.delete(0, tk.END)
        self.ent_pwd.insert(0, vals[3])

    def update_record(self):
        sel = getattr(self, "selected_id", None)
        if not sel:
            messagebox.showwarning("Selection", "Select a record to update.")
            return
        name = self.ent_name.get().strip()
        email = self.ent_email.get().strip()
        pwd = self.ent_pwd.get().strip()
        if not name or not email or not pwd:
            messagebox.showwarning("Validation", "All fields are required.")
            return
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute("UPDATE students SET name=%s, email=%s, password=%s WHERE id=%s", (name, email, pwd, sel))
            conn.commit()
            messagebox.showinfo("Success", "Record updated.")
            self.clear_inputs()
            self.fetch_records()
        except Error as e:
            messagebox.showerror("DB Error", f"Update failed:\n{e}")
        finally:
            cur.close()
            conn.close()
            self.selected_id = None

    def delete_record(self):
        sel = getattr(self, "selected_id", None)
        if not sel:
            messagebox.showwarning("Selection", "Select a record to delete.")
            return
        if not messagebox.askyesno("Confirm", "Delete selected record?"):
            return
        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM students WHERE id=%s", (sel,))
            conn.commit()
            messagebox.showinfo("Success", "Record deleted.")
            self.clear_inputs()
            self.fetch_records()
        except Error as e:
            messagebox.showerror("DB Error", f"Delete failed:\n{e}")
        finally:
            cur.close()
            conn.close()
            self.selected_id = None

    def clear_inputs(self):
        self.ent_name.delete(0, tk.END)
        self.ent_email.delete(0, tk.END)
        self.ent_pwd.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()