import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import psycopg2
from db import get_connection


class ReservationsTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.selected_res_id = None
        self.statuses = ["Confirmed", "Checked-In", "Pending", "Completed", "Cancelled"]
        self.build_ui()
        self.load_dropdowns()
        self.load_reservations()

    def build_ui(self):
        # filtreleme bolumu
        filter_frame = ttk.LabelFrame(self, text="Filter Reservations")
        filter_frame.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(filter_frame, text="Status:").pack(side="left", padx=5, pady=8)
        self.filter_status_var = tk.StringVar(value="All")
        self.filter_status_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_status_var,
            values=["All"] + self.statuses,
            state="readonly",
            width=15,
        )
        self.filter_status_cb.pack(side="left", padx=5, pady=8)

        ttk.Label(filter_frame, text="Guest Name:").pack(side="left", padx=5, pady=8)
        self.filter_guest_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.filter_guest_var, width=20).pack(side="left", padx=5, pady=8)

        ttk.Button(filter_frame, text="Filter", command=self.apply_filter).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Show All", command=self.reset_filter).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Refresh Lists", command=self.refresh_all).pack(side="right", padx=8)

        # rezervasyon listesi tablosu
        table_frame = ttk.Frame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("res_id", "guest", "room_no", "category", "check_in", "check_out", "status", "employee")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=11)

        headers = {
            "res_id": ("ID", 45),
            "guest": ("Guest", 140),
            "room_no": ("Room", 60),
            "category": ("Category", 145),
            "check_in": ("Check-In", 95),
            "check_out": ("Check-Out", 95),
            "status": ("Status", 95),
            "employee": ("Employee", 140),
        }
        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            align = "center" if col in ("res_id", "room_no", "check_in", "check_out", "status") else "w"
            self.tree.column(col, width=width, anchor=align)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        # rezervasyon ekleme ve guncelleme formu
        form_frame = ttk.LabelFrame(self, text="Reservation Details (Add / Update / Delete)")
        form_frame.pack(fill="x", padx=10, pady=(5, 10))

        self.guest_var = tk.StringVar()
        self.room_var = tk.StringVar()
        self.emp_var = tk.StringVar()
        self.checkin_var = tk.StringVar()
        self.checkout_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Confirmed")

        ttk.Label(form_frame, text="Guest:").grid(row=0, column=0, padx=6, pady=6, sticky="e")
        self.guest_cb = ttk.Combobox(form_frame, textvariable=self.guest_var, state="readonly", width=24)
        self.guest_cb.grid(row=0, column=1, padx=6, pady=6)

        ttk.Label(form_frame, text="Room:").grid(row=0, column=2, padx=6, pady=6, sticky="e")
        self.room_cb = ttk.Combobox(form_frame, textvariable=self.room_var, state="readonly", width=26)
        self.room_cb.grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(form_frame, text="Employee:").grid(row=0, column=4, padx=6, pady=6, sticky="e")
        self.emp_cb = ttk.Combobox(form_frame, textvariable=self.emp_var, state="readonly", width=22)
        self.emp_cb.grid(row=0, column=5, padx=6, pady=6)

        ttk.Label(form_frame, text="Check-In (YYYY-MM-DD):").grid(row=1, column=0, padx=6, pady=6, sticky="e")
        ttk.Entry(form_frame, textvariable=self.checkin_var, width=26).grid(row=1, column=1, padx=6, pady=6)

        ttk.Label(form_frame, text="Check-Out (YYYY-MM-DD):").grid(row=1, column=2, padx=6, pady=6, sticky="e")
        ttk.Entry(form_frame, textvariable=self.checkout_var, width=28).grid(row=1, column=3, padx=6, pady=6)

        ttk.Label(form_frame, text="Status:").grid(row=1, column=4, padx=6, pady=6, sticky="e")
        self.status_cb = ttk.Combobox(form_frame, textvariable=self.status_var, values=self.statuses, state="readonly", width=22)
        self.status_cb.grid(row=1, column=5, padx=6, pady=6)

        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=6, pady=10)

        ttk.Button(btn_frame, text="Add Reservation", command=self.add_reservation).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Update Selected", command=self.update_reservation).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_reservation).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Clear Form", command=self.clear_form).pack(side="left", padx=6)

    def load_dropdowns(self):
        # combobox listelerini veritabanindan doldur
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("SELECT guest_id, first_name, last_name FROM guest ORDER BY guest_id;")
            self.guest_cb["values"] = [f"{r[0]} - {r[1]} {r[2]}" for r in cur.fetchall()]

            cur.execute(
                """
                SELECT rm.room_id, rm.room_number, rc.category_name
                FROM room rm
                JOIN room_category rc ON rm.category_id = rc.category_id
                ORDER BY rm.room_number;
                """
            )
            self.room_cb["values"] = [f"{r[0]} - {r[1]} ({r[2]})" for r in cur.fetchall()]

            cur.execute("SELECT employee_id, first_name, last_name FROM employee ORDER BY employee_id;")
            self.emp_cb["values"] = [f"{r[0]} - {r[1]} {r[2]}" for r in cur.fetchall()]
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load dropdown lists:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def load_reservations(self, status_filter="All", guest_filter=""):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            # 5 tabloyu JOIN ile birlestirip rezervasyon detaylarini getir
            query = """
                SELECT r.reservation_id,
                       g.first_name || ' ' || g.last_name AS guest_name,
                       rm.room_number,
                       rc.category_name,
                       r.check_in_date,
                       r.check_out_date,
                       r.status,
                       e.first_name || ' ' || e.last_name AS employee_name
                FROM reservation r
                JOIN guest g ON r.guest_id = g.guest_id
                JOIN room rm ON r.room_id = rm.room_id
                JOIN room_category rc ON rm.category_id = rc.category_id
                JOIN employee e ON r.employee_id = e.employee_id
                WHERE 1=1
            """
            params = []

            if status_filter != "All":
                query += " AND r.status = %s"
                params.append(status_filter)

            if guest_filter:
                query += " AND (g.first_name ILIKE %s OR g.last_name ILIKE %s)"
                pattern = f"%{guest_filter}%"
                params.extend([pattern, pattern])

            query += " ORDER BY r.reservation_id DESC;"

            cur.execute(query, tuple(params))
            for record in cur.fetchall():
                self.tree.insert("", "end", values=record)
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load reservations:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def apply_filter(self):
        self.load_reservations(self.filter_status_var.get(), self.filter_guest_var.get().strip())

    def reset_filter(self):
        self.filter_status_var.set("All")
        self.filter_guest_var.set("")
        self.load_reservations()

    def refresh_all(self):
        self.load_dropdowns()
        self.apply_filter()

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_res_id = values[0]
        self.checkin_var.set(values[4])
        self.checkout_var.set(values[5])
        self.status_var.set(values[6])

        # secilen satirin id degerlerini bulup comboboxlara yerlestir
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT guest_id, room_id, employee_id FROM reservation WHERE reservation_id = %s;",
                (self.selected_res_id,),
            )
            row = cur.fetchone()
            if row:
                g_id, r_id, e_id = row
                for item in self.guest_cb["values"]:
                    if item.startswith(f"{g_id} -"):
                        self.guest_var.set(item)
                        break
                for item in self.room_cb["values"]:
                    if item.startswith(f"{r_id} -"):
                        self.room_var.set(item)
                        break
                for item in self.emp_cb["values"]:
                    if item.startswith(f"{e_id} -"):
                        self.emp_var.set(item)
                        break
        except Exception:
            pass
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def clear_form(self):
        self.selected_res_id = None
        self.guest_var.set("")
        self.room_var.set("")
        self.emp_var.set("")
        self.checkin_var.set("")
        self.checkout_var.set("")
        self.status_var.set("Confirmed")
        self.tree.selection_remove(self.tree.selection())

    def validate_inputs(self):
        if not self.guest_var.get() or not self.room_var.get() or not self.emp_var.get():
            messagebox.showwarning("Validation Error", "Guest, Room, and Employee must be selected.")
            return None

        cin_str = self.checkin_var.get().strip()
        cout_str = self.checkout_var.get().strip()
        try:
            cin = datetime.strptime(cin_str, "%Y-%m-%d").date()
            cout = datetime.strptime(cout_str, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showwarning("Validation Error", "Dates must be in YYYY-MM-DD format (e.g., 2026-12-25).")
            return None

        if cout <= cin:
            messagebox.showwarning("Validation Error", "Check-Out date must be after Check-In date.")
            return None

        guest_id = int(self.guest_var.get().split(" - ")[0])
        room_id = int(self.room_var.get().split(" - ")[0])
        emp_id = int(self.emp_var.get().split(" - ")[0])
        status = self.status_var.get()

        return guest_id, room_id, emp_id, cin_str, cout_str, status

    def has_room_conflict(self, cur, room_id, cin_str, cout_str, exclude_res_id=None):
        # ayni oda icin bu tarihlerde iptal edilmemis baska rezervasyon var mi kontrol et
        query = """
            SELECT reservation_id
            FROM reservation
            WHERE room_id = %s
              AND status != 'Cancelled'
              AND check_in_date < %s
              AND check_out_date > %s
        """
        params = [room_id, cout_str, cin_str]

        # guncelleme yaparken rezervasyonun kendisiyle cakismasini engelle
        if exclude_res_id is not None:
            query += " AND reservation_id != %s"
            params.append(exclude_res_id)

        cur.execute(query + ";", tuple(params))
        return cur.fetchone() is not None

    def add_reservation(self):
        data = self.validate_inputs()
        if not data:
            return

        guest_id, room_id, emp_id, cin_str, cout_str, status = data
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            if status != "Cancelled" and self.has_room_conflict(cur, room_id, cin_str, cout_str):
                messagebox.showerror(
                    "Room Conflict",
                    "This room is already booked for the selected date range.",
                )
                return

            cur.execute(
                """
                INSERT INTO reservation (guest_id, room_id, employee_id, check_in_date, check_out_date, status)
                VALUES (%s, %s, %s, %s, %s, %s);
                """,
                data,
            )
            conn.commit()
            messagebox.showinfo("Success", "New reservation created successfully.")
            self.clear_form()
            self.load_reservations()
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", f"Failed to add reservation:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def update_reservation(self):
        if not self.selected_res_id:
            messagebox.showwarning("Selection Error", "Please select a reservation from the table to update.")
            return

        data = self.validate_inputs()
        if not data:
            return

        guest_id, room_id, emp_id, cin_str, cout_str, status = data
        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            if status != "Cancelled" and self.has_room_conflict(
                cur, room_id, cin_str, cout_str, exclude_res_id=self.selected_res_id
            ):
                messagebox.showerror(
                    "Room Conflict",
                    "This room is already booked for the selected date range.",
                )
                return

            cur.execute(
                """
                UPDATE reservation
                SET guest_id = %s, room_id = %s, employee_id = %s,
                    check_in_date = %s, check_out_date = %s, status = %s
                WHERE reservation_id = %s;
                """,
                (*data, self.selected_res_id),
            )
            conn.commit()
            messagebox.showinfo("Success", "Reservation updated successfully.")
            self.clear_form()
            self.load_reservations()
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", f"Failed to update reservation:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def delete_reservation(self):
        if not self.selected_res_id:
            messagebox.showwarning("Selection Error", "Please select a reservation from the table to delete.")
            return

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete reservation ID {self.selected_res_id}?")
        if not confirm:
            return

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM reservation WHERE reservation_id = %s;", (self.selected_res_id,))
            conn.commit()
            messagebox.showinfo("Success", "Reservation deleted successfully.")
            self.clear_form()
            self.load_reservations()
        except psycopg2.errors.ForeignKeyViolation:
            if conn:
                conn.rollback()
            messagebox.showerror(
                "Constraint Violation",
                "Cannot delete this reservation because it has linked payment records (FOREIGN KEY constraint).",
            )
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Database Error", f"Failed to delete reservation:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()