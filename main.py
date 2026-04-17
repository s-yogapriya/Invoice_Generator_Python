import tkinter as tk
from ttkbootstrap import Style
from tkinter import ttk
from tkinter import messagebox
from services import services
from database import connect_db
from fpdf import FPDF # fpdf library and main class
from datetime import datetime #built in python module
from pdf_generator import generate_pdf
import adminsignup
import re

def run_gui(root):
    conn = connect_db()
    cursor = conn.cursor()

    style = Style("minty")
    root.title("Invoice Generator")
    root.geometry("2000x1000")
    root.resizable(True, True)

    content = tk.Frame(root, width=400)
    content.pack(pady=20)

    ttk.Label(content, text="Client Name", font=("Segoe UI", 11)).pack(pady=(10, 0))
    entry_name = ttk.Entry(content, width=30)
    entry_name.pack(pady=5)

    ttk.Label(content, text="Phone Number", font=("Segoe UI", 11)).pack()
    entry_phone = ttk.Entry(content, width=30)
    entry_phone.pack(pady=5)

    # Scrollable frame setup
    container = tk.Frame(root)
    canvas = tk.Canvas(container, width=700, height=400)
    scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    # Packing the scrollable area
    container.pack()
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    ttk.Label(scrollable_frame, text="Select the required web Services", font=("Segoe UI", 11, "bold")).pack(pady=(10, 20))

    selected_services = {}
    detail_labels = {}

    def toggle_details(service_name, detail_label, var):
        if var.get():
            info = services[service_name]
            detail_label.config(text=f"Price: ₹{info['price']}\n{info['description']}")
        else:
            detail_label.config(text="")

    for name in services:
        var = tk.BooleanVar()

        chk = ttk.Checkbutton(scrollable_frame, text=name, variable=var,
                      command=lambda n=name, v=var: toggle_details(n, detail_labels[n], v))
        chk.pack(anchor="w", padx=20, pady=2)

        lbl = ttk.Label(scrollable_frame, text="", wraplength=500, justify="left")
        lbl.pack(anchor="w", padx=40)
        selected_services[name] = var
        detail_labels[name] = lbl
   

    class InvoicePDF(FPDF):
        def header(self):
            try:
                self.image("logo.png", 10, 8, 33)
            except RuntimeError:
                pass
            self.set_font("Arial", "B", 14)
            self.cell(0, 10, "WEB SERVICE AGENCIES", ln=True, align="C")
            self.set_font("Arial", "B", 12)
            self.set_text_color(33, 66, 133)
            self.cell(0, 10, "INVOICE", ln=True, align="C")
            self.ln(5)

        def footer(self):
            self.set_y(-30)
            self.set_font("Arial", "I", 8)
            self.set_text_color(100)
            self.multi_cell(0, 5, "Terms & Conditions:\nPayment due within 15 days. Late payments may incur a 5% fee.")
            self.set_y(-10)
            #self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def generate_invoice():
        name = entry_name.get().strip()
        phone = entry_phone.get().strip()
        chosen = [(service, services[service]['price']) for service in services if selected_services[service].get()]


        if not name or not phone:  
            messagebox.showwarning("Missing Info", "Please fill in the client name and phone number.")
            return
        if not re.fullmatch(r"\d{10}", phone):
            messagebox.showerror("Invalid phone number","phone number must contain exactly 10 digits.")
            return

        if not chosen:
            messagebox.showwarning("No Service Selected", "Please select at least one service.")
            return

        total = sum(price for _,price in chosen)

        try:
            cursor.execute("INSERT INTO customers (name, phone) VALUES (?, ?)", (name, phone))
            customer_id = cursor.lastrowid

            cursor.execute("INSERT INTO invoices (customer_id, total) VALUES (?, ?)", (customer_id, total))
            invoice_id = cursor.lastrowid
            for service, price in chosen:
                cursor.execute(
                    "INSERT INTO invoice_items (invoice_id, product_id, price) VALUES (?, ?, ?)",
                    (invoice_id, 1, price)
                )

            conn.commit()

            # Generate and Save PDF
            pdf = InvoicePDF()
            pdf.add_page()
            pdf.set_font("Arial", "", 11)
            pdf.set_text_color(0)
            pdf.cell(0, 10, f"Invoice #: INV-{invoice_id}", ln=True)
            pdf.cell(0, 10, f"Issue Date: {datetime.now().strftime('%B %d, %Y')}", ln=True)
            pdf.ln(5)
            pdf.cell(0, 10, f"Bill To: {name} | {phone}", ln=True)
            pdf.ln(10)

            pdf.set_fill_color(33, 66, 133)
            pdf.set_text_color(255)
            pdf.set_font("Arial", "B", 11)
            pdf.cell(80, 10, "Item Description", border=1, fill=True)
            pdf.cell(30, 10, "Price", border=1, fill=True)
            pdf.cell(30, 10, "Qty", border=1, fill=True)
            pdf.cell(30, 10, "Total", border=1, ln=True, fill=True)

            pdf.set_font("Arial", "", 10)
            pdf.set_text_color(0)

            fill = False
            for service, price in chosen:
                pdf.set_fill_color(240, 240, 240) if fill else pdf.set_fill_color(255, 255, 255)
                pdf.cell(80, 10, service, border=1, fill=True)
                pdf.cell(30, 10, f"₹{price:.2f}", border=1, fill=True)
                pdf.cell(30, 10, "1", border=1, fill=True)
                pdf.cell(30, 10, f"₹{price:.2f}", border=1, ln=True, fill=True)
                fill = not fill

            pdf.set_font("Arial", "B", 11)
            pdf.cell(140, 10, "Total Amount", border=1)
            pdf.cell(30, 10, f"₹{total:.2f}", border=1, ln=True)

            # Call external PDF generator (optional)
            generate_pdf(invoice_id, name, phone, chosen, total)

            messagebox.showinfo("Success", f"Invoice #{invoice_id} generated!")

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Database Error", str(e))

    ttk.Button(root, text="Generate Invoice", bootstyle="primary", command=generate_invoice).pack(pady=30)

    root.mainloop()

# --- Main App Entry ---
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # Hide root until login completes

    if adminsignup.admin_login(root):
        root.deiconify()
        run_gui(root)
    else:
        root.destroy()


