import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class ReportsTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.build_ui()
        self.load_reports()

    def build_ui(self):
        top_bar = ttk.Frame(self)
        top_bar.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(top_bar, text="Summary Reports", font=("Segoe UI", 10, "bold")).pack(side="left")
        ttk.Button(top_bar, text="Refresh Reports", command=self.load_reports).pack(side="right")

        # oda kategorilerine gore gelir ve rezervasyon raporu
        rev_frame = ttk.LabelFrame(self, text="Revenue & Reservations by Room Category")
        rev_frame.pack(fill="both", expand=True, padx=10, pady=5)

        cols1 = ("category", "res_count", "total_rev", "avg_pay")
        self.tree_rev = ttk.Treeview(rev_frame, columns=cols1, show="headings", height=8)
        self.tree_rev.heading("category", text="Room Category")
        self.tree_rev.heading("res_count", text="Total Reservations")
        self.tree_rev.heading("total_rev", text="Total Revenue (TL)")
        self.tree_rev.heading("avg_pay", text="Average Payment (TL)")

        self.tree_rev.column("category", width=220)
        self.tree_rev.column("res_count", width=180, anchor="center")
        self.tree_rev.column("total_rev", width=200, anchor="e")
        self.tree_rev.column("avg_pay", width=200, anchor="e")

        self.tree_rev.pack(fill="both", expand=True, padx=5, pady=5)

        # rezervasyon durumlarina gore dagilim
        stat_frame = ttk.LabelFrame(self, text="Reservations Count by Status")
        stat_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        cols2 = ("status", "count")
        self.tree_stat = ttk.Treeview(stat_frame, columns=cols2, show="headings", height=6)
        self.tree_stat.heading("status", text="Reservation Status")
        self.tree_stat.heading("count", text="Total Count")

        self.tree_stat.column("status", width=250)
        self.tree_stat.column("count", width=180, anchor="center")

        self.tree_stat.pack(fill="both", expand=True, padx=5, pady=5)

    def load_reports(self):
        for row in self.tree_rev.get_children():
            self.tree_rev.delete(row)
        for row in self.tree_stat.get_children():
            self.tree_stat.delete(row)

        conn = None
        cur = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            # kategori bazli rezervasyon sayisi, toplam ve ortalama gelir
            cur.execute(
                """
                SELECT rc.category_name,
                       COUNT(r.reservation_id) AS total_reservations,
                       COALESCE(SUM(p.amount), 0) AS total_revenue,
                       ROUND(COALESCE(AVG(p.amount), 0), 2) AS avg_payment
                FROM room_category rc
                LEFT JOIN room rm ON rc.category_id = rm.category_id
                LEFT JOIN reservation r ON rm.room_id = r.room_id
                LEFT JOIN payment p ON r.reservation_id = p.reservation_id
                GROUP BY rc.category_name
                ORDER BY total_revenue DESC;
                """
            )
            for record in cur.fetchall():
                self.tree_rev.insert("", "end", values=record)

            # durumlara gore rezervasyon sayilari
            cur.execute(
                """
                SELECT status, COUNT(*) AS status_count
                FROM reservation
                GROUP BY status
                ORDER BY status_count DESC;
                """
            )
            for record in cur.fetchall():
                self.tree_stat.insert("", "end", values=record)

        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load reports:\n{e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()