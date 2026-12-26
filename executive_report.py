from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)

output = Path(__file__).resolve().parent / "executive_report.pdf"
doc = SimpleDocTemplate(str(output), rightMargin=48, leftMargin=48,
                        topMargin=48, bottomMargin=48)
styles = getSampleStyleSheet()
story = []

def para(text, style="BodyText"):
    story.append(Paragraph(text, styles[style]))
    story.append(Spacer(1, 10))

def table(rows, widths):
    t = Table(rows, colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174A50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.whitesmoke, colors.white]),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.extend([t, Spacer(1, 14)])

para("Tomato Boost Ads", "Title")
para("Executive performance report | 6 Apr - 4 Oct 2026")
para("1. Performance overview", "Heading2")
table([
    ["Metric", "Result"],
    ["Ad spend", "INR 77.71 lakh"],
    ["Valid clicks", "804,508"],
    ["Impressions", "35,090,638"],
    ["CTR", "2.29%"],
    ["Delivered orders", "766,975"],
    ["Delivered GMV", "INR 44.02 crore"],
    ["Attributed revenue", "INR 2.92 crore"],
    ["Attributed ROAS", "3.76x"],
], [240, 220])
para("Interpretation", "Heading2")
para("Attributed revenue was about 3.76 times ad spend. This measures "
     "orders linked to clicks, not revenue proven to be caused by ads.")
para("Attribution counts each delivered order once when the same customer "
     "clicked an ad for the same restaurant within the preceding seven days.")

story.append(PageBreak())
para("Drivers and next steps", "Title")
para("2. Week 20 to week 21", "Heading2")
para("GMV fell by INR 118,154 (0.71%) from 11-17 May to 18-24 May. "
     "Average order value was the main national driver. Delhi had the "
     "largest decline, INR 109,465. Delhi Pizza and Chinese GMV fell "
     "by INR 52,653 and INR 37,743 respectively.")
para("Investigate order mix, discounts and availability in Delhi before "
     "attributing the decline to an operational cause.")
para("3. Incrementality", "Heading2")
para("The preliminary city-level difference-in-differences estimate "
     "was INR 34.31 per restaurant per day (95% CI: -6.27 to 76.06). "
     "Estimated incremental ROAS was 0.48x (95% CI: -0.09 to 1.07). "
     "The placebo estimate was positive, so the causal result is inconclusive.")
para("4. Recommended actions", "Heading2")
para("1. Investigate Delhi's order value and cuisine mix.<br/>"
     "2. Compare city CTR and attributed ROAS before reallocating spend.<br/>"
     "3. Run a better-controlled holdout test before scaling budgets.")
para("Scope: All-city dashboard KPIs; the incrementality analysis uses "
     "a different treatment scope. Figures are rounded.")

doc.build(story)
print(f"Created: {output}")