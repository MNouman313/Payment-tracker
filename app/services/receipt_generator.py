from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime
import os


def generate_receipt_pdf(payment_data) -> bytes:
    """Generate a PDF receipt for a payment."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=24,
        alignment=TA_CENTER,
        spaceAfter=20,
        textColor=colors.HexColor('#1a365d')
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=12,
        alignment=TA_CENTER,
        spaceAfter=30,
        textColor=colors.HexColor('#4a5568')
    )
    
    receipt_style = ParagraphStyle(
        'Receipt',
        parent=styles['Normal'],
        fontSize=14,
        alignment=TA_RIGHT,
        textColor=colors.HexColor('#2d3748')
    )
    
    elements = []
    
    # Header
    elements.append(Paragraph("EDUCATIONAL INSTITUTE", title_style))
    elements.append(Paragraph("Payment Receipt", subtitle_style))
    
    # Receipt number and date
    elements.append(Paragraph(f"<b>Receipt No:</b> {payment_data.receipt_no}", receipt_style))
    elements.append(Paragraph(
        f"<b>Date:</b> {payment_data.payment_date.strftime('%d %B %Y, %I:%M %p')}", 
        receipt_style
    ))
    elements.append(Spacer(1, 20))
    
    # Teacher photo (if available)
    if payment_data.teacher_photo and os.path.exists(payment_data.teacher_photo.lstrip("/")):
        try:
            img = Image(payment_data.teacher_photo.lstrip("/"), width=1.5*inch, height=1.5*inch)
            elements.append(img)
            elements.append(Spacer(1, 10))
        except:
            pass
    
    # Payment details table
    data = [
        ["Student Name", payment_data.student_name],
        ["Contact Number", payment_data.student_contact],
        ["Subject", payment_data.subject_name],
        ["Class", payment_data.class_name],
        ["Teacher", payment_data.teacher_name],
        ["Class Timing", payment_data.class_timing or "N/A"],
        ["Payment Method", payment_data.payment_method],
        ["Amount Paid", f"PKR {payment_data.amount:,}"],
        ["Received By", payment_data.received_by],
    ]
    
    table = Table(data, colWidths=[2.5*inch, 4*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#edf2f7')),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2d3748')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1a202c')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ('BACKGROUND', (0, 7), (-1, 7), colors.HexColor('#c6f6d5')),
        ('FONTNAME', (0, 7), (-1, 7), 'Helvetica-Bold'),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 40))
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#718096')
    )
    
    elements.append(Paragraph(
        "This is a computer-generated receipt. No signature required.",
        footer_style
    ))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y at %I:%M %p')}",
        footer_style
    ))
    
    doc.build(elements)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes
