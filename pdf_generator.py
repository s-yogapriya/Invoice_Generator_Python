def generate_pdf(invoice_id, name, phone, selected_items, total):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.pdfgen import canvas
    from datetime import datetime
    import webbrowser
    import os #module for images use

    filename = f"invoice_{invoice_id}.pdf"
    width, height = A4
    margin = 50

    bg_path = "headfootA4.png"
    logo_path = "logo.png"

    c = canvas.Canvas(filename, pagesize=A4)

    # --- Background Image ---
    if os.path.exists(bg_path):
        c.drawImage(bg_path, 0, 0, width=width, height=height)

    # --- Logo ---
    if os.path.exists(logo_path):
        c.drawImage(logo_path, margin, height - 120, width=80, height=80)

    # --- Company Info (Top Right) ---
    c.setFont("Helvetica-Bold", 16)
    c.drawRightString(width - margin, height - 50, "WEB SERVICE AGENCY")
    c.setFont("Helvetica", 10)
    c.drawRightString(width - margin, height - 70, "Landmark: 17, Anna Nagar, Coimbatore")
    c.drawRightString(width - margin, height - 85, "Phone: +91-9876543210")
    c.drawRightString(width - margin, height - 100, "Email: info@webservices.com")

    # --- Invoice & Client Info (Below Logo) ---
    y = height - 150
    c.setFont("Helvetica", 10)
    c.drawString(margin, y, f"Invoice ID: INV-{invoice_id}")
    y -= 15
    c.drawString(margin, y, f"Date: {datetime.today().strftime('%Y-%m-%d')}")
    y -= 15
    c.drawString(margin, y, f"Client Name: {name}")
    y -= 15
    c.drawString(margin, y, f"Phone: {phone}")

    # --- Services Table ---
    y -= 30  # space before table
    data = [["Service", "Price (INR)"]] + \
           [[item, f"Rs.{price:,}"] for item, price in selected_items] + \
           [["", ""], ["Total", f"Rs.{total:,}"]]

    table = Table(data, colWidths=[300, 150])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4B0082")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.whitesmoke, colors.lightgrey]),
    ]))

    table.wrapOn(c, width, height)
    table.drawOn(c, margin, y - (18 * len(data)))

    # --- Footer ---
    footer_y = 80
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(margin, footer_y + 28, "Terms & Conditions:")
    c.drawString(margin + 15, footer_y + 14, "• Payment due within 15 days.")
    c.drawString(margin + 15, footer_y, "• Late payments may incur a 5% fee.")

    # Thank You Message - Centered
    thank_you_text = "Thank you for choosing us!"
    text_width = c.stringWidth(thank_you_text, "Helvetica-Oblique", 9)
    c.drawString((width - text_width) / 2, footer_y - 15, thank_you_text)

    c.showPage()
    c.save()
    webbrowser.open_new(filename)
