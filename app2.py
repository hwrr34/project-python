import customtkinter as ctk
from tkinter import ttk, messagebox, simpledialog
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import SQLAlchemyError

Base = declarative_base()

class Actor(Base):
    __tablename__ = "actors_db"  # match your actual table name
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50))
    last_name = Column(String(50))
    age = Column(Integer)
    film_count = Column(Integer)


engine = None
SessionLocal = None
session = None
DB_CONNECTED = False

def connect_to_db(user="root", password="root1234", host="localhost", port="3306", dbname="new_schema"):
    global engine, SessionLocal, session, DB_CONNECTED
    try:
        engine = create_engine(
            f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{dbname}",
            pool_pre_ping=True,
            echo=False
        )
        conn = engine.connect()
        conn.close()
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        Base.metadata.create_all(engine)
        DB_CONNECTED = True
        return True, "Connected"
    except SQLAlchemyError as e:
        DB_CONNECTED = False
        engine = None
        SessionLocal = None
        session = None
        return False, str(e)


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")  

app = ctk.CTk()
app.title(" Actor Manager 2026")
app.geometry("1180x760")
app.configure(fg_color="#141618")


header = ctk.CTkFrame(app, fg_color="#181b1f", corner_radius=18)
header.pack(fill="x", padx=18, pady=(18, 12))
title = ctk.CTkLabel(
    header,
    text="Actor Manager — MySQL Connector",
    font=("Inter", 28, "bold"),
    text_color="#00ffcc"
)
title.pack(side="left", padx=16, pady=14)

status_label = ctk.CTkLabel(
    header,
    text="Not connected",
    font=("Inter", 14),
    text_color="#ff5b5b"
)
status_label.pack(side="right", padx=16, pady=14)


conn = ctk.CTkFrame(app, fg_color="#1c2127", corner_radius=18)
conn.pack(fill="x", padx=18, pady=12)

def add_field(row, col, label_text, default="", secret=False, width=180):
    lab = ctk.CTkLabel(conn, text=label_text+":", font=("Inter", 14))
    lab.grid(row=row, column=col, padx=8, pady=10, sticky="w")
    ent = ctk.CTkEntry(conn, width=width, show="*" if secret else None)
    ent.grid(row=row, column=col+1, padx=8, pady=10, sticky="w")
    ent.insert(0, default)
    return ent

host_entry = add_field(0, 0, "Host", "localhost")
port_entry = add_field(0, 2, "Port", "3306", width=120)
db_entry   = add_field(0, 4, "Database", "new_schema", width=200)
user_entry = add_field(1, 0, "User", "root")          
pass_entry = add_field(1, 2, "Password", "root1234",  
                       secret=True, width=220)

main_frame = ctk.CTkFrame(app, fg_color="#181b1f", corner_radius=18)
main_frame.pack(fill="both", expand=True, padx=18, pady=12)

search_entry = ctk.CTkEntry(main_frame, width=280, placeholder_text="Search by name or last name")
search_entry.pack(pady=10)

table_wrap = ctk.CTkFrame(main_frame, fg_color="#1c2127", corner_radius=12)
table_wrap.pack(fill="both", expand=True, padx=14, pady=8)

tree = ttk.Treeview(
    table_wrap,
    columns=("ID","Name","Last","Age","Films"),
    show="headings",
    height=18
)

style = ttk.Style()
style.configure("Treeview", font=("Inter", 13), rowheight=28)
style.configure("Treeview.Heading", font=("Inter", 14, "bold"))

for c in ("ID","Name","Last","Age","Films"):
    tree.heading(c, text=c)
    tree.column(c, width=140, anchor="center")
tree.pack(fill="both", expand=True, side="left", padx=6, pady=6)

scroll = ctk.CTkScrollbar(table_wrap, command=tree.yview)
scroll.pack(side="right", fill="y")
tree.configure(yscrollcommand=scroll.set)


def refresh_table():
    tree.delete(*tree.get_children())
    if not DB_CONNECTED or session is None:
        tree.insert("", "end", values=("", "No DB connection", "", "", ""))
        return
    try:
        q = session.query(Actor)
        term = search_entry.get().strip()
        if term:
            q = q.filter((Actor.name.ilike(f"%{term}%")) | (Actor.last_name.ilike(f"%{term}%")))
        rows = q.order_by(Actor.id).all()
        if not rows:
            tree.insert("", "end", values=("", "No rows", "", "", ""))
            return
        for r in rows:
            tree.insert("", "end", values=(r.id, r.name or "", r.last_name or "", r.age or "", r.film_count or ""))
    except Exception as e:
        messagebox.showerror("Query error", str(e))

# ----------------- CRUD functions -----------------
def get_selected_actor_id():
    sel = tree.selection()
    if not sel:
        return None
    vals = tree.item(sel[0], "values")
    return int(vals[0]) if vals and vals[0] else None

def add_actor():
    if not DB_CONNECTED: 
        messagebox.showinfo("Add actor", "Connect to the database first.")
        return
    name = simpledialog.askstring("Add actor", "First name:")
    if name is None or not name.strip(): return
    last = simpledialog.askstring("Add actor", "Last name:") or ""
    try:
        age = int(simpledialog.askstring("Add actor", "Age:") or "0")
        films = int(simpledialog.askstring("Add actor", "Film count:") or "0")
    except ValueError:
        messagebox.showerror("Input error", "Age and film count must be integers.")
        return
    try:
        a = Actor(name=name.strip(), last_name=last.strip(), age=age, film_count=films)
        session.add(a)
        session.commit()
        refresh_table()
    except SQLAlchemyError as e:
        session.rollback()
        messagebox.showerror("Add error", str(e))

def delete_actor():
    if not DB_CONNECTED: 
        messagebox.showinfo("Delete actor", "Connect to the database first.")
        return
    aid = get_selected_actor_id()
    if not aid:
        messagebox.showinfo("Delete actor", "Select a row first.")
        return
    if not messagebox.askyesno("Delete actor", f"Delete actor ID {aid}?"):
        return
    try:
        a = session.query(Actor).get(aid)
        if a:
            session.delete(a)
            session.commit()
            refresh_table()
    except SQLAlchemyError as e:
        session.rollback()
        messagebox.showerror("Delete error", str(e))

# ----------------- Connect button -----------------
def on_connect():
    status_label.configure(text="Connecting...", text_color="#ffb84d")
    app.update_idletasks()
    ok, msg = connect_to_db(
        user_entry.get().strip(),
        pass_entry.get(),
        host_entry.get().strip(),
        port_entry.get().strip(),
        db_entry.get().strip()
    )
    if ok:
        status_label.configure(text=" Connected", text_color="#00ffaa")
        refresh_table()
    else:
        status_label.configure(text=" Failed", text_color="#ff5b5b")
        messagebox.showerror("DB Connect Failed", msg)

connect_btn = ctk.CTkButton(
    conn, text="Connect",
    command=on_connect,
    width=140, height=38,
    fg_color="#00ffcc",
    hover_color="#00d1a8",
    text_color="#0b0f10",
    font=("Inter", 14, "bold")
)
connect_btn.grid(row=1, column=4, padx=2)
app.mainloop()