import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class RoomsTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.selected_category_name = None
        self.build_ui()
        self.load_categories()
        self.load_rooms()

    def build_ui(self):
        # kategoriye gore filtreleme alani
        filter_frame = ttk.LabelFrame(self, text="Filter Rooms by Category")
        filter_frame.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(filter_frame, text="Category:").pack(side="left", padx=5, pady=8)
        self.filter_cat_var = tk.StringVar(value="All")
        self.filter_cat_cb = ttk.Combobox(filter_frame, textvariable=self.filter_cat_var, state="readonly", width=25)
        self.filter_cat_cb.pack(side="left", padx=5, pady=8)

        ttk.Button(filter_frame, text="Filter", command=self.apply_filter).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Show All", command=self.reset_filter).pack(side="left", padx=5)

        # odalar tablosu
        table_frame = ttk.Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("room_id", "room_number", "category_name", "price_per_night")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=13)

        self.tree.heading("room_id", text="Room ID")
        self.tree.heading("room_number", text="Room Number")
        self.tree.heading("category_name", text="Category")
        self.tree.heading("price_per_night", text="Price / Night (TL)")

        self.tree.column("room_id", width=80, anchor="center")
        self.tree.column("room_number", width=120, anchor="center")
        self.tree.column("category_name", width=250)
        self.tree.column("price_per_night", width=150, anchor="e")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        # secilen kategorinin gecelik fiyatini guncelleme kismi
        form_frame = ttk.LabelFrame(self, text="Update Category Nightly Price")
        form_frame.pack(fill="x", padx=10, pady=(5, 10))

        self.cat_label_var = tk.StringVar(value="Select a room from table...")
        self.price_var = tk.StringVar()

        ttk.Label(form_frame, text="Selected Category:").grid(row=0, column=0, padx=8, pady=8, sticky="e")
        ttk.Label(form_frame, textvariable=self.cat_label_var, font=("Segoe UI", 9, "bold")).grid(row=0, column=1, padx=8, pady=8, sticky="w")

        ttk.Label(form_frame, text="New Price (TL):").grid(row=0, column=2, padx=8, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.price_var, width=18).grid(row=0, column=3, padx=8, pady=8)

        ttk.Button(form_frame, text="Update Price", command=self.update_price).grid(row=0, column=4, padx=10, pady=8)

    def load_categories(self):
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT category_name FROM room_category ORDER BY category_id;")
            cats = ["All"] + [r[0] for r in cur.fetchall()]
            self.filter_cat_cb["values"] = cats
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load categories:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def load_rooms(self, category_filter="All"):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            # oda ve kategori tablolarini birlestirerek getir
            if category_filter != "All":
                cur.execute(
                    """
                    SELECT r.room_id, r.room_number, rc.category_name, rc.price_per_night
                    FROM room r
                    JOIN room_category rc ON r.category_id = rc.category_id
                    WHERE rc.category_name = %s
                    ORDER BY r.room_number;
                    """,
                    (category_filter,),
                )
            else:
                cur.execute(
                    """
                    SELECT r.room_id, r.room_number, rc.category_name, rc.price_per_night
                    FROM room r
                    JOIN room_category rc ON r.category_id = rc.category_id
                    ORDER BY r.room_number;
                    """
                )

            for record in cur.fetchall():
                self.tree.insert("", "end", values=record)
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load rooms:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def apply_filter(self):
        self.load_rooms(self.filter_cat_var.get())

    def reset_filter(self):
        self.filter_cat_var.set("All")
        self.load_rooms()

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_category_name = values[2]
        self.cat_label_var.set(self.selected_category_name)
        self.price_var.set(values[3])

    def update_price(self):
        if not self.selected_category_name:
            messagebox.showwarning("Selection Error", "Please select a room from the table first.")
            return

        # fiyat sifirdan buyuk gecerli bir sayi olmali
        try:
            new_price = float(self.price_var.get().strip())
            if new_price <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validation Error", "Price must be a positive number (e.g., 2500.00).")
            return

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "UPDATE room_category SET price_per_night = %s WHERE category_name = %s;",
                (new_price, self.selected_category_name),
            )
            conn.commit()
            messagebox.showinfo("Success", f"Nightly price for '{self.selected_category_name}' updated successfully.")
            self.apply_filter()
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", f"Failed to update price:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()