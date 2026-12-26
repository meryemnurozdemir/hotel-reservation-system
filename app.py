import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from guests_tab import GuestsTab
from reservations_tab import ReservationsTab
from rooms_tab import RoomsTab
from reports_tab import ReportsTab

# arayuzde kullanilacak renkler
# arayuzde kullanilacak renkler
COLORS = {
    "bg": "#F6F5FA",
    "primary": "#3D2459",
    "primary_hover": "#533478",
    "accent": "#0F8B8D",
    "text": "#1F2937",
    "tab_inactive": "#E5E0EC",
}

class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hotel Reservation Management System")
        self.geometry("1100x690")
        self.minsize(950, 600)
        self.configure(bg=COLORS["bg"])

        self.apply_theme()

        # uygulama acilmadan veritabani baglantisini kontrol et
        if not self.test_db_connection():
            self.destroy()
            return

        # ust kisimdaki baslik alani
        header = tk.Frame(self, bg=COLORS["primary"], height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Hotel Reservation Management System",
            bg=COLORS["primary"],
            fg="white",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left", padx=18)

        tk.Label(
            header,
            text="COMP337 | PostgreSQL Desktop Client",
            bg=COLORS["primary"],
            fg="#CBD5E1",
            font=("Segoe UI", 9),
        ).pack(side="right", padx=18)

        # sekmeleri olusturup ana pencereye ekle
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

        self.tab_guests = GuestsTab(self.notebook)
        self.tab_reservations = ReservationsTab(self.notebook)
        self.tab_rooms = RoomsTab(self.notebook)
        self.tab_reports = ReportsTab(self.notebook)

        self.notebook.add(self.tab_guests, text="  Guests  ")
        self.notebook.add(self.tab_reservations, text="  Reservations  ")
        self.notebook.add(self.tab_rooms, text="  Rooms  ")
        self.notebook.add(self.tab_reports, text="  Reports  ")

        # sekme degistirince veriler otomatik yenilensin
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

    def apply_theme(self):
        # tkinter varsayilan temasini daha duzenli hale getir
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background=COLORS["bg"])
        style.configure("TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=("Segoe UI", 9))

        style.configure("TLabelframe", background=COLORS["bg"], bordercolor="#CBD5E1")
        style.configure(
            "TLabelframe.Label",
            background=COLORS["bg"],
            foreground=COLORS["primary"],
            font=("Segoe UI", 9, "bold"),
        )

        # sekme gorunumu
        style.configure("TNotebook", background=COLORS["bg"], borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=COLORS["tab_inactive"],
            foreground=COLORS["text"],
            font=("Segoe UI", 9, "bold"),
            padding=(12, 6),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", COLORS["primary"])],
            foreground=[("selected", "white")],
        )

        # buton renkleri
        style.configure(
            "TButton",
            background=COLORS["primary"],
            foreground="white",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 5),
            borderwidth=0,
        )
        style.map(
            "TButton",
            background=[("active", COLORS["primary_hover"]), ("pressed", COLORS["accent"])],
        )

        # tablo satirlari ve basliklari
        style.configure(
            "Treeview",
            background="white",
            fieldbackground="white",
            foreground=COLORS["text"],
            rowheight=26,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["primary"],
            foreground="white",
            font=("Segoe UI", 9, "bold"),
            padding=(6, 6),
        )
        style.map("Treeview.Heading", background=[("active", COLORS["primary_hover"])])
        style.map(
            "Treeview",
            background=[("selected", COLORS["accent"])],
            foreground=[("selected", "white")],
        )

    def on_tab_change(self, event):
        # aktif olan sekmeyi bulup listeyi tazele
        current_tab = self.nametowidget(self.notebook.select())
        if current_tab == self.tab_guests:
            self.tab_guests.load_guests(self.tab_guests.search_var.get().strip())
        elif current_tab == self.tab_reservations:
            self.tab_reservations.refresh_all()
        elif current_tab == self.tab_rooms:
            self.tab_rooms.apply_filter()
        elif current_tab == self.tab_reports:
            self.tab_reports.load_reports()

    def test_db_connection(self):
        conn = None
        try:
            conn = get_connection()
            return True
        except Exception as e:
            messagebox.showerror("Database Connection Error", f"Could not connect to database:\n{e}")
            return False
        finally:
            # baglanti acildiysa mutlaka kapat
            if conn:
                conn.close()


if __name__ == "__main__":
    app = HotelApp()
    app.mainloop()