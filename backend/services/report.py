# services/report.py

import os
from reportlab.platypus import SimpleDocTemplate, Table, Paragraph, Spacer, TableStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_fir_report(case_id: str, entities: dict, db=None) -> str:
    """
    Generates a structured PDF report for a case's FIR details and validations.
    Saves it to backend/reports/fir_<case_id>.pdf and returns the file path.
    """
    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)
    path = os.path.join(reports_dir, f"fir_{case_id}.pdf")
    
    # Define document layout with margins
    doc = SimpleDocTemplate(
        path, 
        pagesize=A4, 
        rightMargin=36, 
        leftMargin=36, 
        topMargin=36, 
        bottomMargin=36
    )
    story = []
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1A365D'),
        alignment=1,  # Center
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#4A5568'),
        alignment=1,  # Center
        spaceAfter=20
    )
    
    section_title_style = ParagraphStyle(
        'SecTitle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#2B6CB0'),
        spaceBefore=12,
        spaceAfter=6
    )
    
    cell_bold = ParagraphStyle(
        'CellB',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#2D3748')
    )
    
    cell_normal = ParagraphStyle(
        'CellN',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#2D3748')
    )
    
    # Report Header
    story.append(Paragraph("FIRST INFORMATION REPORT (FIR) DIGEST", title_style))
    story.append(Paragraph(f"Case Reference: {case_id} | Extract Status: Complete", subtitle_style))
    story.append(Spacer(1, 10))
    
    # SECTION 1: FIR Metadata & Incident Details
    story.append(Paragraph("1. FIR General & Occurrence Details", section_title_style))
    meta_data = [
        [Paragraph("FIR Number", cell_bold), Paragraph(entities.get("fir_number", "N/A"), cell_normal)],
        [Paragraph("Police Station (P.S.)", cell_bold), Paragraph(entities.get("ps", "N/A"), cell_normal)],
        [Paragraph("District", cell_bold), Paragraph(entities.get("district", "N/A"), cell_normal)],
        [Paragraph("Date of Occurrence", cell_bold), Paragraph(entities.get("incident", {}).get("date", "N/A"), cell_normal)],
        [Paragraph("Time of Occurrence", cell_bold), Paragraph(entities.get("incident", {}).get("time", "N/A"), cell_normal)],
        [Paragraph("Place of Occurrence", cell_bold), Paragraph(entities.get("incident", {}).get("place", "N/A"), cell_normal)],
    ]
    t_meta = Table(meta_data, colWidths=[150, 370])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#EDF2F7')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 12))
    
    # SECTION 2: Complainant Details
    story.append(Paragraph("2. Complainant / Informant Profile", section_title_style))
    comp = entities.get("complainant", {})
    comp_data = [
        [Paragraph("Full Name", cell_bold), Paragraph(comp.get("name", "N/A"), cell_normal)],
        [Paragraph("Relation (Father/Husband/etc)", cell_bold), Paragraph(comp.get("relation", "N/A"), cell_normal)],
        [Paragraph("Age", cell_bold), Paragraph(str(comp.get("age", "N/A")), cell_normal)],
        [Paragraph("Contact Number", cell_bold), Paragraph(comp.get("phone", "N/A"), cell_normal)],
    ]
    t_comp = Table(comp_data, colWidths=[150, 370])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#EDF2F7')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_comp)
    story.append(Spacer(1, 12))
    
    # SECTION 3: Accused Details
    story.append(Paragraph("3. Accused / Suspect Profile", section_title_style))
    acc = entities.get("accused", {})
    acc_data = [
        [Paragraph("Full Name", cell_bold), Paragraph(acc.get("name", "N/A"), cell_normal)],
        [Paragraph("Relation", cell_bold), Paragraph(acc.get("relation", "N/A"), cell_normal)],
        [Paragraph("Age", cell_bold), Paragraph(str(acc.get("age", "N/A")), cell_normal)],
        [Paragraph("Resident Address", cell_bold), Paragraph(acc.get("address", "N/A"), cell_normal)],
    ]
    t_acc = Table(acc_data, colWidths=[150, 370])
    t_acc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#EDF2F7')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_acc)
    story.append(Spacer(1, 12))
    
    # SECTION 4: Legal Reference & Officer Assigned
    story.append(Paragraph("4. Legal Statutes & Investigation Details", section_title_style))
    legal = entities.get("legal", {})
    io = entities.get("io", {})
    
    legal_data = [
        [Paragraph("Applicable Act", cell_bold), Paragraph(legal.get("act", "N/A"), cell_normal)],
        [Paragraph("Cited Sections", cell_bold), Paragraph(", ".join(legal.get("sections", [])), cell_normal)],
        [Paragraph("GD Entry Reference", cell_bold), Paragraph(legal.get("gd_entry", "N/A"), cell_normal)],
        [Paragraph("MLC Number Reference", cell_bold), Paragraph(legal.get("mlc_number", "N/A"), cell_normal)],
        [Paragraph("Prior Complaint (LC No)", cell_bold), Paragraph(legal.get("prior_lc", "N/A"), cell_normal)],
        [Paragraph("Assigned Beat No", cell_bold), Paragraph(legal.get("beat_number", "N/A"), cell_normal)],
        [Paragraph("Investigating Officer (I.O.)", cell_bold), Paragraph(f"{io.get('rank', 'SI')} {io.get('name', 'N/A')} (Badge: {io.get('badge', 'N/A')})", cell_normal)],
    ]
    t_legal = Table(legal_data, colWidths=[150, 370])
    t_legal.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#EDF2F7')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_legal)
    story.append(Spacer(1, 12))
    
    # SECTION 5: BNS Section Validation Report
    validations = legal.get("validation", [])
    if validations:
        story.append(Paragraph("5. Bharatiya Nyaya Sanhita (BNS) Validation Checks", section_title_style))
        
        # Table columns: Sec, Error Code, Severity, Message Details
        val_data = [
            [
                Paragraph("Section", cell_bold), 
                Paragraph("Result Code", cell_bold), 
                Paragraph("Severity", cell_bold), 
                Paragraph("Validation Message", cell_bold)
            ]
        ]
        
        for v in validations:
            sev = v.get("severity", "ok").lower()
            if sev == 'critical':
                sev_html = "<font color='#C53030'><b>CRITICAL</b></font>"
            elif sev == 'warning':
                sev_html = "<font color='#DD6B20'><b>WARNING</b></font>"
            else:
                sev_html = "<font color='#2F855A'><b>OK</b></font>"
                
            val_data.append([
                Paragraph(v.get("section", ""), cell_normal),
                Paragraph(v.get("error", ""), cell_normal),
                Paragraph(sev_html, cell_normal),
                Paragraph(v.get("message", ""), cell_normal),
            ])
            
        t_val = Table(val_data, colWidths=[70, 110, 70, 270])
        t_val.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#CBD5E0')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#A0AEC0')),
            ('PADDING', (0,0), (-1,-1), 5),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        story.append(t_val)
        
    doc.build(story)
    return path
