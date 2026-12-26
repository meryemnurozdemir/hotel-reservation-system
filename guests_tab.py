import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
from db import get_connection


class GuestsTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.selected_guest_id = None
        self.build_ui()
        self.load_guests()

    def build_ui(self):
        # arama bolumu
        search_frame = ttk.LabelFrame(self, text="Search Guests")
        search_frame.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(search_frame, text="Name / Surname / Email:").pack(side="left", padx=5, pady=8)
        self.search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_var, width=30).pack(side="left", padx=5, pady=8)

        ttk.Button(search_frame, text="Search", command=self.search_guests).pack(side="left", padx=5)
        ttk.Button(search_frame, text="Show All", command=self.reset_search).pack(side="left", padx=5)

        # misafirlerin listelendigi tablo
        table_frame = ttk.Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("guest_id", "first_name", "last_name", "email", "phone")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        self.tree.heading("guest_id", text="ID")
        self.tree.heading("first_name", text="First Name")
        self.tree.heading("last_name", text="Last Name")
        self.tree.heading("email", text="Email")
        self.tree.heading("phone", text="Phone")

        self.tree.column("guest_id", width=50, anchor="center")
        self.tree.column("first_name", width=150)
        self.tree.column("last_name", width=150)
        self.tree.column("email", width=250)
        self.tree.column("phone", width=150)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # tablodan satir secilince bilgileri alttaki kutulara aktar
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        # ekleme ve guncelleme formu
        form_frame = ttk.LabelFrame(self, text="Guest Details (Add / Update / Delete)")
        form_frame.pack(fill="x", padx=10, pady=(5, 10))

        self.first_name_var = tk.StringVar()
        self.last_name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()

        ttk.Label(form_frame, text="First Name :").grid(row=0, column=0, padx=8, pady=6, sticky="e")
        ttk.Entry(form_frame, textvariable=self.first_name_var, width=25).grid(row=0, column=1, padx=8, pady=6)

        ttk.Label(form_frame, text="Last Name :").grid(row=0, column=2, padx=8, pady=6, sticky="e")
        ttk.Entry(form_frame, textvariable=self.last_name_var, width=25).grid(row=0, column=3, padx=8, pady=6)

        ttk.Label(form_frame, text="Email :").grid(row=1, column=0, padx=8, pady=6, sticky="e")
        ttk.Entry(form_frame, textvariable=self.email_var, width=25).grid(row=1, column=1, padx=8, pady=6)

        ttk.Label(form_frame, text="Phone (10-11 digits):").grid(row=1, column=2, padx=8, pady=6, sticky="e")
        ttk.Entry(form_frame, textvariable=self.phone_var, width=25).grid(row=1, column=3, padx=8, pady=6)

        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)

        ttk.Button(btn_frame, text="Add Guest", command=self.add_guest).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Update Selected", command=self.update_guest).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_guest).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Clear Form", command=self.clear_form).pack(side="left", padx=6)

    def load_guests(self, search_term=""):
        # once eski satirlari temizle
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            # arama kutusu doluysa parametreli ILIKE sorgusu calistir
            if search_term:
                pattern = f"%{search_term}%"
                cur.execute(
                    """
                    SELECT guest_id, first_name, last_name, email, phone
                    FROM guest
                    WHERE first_name ILIKE %s OR last_name ILIKE %s OR email ILIKE %s
                    ORDER BY guest_id ASC;
                    """,
                    (pattern, pattern, pattern),
                )
            else:
                cur.execute(
                    """
                    SELECT guest_id, first_name, last_name, email, phone
                    FROM guest
                    ORDER BY guest_id ASC;
                    """
                )

            for record in cur.fetchall():
                # telefon NULL ise tabloda bos goster
                clean_row = (record[0], record[1], record[2], record[3], record[4] or "")
                self.tree.insert("", "end", values=clean_row)

        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load guests:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def search_guests(self):
        self.load_guests(self.search_var.get().strip())

    def reset_search(self):
        self.search_var.set("")
        self.load_guests()

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_guest_id = values[0]
        self.first_name_var.set(values[1])
        self.last_name_var.set(values[2])
        self.email_var.set(values[3])
        self.phone_var.set(values[4])

    def clear_form(self):
        self.selected_guest_id = None
        self.first_name_var.set("")
        self.last_name_var.set("")
        self.email_var.set("")
        self.phone_var.set("")
        self.tree.selection_remove(self.tree.selection())

    def validate_inputs(self):
        first = self.first_name_var.get().strip()
        last = self.last_name_var.get().strip()
        email = self.email_var.get().strip()
        phone = self.phone_var.get().strip()

        # zorunlu alan kontrolu
        if not first or not last or not email:
            messagebox.showwarning("Validation Error", "First Name, Last Name, and Email are required.")
            return None

        # veritabanindaki VARCHAR sinirlarini asmasini engelle
        if len(first) > 20 or len(last) > 20:
            messagebox.showwarning("Validation Error", "First Name and Last Name cannot exceed 20 characters.")
            return None

        if len(email) > 50 or " " in email or "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showwarning("Validation Error", "Please enter a valid email address (max 50 characters).")
            return None

        # telefon girildiyse sadece rakam ve 10-11 hane olmali
        if phone:
            if not phone.isdigit() or not (10 <= len(phone) <= 11):
                messagebox.showwarning("Validation Error", "Phone number must contain only digits (10-11 digits).")
                return None

        return first, last, email, (phone if phone else None)

    def add_guest(self):
        data = self.validate_inputs()
        if not data:
            return

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO guest (first_name, last_name, email, phone)
                VALUES (%s, %s, %s, %s);
                """,
                data,
            )
            conn.commit()
            messagebox.showinfo("Success", "New guest added successfully.")
            self.clear_form()
            self.load_guests()
        except psycopg2.errors.UniqueViolation:
            if conn:
                conn.rollback()
            messagebox.showerror("Constraint Violation", "This email address is already registered (UNIQUE constraint).")
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", f"Failed to add guest:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def update_guest(self):
        if not self.selected_guest_id:
            messagebox.showwarning("Selection Error", "Please select a guest from the table to update.")
            return

        data = self.validate_inputs()
        if not data:
            return

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE guest
                SET first_name = %s, last_name = %s, email = %s, phone = %s
                WHERE guest_id = %s;
                """,
                (*data, self.selected_guest_id),
            )
            conn.commit()
            messagebox.showinfo("Success", "Guest information updated successfully.")
            self.clear_form()
            self.load_guests()
        except psycopg2.errors.UniqueViolation:
            if conn:
                conn.rollback()
            messagebox.showerror("Constraint Violation", "This email address belongs to another guest (UNIQUE constraint).")
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", f"Failed to update guest:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def delete_guest(self):
        if not self.selected_guest_id:
            messagebox.showwarning("Selection Error", "Please select a guest from the table to delete.")
            return

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete guest ID {self.selected_guest_id}?")
        if not confirm:
            return

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM guest WHERE guest_id = %s;", (self.selected_guest_id,))
            conn.commit()
            messagebox.showinfo("Success", "Guest deleted successfully.")
            self.clear_form()
            self.load_guests()
        except psycopg2.errors.ForeignKeyViolation:
            if conn:
                conn.rollback()
            messagebox.showerror(
                "Constraint Violation",
                "Cannot delete this guest because they have existing reservation records (FOREIGN KEY constraint).",
            )
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", f"Failed to delete guest:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()