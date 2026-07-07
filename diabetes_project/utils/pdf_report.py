"""
utils/pdf_report.py
===================
Generate a professional PDF patient risk report.
Uses only the standard library + reportlab (or falls back to plain text).
Install: pip install reportlab
"""

import os
import io
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


RISK_COLORS = {
    "High Risk":   "#E74C3C",
    "Medium Risk": "#F39C12",
    "Low Risk":    "#27AE60",
}


def generate_pdf_report(patient: dict, prediction: dict, shap: dict = None) -> bytes:
    """
    Generate a PDF report and return raw bytes.
    patient   = {full_name, email, phone, gender, age}
    prediction = result from ml_pipeline.predict()
    shap      = feature contributions dict (optional)
    """
    if not REPORTLAB_AVAILABLE:
        return _fallback_text_report(patient, prediction)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    BLUE   = HexColor("#1A73E8")
    GREY   = HexColor("#F8F9FA")
    DARK   = HexColor("#2C3E50")

    title_style = ParagraphStyle(
        "Title", parent=styles["Title"],
        fontSize=20, textColor=BLUE, alignment=TA_CENTER, spaceAfter=6
    )
    sub_style = ParagraphStyle(
        "Sub", parent=styles["Normal"],
        fontSize=11, textColor=DARK, alignment=TA_CENTER, spaceAfter=12
    )
    heading_style = ParagraphStyle(
        "Heading", parent=styles["Heading2"],
        fontSize=13, textColor=BLUE, spaceBefore=12, spaceAfter=6
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"],
        fontSize=10, textColor=DARK, spaceAfter=4
    )

    risk  = prediction.get("risk_level", "Unknown")
    color = HexColor(RISK_COLORS.get(risk, "#888888"))

    risk_style = ParagraphStyle(
        "Risk", parent=styles["Normal"],
        fontSize=22, textColor=color,
        alignment=TA_CENTER, spaceBefore=8, spaceAfter=8
    )

    story = []

    # ── Header ───────────────────────────────────────────────
    story.append(Paragraph("AI-Based Diabetes Risk Assessment", title_style))
    story.append(Paragraph("Patient Prediction Report", sub_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}",
        ParagraphStyle("date", parent=styles["Normal"], alignment=TA_CENTER,
                       fontSize=9, textColor=HexColor("#888888"))
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=BLUE, spaceAfter=12))

    # ── Patient Info ──────────────────────────────────────────
    story.append(Paragraph("Patient Information", heading_style))
    p_data = [
        ["Full Name", patient.get("full_name", "—")],
        ["Email",     patient.get("email", "—")],
        ["Phone",     patient.get("phone", "—")],
        ["Gender",    patient.get("gender", "—")],
        ["Age",       str(patient.get("age", "—"))],
        ["Report Date", datetime.now().strftime("%d/%m/%Y")],
    ]
    p_table = Table(p_data, colWidths=[5*cm, 12*cm])
    p_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), GREY),
        ("FONTSIZE",   (0, 0), (-1, -1), 10),
        ("GRID",       (0, 0), (-1, -1), 0.5, HexColor("#DDDDDD")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [white, GREY]),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
    ]))
    story.append(p_table)
    story.append(Spacer(1, 12))

    # ── Risk Result ───────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor("#DDDDDD")))
    story.append(Paragraph("Prediction Result", heading_style))
    story.append(Paragraph(f"🔴 {risk}", risk_style))

    prob_data = [
        ["Risk Category", "Probability (%)"],
        ["🔴 High Risk",   f"{prediction.get('high_prob', 0):.1f}%"],
        ["🟡 Medium Risk", f"{prediction.get('medium_prob', 0):.1f}%"],
        ["🟢 Low Risk",    f"{prediction.get('low_prob', 0):.1f}%"],
        ["Confidence",     f"{prediction.get('confidence', 0):.1f}%"],
    ]
    prob_table = Table(prob_data, colWidths=[9*cm, 8*cm])
    prob_table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR",   (0, 0), (-1, 0), white),
        ("FONTSIZE",    (0, 0), (-1, -1), 10),
        ("GRID",        (0, 0), (-1, -1), 0.5, HexColor("#DDDDDD")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, GREY]),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
    ]))
    story.append(prob_table)
    story.append(Spacer(1, 12))

    # ── Recommendations ───────────────────────────────────────
    story.append(Paragraph("Health Recommendations", heading_style))
    for line in prediction.get("recommendations", "").split("\n"):
        if line.strip():
            story.append(Paragraph(line, body_style))

    # ── Feature Contributions ─────────────────────────────────
    if shap:
        story.append(Spacer(1, 8))
        story.append(Paragraph("Key Risk Factors (Feature Contributions)", heading_style))
        sorted_shap = sorted(shap.items(), key=lambda x: x[1], reverse=True)[:6]
        shap_data   = [["Feature", "Contribution (%)"]] + [
            [feat.replace("_enc","").replace("_"," ").title(), f"{val:.1f}%"]
            for feat, val in sorted_shap
        ]
        shap_table = Table(shap_data, colWidths=[11*cm, 6*cm])
        shap_table.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (-1, 0), HexColor("#27AE60")),
            ("TEXTCOLOR",   (0, 0), (-1, 0), white),
            ("FONTSIZE",    (0, 0), (-1, -1), 10),
            ("GRID",        (0, 0), (-1, -1), 0.5, HexColor("#DDDDDD")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, GREY]),
            ("LEFTPADDING",  (0, 0), (-1, -1), 8),
            ("TOPPADDING",   (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ]))
        story.append(shap_table)

    # ── Footer ────────────────────────────────────────────────
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor("#DDDDDD")))
    story.append(Paragraph(
        "⚠️ This report is generated by an AI system and is for informational purposes only. "
        "It does not replace professional medical advice. Please consult a qualified healthcare provider.",
        ParagraphStyle("footer", parent=styles["Normal"], fontSize=8,
                       textColor=HexColor("#888888"), alignment=TA_CENTER)
    ))

    doc.build(story)
    return buffer.getvalue()


def generate_table_pdf_report(title: str, columns: list, rows: list, subtitle: str = "") -> bytes:
    """
    Generic tabular PDF — used for exporting things like the patient
    registry (Doctor Dashboard) or an assessment history table, where
    the data is already a simple list of rows rather than a single
    patient's risk-prediction result.

    columns : list[str] — column headers
    rows    : list[list] — table rows (all values will be stringified)
    """
    if not REPORTLAB_AVAILABLE:
        lines = ["=" * 60, title, "=" * 60]
        if subtitle:
            lines.append(subtitle)
        lines.append("")
        lines.append(" | ".join(str(c) for c in columns))
        for r in rows:
            lines.append(" | ".join(str(v) for v in r))
        return "\n".join(lines).encode("utf-8")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=1.5*cm, leftMargin=1.5*cm,
        topMargin=1.5*cm, bottomMargin=1.5*cm
    )

    styles = getSampleStyleSheet()
    BLUE = HexColor("#1A73E8")
    GREY = HexColor("#F8F9FA")
    DARK = HexColor("#2C3E50")

    title_style = ParagraphStyle(
        "Title", parent=styles["Title"],
        fontSize=17, textColor=BLUE, alignment=TA_CENTER, spaceAfter=4
    )
    sub_style = ParagraphStyle(
        "Sub", parent=styles["Normal"],
        fontSize=9, textColor=DARK, alignment=TA_CENTER, spaceAfter=10
    )
    cell_style = ParagraphStyle(
        "Cell", parent=styles["Normal"], fontSize=7.5, textColor=DARK, leading=9
    )
    header_style = ParagraphStyle(
        "Header", parent=styles["Normal"], fontSize=7.5, textColor=white, leading=9
    )

    story = [
        Paragraph(title, title_style),
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}"
            + (f" · {subtitle}" if subtitle else ""),
            sub_style,
        ),
        HRFlowable(width="100%", thickness=1.5, color=BLUE, spaceAfter=10),
    ]

    header_row = [Paragraph(str(c), header_style) for c in columns]
    data = [header_row]
    for row in rows:
        data.append([Paragraph(str(v) if v is not None else "—", cell_style) for v in row])

    n_cols = max(1, len(columns))
    page_width = A4[0] - 3*cm
    col_width = page_width / n_cols

    table = Table(data, colWidths=[col_width] * n_cols, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#DDDDDD")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, GREY]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(table)

    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor("#DDDDDD")))
    story.append(Paragraph(
        "⚠️ This report is generated by an AI-assisted system and is for informational "
        "purposes only. It does not replace professional medical advice.",
        ParagraphStyle("footer", parent=styles["Normal"], fontSize=7.5,
                       textColor=HexColor("#888888"), alignment=TA_CENTER)
    ))

    doc.build(story)
    return buffer.getvalue()


def _fallback_text_report(patient: dict, prediction: dict) -> bytes:
    """Plain-text fallback when reportlab is not installed."""
    lines = [
        "=" * 60,
        "AI-BASED DIABETES RISK ASSESSMENT REPORT",
        "=" * 60,
        f"Patient: {patient.get('full_name', '—')}",
        f"Email:   {patient.get('email', '—')}",
        f"Date:    {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        "",
        f"RISK LEVEL:  {prediction.get('risk_level', '—')}",
        f"Confidence:  {prediction.get('confidence', 0):.1f}%",
        f"High Risk:   {prediction.get('high_prob', 0):.1f}%",
        f"Medium Risk: {prediction.get('medium_prob', 0):.1f}%",
        f"Low Risk:    {prediction.get('low_prob', 0):.1f}%",
        "",
        "RECOMMENDATIONS:",
        prediction.get("recommendations", ""),
        "",
        "=" * 60,
        "This is an AI-generated report. Consult a doctor.",
    ]
    return "\n".join(lines).encode("utf-8")
