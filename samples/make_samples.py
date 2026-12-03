"""Regenerate the made-up sample files in this folder (dev only: needs reportlab and Pillow)."""
import random
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
OUT = os.path.dirname(os.path.abspath(__file__)) + "/"
ss = getSampleStyleSheet()
small = ParagraphStyle("s", parent=ss["Normal"], fontSize=9, leading=12)

# ---------- invoice PDF (2 pages: invoice + terms)
doc = SimpleDocTemplate(OUT + "invoice_northwind_design.pdf", pagesize=letter,
                        leftMargin=0.8*inch, rightMargin=0.8*inch, topMargin=0.7*inch)
story = [Paragraph("<b>Northwind Design Studio</b>", ss["Title"]),
         Paragraph("128 Harbour Street, Toronto, ON M5J 2L2 · billing@northwind.example", small),
         Spacer(1, 14),
         Paragraph("<b>INVOICE</b> #NW-2026-0417", ss["Heading2"]),
         Paragraph("Issue date: 2026-04-17 &nbsp;&nbsp; Due date: 2026-05-17 (Net 30)", ss["Normal"]),
         Paragraph("Bill to: Maple Leaf Coffee Co., 55 Queen St W, Toronto, ON", ss["Normal"]),
         Paragraph("Sample document with made-up data, for demo purposes.", small),
         Spacer(1, 14)]
items = [("Brand identity refresh (logo, palette, type)", 1, 2400.00),
         ("Menu board design, 3 locations", 3, 350.00),
         ("Website landing page design", 1, 1800.00),
         ("Social media templates (pack of 12)", 1, 480.00),
         ("Print-ready packaging files", 2, 275.00),
         ("Project management (hours)", 6, 85.00)]
rows = [["Description", "Qty", "Unit price", "Amount"]]
sub = 0
for d, q, p in items:
    rows.append([d, str(q), f"${p:,.2f}", f"${q*p:,.2f}"]); sub += q*p
tax = round(sub*0.13, 2)
rows += [["", "", "Subtotal", f"${sub:,.2f}"], ["", "", "HST 13%", f"${tax:,.2f}"],
         ["", "", "Total due", f"${sub+tax:,.2f}"]]
t = Table(rows, colWidths=[3.6*inch, 0.6*inch, 1.1*inch, 1.2*inch])
t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#6C4CF1")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("ALIGN", (1,0), (-1,-1), "RIGHT"), ("GRID", (0,0), (-1,len(items)), 0.4, colors.HexColor("#DDD")),
    ("FONTNAME", (2,-1), (-1,-1), "Helvetica-Bold"), ("TOPPADDING", (0,0), (-1,-1), 6)]))
story += [t, Spacer(1, 18),
          Paragraph("Payment: bank transfer to Northwind Design Studio, account 0042-118-7731. "
                    "Please include the invoice number as the reference.", ss["Normal"]),
          PageBreak(), Paragraph("<b>Terms and conditions</b>", ss["Heading2"])]
terms = ["1. Payment is due within 30 days of the issue date.",
         "2. Late payments incur a fee of 1.5% per month on the outstanding balance.",
         "3. Two rounds of revisions are included per deliverable; further revisions are billed at $85 per hour.",
         "4. Final files are delivered once the invoice is paid in full.",
         "5. The client may cancel with 14 days' written notice; work completed to that date is billable.",
         "6. Northwind may show the finished work in its portfolio unless the client opts out in writing."]
story += [Paragraph(x, ss["Normal"]) for x in terms]
doc.build(story)

# ---------- resume PDF
doc = SimpleDocTemplate(OUT + "resume_alex_rivera.pdf", pagesize=letter,
                        leftMargin=0.8*inch, rightMargin=0.8*inch, topMargin=0.6*inch)
h = ss["Heading3"]
story = [Paragraph("<b>Alex Rivera</b>", ss["Title"]),
         Paragraph("Data Analyst · Vancouver, BC · alex.rivera@example.com · sample résumé, fictional person", small),
         Spacer(1, 10), Paragraph("Summary", h),
         Paragraph("Data analyst with 6 years of experience turning messy operational data into "
                   "dashboards and decisions for retail and logistics teams. Strong in SQL, Python and "
                   "stakeholder communication.", ss["Normal"]),
         Paragraph("Experience", h),
         Paragraph("<b>Senior Data Analyst</b>, Coastline Logistics, Vancouver (Mar 2023 – present)", ss["Normal"]),
         Paragraph("• Built a delivery-delay model that cut late shipments by 18% in 12 months.<br/>"
                   "• Led migration of 40+ reports from Excel to Power BI, saving ~25 analyst hours a week.<br/>"
                   "• Mentored 3 junior analysts.", small), Spacer(1, 6),
         Paragraph("<b>Data Analyst</b>, Greenleaf Grocers, Calgary (Jun 2020 – Feb 2023)", ss["Normal"]),
         Paragraph("• Designed weekly sales and inventory dashboards used by 120 store managers.<br/>"
                   "• Ran pricing A/B tests that raised basket size by 6%.", small), Spacer(1, 6),
         Paragraph("<b>Junior Analyst</b>, Prairie Insights, Calgary (Jan 2019 – May 2020)", ss["Normal"]),
         Paragraph("• Cleaned and merged survey data for 15 client projects.", small),
         Paragraph("Education", h),
         Paragraph("B.Sc. Statistics, University of Calgary, 2018", ss["Normal"]),
         Paragraph("Skills", h),
         Paragraph("SQL, Python (pandas, scikit-learn), Power BI, Tableau, Excel, A/B testing, dbt", ss["Normal"]),
         Paragraph("Certifications", h),
         Paragraph("Google Data Analytics Certificate (2021); Microsoft PL-300 Power BI Data Analyst (2023)", ss["Normal"])]
doc.build(story)

# ---------- receipt photo
W, H = 520, 980
paper = Image.new("RGB", (W, H), (250, 248, 242))
d = ImageDraw.Draw(paper)
mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 28)
y = 40
def line(t, f=mono, center=False):
    global y
    w = d.textlength(t, font=f)
    d.text(((W-w)/2 if center else 36, y), t, fill=(40, 40, 40), font=f); y += f.size + 12
line("FRESH MARKET", bold, True); line("1200 Main St, Vancouver BC", center=True)
line("2026-11-28  14:32  Till 3", center=True); line("-"*34)
items = [("Bananas 1.2kg", 2.15), ("Oat milk 2x", 7.98), ("Sourdough loaf", 5.49),
         ("Eggs dozen", 6.29), ("Chicken breast", 12.84), ("Spinach", 3.99),
         ("Coffee beans 1lb", 14.99), ("Dark chocolate", 3.49)]
for n, p in items:
    s = f"{n:<24}{p:>8.2f}"; line(s)
sub = sum(p for _, p in items); tax = round(sub*0.05, 2)
line("-"*34); line(f"{'SUBTOTAL':<24}{sub:>8.2f}"); line(f"{'GST 5%':<24}{tax:>8.2f}")
line(f"{'TOTAL':<24}{sub+tax:>8.2f}", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)); line("VISA ****4821   APPROVED"); y += 10
line("Thank you for shopping!", center=True); line("Sample receipt, made-up data", center=True)
paper = paper.crop((0, 0, W, y + 30))
bg = Image.new("RGB", (820, 1020), (92, 74, 60))
noise = Image.effect_noise((820, 1020), 18).convert("RGB")
bg = Image.blend(bg, noise, 0.12)
shadow = Image.new("RGBA", paper.size, (0, 0, 0, 120)).rotate(-4, expand=True)
rp = paper.convert("RGBA").rotate(-4, expand=True, fillcolor=(0, 0, 0, 0))
bg.paste(shadow, (165, 75), shadow.split()[3].filter(ImageFilter.GaussianBlur(12)))
bg.paste(rp, (150, 55), rp)
bg = bg.filter(ImageFilter.GaussianBlur(0.6))
bg.save(OUT + "receipt_photo.jpg", quality=86)
print("ok", sub, tax)
