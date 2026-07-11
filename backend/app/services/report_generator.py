"""Report generation service for CSMS.

Handles generation of various reports in different formats.
"""

import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from io import BytesIO

from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors

from app.models import (
    Schedule,
    Instructor,
    Room,
    Section,
    Semester,
    Conflict,
)

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate various reports from CSMS data."""

    def __init__(self, db: Session):
        """Initialize report generator.
        
        Args:
            db: Database session
        """
        self.db = db
        self.styles = getSampleStyleSheet()
        self._add_custom_styles()

    def _add_custom_styles(self) -> None:
        """Add custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name="Title",
            fontSize=24,
            textColor=colors.HexColor("#1976d2"),
            spaceAfter=30,
            alignment=1,  # Center
        ))
        self.styles.add(ParagraphStyle(
            name="Heading",
            fontSize=14,
            textColor=colors.HexColor("#1976d2"),
            spaceAfter=12,
            spaceBefore=12,
        ))
        self.styles.add(ParagraphStyle(
            name="Normal",
            fontSize=10,
            spaceAfter=6,
        ))

    def generate_teaching_load_report(
        self,
        semester_id: int,
        format: str = "pdf",
    ) -> BytesIO:
        """Generate teaching load report.
        
        Args:
            semester_id: Semester to report on
            format: Output format (pdf, excel)
            
        Returns:
            Report data as BytesIO
        """
        logger.info(f"Generating teaching load report for semester {semester_id}")
        
        # Get semester
        semester = self.db.query(Semester).filter(
            Semester.id == semester_id
        ).first()
        
        if not semester:
            raise ValueError(f"Semester {semester_id} not found")
        
        # Get instructor loads
        instructors = self.db.query(Instructor).all()
        loads = []
        
        for instructor in instructors:
            schedules = self.db.query(Schedule).filter(
                Schedule.instructor_id == instructor.id,
                Schedule.semester_id == semester_id,
            ).all()
            
            total_hours = sum(
                s.course.hours_per_week for s in schedules
            )
            
            load_percentage = (
                (total_hours / max(instructor.max_hours_per_week, 1)) * 100
            )
            
            loads.append({
                "name": f"{instructor.user.first_name} {instructor.user.last_name}",
                "employee_id": instructor.employee_id,
                "department": instructor.department,
                "classes": len(schedules),
                "hours": total_hours,
                "max_hours": instructor.max_hours_per_week,
                "load_percentage": load_percentage,
            })
        
        if format == "pdf":
            return self._generate_pdf_report(
                title="Teaching Load Report",
                semester=semester,
                data=loads,
            )
        elif format == "excel":
            return self._generate_excel_report(loads)
        else:
            raise ValueError(f"Unknown format: {format}")

    def generate_room_utilization_report(
        self,
        semester_id: int,
        format: str = "pdf",
    ) -> BytesIO:
        """Generate room utilization report.
        
        Args:
            semester_id: Semester to report on
            format: Output format (pdf, excel)
            
        Returns:
            Report data as BytesIO
        """
        logger.info(f"Generating room utilization report for semester {semester_id}")
        
        semester = self.db.query(Semester).filter(
            Semester.id == semester_id
        ).first()
        
        if not semester:
            raise ValueError(f"Semester {semester_id} not found")
        
        # Calculate room utilization
        rooms = self.db.query(Room).all()
        utilization = []
        
        for room in rooms:
            schedules = self.db.query(Schedule).filter(
                Schedule.room_id == room.id,
                Schedule.semester_id == semester_id,
            ).all()
            
            # Assume 25 time slots per week (5 days * 5 hours each)
            max_slots = 25
            utilization_percentage = (
                (len(schedules) / max_slots) * 100
            )
            
            utilization.append({
                "room_code": room.code,
                "building": room.building.name,
                "capacity": room.capacity,
                "classes": len(schedules),
                "max_slots": max_slots,
                "utilization_percentage": utilization_percentage,
                "room_type": room.room_type,
            })
        
        if format == "pdf":
            return self._generate_pdf_report(
                title="Room Utilization Report",
                semester=semester,
                data=utilization,
            )
        elif format == "excel":
            return self._generate_excel_report(utilization)
        else:
            raise ValueError(f"Unknown format: {format}")

    def generate_instructor_schedule(
        self,
        instructor_id: int,
        semester_id: int,
        format: str = "pdf",
    ) -> BytesIO:
        """Generate instructor schedule report.
        
        Args:
            instructor_id: Instructor to report on
            semester_id: Semester
            format: Output format
            
        Returns:
            Report data as BytesIO
        """
        logger.info(
            f"Generating schedule for instructor {instructor_id} "
            f"in semester {semester_id}"
        )
        
        instructor = self.db.query(Instructor).filter(
            Instructor.id == instructor_id
        ).first()
        
        if not instructor:
            raise ValueError(f"Instructor {instructor_id} not found")
        
        schedules = self.db.query(Schedule).filter(
            Schedule.instructor_id == instructor_id,
            Schedule.semester_id == semester_id,
        ).all()
        
        # Sort by day and time
        schedules.sort(
            key=lambda x: (x.day_of_week, x.start_time)
        )
        
        schedule_data = []
        for schedule in schedules:
            schedule_data.append({
                "course": schedule.course.code,
                "section": schedule.section.code,
                "day": ["Mon", "Tue", "Wed", "Thu", "Fri"][schedule.day_of_week],
                "time": f"{schedule.start_time} - {schedule.end_time}",
                "room": schedule.room.code,
                "capacity": schedule.room.capacity,
            })
        
        if format == "pdf":
            return self._generate_pdf_report(
                title=f"Schedule for {instructor.user.first_name} "
                      f"{instructor.user.last_name}",
                semester=None,
                data=schedule_data,
            )
        elif format == "excel":
            return self._generate_excel_report(schedule_data)
        else:
            raise ValueError(f"Unknown format: {format}")

    def generate_student_timetable(
        self,
        section_id: int,
        semester_id: int,
        format: str = "pdf",
    ) -> BytesIO:
        """Generate student timetable report.
        
        Args:
            section_id: Section to report on
            semester_id: Semester
            format: Output format
            
        Returns:
            Report data as BytesIO
        """
        logger.info(
            f"Generating timetable for section {section_id} "
            f"in semester {semester_id}"
        )
        
        section = self.db.query(Section).filter(
            Section.id == section_id
        ).first()
        
        if not section:
            raise ValueError(f"Section {section_id} not found")
        
        schedules = self.db.query(Schedule).filter(
            Schedule.section_id == section_id,
            Schedule.semester_id == semester_id,
        ).all()
        
        # Sort by day and time
        schedules.sort(
            key=lambda x: (x.day_of_week, x.start_time)
        )
        
        timetable_data = []
        for schedule in schedules:
            timetable_data.append({
                "course": schedule.course.title,
                "code": schedule.course.code,
                "day": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"][schedule.day_of_week],
                "time": f"{schedule.start_time} - {schedule.end_time}",
                "room": schedule.room.code,
                "instructor": f"{schedule.instructor.user.first_name} "
                            f"{schedule.instructor.user.last_name}",
            })
        
        if format == "pdf":
            return self._generate_pdf_report(
                title=f"Timetable for {section.code}",
                semester=None,
                data=timetable_data,
            )
        elif format == "excel":
            return self._generate_excel_report(timetable_data)
        else:
            raise ValueError(f"Unknown format: {format}")

    def generate_conflict_report(
        self,
        semester_id: int,
        format: str = "pdf",
    ) -> BytesIO:
        """Generate conflict report.
        
        Args:
            semester_id: Semester to report on
            format: Output format
            
        Returns:
            Report data as BytesIO
        """
        logger.info(f"Generating conflict report for semester {semester_id}")
        
        # Get all conflicts in semester
        schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        conflicts = self.db.query(Conflict).filter(
            Conflict.schedule_id.in_([s.id for s in schedules])
        ).all()
        
        conflict_data = []
        for conflict in conflicts:
            schedule = conflict.schedule
            conflict_data.append({
                "course": schedule.course.code,
                "type": conflict.conflict_type,
                "description": conflict.description,
                "suggestion": conflict.resolution_suggestion,
                "status": "Resolved" if conflict.is_resolved else "Unresolved",
            })
        
        if format == "pdf":
            return self._generate_pdf_report(
                title="Conflict Report",
                semester=None,
                data=conflict_data,
            )
        elif format == "excel":
            return self._generate_excel_report(conflict_data)
        else:
            raise ValueError(f"Unknown format: {format}")

    def _generate_pdf_report(
        self,
        title: str,
        semester: Optional[Semester],
        data: List[Dict[str, Any]],
    ) -> BytesIO:
        """Generate PDF report.
        
        Args:
            title: Report title
            semester: Semester info (if any)
            data: Report data
            
        Returns:
            PDF as BytesIO
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(letter),
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch,
        )
        
        elements = []
        
        # Title
        title_style = self.styles["Title"]
        elements.append(Paragraph(title, title_style))
        
        # Date and semester info
        info_text = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        if semester:
            info_text += f" | {semester.name}"
        elements.append(Paragraph(info_text, self.styles["Normal"]))
        elements.append(Spacer(1, 0.3 * inch))
        
        # Data table
        if data:
            headers = list(data[0].keys())
            rows = [headers]
            
            for item in data:
                row = [str(item.get(h, "")) for h in headers]
                rows.append(row)
            
            table = Table(rows, colWidths=2.5 * inch)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1976d2")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ]))
            elements.append(table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        return buffer

    def _generate_excel_report(
        self,
        data: List[Dict[str, Any]],
    ) -> BytesIO:
        """Generate Excel report.
        
        Args:
            data: Report data
            
        Returns:
            Excel file as BytesIO
        """
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill
        except ImportError:
            logger.warning("openpyxl not installed, returning CSV instead")
            return self._generate_csv_report(data)
        
        from openpyxl import Workbook
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Report"
        
        if not data:
            return BytesIO()
        
        # Headers
        headers = list(data[0].keys())
        ws.append(headers)
        
        # Format headers
        header_fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        
        # Data
        for item in data:
            row = [item.get(h, "") for h in headers]
            ws.append(row)
        
        # Adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        return buffer

    def _generate_csv_report(
        self,
        data: List[Dict[str, Any]],
    ) -> BytesIO:
        """Generate CSV report.
        
        Args:
            data: Report data
            
        Returns:
            CSV file as BytesIO
        """
        import csv
        
        buffer = BytesIO()
        
        if not data:
            return buffer
        
        # Create CSV writer
        text_buffer = BytesIO()
        writer = csv.DictWriter(
            text_buffer,
            fieldnames=list(data[0].keys()),
        )
        
        writer.writeheader()
        writer.writerows(data)
        
        text_buffer.seek(0)
        buffer.write(text_buffer.read())
        buffer.seek(0)
        
        return buffer
