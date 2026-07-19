"""
Report generation service.
Produces PDF and Excel reports for attendance, results, fee receipts.
"""
import io
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession


async def generate_attendance_pdf(db: AsyncSession, student_id: uuid.UUID) -> io.BytesIO:
    """Generate a PDF attendance report for a student using ReportLab."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer,
                                        Table, TableStyle)

        from app.services.attendance_service import get_student_attendance_summary

        summary = await get_student_attendance_summary(db, student_id)

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        elements = []

        # Title
        elements.append(Paragraph("AI Smart College Management", styles["Title"]))
        elements.append(Paragraph("Attendance Report", styles["Heading2"]))
        elements.append(Spacer(1, 0.5*cm))

        # Summary table
        data = [
            ["Student ID", str(student_id)[:8] + "..."],
            ["Total Classes", str(summary["total_classes"])],
            ["Present", str(summary["total_present"])],
            ["Absent", str(summary["total_absent"])],
            ["Attendance %", f"{summary['percentage']}%"],
            ["Status", "Eligible" if summary["is_eligible"] else "Short Attendance"],
            ["Generated On", datetime.now().strftime("%d %b %Y %H:%M")],
        ]

        table = Table(data, colWidths=[6*cm, 10*cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        elements.append(table)

        doc.build(elements)
        buf.seek(0)
        return buf

    except ImportError:
        # Return a minimal PDF if ReportLab not available
        return _minimal_pdf("Attendance Report", f"Student ID: {student_id}")


async def generate_attendance_excel(db: AsyncSession, student_id: uuid.UUID) -> io.BytesIO:
    """Generate Excel attendance report using openpyxl."""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment

        from app.services.attendance_service import get_student_attendance_summary

        summary = await get_student_attendance_summary(db, student_id)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Attendance Report"

        # Header row
        header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)

        headers = ["Metric", "Value"]
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        # Data rows
        rows = [
            ("Student ID", str(student_id)),
            ("Total Classes", summary["total_classes"]),
            ("Present", summary["total_present"]),
            ("Absent", summary["total_absent"]),
            ("Attendance %", f"{summary['percentage']}%"),
            ("Eligible for Exam", "Yes" if summary["is_eligible"] else "No"),
            ("Report Generated", datetime.now().strftime("%d %b %Y %H:%M")),
        ]

        for row_num, (metric, value) in enumerate(rows, 2):
            ws.cell(row=row_num, column=1, value=metric).font = Font(bold=True)
            ws.cell(row=row_num, column=2, value=str(value))

        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 30

        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        return buf

    except ImportError:
        buf = io.BytesIO(b"Attendance data (openpyxl not installed)")
        buf.seek(0)
        return buf


async def generate_result_pdf(
    db: AsyncSession, student_id: uuid.UUID, semester: Optional[int]
) -> io.BytesIO:
    """Generate examination result PDF."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

        from app.services.exam_service import get_student_results
        results = await get_student_results(db, student_id, semester)

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("AI Smart College Management", styles["Title"]))
        elements.append(Paragraph(f"Examination Results — Semester {semester or 'All'}", styles["Heading2"]))
        elements.append(Spacer(1, 0.5*cm))

        if results:
            data = [["Exam Name", "Type", "Marks", "Total", "Grade"]]
            for r in results:
                data.append([
                    r["exam_name"] or "—",
                    r["exam_type"] or "—",
                    str(r["marks_obtained"] or "AB"),
                    str(r["total_marks"]),
                    r["grade"] or "—",
                ])

            table = Table(data, colWidths=[7*cm, 3*cm, 2*cm, 2*cm, 2*cm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("PADDING", (0, 0), (-1, -1), 6),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]))
            elements.append(table)
        else:
            elements.append(Paragraph("No results found.", styles["Normal"]))

        doc.build(elements)
        buf.seek(0)
        return buf

    except ImportError:
        return _minimal_pdf("Results Report", f"Student ID: {student_id}")


async def generate_fee_receipt_pdf(db: AsyncSession, invoice_id: uuid.UUID) -> io.BytesIO:
    """Generate a fee receipt PDF."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

        from app.services.fee_service import get_student_invoices

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("AI Smart College Management", styles["Title"]))
        elements.append(Paragraph("Fee Receipt", styles["Heading2"]))
        elements.append(Spacer(1, 0.5*cm))
        elements.append(Paragraph(f"Invoice ID: {invoice_id}", styles["Normal"]))
        elements.append(Paragraph(f"Generated: {datetime.now().strftime('%d %b %Y')}", styles["Normal"]))

        doc.build(elements)
        buf.seek(0)
        return buf

    except ImportError:
        return _minimal_pdf("Fee Receipt", f"Invoice ID: {invoice_id}")


def _minimal_pdf(title: str, body: str) -> io.BytesIO:
    """Minimal PDF output when ReportLab is unavailable (plain text)."""
    content = f"%PDF-1.4\nThis is a placeholder for: {title}\n{body}"
    buf = io.BytesIO(content.encode())
    buf.seek(0)
    return buf
