import io
from typing import List, Dict, Any
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

class TimetableExportService:
    """
    Generates high-quality PDF and Excel timetable documents.
    """

    @staticmethod
    def generate_excel_timetable(
        title: str,
        working_days: List[str],
        periods_per_day: int,
        grid_data: Dict[str, Dict[int, Dict[str, Any]]] # grid_data[day][period] = entry
    ) -> bytes:
        wb = Workbook()
        ws = wb.active
        ws.title = "Master Timetable"

        # Title Row
        ws.merge_cells("A1:I1")
        title_cell = ws["A1"]
        title_cell.value = title.upper()
        title_cell.font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 35

        # Subtitle Row
        ws.merge_cells("A2:I2")
        sub_cell = ws["A2"]
        sub_cell.value = "AI-Generated NEP 2020 Compliant Timetable Schedule"
        sub_cell.font = Font(name="Calibri", size=11, italic=True, color="475569")
        sub_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[2].height = 20

        # Header Row
        headers = ["Day"] + [f"Period {p}" for p in range(1, periods_per_day + 1)]
        ws.append([]) # Row 3 blank
        ws.append(headers) # Row 4

        header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        border_thin = Border(
            left=Side(style='thin', color='CBD5E1'),
            right=Side(style='thin', color='CBD5E1'),
            top=Side(style='thin', color='CBD5E1'),
            bottom=Side(style='thin', color='CBD5E1')
        )

        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=4, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border_thin
        ws.row_dimensions[4].height = 28

        # Data Rows
        current_row = 5
        for day in working_days:
            row_vals = [day]
            ws.cell(row=current_row, column=1, value=day).font = Font(bold=True, color="1E293B")
            ws.cell(row=current_row, column=1).alignment = Alignment(horizontal="center", vertical="center")
            ws.cell(row=current_row, column=1).fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
            ws.cell(row=current_row, column=1).border = border_thin

            for p in range(1, periods_per_day + 1):
                cell = ws.cell(row=current_row, column=p + 1)
                cell.border = border_thin
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

                entry = grid_data.get(day, {}).get(p)
                if entry:
                    subj = entry.get("subject_code", "") or entry.get("subject_name", "")
                    fac = entry.get("faculty_name", "")
                    rm = entry.get("room_number", "")
                    is_lock = entry.get("is_locked", False)

                    prefix = "[LOCKED 🔒] " if is_lock else ""
                    cell.value = f"{prefix}{subj}\n{fac}\n({rm})"
                    
                    if is_lock:
                        cell.fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid") # Amber
                    elif entry.get("is_open_elective"):
                        cell.fill = PatternFill(start_color="EDE9FE", end_color="EDE9FE", fill_type="solid") # Purple
                    elif entry.get("is_lab"):
                        cell.fill = PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid") # Sky blue
                    else:
                        cell.fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
                else:
                    cell.value = "-"
                    cell.fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

            ws.row_dimensions[current_row].height = 50
            current_row += 1

        # Column widths
        ws.column_dimensions['A'].width = 16
        for c in ['B', 'C', 'D', 'E', 'F', 'G', 'H', 'I']:
            ws.column_dimensions[c].width = 22

        output = io.BytesIO()
        wb.save(output)
        return output.getvalue()

    @staticmethod
    def generate_pdf_timetable(
        title: str,
        working_days: List[str],
        periods_per_day: int,
        grid_data: Dict[str, Dict[int, Dict[str, Any]]]
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(letter),
            rightMargin=20,
            leftMargin=20,
            topMargin=20,
            bottomMargin=20
        )
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor("#1E3A8A"),
            alignment=1, # Center
            spaceAfter=4
        )
        sub_style = ParagraphStyle(
            'SubStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            alignment=1,
            spaceAfter=12
        )
        cell_style = ParagraphStyle(
            'CellStyle',
            parent=styles['Normal'],
            fontSize=7.5,
            leading=9,
            alignment=1
        )
        header_cell_style = ParagraphStyle(
            'HeaderCellStyle',
            parent=styles['Normal'],
            fontSize=8.5,
            leading=10,
            textColor=colors.white,
            alignment=1,
            fontName="Helvetica-Bold"
        )

        elements.append(Paragraph(title, title_style))
        elements.append(Paragraph("AI-Generated NEP 2020 Compliant Academic Schedule | 🔒 Fixed Periods Preserved", sub_style))

        # Build Table Matrix
        header_row = [Paragraph("Day / Period", header_cell_style)]
        for p in range(1, periods_per_day + 1):
            header_row.append(Paragraph(f"Period {p}", header_cell_style))

        table_data = [header_row]

        table_style_commands = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
        ]

        row_idx = 1
        for day in working_days:
            row = [Paragraph(f"<b>{day}</b>", cell_style)]
            table_style_commands.append(('BACKGROUND', (0, row_idx), (0, row_idx), colors.HexColor("#F1F5F9")))

            for p in range(1, periods_per_day + 1):
                entry = grid_data.get(day, {}).get(p)
                if entry:
                    subj = entry.get("subject_code", "") or entry.get("subject_name", "")
                    fac = entry.get("faculty_name", "")
                    rm = entry.get("room_number", "")
                    is_lock = entry.get("is_locked", False)

                    prefix = "🔒 " if is_lock else "🤖 "
                    cell_html = f"<b>{prefix}{subj}</b><br/>{fac}<br/><i>{rm}</i>"
                    row.append(Paragraph(cell_html, cell_style))

                    if is_lock:
                        table_style_commands.append(('BACKGROUND', (p, row_idx), (p, row_idx), colors.HexColor("#FEF3C7")))
                    elif entry.get("is_open_elective"):
                        table_style_commands.append(('BACKGROUND', (p, row_idx), (p, row_idx), colors.HexColor("#EDE9FE")))
                    elif entry.get("is_lab"):
                        table_style_commands.append(('BACKGROUND', (p, row_idx), (p, row_idx), colors.HexColor("#E0F2FE")))
                    else:
                        table_style_commands.append(('BACKGROUND', (p, row_idx), (p, row_idx), colors.HexColor("#F8FAFC")))
                else:
                    row.append(Paragraph("-", cell_style))
                    table_style_commands.append(('BACKGROUND', (p, row_idx), (p, row_idx), colors.white))

            table_data.append(row)
            row_idx += 1

        col_widths = [75] + [85] * periods_per_day
        t = Table(table_data, colWidths=col_widths)
        t.setStyle(TableStyle(table_style_commands))
        elements.append(t)

        doc.build(elements)
        return buffer.getvalue()

    @staticmethod
    def generate_daily_excel_timetable(
        title: str,
        day: str,
        daily_entries: List[Dict[str, Any]]  # List of entry dicts sorted by period
    ) -> bytes:
        wb = Workbook()
        ws = wb.active
        ws.title = f"Today - {day}"

        # Title Row
        ws.merge_cells("A1:G1")
        title_cell = ws["A1"]
        title_cell.value = f"{title.upper()} — TODAY'S TIMETABLE ({day.upper()})"
        title_cell.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 30

        # Header Row
        headers = ["Period", "Time Slot", "Course Code", "Course Name", "Section", "Room / Lab", "Faculty"]
        ws.append(headers) # Row 2

        header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        border_thin = Border(
            left=Side(style='thin', color='CBD5E1'),
            right=Side(style='thin', color='CBD5E1'),
            top=Side(style='thin', color='CBD5E1'),
            bottom=Side(style='thin', color='CBD5E1')
        )

        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=2, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border_thin
        ws.row_dimensions[2].height = 25

        row_idx = 3
        if not daily_entries:
            ws.merge_cells("A3:G3")
            empty_cell = ws["A3"]
            empty_cell.value = "No classes scheduled for today."
            empty_cell.alignment = Alignment(horizontal="center", vertical="center")
            empty_cell.font = Font(name="Calibri", size=11, italic=True, color="64748B")
            ws.row_dimensions[3].height = 30
        else:
            for item in daily_entries:
                row_vals = [
                    f"Period {item.get('period', '-')}",
                    item.get("time", ""),
                    item.get("subject_code", ""),
                    item.get("subject_name", ""),
                    item.get("class_name", ""),
                    item.get("room_number", ""),
                    item.get("faculty_name", "")
                ]
                for col_idx, val in enumerate(row_vals, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=val)
                    cell.border = border_thin
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                    if item.get("is_locked"):
                        cell.fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
                    elif item.get("is_lab"):
                        cell.fill = PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid")
                    else:
                        cell.fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
                ws.row_dimensions[row_idx].height = 25
                row_idx += 1

        widths = [12, 18, 16, 32, 14, 16, 25]
        for idx, col_letter in enumerate(['A', 'B', 'C', 'D', 'E', 'F', 'G']):
            ws.column_dimensions[col_letter].width = widths[idx]

        output = io.BytesIO()
        wb.save(output)
        return output.getvalue()

    @staticmethod
    def generate_daily_pdf_timetable(
        title: str,
        day: str,
        daily_entries: List[Dict[str, Any]]
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30
        )
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'TitleStyleDaily',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor("#1E3A8A"),
            alignment=1,
            spaceAfter=4
        )
        sub_style = ParagraphStyle(
            'SubStyleDaily',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            alignment=1,
            spaceAfter=15
        )
        cell_style = ParagraphStyle(
            'CellStyleDaily',
            parent=styles['Normal'],
            fontSize=8.5,
            leading=11,
            alignment=1
        )
        header_cell_style = ParagraphStyle(
            'HeaderCellStyleDaily',
            parent=styles['Normal'],
            fontSize=9,
            leading=12,
            textColor=colors.white,
            alignment=1,
            fontName="Helvetica-Bold"
        )

        elements.append(Paragraph(f"<b>{title}</b>", title_style))
        elements.append(Paragraph(f"Today's Schedule — <b>{day}</b>", sub_style))

        headers = [
            Paragraph("Period", header_cell_style),
            Paragraph("Time", header_cell_style),
            Paragraph("Course", header_cell_style),
            Paragraph("Section", header_cell_style),
            Paragraph("Room", header_cell_style),
            Paragraph("Faculty", header_cell_style)
        ]
        table_data = [headers]

        table_style_commands = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ]

        if not daily_entries:
            empty_row = [Paragraph("<i>No classes scheduled for today.</i>", cell_style)] + [Paragraph("", cell_style)] * 5
            table_data.append(empty_row)
            table_style_commands.append(('SPAN', (0, 1), (-1, 1)))
        else:
            for r_idx, item in enumerate(daily_entries, start=1):
                row = [
                    Paragraph(f"<b>P{item.get('period', '-')}</b>", cell_style),
                    Paragraph(item.get("time", ""), cell_style),
                    Paragraph(f"<b>{item.get('subject_code', '')}</b><br/>{item.get('subject_name', '')}", cell_style),
                    Paragraph(item.get("class_name", "-"), cell_style),
                    Paragraph(f"<b>{item.get('room_number', '-')}</b>", cell_style),
                    Paragraph(item.get("faculty_name", "-"), cell_style)
                ]
                table_data.append(row)
                if item.get("is_locked"):
                    table_style_commands.append(('BACKGROUND', (0, r_idx), (-1, r_idx), colors.HexColor("#FEF3C7")))
                elif item.get("is_lab"):
                    table_style_commands.append(('BACKGROUND', (0, r_idx), (-1, r_idx), colors.HexColor("#E0F2FE")))
                else:
                    table_style_commands.append(('BACKGROUND', (0, r_idx), (-1, r_idx), colors.HexColor("#F8FAFC")))

        col_widths = [45, 85, 170, 60, 60, 130]
        t = Table(table_data, colWidths=col_widths)
        t.setStyle(TableStyle(table_style_commands))
        elements.append(t)

        doc.build(elements)
        return buffer.getvalue()

