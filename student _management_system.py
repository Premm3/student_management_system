import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import csv
import hashlib

# ---------------- DATABASE ----------------
conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    course TEXT,
    email TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")
conn.commit()

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("Student Management System")
root.geometry("1100x720")
root.minsize(950, 620)
root.configure(bg="#eef2f7")

login_window = None
current_username = ""

# ---------------- DASHBOARD LAYOUT ----------------
sidebar = tk.Frame(root, bg="#172554", width=190)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(
    sidebar,
    text="STUDENT\nMANAGER",
    font=("Arial", 18, "bold"),
    fg="white",
    bg="#172554",
    justify="center"
).pack(pady=(24, 25))

main_area = tk.Frame(root, bg="#eef2f7")
main_area.pack(side="left", fill="both", expand=True)

header_frame = tk.Frame(main_area, bg="#eef2f7")
header_frame.pack(fill="x", padx=22, pady=(18, 8))

title = tk.Label(
    header_frame,
    text="STUDENT MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#eef2f7",
    fg="#1e293b"
)
title.pack()

welcome_label = tk.Label(
    header_frame,
    text="Welcome!",
    font=("Arial", 11, "bold"),
    bg="#eef2f7",
    fg="#2563eb"
)
welcome_label.pack(pady=(5, 0))

# ---------------- STUDENT INPUTS ----------------
input_frame = tk.Frame(main_area, bg="white", padx=18, pady=12)
input_frame.pack(pady=8)

tk.Label(input_frame, text="Student Name", bg="white").grid(
    row=0, column=0, padx=10, pady=7, sticky="e"
)
name_entry = tk.Entry(input_frame, width=27, font=("Arial", 10))
name_entry.grid(row=0, column=1, padx=10, pady=7)

tk.Label(input_frame, text="Age", bg="white").grid(
    row=1, column=0, padx=10, pady=7, sticky="e"
)
age_entry = tk.Entry(input_frame, width=27, font=("Arial", 10))
age_entry.grid(row=1, column=1, padx=10, pady=7)

tk.Label(input_frame, text="Course", bg="white").grid(
    row=2, column=0, padx=10, pady=7, sticky="e"
)
course_entry = tk.Entry(input_frame, width=27, font=("Arial", 10))
course_entry.grid(row=2, column=1, padx=10, pady=7)

tk.Label(input_frame, text="Email", bg="white").grid(
    row=3, column=0, padx=10, pady=7, sticky="e"
)
email_entry = tk.Entry(input_frame, width=27, font=("Arial", 10))
email_entry.grid(row=3, column=1, padx=10, pady=7)

# ---------------- FUNCTIONS ----------------
def clear_fields():
    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)
    course_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)


def refresh_statistics():
    cursor.execute("SELECT COUNT(*) FROM students")
    count_label.config(text=str(cursor.fetchone()[0]))

    cursor.execute("SELECT COUNT(DISTINCT course) FROM students")
    course_count_label.config(text=str(cursor.fetchone()[0]))

    cursor.execute("SELECT name FROM students ORDER BY id DESC LIMIT 1")
    latest = cursor.fetchone()
    latest_student_label.config(text=latest[0] if latest else "None")


def view_students():
    for item in table.get_children():
        table.delete(item)

    cursor.execute("SELECT * FROM students ORDER BY id")
    for student in cursor.fetchall():
        table.insert("", tk.END, values=student)

    refresh_statistics()


def add_student():
    name = name_entry.get().strip()
    age_text = age_entry.get().strip()
    course = course_entry.get().strip()
    email = email_entry.get().strip()

    if not name or not age_text or not course or not email:
        messagebox.showwarning("Missing Details", "Please fill all fields.")
        return

    if not name.replace(" ", "").isalpha():
        messagebox.showerror("Invalid Name", "Name should contain only letters and spaces.")
        return

    if "@" not in email or "." not in email.split("@")[-1]:
        messagebox.showerror("Invalid Email", "Please enter a valid email address.")
        return

    try:
        age = int(age_text)
        if age <= 0 or age > 120:
            raise ValueError
    except ValueError:
        messagebox.showerror("Invalid Age", "Please enter an age between 1 and 120.")
        return

    cursor.execute(
        "INSERT INTO students (name, age, course, email) VALUES (?, ?, ?, ?)",
        (name, age, course, email)
    )
    conn.commit()
    view_students()
    clear_fields()
    messagebox.showinfo("Success", "Student added successfully.")


def select_student(event=None):
    selected = table.selection()
    if not selected:
        return

    values = table.item(selected[0], "values")
    clear_fields()
    name_entry.insert(0, values[1])
    age_entry.insert(0, values[2])
    course_entry.insert(0, values[3])
    email_entry.insert(0, values[4])


def update_student():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Select Student", "Select a student from the table first.")
        return

    student_id = table.item(selected[0], "values")[0]
    name = name_entry.get().strip()
    age_text = age_entry.get().strip()
    course = course_entry.get().strip()
    email = email_entry.get().strip()

    if not name or not age_text or not course or not email:
        messagebox.showwarning("Missing Details", "Select a student and fill all fields.")
        return

    if not name.replace(" ", "").isalpha():
        messagebox.showerror("Invalid Name", "Name should contain only letters and spaces.")
        return

    if "@" not in email or "." not in email.split("@")[-1]:
        messagebox.showerror("Invalid Email", "Please enter a valid email address.")
        return

    try:
        age = int(age_text)
        if age <= 0 or age > 120:
            raise ValueError
    except ValueError:
        messagebox.showerror("Invalid Age", "Please enter an age between 1 and 120.")
        return

    cursor.execute("""
        UPDATE students
        SET name=?, age=?, course=?, email=?
        WHERE id=?
    """, (name, age, course, email, student_id))
    conn.commit()
    view_students()
    clear_fields()
    messagebox.showinfo("Success", "Student updated successfully.")


def delete_student():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Select Student", "Select a student from the table first.")
        return

    student_id = table.item(selected[0], "values")[0]
    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this student?"
    )

    if confirm:
        cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
        conn.commit()
        view_students()
        clear_fields()
        messagebox.showinfo("Success", "Student deleted successfully.")


def search_student():
    student_id = search_entry.get().strip()
    if not student_id.isdigit():
        messagebox.showwarning("Invalid ID", "Enter a valid numeric Student ID.")
        return

    for item in table.get_children():
        table.delete(item)

    cursor.execute("SELECT * FROM students WHERE id=?", (int(student_id),))
    student = cursor.fetchone()

    if student:
        table.insert("", tk.END, values=student)
    else:
        messagebox.showinfo("Not Found", "Student not found.")

    refresh_statistics()


def export_students():
    cursor.execute("SELECT * FROM students ORDER BY id")
    records = cursor.fetchall()

    if not records:
        messagebox.showwarning("No Data", "There are no students to export.")
        return

    with open("students_export.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Name", "Age", "Course", "Email"])
        writer.writerows(records)

    messagebox.showinfo(
        "Export Complete",
        "Student records exported to students_export.csv."
    )


def show_all_students():
    search_entry.delete(0, tk.END)
    view_students()


# ---------------- DASHBOARD BUTTONS ----------------
def sidebar_button(text, command):
    button = tk.Button(
        sidebar,
        text=text,
        font=("Arial", 10, "bold"),
        bg="#1e3a8a",
        fg="white",
        activebackground="#3b82f6",
        activeforeground="white",
        relief="flat",
        bd=0,
        width=19,
        pady=8,
        cursor="hand2",
        command=command
    )
    button.pack(padx=8, pady=4, fill="x")
    return button


# ---------------- ACTION BUTTONS ----------------
action_frame = tk.Frame(main_area, bg="#eef2f7")
action_frame.pack(pady=7)

def action_button(text, command, column):
    tk.Button(
        action_frame,
        text=text,
        width=14,
        font=("Arial", 9, "bold"),
        bg="#dbeafe",
        fg="#1e3a8a",
        activebackground="#bfdbfe",
        relief="flat",
        cursor="hand2",
        command=command
    ).grid(row=0, column=column, padx=4, pady=3)


action_button("Add Student", add_student, 0)
action_button("Update Student", update_student, 1)
action_button("Delete Student", delete_student, 2)
action_button("View Students", show_all_students, 3)
action_button("Clear Fields", clear_fields, 4)

# ---------------- SEARCH ----------------
search_frame = tk.Frame(main_area, bg="#eef2f7")
search_frame.pack(pady=6)

tk.Label(
    search_frame,
    text="Search by Student ID:",
    bg="#eef2f7",
    font=("Arial", 9, "bold")
).pack(side="left", padx=5)

search_entry = tk.Entry(search_frame, width=15, font=("Arial", 10))
search_entry.pack(side="left", padx=5, ipady=3)

tk.Button(
    search_frame,
    text="Search",
    bg="#2563eb",
    fg="white",
    relief="flat",
    padx=12,
    cursor="hand2",
    command=search_student
).pack(side="left", padx=4)

tk.Button(
    search_frame,
    text="Show All",
    bg="#e2e8f0",
    fg="#1e293b",
    relief="flat",
    padx=12,
    cursor="hand2",
    command=show_all_students
).pack(side="left", padx=4)

# ---------------- TABLE ----------------
table_frame = tk.Frame(main_area, bg="#eef2f7")
table_frame.pack(fill="both", expand=True, padx=18, pady=(8, 10))

columns = ("ID", "Name", "Age", "Course", "Email")
style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background="white",
    foreground="#1e293b",
    rowheight=29,
    font=("Arial", 9),
    fieldbackground="white"
)
style.configure(
    "Treeview.Heading",
    background="#2563eb",
    foreground="white",
    font=("Arial", 10, "bold"),
    padding=7
)
style.map(
    "Treeview",
    background=[("selected", "#bfdbfe")],
    foreground=[("selected", "#1e293b")]
)

table = ttk.Treeview(table_frame, columns=columns, show="headings")
for column in columns:
    table.heading(column, text=column)
    table.column(column, width=130, minwidth=90, anchor="w")

scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
table.configure(yscrollcommand=scrollbar.set)
table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")
table.bind("<<TreeviewSelect>>", select_student)

# ---------------- STATISTICS ----------------
stats_frame = tk.Frame(main_area, bg="#eef2f7")
stats_frame.pack(pady=(0, 12))

def make_stat_card(parent, heading, value, color, column):
    card = tk.Frame(parent, bg="white", padx=18, pady=8)
    card.grid(row=0, column=column, padx=7)

    tk.Label(
        card,
        text=heading,
        font=("Arial", 9, "bold"),
        bg="white",
        fg="#64748b"
    ).pack()

    value_label = tk.Label(
        card,
        text=value,
        font=("Arial", 18, "bold"),
        bg="white",
        fg=color
    )
    value_label.pack(pady=(3, 0))
    return value_label


count_label = make_stat_card(stats_frame, "TOTAL STUDENTS", "0", "#2563eb", 0)
course_count_label = make_stat_card(stats_frame, "TOTAL COURSES", "0", "#16a34a", 1)
latest_student_label = make_stat_card(stats_frame, "LATEST STUDENT", "None", "#9333ea", 2)

# Sidebar menu buttons
sidebar_button("Dashboard", show_all_students)
sidebar_button("Add Student", lambda: name_entry.focus_set())
sidebar_button("View Students", show_all_students)
sidebar_button("Update Student", update_student)
sidebar_button("Delete Student", delete_student)
sidebar_button("Clear Fields", clear_fields)
sidebar_button("Search Student", lambda: search_entry.focus_set())
sidebar_button("Export Students", export_students)

# Logout is added after its function is defined below.

# ---------------- LOGIN / REGISTRATION ----------------
def password_hash(password):
    # Simple hash for this learning project; production apps should use salted,
    # slow password hashing such as Argon2 or bcrypt.
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def login_user(username, password):
    username = username.strip()

    if not username or not password:
        messagebox.showwarning("Missing Details", "Enter username and password.", parent=login_window)
        return

    cursor.execute("SELECT password FROM users WHERE username=?", (username,))
    result = cursor.fetchone()

    if result and password_hash(password) == result[0]:
        global current_username
        current_username = username
        welcome_label.config(text=f"Welcome, {current_username}!")
        login_window.destroy()
        root.deiconify()
        root.lift()
    elif result:
        messagebox.showerror("Login Failed", "Incorrect password.", parent=login_window)
    else:
        messagebox.showerror("Login Failed", "Username not found. Please create an account.", parent=login_window)


def register_user():
    register_window = tk.Toplevel(login_window)
    register_window.title("Create New Account")
    register_window.geometry("380x390")
    register_window.configure(bg="#f8fafc")
    register_window.resizable(False, False)
    register_window.transient(login_window)
    register_window.grab_set()

    tk.Label(
        register_window,
        text="CREATE ACCOUNT",
        font=("Arial", 19, "bold"),
        bg="#f8fafc",
        fg="#172554"
    ).pack(pady=(24, 18))

    tk.Label(register_window, text="Username", bg="#f8fafc", font=("Arial", 10, "bold")).pack()
    new_username = tk.Entry(register_window, font=("Arial", 11), width=28)
    new_username.pack(pady=(5, 12), ipady=5)

    tk.Label(register_window, text="Password", bg="#f8fafc", font=("Arial", 10, "bold")).pack()
    new_password = tk.Entry(register_window, font=("Arial", 11), width=28, show="*")
    new_password.pack(pady=(5, 12), ipady=5)

    tk.Label(register_window, text="Confirm Password", bg="#f8fafc", font=("Arial", 10, "bold")).pack()
    confirm_password = tk.Entry(register_window, font=("Arial", 11), width=28, show="*")
    confirm_password.pack(pady=(5, 14), ipady=5)

    def create_account():
        username = new_username.get().strip()
        password = new_password.get()
        confirm = confirm_password.get()

        if not username or not password or not confirm:
            messagebox.showwarning("Missing Details", "Please fill all fields.", parent=register_window)
            return

        if len(password) < 6:
            messagebox.showwarning("Weak Password", "Password must be at least 6 characters.", parent=register_window)
            return

        if password != confirm:
            messagebox.showerror("Password Mismatch", "Passwords do not match.", parent=register_window)
            return

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password_hash(password))
            )
            conn.commit()
            messagebox.showinfo("Success", "Account created. You can now log in.", parent=register_window)
            register_window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Username Exists", "This username is already registered.", parent=register_window)

    tk.Button(
        register_window,
        text="CREATE ACCOUNT",
        font=("Arial", 10, "bold"),
        bg="#2563eb",
        fg="white",
        activebackground="#1d4ed8",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=18,
        pady=9,
        command=create_account
    ).pack(pady=8)


def open_login():
    global login_window

    login_window = tk.Toplevel(root)
    login_window.title("Student Manager - Login")
    login_window.geometry("460x570")
    login_window.configure(bg="#172554")
    login_window.resizable(False, False)
    login_window.protocol("WM_DELETE_WINDOW", close_app)

    card = tk.Frame(login_window, bg="white")
    card.place(relx=0.5, rely=0.5, anchor="center", width=370, height=500)

    tk.Label(
        card,
        text="STUDENT MANAGER",
        font=("Arial", 22, "bold"),
        bg="white",
        fg="#172554"
    ).pack(pady=(28, 4))

    tk.Label(
        card,
        text="Smart Student Management System",
        font=("Arial", 10),
        bg="white",
        fg="#64748b"
    ).pack(pady=(0, 18))

    tk.Label(card, text="Username", font=("Arial", 10, "bold"), bg="white").pack(anchor="w", padx=38)
    username_entry = tk.Entry(card, font=("Arial", 12), width=28)
    username_entry.pack(pady=(5, 14), ipady=6)

    tk.Label(card, text="Password", font=("Arial", 10, "bold"), bg="white").pack(anchor="w", padx=38)
    password_entry = tk.Entry(card, font=("Arial", 12), width=28, show="*")
    password_entry.pack(pady=(5, 3), ipady=6)

    def toggle_password():
        if password_entry.cget("show") == "*":
            password_entry.config(show="")
            show_button.config(text="Hide")
        else:
            password_entry.config(show="*")
            show_button.config(text="Show")

    show_button = tk.Button(
        card,
        text="Show",
        font=("Arial", 9),
        bg="white",
        fg="#2563eb",
        bd=0,
        cursor="hand2",
        command=toggle_password
    )
    show_button.pack(anchor="e", padx=38)

    tk.Button(
        card,
        text="LOGIN",
        font=("Arial", 11, "bold"),
        bg="#2563eb",
        fg="white",
        activebackground="#1d4ed8",
        activeforeground="white",
        width=25,
        pady=9,
        relief="flat",
        cursor="hand2",
        command=lambda: login_user(username_entry.get(), password_entry.get())
    ).pack(pady=(18, 10))

    tk.Button(
        card,
        text="Create New Account",
        font=("Arial", 10, "bold"),
        bg="white",
        fg="#2563eb",
        bd=0,
        cursor="hand2",
        command=register_user
    ).pack(pady=4)

    tk.Label(
        card,
        text="DESIGNED & DEVELOPED BY",
        font=("Arial", 9),
        bg="white",
        fg="#64748b"
    ).pack(pady=(25, 2))

    tk.Label(
        card,
        text="PREM JADHAV",
        font=("Arial", 14, "bold"),
        bg="white",
        fg="#172554"
    ).pack()

    tk.Label(
        card,
        text="BCA Student | Python Developer",
        font=("Arial", 9),
        bg="white",
        fg="#64748b"
    ).pack(pady=3)

    username_entry.focus_set()


def logout():
    if messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=root):
        root.withdraw()
        open_login()


sidebar_button("Logout", logout)

# ---------------- CLOSE APP ----------------
def close_app():
    try:
        conn.close()
    except sqlite3.Error:
        pass
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_app)

# Load existing student records and show login first.
view_students()
root.withdraw()
open_login()
root.mainloop()
