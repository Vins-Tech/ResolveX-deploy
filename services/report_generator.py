import os
import sys
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image
from reportlab.lib.enums import TA_CENTER
from datetime import datetime
from PIL import Image as PILImage


def convert_to_png(image_path: str) -> str | None:
    """Convert any image to PNG for ReportLab compatibility."""
    try:
        png_path = os.path.join(tempfile.gettempdir(), os.path.splitext(os.path.basename(image_path))[0] + "_converted.png")
        img = PILImage.open(image_path)
        img = img.convert("RGB")
        img.save(png_path, "PNG")
        if os.path.isfile(png_path) and os.path.getsize(png_path) > 0:
            return png_path
        return None
    except Exception as e:
        print(f"⚠️ Could not convert image: {e}")
        return None


def make_table(data, col_widths=[4*cm, 12*cm]):
    """Helper to create a styled two-column table."""
    table = Table(data, colWidths=col_widths)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1a1a2e")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.HexColor("#f8f9fa"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dee2e6")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def generate_complaint_report(
    user_details: dict,
    ride_details: dict,
    complaint_summary: str,
    severity: str,
    policies_violated: list[str],
    proof_paths: list[str] = [],
    output_dir: str = None
) -> str:
    """Generate a PDF complaint report and return the file path."""

    # ── use tempdir for cloud ──
    if output_dir is None:
        output_dir = tempfile.gettempdir()

    filename = f"complaint_report_{ride_details.get('id', 'unknown')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    # ── custom styles ──
    title_style = ParagraphStyle(
        "title",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#1a1a2e"),
        alignment=TA_CENTER,
        spaceAfter=6
    )
    subtitle_style = ParagraphStyle(
        "subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER,
        spaceAfter=4
    )
    section_style = ParagraphStyle(
        "section",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.white,
        backColor=colors.HexColor("#1a1a2e"),
        spaceBefore=12,
        spaceAfter=6,
        leftIndent=-10,
        rightIndent=-10,
        borderPadding=(4, 8, 4, 8)
    )
    normal_style = ParagraphStyle(
        "normal",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#333333"),
        spaceAfter=4
    )

    # ── severity color ──
    severity_colors = {
        "low":    colors.HexColor("#28a745"),
        "medium": colors.HexColor("#ffc107"),
        "high":   colors.HexColor("#fd7e14"),
        "urgent": colors.HexColor("#dc3545")
    }
    sev_color = severity_colors.get(severity.lower(), colors.grey)

    elements = []

    # ── header ──
    elements.append(Paragraph("ResolveX", title_style))
    elements.append(Paragraph("Complaint Report", subtitle_style))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a1a2e")))
    elements.append(Spacer(1, 0.3*cm))

    # ── severity badge ──
    severity_table = Table(
        [[Paragraph(f"Severity: {severity.upper()}", ParagraphStyle("sev", fontSize=12, textColor=colors.white, alignment=TA_CENTER))]],
        colWidths=[5*cm]
    )
    severity_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), sev_color),
        ("ROUNDEDCORNERS", [5]),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(severity_table)
    elements.append(Spacer(1, 0.4*cm))

    # ── user details ──
    elements.append(Paragraph("  User Details", section_style))
    user_data = [
        ["Name",         user_details.get("name", "N/A")],
        ["Email",        user_details.get("email", "N/A")],
        ["Phone",        user_details.get("phone", "N/A")],
        ["Member Since", user_details.get("member_since", "N/A")],
        ["Total Rides",  str(user_details.get("total_rides", "N/A"))],
    ]
    elements.append(make_table(user_data))
    elements.append(Spacer(1, 0.3*cm))

    # ── driver profile ──
    elements.append(Paragraph("  Driver Profile", section_style))
    driver_data = [
        ["Name",        ride_details.get("driver_name", "N/A")],
        ["Phone",       ride_details.get("driver_phone", "N/A")],
        ["Rating",      str(ride_details.get("driver_rating", "N/A"))],
        ["Status",      ride_details.get("driver_status", "N/A").upper()],
        ["Warnings",    str(ride_details.get("driver_warnings", "N/A"))],
        ["Total Rides", str(ride_details.get("driver_total_rides", "N/A"))],
    ]
    elements.append(make_table(driver_data))
    elements.append(Spacer(1, 0.3*cm))

    # ── ride details ──
    elements.append(Paragraph("  Ride Details", section_style))
    ride_data = [
        ["Ride ID",          ride_details.get("id", "N/A")],
        ["Date",             ride_details.get("date", "N/A")],
        ["Pickup",           ride_details.get("pickup_location", "N/A")],
        ["Drop",             ride_details.get("drop_location", "N/A")],
        ["Route",            ride_details.get("route", "N/A")],
        ["Est. Amount",      f"Rs. {ride_details.get('estimated_amount', 'N/A')}"],
        ["Actual Amount",    f"Rs. {ride_details.get('amount', 'N/A')}"],
        ["Est. Distance",    f"{ride_details.get('estimated_distance', 'N/A')} km"],
        ["Actual Distance",  f"{ride_details.get('actual_distance', 'N/A')} km"],
        ["Est. Duration",    f"{ride_details.get('estimated_duration', 'N/A')} mins"],
        ["Actual Duration",  f"{ride_details.get('actual_duration', 'N/A')} mins"],
        ["Status",           ride_details.get("status", "N/A").upper()],
    ]
    if ride_details.get("cancellation_reason"):
        ride_data.append(["Cancel Reason", ride_details.get("cancellation_reason")])
    if ride_details.get("cancelled_by"):
        ride_data.append(["Cancelled By",  ride_details.get("cancelled_by").upper()])
    elements.append(make_table(ride_data))
    elements.append(Spacer(1, 0.3*cm))

    # ── ride timeline ──
    elements.append(Paragraph("  Ride Timeline", section_style))
    timeline_data = [
        ["Booked Time",     ride_details.get("booked_time", "N/A") or "N/A"],
        ["Driver Accepted", ride_details.get("driver_accepted_time", "N/A") or "N/A"],
        ["Journey Start",   ride_details.get("journey_start_time", "N/A") or "Not Started"],
        ["Journey End",     ride_details.get("journey_end_time", "N/A") or "Not Completed"],
    ]
    elements.append(make_table(timeline_data))
    elements.append(Spacer(1, 0.3*cm))

    # ── complaint summary ──
    elements.append(Paragraph("  Complaint Summary", section_style))
    elements.append(Spacer(1, 0.2*cm))
    elements.append(Paragraph(complaint_summary, normal_style))
    elements.append(Spacer(1, 0.3*cm))

    # ── policies violated ──
    elements.append(Paragraph("  Policies Violated", section_style))
    elements.append(Spacer(1, 0.2*cm))
    if policies_violated:
        for policy in policies_violated:
            elements.append(Paragraph(f"• {policy}", normal_style))
    else:
        elements.append(Paragraph("No specific policies identified.", normal_style))
    elements.append(Spacer(1, 0.3*cm))

    # ── proof / evidence ──
    if proof_paths:
        elements.append(Paragraph("  Proof / Evidence", section_style))
        elements.append(Spacer(1, 0.2*cm))
        for proof_path in proof_paths:
            if os.path.isfile(proof_path):
                try:
                    png_path = convert_to_png(proof_path)
                    if png_path:
                        pil_img = PILImage.open(png_path)
                        orig_w, orig_h = pil_img.size
                        pil_img.close()

                        max_w = 12 * cm
                        scale = max_w / orig_w
                        draw_w = max_w
                        draw_h = orig_h * scale

                        img = Image(png_path, width=draw_w, height=draw_h)
                        img.hAlign = "LEFT"
                        elements.append(img)
                        elements.append(Paragraph(
                            os.path.basename(proof_path), subtitle_style
                        ))
                        elements.append(Spacer(1, 0.3*cm))
                except Exception as e:
                    elements.append(Paragraph(
                        f"• {os.path.basename(proof_path)} (error: {str(e)})", normal_style
                    ))
            else:
                elements.append(Paragraph(
                    f"• {os.path.basename(proof_path)} (file not found)", normal_style
                ))

    # ── footer ──
    elements.append(Spacer(1, 0.5*cm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    elements.append(Paragraph(
        "This report was auto-generated by ResolveX. Confidential - For Internal Use Only.",
        subtitle_style
    ))

    doc.build(elements)
    print(f"✅ Report generated: {filepath}")
    return filepath
