import tkinter as tk #library
from ttkbootstrap import Style  # pack & class For modern themes/styles
from tkinter import ttk # Modern themed widgets    
from tkinter import messagebox  # module For pop-up messages

# Set admin credentials
ADMIN_USERNAME = "sai"
ADMIN_PASSWORD = "sai@23"

def admin_login(root):
    # Mutable variables for tracking login state
    login_success = [False]
    login_attempts = [0]
    max_attempts = 3
    password_visible = [False]  # Whether the password is shown or hidden

    # Toggle password visibility when "Show/Hide" button is clicked
    def toggle_password():
        password_visible[0] = not password_visible[0]  # Flip visibility
        entry_password.config(show="" if password_visible[0] else "*")
        toggle_btn.config(text="Hide" if password_visible[0] else "Show")

    # Check credentials and handle login logic
    def attempt_login():
        username = entry_username.get().strip()
        password = entry_password.get().strip()

        if not username or not password:
            messagebox.showwarning("Missaiing Info", "Please enter both username and password.")
            return

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            login_success[0] = True
            messagebox.showinfo("Login Success", f"Welcome, {username}!")
            login_window.destroy()
        else:
            login_attempts[0] += 1
            attempts_left = max_attempts - login_attempts[0]

            if login_attempts[0] >= max_attempts:
                messagebox.showerror("Access Denied", "Too many failed attempts. Try again later.")
                login_window.destroy()
            else:
                messagebox.showerror("Login Failed", f"Invalid credentials. {attempts_left} attempt(s) left.")

    # Create the login pop-up window
    style = Style("minty")  # Choose a nice visual theme
    login_window = tk.Toplevel(root)  # Child window for login
    login_window.title("Admin Login")
    login_window.geometry("2000x1000")  # Smaller, realistic size
    login_window.resizable(True, True)

    # Customize background color using ttkbootstrap styles
    style.configure("LoginFrame.TFrame", background="#dcf5e9")

    # Centered frame for login widgets
    frame = tk.Frame(login_window)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    # Title
    ttk.Label(frame, text="Admin Login", font=("Segoe UI", 18, "bold")).pack(pady=(0, 15))

    # Username input
    ttk.Label(frame, text="Username:").pack()
    entry_username = ttk.Entry(frame, width=30)
    entry_username.pack(pady=5)

    # Password input
    ttk.Label(frame, text="Password:").pack()
    entry_password = ttk.Entry(frame, width=30, show="*")
    entry_password.pack(pady=5)

    # Show/Hide password button
    toggle_btn = ttk.Button(frame, text="Show", width=10, bootstyle="secondary", command=toggle_password)
    toggle_btn.pack(pady=2)

    # Login button
    ttk.Button(frame, text="Login", width=20, bootstyle="success", command=attempt_login).pack(pady=15)

    # Make this window modal (blocks interaction with main window)
    login_window.grab_set()
    root.wait_window(login_window)

    return login_success[0]  # Return whether login succeeded
