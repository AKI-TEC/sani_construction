from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "pdf" / "sani-construction-user-guide.pdf"
SHOT = ROOT / "docs" / "screenshots"

NAVY = colors.HexColor("#102a43")
BLUE = colors.HexColor("#1d5f91")
LIGHT_BLUE = colors.HexColor("#eaf3fb")
TEXT = colors.HexColor("#243b53")
MUTED = colors.HexColor("#52606d")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=28, leading=34, textColor=colors.white, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontName="Helvetica", fontSize=13, leading=18, textColor=colors.HexColor("#d9eaf7"), alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=19, leading=24, textColor=NAVY, spaceBefore=10, spaceAfter=9))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=BLUE, spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.5, leading=14, textColor=TEXT, spaceAfter=6))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontName="Helvetica", fontSize=8, leading=11, textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="Caption", parent=styles["BodyText"], fontName="Helvetica-Oblique", fontSize=8, leading=10, textColor=MUTED, alignment=TA_CENTER, spaceBefore=4, spaceAfter=10))
styles.add(ParagraphStyle(name="Bulletx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.5, leading=13, leftIndent=14, firstLineIndent=-8, textColor=TEXT, spaceAfter=3))


def p(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def bullets(items):
    return [p(f"- {item}", "Bulletx") for item in items]


def screenshot(filename, caption, max_width=6.7 * inch, max_height=7.0 * inch):
    path = SHOT / filename
    image = Image(str(path))
    scale = min(max_width / image.imageWidth, max_height / image.imageHeight)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    image.hAlign = "CENTER"
    return [image, p(caption, "Caption")]


def page_header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setFillColor(NAVY)
        canvas.rect(0, height - 0.38 * inch, width, 0.38 * inch, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(0.55 * inch, height - 0.25 * inch, "SANI CONSTRUCTION - USER GUIDE")
    canvas.setStrokeColor(colors.HexColor("#d9e2ec"))
    canvas.line(0.55 * inch, 0.48 * inch, width - 0.55 * inch, 0.48 * inch)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(0.55 * inch, 0.29 * inch, "Sani Construction business management application")
    canvas.drawRightString(width - 0.55 * inch, 0.29 * inch, f"Page {doc.page}")
    canvas.restoreState()


story = []

cover_data = [[p("SANI CONSTRUCTION", "CoverTitle")], [p("Application User Guide", "CoverSub")], [Spacer(1, 0.22 * inch)], [p("Quotations, invoices, expenses, labour, attendance, projects, GST, accounting, and company settings", "CoverSub")]]
cover = Table(cover_data, colWidths=[6.9 * inch], rowHeights=[1.1 * inch, 0.35 * inch, 0.3 * inch, 0.7 * inch])
cover.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), NAVY),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("BOX", (0, 0), (-1, -1), 1, BLUE),
    ("LEFTPADDING", (0, 0), (-1, -1), 18),
    ("RIGHTPADDING", (0, 0), (-1, -1), 18),
]))
story += [Spacer(1, 1.2 * inch), cover, Spacer(1, 0.35 * inch), p("Full documentation with current application screenshots", "Smallx"), PageBreak()]

story += [p("Contents", "H1x")]
story += bullets([
    "1. Signing in and navigation",
    "2. Dashboard modules",
    "3. Creating quotations",
    "4. Quotation and invoice documents",
    "5. Company settings",
    "6. Dark mode and responsive use",
    "7. Local development and maintenance",
])
story += [Spacer(1, 10), p("This guide describes the current Sani Construction application behavior and the fields available in the current build.", "Bodyx"), PageBreak()]

story += [p("1. Signing in and navigation", "H1x"), p("Open http://127.0.0.1:5000 and sign in with your username or email and password. The main application is protected behind authentication. The bottom navigation provides quick access to Home, History, Add Expense, Projects, alerts, and sign out.", "Bodyx")]
story += screenshot("dashboard.png", "Figure 1 - Application dashboard")

story += [p("2. Dashboard modules", "H1x"), p("The dashboard is the starting point for the business workflow. Each module opens a focused area of the application:", "Bodyx")]
story += bullets([
    "Expense: record and review business expenses.",
    "Labour: manage team members and wage information.",
    "Attendance: record work time by day or date range.",
    "Sales: create quotations, review documents, and issue invoices.",
    "Purchase: record supplier bills and GST input.",
    "GST: review returns, ledgers, and exports.",
    "Projects: manage project delivery and status.",
    "Accounting: review financial control information.",
    "Settings: maintain company, tax, bank, document, and branding details.",
])
story += [PageBreak(), p("3. Creating quotations", "H1x"), p("Open Sales and choose Create quotation. The quotation form is organized into sales type, customer and document details, items, pricing, and Work details.", "Bodyx"), p("Sales type", "H2x")]
story += bullets([
    "GST Sales shows GST rate, HSN/SAC, line HSN/SAC, and the GST summary.",
    "Customer GSTIN is visible and mandatory for GST Sales.",
    "Simple Sales hides GST-specific fields and does not require customer GSTIN.",
    "The selected sales type controls the tax calculation used when saving the quotation.",
])
story += [p("Customer and document fields", "H2x")]
story += bullets([
    "Customer name, quotation date, email, phone, and valid-until date.",
    "Customer GSTIN / UIN and HSN/SAC code.",
    "Waybill No.",
    "Mode/Terms of Payment.",
    "Buyer's Order No. and Dated.",
    "Terms of Delivery.",
])
story += screenshot("quotation-form.png", "Figure 2 - Quotation form in light mode")

story += [p("Adding items and pricing", "H2x")]
story += bullets([
    "Enter an item or service description, quantity, unit, and unit price.",
    "Use Add item for additional rows.",
    "Use the item suggestion list to select saved catalog items when available.",
    "Choose a percentage discount or a fixed discount amount.",
    "The summary calculates gross subtotal, discount, taxable value, GST, and grand total.",
])
story += [p("Work Details", "H2x"), p("Use Work details for the job scope, site information, or service notes. The text is printed in the Work Details area of the quotation or invoice.", "Bodyx"), PageBreak()]

story += [p("4. Quotation and invoice documents", "H1x"), p("Saved quotations preserve the customer, tax, item, payment, delivery, buyer-order, waybill, and Work Details information. When a quotation is converted to an invoice, those values are carried into the document view.", "Bodyx")]
story += bullets([
    "The document title is Job Bill / GST Invoice for the current invoice layout.",
    "The company header uses the configured company name, description, logo, address, contact details, and GSTIN.",
    "Mode/Terms of Payment and Terms of Delivery are separate fields.",
    "Buyer order number and date are shown in their own document cells.",
    "The document includes particulars, HSN/SAC, quantity, unit, rate, amount, tax summary, and amount in words.",
    "Use Print / Save PDF to create a printable copy.",
])
story += [p("Important field behavior", "H2x"), p("Payment terms and delivery terms are stored independently. Changing one does not overwrite the other. Older records created before the separate delivery field was introduced may show an empty delivery value until updated.", "Bodyx"), PageBreak()]

story += [p("5. Company settings", "H1x"), p("Settings is the central source for the company information printed across the application and documents. Administrators unlock settings with their password before editing.", "Bodyx")]
story += bullets([
    "Company Information: company name, legal name, business type, logo, website, and description.",
    "Address and Contact: address, city, state, PIN, phone, alternate phone, and email.",
    "Country and Currency: country, language, timezone, date format, currency, and default payment method.",
    "Tax and GST Configuration: GST registration, GSTIN, PAN, registration type, and default tax rates.",
    "Bank Accounts: company bank details used for document presentation.",
    "Quotation and Invoices: numbering, validity, and document defaults.",
    "Branding: logo, document colors, and footer configuration.",
])
story += screenshot("settings.png", "Figure 3 - Company settings")

story += [PageBreak(), p("6. Dark mode and responsive use", "H1x"), p("Use the theme button in the top-right corner to switch between light and dark mode. Dark mode includes dedicated colors for forms, item dropdowns, autocomplete suggestions, buttons, borders, and summary panels.", "Bodyx")]
story += screenshot("quotation-form-dark.png", "Figure 4 - Quotation form in dark mode")
story += [p("Responsive behavior", "H2x")]
story += bullets([
    "Forms stack vertically on smaller screens.",
    "Quotation item rows reflow for mobile widths.",
    "Navigation remains available at the bottom of the screen.",
    "Long documents and lists can be scrolled without shrinking text below readable sizes.",
])

story += [PageBreak(), p("7. Local development and maintenance", "H1x"), p("Configure DATABASE_URL and SECRET_KEY in .env, then apply the database migrations before starting the application.", "Bodyx")]
code = Table([[p("flask --app run.py db upgrade", "Smallx")], [p("flask --app run.py run --debug", "Smallx")]], colWidths=[6.8 * inch])
code.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3f7fa")), ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#bcccdc")), ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
story += [code, Spacer(1, 8), p("Open http://127.0.0.1:5000 in a browser. For deployment, use a production WSGI server, HTTPS, secure environment variables, and flask db upgrade rather than init-db.", "Bodyx"), p("Support checklist", "H2x")]
story += bullets([
    "Run database migrations after deploying schema changes.",
    "Keep DATABASE_URL and SECRET_KEY out of source control.",
    "Verify company settings before printing customer documents.",
    "Use GST Sales only when a valid customer GSTIN is available.",
    "Review payment and delivery terms independently before issuing an invoice.",
])

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=0.55 * inch, leftMargin=0.55 * inch, topMargin=0.62 * inch, bottomMargin=0.62 * inch, title="Sani Construction User Guide", author="Sani Construction")
doc.build(story, onFirstPage=page_header_footer, onLaterPages=page_header_footer)
print(OUT)
