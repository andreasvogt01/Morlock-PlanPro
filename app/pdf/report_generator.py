from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
    Table, TableStyle,
)

from app.services.project_service import ProjectService
from app.services.room_service import RoomService
from app.services.settings_service import SettingsService


BASE_DIR = Path(__file__).resolve().parents[2]
EXPORTS_DIR = BASE_DIR / "exports"


class ReportGenerator:
    @staticmethod
    def create_project_report(project_id: int) -> Path:
        project = ProjectService.get(project_id)
        if not project:
            raise ValueError("Projekt nicht gefunden.")

        rooms = RoomService.list_for_project(project_id)
        company = SettingsService.get()

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        safe_customer = "".join(
            char if char.isalnum() else "_"
            for char in project["customer"]
        ).strip("_")
        output_path = EXPORTS_DIR / (
            f'{project["project_number"]}_{safe_customer}_Kundenmappe.pdf'
        )

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
            title="Heizlastberechnung und hydraulischer Abgleich",
            author=company.get("company_name", ""),
        )

        styles = getSampleStyleSheet()
        styles.add(
            ParagraphStyle(
                name="MorlockTitle",
                parent=styles["Title"],
                textColor=colors.HexColor("#29235c"),
                fontSize=22,
                leading=26,
                spaceAfter=8,
            )
        )
        styles.add(
            ParagraphStyle(
                name="MorlockHeading",
                parent=styles["Heading2"],
                textColor=colors.HexColor("#29235c"),
                fontSize=14,
                leading=18,
                spaceBefore=8,
                spaceAfter=8,
            )
        )

        story = []

        logo_value = company.get("logo_path", "")
        logo_path = Path(logo_value)
        if not logo_path.is_absolute():
            logo_path = BASE_DIR / logo_path

        if logo_path.exists():
            image = Image(str(logo_path), width=165 * mm, height=44 * mm)
            image.hAlign = "CENTER"
            story.append(image)
            story.append(Spacer(1, 6 * mm))

        story.append(
            Paragraph(
                "TECHNISCHE PLANUNGSDOKUMENTATION",
                styles["MorlockTitle"],
            )
        )
        story.append(
            Paragraph(
                "Heizlastberechnung mit hydraulischem Abgleich",
                styles["Heading2"],
            )
        )
        story.append(Spacer(1, 10 * mm))

        project_data = [
            ["Projekt", project["project_number"]],
            ["Kunde", project["customer"]],
            ["Anschrift", f'{project["street"]}<br/>{project["postcode"]} {project["city"]}'],
            ["Baujahr", str(project["construction_year"])],
            ["Beheizte Fläche", f'{project["heated_area_m2"]:.2f} m²'],
            ["Normaußentemperatur", f'{project["outdoor_temperature_c"]:.1f} °C'],
            ["Erstellt am", date.today().strftime("%d.%m.%Y")],
            ["Bearbeiter", project["editor"]],
        ]

        table = Table(project_data, colWidths=[48 * mm, 112 * mm])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eeeeee")),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#29235c")),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#aaaaaa")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 12 * mm))

        company_text = (
            f'<b>{company.get("company_name", "")}</b><br/>'
            f'{company.get("contact_name", "")}<br/>'
            f'{company.get("street", "")}<br/>'
            f'{company.get("postcode", "")} {company.get("city", "")}<br/><br/>'
            f'Telefon: {company.get("phone", "")}<br/>'
            f'E-Mail: {company.get("email", "")}<br/>'
            f'Web: {company.get("website", "")}'
        )
        story.append(
            Paragraph("Berechnung erstellt durch", styles["MorlockHeading"])
        )
        story.append(Paragraph(company_text, styles["BodyText"]))

        story.append(PageBreak())
        story.append(Paragraph("Raumweise Heizlast", styles["MorlockHeading"]))

        room_rows = [
            ["Geschoss", "Nr.", "Raum", "Fläche", "Solltemp.", "Heizlast"]
        ]
        total_area = 0.0
        total_load = 0.0

        for room in rooms:
            total_area += room["area_m2"]
            total_load += room["heating_load_w"]
            room_rows.append(
                [
                    room["floor"],
                    room["room_number"] or "",
                    room["room_name"],
                    f'{room["area_m2"]:.2f} m²',
                    f'{room["temperature_c"]:.1f} °C',
                    f'{room["heating_load_w"]:.0f} W',
                ]
            )

        room_rows.append(
            [
                "",
                "",
                "Gesamt",
                f"{total_area:.2f} m²",
                "",
                f"{total_load / 1000:.2f} kW",
            ]
        )

        room_table = Table(
            room_rows,
            repeatRows=1,
            colWidths=[29 * mm, 18 * mm, 39 * mm, 26 * mm, 25 * mm, 26 * mm],
        )
        room_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#29235c")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#eeeeee")),
                    ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#aaaaaa")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (3, 1), (-1, -1), "RIGHT"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(room_table)
        story.append(Spacer(1, 8 * mm))

        story.append(Paragraph("Hinweis", styles["MorlockHeading"]))
        story.append(
            Paragraph(
                "Diese erste Kundenmappe übernimmt die gespeicherten Projekt- "
                "und Raumdaten. Die vollständige Heizlastberechnung, der "
                "hydraulische Abgleich, Ventilvoreinstellungen, Pumpendaten "
                "und Grundrissseiten werden in den folgenden Releases ergänzt.",
                styles["BodyText"],
            )
        )

        doc.build(story)
        return output_path
