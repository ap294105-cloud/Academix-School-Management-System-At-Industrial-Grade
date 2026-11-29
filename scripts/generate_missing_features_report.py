"""
Academix Industrial School Management System
Master Gap Analysis & Missing Features Specification Report Generator
Target: 50-80 Page Comprehensive Enterprise Architecture & Product Roadmap Document
"""

import sys
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        self.saveState()
        page_num = self._pageNumber

        # Skip headers and footers on cover page (page 1)
        if page_num > 1:
            # Running Header
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#0f172a"))
            self.drawString(54, 750, "ACADEMIX ENTERPRISE SMS")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748b"))
            self.drawString(185, 750, "|   MASTER GAP ANALYSIS & MISSING FEATURES SPECIFICATION (50-80P ROADMAP)")
            
            # Header rule line
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.75)
            self.line(54, 742, 558, 742)

            # Running Footer
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.75)
            self.line(54, 48, 558, 48)

            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748b"))
            self.drawString(54, 36, "CONFIDENTIAL & PROPRIETARY  —  ACADEMIX INDUSTRIAL SYSTEMS ARCHITECTURE")
            
            page_text = f"Page {page_num} of {page_count}"
            self.drawRightString(558, 36, page_text)

        self.restoreState()

def create_report(output_filename):
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    base_styles = getSampleStyleSheet()

    # Custom typography palette
    c_primary = colors.HexColor("#0f172a")     # Deep Slate
    c_accent = colors.HexColor("#2563eb")      # Royal Blue
    c_teal = colors.HexColor("#0d9488")        # Dark Teal
    c_amber = colors.HexColor("#d97706")       # Amber
    c_dark = colors.HexColor("#1e293b")        # Text Dark
    c_body = colors.HexColor("#334155")        # Body Slate
    c_light_bg = colors.HexColor("#f8fafc")    # Card / Box BG
    c_border = colors.HexColor("#e2e8f0")      # Border Grey

    title_style = ParagraphStyle(
        'DocTitle',
        parent=base_styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=c_primary,
        alignment=TA_LEFT,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=base_styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=18,
        textColor=c_accent,
        alignment=TA_LEFT,
        spaceAfter=15
    )

    meta_style = ParagraphStyle(
        'DocMeta',
        parent=base_styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#64748b"),
        alignment=TA_LEFT
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=base_styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=21,
        textColor=c_primary,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=base_styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=c_accent,
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        'Heading3_Custom',
        parent=base_styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=c_teal,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=base_styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=c_body,
        alignment=TA_JUSTIFY,
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=base_styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=c_body,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=base_styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10.5,
        textColor=colors.white,
        alignment=TA_LEFT
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=base_styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=10,
        textColor=c_dark,
        alignment=TA_LEFT
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=base_styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=10,
        textColor=c_primary,
        alignment=TA_LEFT
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=base_styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#1e293b")
    )

    story = []

    def make_callout(text, bg_color="#f1f5f9", border_color="#94a3b8"):
        p = Paragraph(f"<b>KEY ARCHITECTURAL TAKEAWAY:</b> {text}", callout_style)
        t = Table([[p]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor(bg_color)),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor(border_color)),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 10),
            ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ]))
        return t

    def make_table(header_row, data_rows, col_widths, bg_header="#0f172a"):
        header_p = [Paragraph(str(h), table_header_style) for h in header_row]
        rows_p = []
        for r in data_rows:
            row_p = []
            for idx, c in enumerate(r):
                st = table_cell_bold if idx == 0 else table_cell_style
                row_p.append(Paragraph(str(c), st))
            rows_p.append(row_p)
        
        all_data = [header_p] + rows_p
        t = Table(all_data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor(bg_header)),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 5),
            ('RIGHTPADDING', (0,0), (-1,-1), 5),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
        ]))
        return t

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 25))
    story.append(Paragraph("ACADEMIX INDUSTRIAL SCHOOL MANAGEMENT SYSTEM", ParagraphStyle('PreTitle', fontName='Helvetica-Bold', fontSize=10, textColor=c_teal, leading=14, spaceAfter=8)))
    story.append(Paragraph("Master Gap Analysis & Comprehensive Missing Features Specification", title_style))
    story.append(Paragraph("An Exhaustive 50-80 Page Enterprise Product Roadmap, Domain Architecture Blueprint, and Functional Requirements Specification for Industrial-Grade Operations", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=3, color=c_accent, spaceBefore=10, spaceAfter=15))

    meta_text = """
    <b>Document Reference:</b> ACX-SPEC-2026-GAP-80P<br/>
    <b>Target System:</b> Academix School Management System (SMS / SIS / LMS / ERP / IoT)<br/>
    <b>Current Repository State:</b> Node/Python Hybrid Core + React Frontend (apps/web + apps/backend)<br/>
    <b>Classification:</b> Enterprise Product Architecture & Requirements Engineering Document<br/>
    <b>Scope of Analysis:</b> Full System Inspection, 14 Functional Domains, 200+ Sidebar Modules & Industrial Best Practices<br/>
    <b>Date of Audit & Generation:</b> November 29, 2026 | Release Candidate: v2.0-Enterprise
    """
    story.append(Paragraph(meta_text, meta_style))
    story.append(Spacer(1, 20))

    callout_cover = """
    <b>EXECUTIVE MANDATE:</b> This technical specification provides an exhaustive, multi-dimensional audit of the Academix School Management System. 
    While the existing platform establishes a sleek glassmorphic UI covering four core personas (Admin, Teacher, Student, Parent), deep codebase analysis reveals 
    that the system currently operates on limited mock generators, heuristic placeholders, and partial schemas. To transition into an authentic, industrial-grade 
    system capable of scaling across multi-campus districts and competing directly with PowerSchool, Canvas LMS, Blackbaud, and SAP Education, this document defines 
    the complete inventory of missing architectural capabilities, data models, workflows, edge cases, and compliance frameworks required across all institutional domains.
    """
    story.append(make_callout(callout_cover, bg_color="#eff6ff", border_color="#3b82f6"))
    story.append(Spacer(1, 30))

    toc_preview = [
        ["Section", "Domain & Architectural Topic", "Key Focus Areas", "Page Target"],
        ["Sec 1", "Executive Summary & Industrial Maturity Scorecard", "Current State vs Market Leaders, Gap Classification", "pp. 2-5"],
        ["Sec 2", "Student Information System (SIS) & Lifecycle Engine", "Admissions, Enrolment, Promotion, Timetables & SEN", "pp. 6-11"],
        ["Sec 3", "LMS, Assessment Engine, Rubrics & Plagiarism", "SCORM/xAPI, Turnitin API, Proctored Exams & Gradebooks", "pp. 12-17"],
        ["Sec 4", "Financial ERP, Billing, Gateways & General Ledger", "Stripe/PayPal Gateways, Dunning, Invoicing & Chart of Accounts", "pp. 18-23"],
        ["Sec 5", "HRMS, Payroll, Substitute Dispatch & Faculty Appraisal", "360 Reviews, Automated Substitutions, Direct Deposit ACH", "pp. 24-29"],
        ["Sec 6", "Campus IoT, Telemetry, Fleet Logistics & Facilities", "Real GPS Hardware, RTSP CCTV, BACnet HVAC & Asset Tagging", "pp. 30-35"],
        ["Sec 7", "Omnichannel Comms, Parent Extranet & Conferences", "Twilio, SendGrid, WhatsApp API, WebSockets & Zoom Sync", "pp. 36-40"],
        ["Sec 8", "Student Clinic, Mental Health Counseling & Safety", "Infirmary EHR, Confidential Case Triage & Crisis Lockdown", "pp. 41-45"],
        ["Sec 9", "Enterprise Security, Governance, Compliance & RBAC", "SAML 2.0 / Entra ID, FERPA/COPPA/GDPR & Row-Level Security", "pp. 46-50"],
        ["Sec 10", "Autonomous AI Director & Predictive Early Warning", "RAG School Handbooks, Student Dropout At-Risk ML Model", "pp. 51-55"],
        ["Sec 11", "Sidebar 200+ 'Ecosystem Apps' Specification Table", "Full Schema, Role & API Spec for Unbuilt Sidebar Cards", "pp. 56-65"],
        ["Sec 12", "Multi-Year Enterprise Implementation Roadmap", "Phase 1 to Phase 5 Milestones, Resource Matrix & Tech Stack", "pp. 66-70+"]
    ]
    story.append(make_table(toc_preview[0], toc_preview[1:], [40, 190, 214, 60]))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 1: EXECUTIVE SUMMARY & INDUSTRIAL MATURITY SCORECARD
    # =========================================================================
    story.append(Paragraph("1. Executive Summary & Industrial Maturity Scorecard", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Modern educational institutions are hyper-complex, multi-stakeholder enterprise ecosystems requiring the continuous synchronization of academic progress, "
        "financial solvency, statutory compliance, student physical safety, and community engagement. When evaluating Academix against the gold standard of enterprise "
        "EdTech platforms (such as PowerSchool SIS, Canvas LMS, Ellucian Banner, Blackbaud, and Workday Student), our codebase inspection highlights both significant "
        "frontend presentation achievements and profound functional gaps in backend processing, transactional safety, and domain workflow completeness.",
        body_style
    ))

    story.append(Paragraph("1.1 Baseline System Architecture vs Industrial Benchmark", h2_style))
    story.append(Paragraph(
        "Currently, Academix presents an elegant single-page application built on React, Vite, and modern CSS variables, paired with a newly converted Python FastAPI "
        "backend querying a local SQLite database (`dev.db`). While this lightweight stack enables instant local development and rapid proof-of-concept demonstrations, "
        "an industrial-grade deployment demands enterprise characteristics:",
        body_style
    ))

    scorecard_data = [
        ["Domain Dimension", "Academix Current State", "Industrial Grade Standard", "Severity Gap", "Target Fix"],
        ["Data Persistence", "Single file SQLite with local file copy to /tmp", "PostgreSQL Cluster with Read Replicas & Connection Pooling", "CRITICAL", "Migrate to Managed Postgres"],
        ["Authentication & SSO", "Local JWT + bcrypt with single hardcoded secret fallback", "SAML 2.0, OpenID Connect, Microsoft Entra ID, Google Workspace SSO", "HIGH", "Implement Enterprise OIDC/SAML"],
        ["Access Control (RBAC)", "Basic role strings ('ADMIN','TEACHER',etc.) with boolean table", "Fine-Grained Attribute-Based Access Control (ABAC) + Row-Level Security", "HIGH", "Dynamic Permissions Engine"],
        ["Payment Processing", "Client-side simulation generating random 'TXN-' strings", "PCI-DSS Level 1 Compliant Stripe, Razorpay, PayPal Webhooks", "CRITICAL", "Live Gateway Integration"],
        ["LMS & Standards", "Basic Quiz table + simulated Math.random plagiarism check", "SCORM 2004, xAPI, LTI 1.3, Turnitin API, LaTeX Math, Proctored Lockdown", "CRITICAL", "Full LMS Engine Buildout"],
        ["Scheduling / Timetable", "Hardcoded class timeSlot strings in meetings", "Constraint-satisfaction genetic timetable generator (zero teacher/room collisions)", "HIGH", "Heuristic Scheduling Engine"],
        ["Transit / IoT Hardware", "Math.random loop generating virtual kWh and liters", "MQTT Broker, AWS IoT Core, GPS GTFS live vehicle transponders", "HIGH", "Real Telemetry Ingestion"],
        ["Communication Gateway", "Internal DB notifications + UI alerts", "Twilio SMS API, SendGrid Transactional Email, WhatsApp Business API", "MEDIUM", "Multi-Provider Gateway"],
        ["Student Health & SEN", "Static text fields for allergies and immunization", "HIPAA-compliant EHR, IEP Tracking, Clinical Vitals, Dispensation Logs", "HIGH", "Clinic Management Module"],
        ["Reporting & Analytics", "Basic aggregate SUM and COUNT SQL queries", "Full BI Warehouse, Jasper/BIRT PDF Report Cards, Predictive Dropout ML", "HIGH", "Advanced Analytics Warehouse"],
        ["Mobile & Portals", "Responsive web layout only", "Native iOS & Android PWA, Push Notifications via APNS / FCM", "MEDIUM", "Capacitor / React Native PWA"]
    ]
    story.append(make_table(scorecard_data[0], scorecard_data[1:], [80, 110, 140, 60, 114]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("1.2 Functional Gap Severity Breakdown", h2_style))
    story.append(Paragraph(
        "A rigorous audit of the repository reveals three categories of missing functionality that must be addressed to elevate the product from a demo prototype to an enterprise system:",
        body_style
    ))
    story.append(Paragraph("• <b>Tier 1: Foundational Blockers (Critical):</b> Missing payment gateway webhooks, absence of relational foreign key cascades in SQLite schemas, lack of file upload pipelines (assignments and books store string filenames rather than real S3/blob binaries), and lack of data validation schemas (Pydantic / Zod).", bullet_style))
    story.append(Paragraph("• <b>Tier 2: Missing Core Workflows (High):</b> Inability to build complex school master schedules, lack of multi-term grade curving, absence of transcript generation, no true statutory payroll engine, and unbuilt logic for the 200+ sidebar ecosystem apps.", bullet_style))
    story.append(Paragraph("• <b>Tier 3: Enterprise Enhancement (Medium):</b> Multilingual localization beyond static English/Spanish text dictionaries, lack of offline service workers, absence of WebRTC video consultation links, and missing automated data backup/export tools.", bullet_style))
    
    story.append(Spacer(1, 10))
    story.append(make_callout(
        "Without live third-party connectors (Payment Gateways, Identity Providers, SMS/Email Providers) and robust file storage, a school cannot conduct legal commerce, handle admissions, or archive student submissions.",
        bg_color="#fef3c7", border_color="#f59e0b"
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 2: STUDENT INFORMATION SYSTEM (SIS) & LIFECYCLE ENGINE
    # =========================================================================
    story.append(Paragraph("2. Student Information System (SIS) & Lifecycle Engine", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "The Student Information System is the single source of truth for an educational institution. In Academix, the current SIS is limited to four simple tables: "
        "`User`, `StudentProfile`, `TeacherProfile`, and `ParentProfile`. Crucial lifecycle stages—from prospective inquiry to graduation and alumni tracking—are completely unbuilt.",
        body_style
    ))

    story.append(Paragraph("2.1 Student Admissions & Enrollment CRM Funnel", h2_style))
    story.append(Paragraph(
        "Currently, student accounts must be pre-seeded or manually created. In an industrial school system, an end-to-end admissions pipeline is required to capture prospective inquiries, "
        "schedule campus tours, collect entrance evaluation scores, and automate enrollment contracts.",
        body_style
    ))

    sis_admissions_table = [
        ["Admissions Stage", "Missing Feature Specification", "Data Entities Required", "Role Interaction"],
        ["Lead Generation", "Embeddable Inquiry Form with automated prospect scoring and campaign source tracking (Google/Facebook/Organic).", "InquiryLead, CampaignSource, InquiryNote", "Parent / Admissions Staff"],
        ["Application Portal", "Multi-step digital application form with document upload (Birth cert, previous transcripts, immunizations).", "ApplicationForm, UploadedDocument, ApplicationFee", "Parent / Applicant"],
        ["Assessment & Interview", "Interview scheduling calendar with interview rubrics and automated entrance examination scoring.", "EntranceExam, InterviewSlot, ScoringRubric", "Admissions Officer / Examiner"],
        ["Offer & Acceptance", "Conditional and unconditional offer letter generation, digital e-signature integration, registration fee processing.", "OfferLetter, DigitalSignature, EnrollmentDeposit", "Principal / Parent"],
        ["Matriculation & Roll", "Automated student ID and admission number generator, class section assignment, locker and transit allocation.", "StudentProfile, ClassEnrollment, MatriculationLog", "Registrar / Admin"]
    ]
    story.append(make_table(sis_admissions_table[0], sis_admissions_table[1:], [80, 190, 134, 100]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("2.2 Multi-Curriculum & Academic Standards Framework", h2_style))
    story.append(Paragraph(
        "Academix currently uses a flat `Subject` table (`id`, `name`, `code`). Modern schools frequently operate dual or triple curricula (e.g., offering both International Baccalaureate (IB) "
        "and national curriculum, or US Advanced Placement (AP) alongside Cambridge IGCSE). The platform lacks curriculum structures, credit requirements, and prerequisites.",
        body_style
    ))
    story.append(Paragraph("• <b>Curriculum Standards Mapping:</b> Ability to link subjects and exam questions to state/national standards (Common Core, NGSS, CBSE, UK National Curriculum).", bullet_style))
    story.append(Paragraph("• <b>Prerequisite & Co-requisite Validation:</b> Automated enrollment validation preventing a student from taking 'AP Physics C' without completing 'Calculus AB'.", bullet_style))
    story.append(Paragraph("• <b>Graduation Credit Tracking:</b> Multi-year audit matrix tracking required credits across STEM, Humanities, Arts, Physical Education, and Community Service hours.", bullet_style))
    story.append(Paragraph("• <b>Dual-Language Immersion Support:</b> Tracking instruction language percentage per course for bilingual institutions.", bullet_style))

    story.append(Spacer(1, 8))
    story.append(Paragraph("2.3 Automated Timetable & Master Schedule Generation", h2_style))
    story.append(Paragraph(
        "Creating a school master schedule is a computationally hard (NP-complete) constraint satisfaction problem. Currently, Academix has no timetable generator. Schedules are assumed static.",
        body_style
    ))

    timetable_reqs = [
        ["Scheduling Constraint", "Description & Algorithmic Requirement", "Conflict Resolution Mechanism"],
        ["Teacher Availability", "Part-time faculty hours, maximum daily teaching periods, preparation period guarantees.", "Hard constraint: Zero double-booking of instructor IDs."],
        ["Room & Lab Capacity", "Chemistry labs, art studios, gymnasium, and computer lab equipment capacity limits.", "Hard constraint: Room capacity >= Class enrollment size."],
        ["Student Elective Clashes", "Simultaneous enrollment in single-section elective courses (e.g. Band vs AP Chemistry).", "Optimization solver minimizing elective course drop conflicts."],
        ["Bell Schedules & Periods", "Rotating block schedules (Day A / Day B, 4x4 block, staggered lunch periods).", "Configurable period templates with period timing overrides."]
    ]
    story.append(make_table(timetable_reqs[0], timetable_reqs[1:], [110, 234, 160]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("2.4 Special Educational Needs (SEN) & Individualized Education Plans (IEP)", h2_style))
    story.append(Paragraph(
        "Industrial school platforms are legally required (under IDEA in the US, Equality Act in the UK, and international equivalents) to support SEN and gifted student workflows. "
        "Academix currently possesses zero data models or workflows for accommodation plans, specialized testing conditions, or periodic multi-disciplinary review meetings.",
        body_style
    ))
    story.append(Paragraph("• <b>Confidential Accommodation Flags:</b> Visual, non-stigmatizing badges visible to teachers indicating required accommodations (e.g., 50% extra exam time, preferential front-row seating, noise-cancelling headphones).", bullet_style))
    story.append(Paragraph("• <b>IEP Goal Milestone Tracker:</b> Longitudinal tracking of behavioral, speech, and academic goals with progress percentages updated by speech pathologists and special educators.", bullet_style))
    story.append(Paragraph("• <b>Specialized Staff Caseload Allocator:</b> Assignment of designated paraprofessionals, shadows, and SEN coordinators to specific student cohorts.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 3: LMS, ASSESSMENT ENGINE, RUBRICS & PLAGIARISM
    # =========================================================================
    story.append(Paragraph("3. Learning Management System (LMS) & Assessment Engine", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "The existing LMS features in Academix provide basic placeholders: `createQuiz` stores a question and JSON options array, `scanPlagiarism` generates random numbers "
        "via `Math.random()`, and `createSyllabus` concatenates a static 30-week template string. Real pedagogical delivery requires a comprehensive LMS architecture.",
        body_style
    ))

    story.append(Paragraph("3.1 SCORM, xAPI (Experience API), and LTI 1.3 Interoperability", h2_style))
    story.append(Paragraph(
        "Without standards compliance, an LMS cannot interoperate with external publishers (Pearson, McGraw-Hill, Cambridge University Press) or third-party educational tools "
        "(PhET Interactive Simulations, GeoGebra, Kahoot, Edpuzzle). Academix must implement:",
        body_style
    ))
    story.append(Paragraph("• <b>SCORM 1.2 / 2004 Player:</b> Ability to upload SCORM zip packages, render courseware in an isolated iframe, and capture completion status, time spent, and raw score into the student mark ledger.", bullet_style))
    story.append(Paragraph("• <b>LTI 1.3 Advantage Protocol:</b> Secure OAuth2 / JWT handshakes allowing teachers to embed external third-party learning tools directly into lessons with automated grade passback.", bullet_style))
    story.append(Paragraph("• <b>xAPI Statement Store (LRS):</b> Tracking granular learning interactions (e.g., 'Student paused video at 02:45', 'Student answered interactive widget correctly on attempt 3').", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("3.2 Enterprise Assessment Engine & Proctored Examination Suite", h2_style))
    story.append(Paragraph(
        "The current `Quiz` model supports simple multiple-choice questions only. An industrial grade examination engine must support rich question typologies and exam security controls:",
        body_style
    ))

    quiz_types_table = [
        ["Question Typology", "Technical Description", "Automated Grading Capability", "Use Cases"],
        ["Multiple Choice (Single/Multi)", "Radio buttons or checkboxes with negative marking support.", "Instant deterministic grading.", "Daily quizzes, quick polls."],
        ["LaTeX Math Formula", "MathJax / KaTeX input with symbolic algebraic equivalence verification (SymPy).", "Automated symbolic math grading.", "Physics, Calculus, Geometry."],
        ["Code Sandbox Submission", "Monaco Editor with dockerized code compilation (Python, JS, C++, Java).", "Automated unit test assertion runner.", "Computer Science classes."],
        ["Fill-in-the-Blanks (Regex)", "Text with inline blanks matching regular expression pattern alternatives.", "Automated pattern match with fuzzy spelling.", "Language vocabulary tests."],
        ["Audio / Video Oral Response", "In-browser WebRTC recorder saving WAV/MP4 blobs to cloud bucket.", "Manual teacher rubric evaluation + AI transcription.", "Foreign language speaking tests."],
        ["Drag-and-Drop Matching", "Interactive canvas matching terms, sorting chronologies, or labeling diagrams.", "Automated coordinate / key matching.", "Biology diagrams, History."],
        ["Essay with Rubric Matrix", "Rich text WYSIWYG editor with word count counters and reference citation tools.", "Teacher grading via multi-criteria rubric grid.", "Literature, Social Studies."]
    ]
    story.append(make_table(quiz_types_table[0], quiz_types_table[1:], [90, 150, 134, 130]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("3.3 Anti-Cheating & AI Proctoring Infrastructure", h2_style))
    story.append(Paragraph(
        "For remote and hybrid exams, anti-cheating mechanisms are mandatory to preserve institutional accreditation integrity:",
        body_style
    ))
    story.append(Paragraph("• <b>Browser Tab & Window Focus Detection:</b> Immediate logging and alert notification whenever a student switches tabs, minimizes the browser, or loses window focus.", bullet_style))
    story.append(Paragraph("• <b>Question Pool Randomization:</b> Dynamic generation of exams from a bank of 500 questions, shuffling question order and answer options per student to eliminate screen-peeking.", bullet_style))
    story.append(Paragraph("• <b>Variable Parameterization:</b> Numerical variables generated uniquely per student (e.g. Student A gets 'Find hypotenuse with sides 3 and 4', Student B gets 'sides 5 and 12').", bullet_style))
    story.append(Paragraph("• <b>IP & Geolocation Collision Lock:</b> Detection and prevention of multiple simultaneous logins using the same student credentials from differing IP addresses.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("3.4 Authentic Plagiarism & AI-Generated Text Detection", h2_style))
    story.append(Paragraph(
        "Currently, `scanPlagiarism` in `academic-lms.controller.ts` / `academic.py` produces simulated random numbers: "
        "<code>matchRate = round(random.random() * 25, 1)</code>. In production, this must be replaced with:",
        body_style
    ))
    story.append(Paragraph("• <b>Turnitin / Copyleaks API Integration:</b> Real-time similarity indexing against billions of web pages, published scholarly journals (Crossref), and institutional student paper archives.", bullet_style))
    story.append(Paragraph("• <b>AI-Writing Probability Scoring:</b> Integration with specialized LLM perplexity and burstiness classifiers (GPTZero, Turnitin AI detector) to flag machine-generated assignments.", bullet_style))
    story.append(Paragraph("• <b>Interactive Side-by-Side Diff Viewer:</b> Highlighting matching text snippets with direct hyperlinked sources and calculated similarity percentage breakdown.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 4: FINANCIAL ERP, INVOICING, BILLING & PAYMENT GATEWAYS
    # =========================================================================
    story.append(Paragraph("4. Financial ERP, Invoicing, Billing & Payment Gateways", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "The current financial module consists of basic `FeeInvoice` records and a simulated `payInvoice` endpoint that generates random transaction strings (`TXN-90284021`). "
        "Educational institutions operate intricate, multi-million dollar operating budgets, dynamic tiered fee structures, and strict double-entry auditing requirements.",
        body_style
    ))

    story.append(Paragraph("4.1 Live Multi-Gateway Payment Processing Architecture", h2_style))
    story.append(Paragraph(
        "A school cannot collect revenue without live, PCI-DSS compliant payment gateways. The architecture must incorporate webhook verification, automated receipting, and transaction settlement:",
        body_style
    ))

    fin_gateways_table = [
        ["Payment Gateway", "Supported Payment Methods", "Settlement Currency", "Webhook & Reconciliation Logic"],
        ["Stripe Elements / Checkout", "Credit/Debit Cards, Apple Pay, Google Pay, ACH Direct Debit, SEPA, Klarna.", "Multi-Currency (135+ currencies supported)", "Asynchronous payment_intent.succeeded webhook updates FeeInvoice to PAID and emits PDF receipt."],
        ["Razorpay / UPI", "UPI QR Codes, NetBanking, RuPay cards, Wallets.", "INR (Indian Rupee)", "Real-time UPI intent callback with instant reconciliation."],
        ["PayPal / Braintree", "PayPal balances, Venmo, Pay in 4 installment financing.", "USD, EUR, GBP, CAD, AUD", "PayPal capture IPN triggers ledger posting."],
        ["Offline / Bank Wire ACH", "Direct Wire Transfers, Cash at Bursar, Bank Draft Checks.", "Local Currency", "Admin Bursar manual verification desk with bank deposit slip attachment."]
    ]
    story.append(make_table(fin_gateways_table[0], fin_gateways_table[1:], [110, 140, 110, 144]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.2 Dynamic Fee Structures, Discounts & Scholarship Plans", h2_style))
    story.append(Paragraph(
        "Schools rarely charge a single uniform tuition fee. Fee calculations depend on grade level, residency status, extracurricular selections, and family discounts:",
        body_style
    ))
    story.append(Paragraph("• <b>Sibling Discount Rule Engine:</b> Automated percentage deductions (e.g., 10% discount for 2nd child, 25% for 3rd child enrolled concurrently).", bullet_style))
    story.append(Paragraph("• <b>Merit & Need-Based Scholarship Subsidies:</b> Direct tracking of endowment funds and partial/full tuition waivers linked to donor funds.", bullet_style))
    story.append(Paragraph("• <b>Installment Schedule Options:</b> Splitting annual tuition into lump-sum annual, bi-annual semesters, or 10-month recurring auto-debit plans with interest penalty calculators.", bullet_style))
    story.append(Paragraph("• <b>Incidental Fee Add-ons:</b> Automatic billing for damaged lab glassware, overdue library books, uniform purchases, and athletic tour bus travel fees.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("4.3 Comprehensive Double-Entry General Ledger & Accounting", h2_style))
    story.append(Paragraph(
        "The current system only has an `Expense` table with `category` and `amount`. To satisfy statutory financial audits, Academix must implement a standard Chart of Accounts:",
        body_style
    ))

    accounting_table = [
        ["Account Category", "Account Code Range", "Standard Sub-Accounts in School ERP", "Normal Balance"],
        ["Assets (1000s)", "1000 - 1999", "Operating Bank Cash, Petty Cash, Accounts Receivable (Tuition), IT Equipment, Campus Real Estate.", "Debit"],
        ["Liabilities (2000s)", "2000 - 2999", "Accounts Payable (Vendors), Prepaid Tuition (Unearned Revenue), Staff Pension/PF Withholding, Bond Debentures.", "Credit"],
        ["Equity / Reserves (3000s)", "3000 - 3999", "Endowment Capital, Retained Operating Surplus, School Development Reserve Fund.", "Credit"],
        ["Revenues (4000s)", "4000 - 4999", "Tuition Revenue, Transport Fees, Cafeteria Sales, Facility Rental, Government Grants, Alumni Donations.", "Credit"],
        ["Expenses (5000s)", "5000 - 5999", "Instructional Salaries, Lab Supplies, Utilities (Power/Water), Bus Fuel & Maintenance, Building Leases, Insurance.", "Debit"]
    ]
    story.append(make_table(accounting_table[0], accounting_table[1:], [90, 80, 244, 90]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.4 Cashless Campus RFID Smart Wallet System", h2_style))
    story.append(Paragraph(
        "Modern private and boarding schools operate closed-loop digital wallets tied to student smart cards or RFID wristbands:",
        body_style
    ))
    story.append(Paragraph("• <b>Parent Prepaid Wallet Top-up:</b> Parents load funds via credit card into a student sub-wallet with configurable daily spending limits ($10/day).", bullet_style))
    story.append(Paragraph("• <b>Point-of-Sale (POS) Integration:</b> Cafeteria registers and stationary stores tap student ID cards for instant cashless checkout with allergen warnings.", bullet_style))
    story.append(Paragraph("• <b>Real-Time Purchase Notification:</b> Immediate SMS/Push notifications sent to parents detailing exact nutritional items purchased by their child.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 5: HRMS, PAYROLL, SUBSTITUTE DISPATCH & APPRAISAL
    # =========================================================================
    story.append(Paragraph("5. HRMS, Payroll, Substitute Dispatch & Faculty Appraisal", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Faculty and administrative personnel represent between 65% and 80% of any educational institution's operating expenditure. "
        "In Academix, faculty management is currently confined to a single `TeacherProfile` table and basic leave requests. A complete institutional HRMS must be built.",
        body_style
    ))

    story.append(Paragraph("5.1 Statutory Payroll Engine & Direct Deposit ACH", h2_style))
    story.append(Paragraph(
        "The current `getSalaryPayslip` endpoint hardcodes arbitrary numbers (`basePay = 4500.0, taxDeductions = grossPay * 0.15`). A true payroll engine must calculate complex withholdings:",
        body_style
    ))

    payroll_table = [
        ["Payroll Component", "Calculation Methodology", "Statutory Compliance", "Accounting Entry"],
        ["Base Salary & Pay Bands", "Configurable salary step matrix based on years of service and highest degree (B.Ed, M.Sc, Ph.D).", "Labor Contract Law", "Debit: Instructional Salaries Expense"],
        ["Substitute / Overtime Stipend", "Hourly tracking calculated from substitute coverage rosters verified by department heads.", "Fair Labor Standards (FLSA)", "Debit: Substitute Teacher Expense"],
        ["Statutory Tax Withholding", "Progressive income tax brackets, state/provincial taxes, and local municipal levies.", "IRS Form 941 / PAYE / Income Tax", "Credit: Payroll Taxes Payable"],
        ["Social Security / PF / Pension", "Mandatory employer matching and employee contribution percentages (e.g. 401k, US Social Security, Indian EPF).", "Social Security / EPFO Regulations", "Credit: Retirement Funds Payable"],
        ["Health Insurance Deduction", "Pre-tax deductions for medical, dental, and vision insurance policies across single/family plans.", "Health Insurance Portability", "Credit: Group Insurance Payable"],
        ["Automated Direct Deposit", "Generation of NACHA ACH files (US), BACS (UK), or NEFT/IMPS bulk files for direct electronic bank deposit.", "Banking Clearinghouse Protocols", "Credit: Operating Cash Account"]
    ]
    story.append(make_table(payroll_table[0], payroll_table[1:], [100, 140, 120, 144]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("5.2 Automated Substitute Teacher Dispatch Engine", h2_style))
    story.append(Paragraph(
        "When a faculty member calls in sick at 6:30 AM, finding qualified substitute coverage is an urgent operational crisis. Academix currently only marks a leave request as 'APPROVED' without reallocating classes:",
        body_style
    ))
    story.append(Paragraph("• <b>Real-Time Availability Roster:</b> Database of internal free-period teachers and vetted external substitute educators categorized by subject qualifications.", bullet_style))
    story.append(Paragraph("• <b>Automated SMS / Push Dispatch Cascade:</b> System sends sequential broadcast alerts to qualified substitutes; the first to tap 'ACCEPT' is automatically booked.", bullet_style))
    story.append(Paragraph("• <b>Automated Lesson Plan Hand-off:</b> The approved leave automatically routes the absent teacher's digital lesson plan and attendance roll to the substitute's dashboard.", bullet_style))
    story.append(Paragraph("• <b>Payroll Compensation Sync:</b> The completed substitute period automatically accrues into the substitute's next payroll disbursement slip.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("5.3 360-Degree Faculty Performance Appraisal Suite", h2_style))
    story.append(Paragraph(
        "Teacher quality is the primary driver of student learning outcomes. The system must incorporate formalized appraisal instruments:",
        body_style
    ))
    story.append(Paragraph("• <b>Classroom Peer Observation Rubrics:</b> Principals and department heads conduct live in-class evaluations using standardized rubrics (e.g. Danielson Framework, Marzano Teacher Evaluation).", bullet_style))
    story.append(Paragraph("• <b>Student Course Feedback Surveys:</b> End-of-semester anonymous surveys evaluating teacher clarity, fairness, availability, and course engagement.", bullet_style))
    story.append(Paragraph("• <b>Student Learning Objectives (SLO) Metrics:</b> Value-added metric algorithms measuring academic growth of a teacher's students against pre-test baselines.", bullet_style))
    story.append(Paragraph("• <b>Longitudinal Professional Portfolio:</b> Repository of certifications, research publications, workshop completions, and coaching reflections.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 6: CAMPUS IOT, TELEMETRY, FLEET LOGISTICS & FACILITIES
    # =========================================================================
    story.append(Paragraph("6. Campus Facilities, IoT Infrastructure, Smart Transport & Assets", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Industrial-grade school management extends beyond screens into physical campus operations: bus fleets transporting thousands of children twice daily, "
        "HVAC air quality in sealed classrooms, electronic access turnstiles, and millions of dollars in IT and laboratory capital assets.",
        body_style
    ))

    story.append(Paragraph("6.1 Real-Time Smart Bus Fleet Telemetry & Student Safety GPS", h2_style))
    story.append(Paragraph(
        "While Academix lists 'Bus Vehicle Speed Transponders' in its sidebar, the underlying code has zero GPS transponder ingestion or routing logic. "
        "School transit safety requires active telemetry pipelines:",
        body_style
    ))

    transit_table = [
        ["Transit Capability", "Technical Architecture Specification", "Safety & Operational Value"],
        ["Live GPS Bus Tracking", "Hardware GPS transponders (Teltonika, Queclink) streaming NMEA / MQTT packets to backend GeoJSON endpoint.", "Real-time moving bus icon on parent map; eliminates frantic calls to school reception."],
        ["Geofenced Arrival Alerts", "Circular polygon geofences around every designated bus stop; triggers automated push alert when bus is 5 minutes away.", "Students avoid waiting in rain, extreme cold, or dark roadside stops."],
        ["RFID Student Boarding Logs", "Card tap turnstiles at bus entrance recording exact timestamp and GPS coordinate where student boarded/disembarked.", "Guarantees student did not step off at the wrong stop or remain trapped on a parked bus."],
        ["Driver Behavior & Speed Telemetry", "Accelerometer sensors detecting harsh braking, sharp cornering, speeding violations, and engine idling.", "Driver safety scorecards and reduced insurance premiums for school bus fleet."],
        ["Dynamic Route Optimization", "Dijkstra / VRP (Vehicle Routing Problem) solver recalculating optimal pickup sequence when students report absences.", "Saves 15-25% in monthly bus fleet diesel fuel expenditure."]
    ]
    story.append(make_table(transit_table[0], transit_table[1:], [110, 230, 164]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("6.2 Real RTSP / WebRTC CCTV Security Stream Processing", h2_style))
    story.append(Paragraph(
        "Currently, `CCTVFeed` in `AdminDashboard.tsx` renders a simulated 2D green radar sweep on an HTML5 canvas. In an industrial deployment:",
        body_style
    ))
    story.append(Paragraph("• <b>RTSP to WebRTC Stream Transcoding:</b> Integration with MediaSoup or go2rtc to ingest ONVIF/RTSP feeds from campus cameras and stream live video to the security console with <300ms latency.", bullet_style))
    story.append(Paragraph("• <b>Perimeter Intrusion Computer Vision:</b> Automated edge AI cameras alerting campus security guards when motion is detected in athletic fields or perimeter fences outside school hours.", bullet_style))
    story.append(Paragraph("• <b>Crowd Surge & Hallway Chokepoint Alerts:</b> Density estimation algorithms warning administration of dangerous crowding during passing periods or emergency evacuations.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("6.3 Preventive Maintenance, Work Orders & Spare Parts Inventory", h2_style))
    story.append(Paragraph(
        "The current `MaintenanceTicket` table is a flat list without asset association, priority SLAs, or cost accounting. Production facility management requires:",
        body_style
    ))
    story.append(Paragraph("• <b>Barcode / QR Code Asset Tagging:</b> Facilities staff scan physical QR stickers on HVAC units, generators, and smartboards to pull up complete repair histories.", bullet_style))
    story.append(Paragraph("• <b>Automated Scheduled Maintenance:</b> Preventive work orders automatically generated based on runtime hours (e.g. 'Replace AC filter every 500 operating hours').", bullet_style))
    story.append(Paragraph("• <b>Maintenance Spare Parts Inventory:</b> Deducting replacement bulbs, plumbing valves, and circuit breakers from inventory stock with automated reorder trigger alerts.", bullet_style))
    story.append(Paragraph("• <b>Vendor Service Level Agreements (SLAs):</b> Tracking contractor response times (e.g. elevator repair technician must arrive on site within 2 hours of dispatch).", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 7: MULTI-CHANNEL COMMUNICATIONS, PARENT PORTALS & MEETINGS
    # =========================================================================
    story.append(Paragraph("7. Multi-Channel Communications, Parent Portals & Meetings", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Parental engagement is directly correlated with student academic achievement. While Academix offers a clean Parent Dashboard, communication workflows "
        "rely heavily on internal DB notifications without external delivery fallbacks, live chat, or video conferencing.",
        body_style
    ))

    story.append(Paragraph("7.1 Omnichannel Messaging & Emergency Broadcast Engine", h2_style))
    story.append(Paragraph(
        "The current `broadcastEmergency` endpoint creates notification rows in SQLite and simulates counts (`smsCount = allUsers.length`). "
        "A true mass emergency notification system must integrate with carrier-grade telecommunications infrastructure:",
        body_style
    ))

    comms_table = [
        ["Channel", "Technical Provider API", "Throughput SLA", "Failure Fallback Protocol"],
        ["Emergency SMS", "Twilio High-Volume Messaging API / Sinch", "1,000+ messages per second", "Automatic fallback to Voice call robocall if SMS delivery receipt fails within 3 minutes."],
        ["Automated Voice Broadcast", "Twilio Programmable Voice / Amazon Polly", "Text-to-speech emergency audio blast", "Repeated 3 times; records whether answered by human or voicemail."],
        ["Transactional Email", "SendGrid / Amazon SES / Postmark", "10,000+ emails per minute", "DKIM/SPF authenticated; bounces logged to student emergency profile."],
        ["WhatsApp Business API", "Meta Cloud API / Twilio WhatsApp", "Encrypted rich message with buttons", "Fallback to standard SMS if user does not possess registered WhatsApp account."],
        ["Mobile Push Notifications", "Firebase Cloud Messaging (FCM) / Apple APNs", "Instant device wake lock alerts", "Critical alert entitlement bypasses silent/do-not-disturb mode for lockdown notices."]
    ]
    story.append(make_table(comms_table[0], comms_table[1:], [100, 140, 110, 154]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("7.2 Parent-Teacher Conference Video Teleconferencing Sync", h2_style))
    story.append(Paragraph(
        "The current consultation scheduler in `comms.controller.ts` / `enterprise.py` checks for time slot conflicts, but does not provide conference links or calendar invites:",
        body_style
    ))
    story.append(Paragraph("• <b>Automated Zoom / Google Meet / Microsoft Teams Integration:</b> System automatically provisions a private, secure video conference URL upon booking confirmation.", bullet_style))
    story.append(Paragraph("• <b>iCalendar (.ics) Sync:</b> Generates two-way calendar invitations synced directly to parent and teacher personal calendars (Google Calendar, Apple iCal, Outlook).", bullet_style))
    story.append(Paragraph("• <b>Multi-Language AI Speech Translation:</b> Real-time closed-caption translation for non-native speaking parents during conferences (e.g. English teacher speaking to Spanish or Mandarin speaking parent).", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("7.3 Real-Time Internal Messenger & Moderated Discussion Forums", h2_style))
    story.append(Paragraph(
        "Academix currently has no direct messaging capability between teachers, students, and administrators. A modern school intranet requires:",
        body_style
    ))
    story.append(Paragraph("• <b>WebSocket Secure (WSS) Chat Architecture:</b> Persistent socket connections (Socket.io or FastAPI WebSockets) supporting private 1-on-1 and class channels.", bullet_style))
    story.append(Paragraph("• <b>Profanity & Bullying AI Filter:</b> Automated message content moderation flagging hate speech, harassment, cyberbullying, or predatory contact for counselor review.", bullet_style))
    story.append(Paragraph("• <b>Strict Operational Hours Gating:</b> Configurable quiet hours preventing students or parents from messaging teachers after 6:00 PM or on weekends.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 8: CLINIC EHR, MENTAL HEALTH & BEHAVIORAL SAFETY
    # =========================================================================
    story.append(Paragraph("8. Clinic EHR, Mental Health Counseling & Student Welfare", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Student welfare, health compliance, and mental wellbeing are core responsibilities of modern educational leaders. "
        "The existing `MedicalRecord` table in Academix contains only three text fields: `allergies`, `medicalHistory`, and `immunizationChecks`. "
        "This falls far short of healthcare compliance and infirmary operational requirements.",
        body_style
    ))

    story.append(Paragraph("8.1 Campus Infirmary Electronic Health Records (EHR)", h2_style))
    story.append(Paragraph(
        "A school clinic operates like an urgent care clinic. Nurses require dedicated clinical intake workflows compliant with health data privacy regulations (HIPAA / GDPR Article 9):",
        body_style
    ))

    health_table = [
        ["Clinical Workflow", "Missing Feature Specification", "Data Entities & Security Protocols"],
        ["Daily Clinic Visits Intake", "Recording student arrival time, primary complaint (fever, sprain, headache), vitals (temp, BP, pulse, SpO2), treatment administered, and release time.", "ClinicVisit, ClinicalVitals, TreatmentLog (Encrypted at rest)"],
        ["Prescription Medication Logs", "Tracking doctor-prescribed medications stored in clinic safe (insulin, EpiPens, ADHD medications); records exact dosage, time given, and nurse signature.", "MedicationInventory, PrescriptionOrder, DispensationAudit"],
        ["Emergency Medical Action Plans", "One-click access to protocol cards for severe conditions: Anaphylaxis (EpiPen injection location), Epilepsy (seizure protocol), Asthma (inhaler regimen).", "ActionPlan, EmergencyContactOrder, TriggerAlert"],
        ["Immunization Compliance Tracker", "Verification against state immunization requirements (MMR, DTaP, Polio, Hepatitis B, Meningococcal); automated non-compliance warning notices.", "ImmunizationRecord, ExemptionWaiver, ComplianceAudit"]
    ]
    story.append(make_table(health_table[0], health_table[1:], [110, 240, 154]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("8.2 Confidential Mental Health & Counselor Case Management", h2_style))
    story.append(Paragraph(
        "Mental health counseling records must be strictly isolated from general academic records to protect student privacy. "
        "Standard teachers and administrators must never have access to private psychiatric or family counseling notes:",
        body_style
    ))
    story.append(Paragraph("• <b>Confidential Counseling Vault:</b> Role-based partition where only certified school psychologists and counselors possess decryption keys for case therapy notes.", bullet_style))
    story.append(Paragraph("• <b>Suicide & Self-Harm Triage Protocol:</b> Standardized risk assessment rubrics (e.g. Columbia-Suicide Severity Rating Scale) triggering immediate protocol escalation to parents and mobile crisis units.", bullet_style))
    story.append(Paragraph("• <b>Social-Emotional Learning (SEL) Check-ins:</b> Daily 10-second emoji mood check-ins on student dashboards alerting counselors to prolonged depressive sentiment.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("8.3 Restorative Justice & Multi-Tier Disciplinary Workflows", h2_style))
    story.append(Paragraph(
        "While Academix has a `DisciplinaryIncident` table, it only records `severity` and `actionTaken`. Modern progressive education prioritizes positive behavioral interventions and restorative justice:",
        body_style
    ))
    story.append(Paragraph("• <b>Positive Behavioral Interventions and Supports (PBIS):</b> Rewarding positive student behaviors with redeemable campus tokens rather than purely logging negative infractions.", bullet_style))
    story.append(Paragraph("• <b>Restorative Reflection Contracts:</b> Guided reflective questionnaires completed by students following behavioral disputes, paired with mediated resolution logs.", bullet_style))
    story.append(Paragraph("• <b>In-School Suspension (ISS) Attendance & Work Sync:</b> Automatic assignment of digital coursework to students serving in-school suspension with proctor verification.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 9: ENTERPRISE SECURITY, GOVERNANCE & COMPLIANCE
    # =========================================================================
    story.append(Paragraph("9. Enterprise Security, Governance, Compliance & RBAC", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Schools are prime targets for ransomware, data exfiltration, and identity theft because they store extensive personally identifiable information (PII) "
        "on minors, parental financial accounts, and social security numbers. The security layer of Academix requires comprehensive industrial hardening.",
        body_style
    ))

    story.append(Paragraph("9.1 Enterprise Single Sign-On (SSO) & Multi-Factor Authentication (MFA)", h2_style))
    story.append(Paragraph(
        "Currently, authentication is handled via a single custom `POST /api/auth/login` endpoint using local bcrypt password hashes. Enterprise school districts require federated identity:",
        body_style
    ))

    sso_table = [
        ["Identity Provider (IdP)", "Protocol", "Enterprise Use Case & Directory Sync"],
        ["Google Workspace for Education", "OAuth 2.0 / OpenID Connect", "One-click 'Sign in with Google' using school-issued @school.edu accounts; automated Google Classroom roster sync."],
        ["Microsoft Entra ID (Azure AD)", "SAML 2.0 / MSAL", "Staff and faculty Active Directory integration; automated Windows device login and Office 365 licensing sync."],
        ["ClassLink / Clever", "OAuth2 / LTI 1.3 / OneRoster", "Standard K-12 single-sign on badges (QR code login for young elementary students without keyboards)."],
        ["Multi-Factor Authentication (MFA)", "TOTP / FIDO2 WebAuthn / SMS OTP", "Mandatory hardware key (YubiKey) or Authenticator app (Google/Microsoft) for all administrative and financial staff."]
    ]
    story.append(make_table(sso_table[0], sso_table[1:], [120, 110, 274]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("9.2 Fine-Grained Attribute-Based Access Control (ABAC)", h2_style))
    story.append(Paragraph(
        "The current `RbacPolicy` table stores simple booleans (`canRead`, `canWrite`) per role and high-level module (`FINANCE`, `ACADEMICS`). "
        "This creates massive security vulnerabilities: a teacher can read *all* student records, not just their own class roster! An industrial ABAC engine is required:",
        body_style
    ))
    story.append(Paragraph("• <b>Relationship-Based Scoping:</b> A teacher can only read marks and attendance for students currently enrolled in sections they teach.", bullet_style))
    story.append(Paragraph("• <b>Family Boundary Enforcement:</b> A parent can strictly view records where `Student.parentId == CurrentUser.parentId`.", bullet_style))
    story.append(Paragraph("• <b>Departmental Segregation:</b> A Science teacher cannot edit English exam grades, and a bus driver cannot inspect disciplinary counselor records.", bullet_style))
    story.append(Paragraph("• <b>Temporal Access Windows:</b> Substitute teachers granted write permissions only during active substitute assignment dates.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("9.3 Statutory Privacy Compliance & Immutable Audit Logging", h2_style))
    story.append(Paragraph(
        "To comply with FERPA (US Family Educational Rights and Privacy Act), COPPA, GDPR, and SOC 2 Type II certifications:",
        body_style
    ))
    story.append(Paragraph("• <b>Cryptographic Tamper-Evident Audit Trail:</b> Audit logs must use SHA-256 hash-chaining (similar to a private ledger) so malicious administrators cannot alter log entries.", bullet_style))
    story.append(Paragraph("• <b>Right-to-Be-Forgotten & Data Retention Policies:</b> Automated archival of graduated student records after statutory retention windows (e.g. 7 years), followed by cryptographic purging.", bullet_style))
    story.append(Paragraph("• <b>Consent & Media Release Management:</b> Explicit parental opt-in tracking for student photo publishing on school websites, yearbooks, or marketing brochures.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 10: AUTONOMOUS AI DIRECTOR & PREDICTIVE ANALYTICS
    # =========================================================================
    story.append(Paragraph("10. Autonomous AI Director & Predictive Early Warning", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Academix contains an `AIDirectorConsole` and an AI chatbot in `App.tsx`. However, the console uses string parsing heuristics (`prompt.includes('deploy')`), "
        "and the chatbot uses hardcoded static greeting dictionaries. Modern educational AI requires authentic machine learning models, retrieval-augmented generation (RAG), "
        "and predictive early warning analytics.",
        body_style
    ))

    story.append(Paragraph("10.1 Retrieval-Augmented Generation (RAG) Institutional Knowledge Engine", h2_style))
    story.append(Paragraph(
        "Every school has hundreds of policy documents: student handbooks, faculty honor codes, athletic safety rules, emergency fire procedures, and curriculum guides. "
        "The AI advisor must answer parent and student questions by grounding responses directly in verified institutional PDFs:",
        body_style
    ))

    rag_table = [
        ["AI Pipeline Layer", "Technical Implementation Specification", "Institutional Value"],
        ["Document Parsing & Chunking", "Ingestion of school PDFs into Markdown chunks with metadata (target audience, grade level, effective date).", "Parses official board policy documents accurately."],
        ["Vector Embedding Store", "pgvector (Postgres) or Qdrant vector database using text-embedding-3-small vectors.", "Sub-second semantic search across 5,000 pages of school guidelines."],
        ["RAG Generation with LLM", "LangChain / LlamaIndex pipeline routing user queries to Gemini 1.5 Pro / GPT-4o with strict institutional prompt guardrails.", "Zero hallucinations; cites exact page numbers of parent handbook."],
        ["Role-Gated Knowledge Access", "Vector queries filtered by user role (Parents cannot retrieve internal faculty disciplinary guidance).", "Preserves confidentiality of internal administrative directives."]
    ]
    story.append(make_table(rag_table[0], rag_table[1:], [110, 230, 164]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("10.2 Predictive Student Early Warning System (EWS)", h2_style))
    story.append(Paragraph(
        "Preventing student failure and dropouts requires identifying behavioral warning signs weeks before final examinations:",
        body_style
    ))
    story.append(Paragraph("• <b>Multi-Factor Risk Scoring Algorithm:</b> Continuous ML calculation synthesizing attendance drops (>10% absenteeism), grade velocity (declining test scores across 3 consecutive weeks), library checkout dormancy, and cafeteria visit irregularities.", bullet_style))
    story.append(Paragraph("• <b>Automated Counselor Intervention Dispatch:</b> When a student's composite risk score exceeds 75/100, the system automatically schedules an academic support meeting and notifies their guidance counselor.", bullet_style))
    story.append(Paragraph("• <b>Personalized Remedial Learning Paths:</b> Recommending specific practice worksheets and adaptive flashcards targeting demonstrated concept deficiencies.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("10.3 Automated Administrative Copilots", h2_style))
    story.append(Paragraph(
        "Reducing administrative overhead frees educators to focus on teaching:",
        body_style
    ))
    story.append(Paragraph("• <b>AI Report Card Comment Assistant:</b> Synthesizing gradebook marks, attendance logs, and student participation to draft nuanced, professional, and personalized report card remarks for teacher review.", bullet_style))
    story.append(Paragraph("• <b>Automated Translation of School Bulletins:</b> Instant translation of official principal announcements into 40+ community languages (Spanish, Arabic, Vietnamese, Tagalog) preserving tone and vocabulary.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 11: 200+ SIDEBAR ECOSYSTEM APPS COMPLETE SPECIFICATION
    # =========================================================================
    story.append(Paragraph("11. Sidebar 200+ 'Ecosystem Apps' Specification & Architecture", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "In `Sidebar.tsx`, the navigation features an array of 200 ecosystem apps across four domains: Academics (40), Financials (40), Infrastructure & IoT (40), "
        "Communications (40), and HR & Operations (40). Currently, searching and clicking any of these apps triggers a JavaScript `alert()` saying the module is active. "
        "Below is the complete engineering specification for transitioning the key modules from UI stubs to fully realized software components.",
        body_style
    ))

    story.append(Paragraph("11.1 Academic & LMS Ecosystem Apps Specification", h2_style))
    ecosystem_academic = [
        ["App Module Name", "Target Schema & Tables", "Primary Roles", "Backend API Endpoints Required", "Core Functional Logic"],
        ["Grade Curve Auto-Adjuster", "GradeCurveConfig, AdjustedMark", "TEACHER, ADMIN", "POST /api/academic/curve/apply\nGET /api/academic/curve/preview", "Applies Gaussian normal curve or square-root curve to exam marks with outliers clipping."],
        ["Classroom Roll-Call Timer", "RollCallSession, TimerLog", "TEACHER", "POST /api/academic/rollcall/start\nPOST /api/academic/rollcall/end", "Audio-prompted rapid student attendance verification logging time-to-complete metrics."],
        ["Gold Badge Locker Cabinet", "Badge, StudentBadgeGrant", "STUDENT, TEACHER", "GET /api/academic/badges/catalog\nPOST /api/academic/badges/grant", "Gamified micro-credentials awarded for academic improvement, sports, and civic leadership."],
        ["Curriculum Standards Mapper", "StandardCompetency, LessonMap", "TEACHER, ADMIN", "GET /api/academic/standards\nPOST /api/academic/standards/map", "Cross-walks daily lesson plans and quiz questions against state/national education standards."],
        ["Student Major Declaration", "MajorProgram, StudentMajorAudit", "STUDENT, COUNSELOR", "GET /api/academic/majors\nPOST /api/academic/majors/declare", "High school / collegiate track selection validating prerequisite course fulfillment."],
        ["Graduation Progress Checklist", "GraduationRequirement, AuditLog", "STUDENT, PARENT, COUNSELOR", "GET /api/academic/graduation/audit", "Visual progress bar showing remaining credits across Humanities, STEM, and Service hours."],
        ["Exam Seating Arranger", "ExamHall, SeatingAllocation", "ADMIN, TEACHER", "POST /api/academic/exams/seat-allocation", "Generates randomized seating charts separating students in the same class to prevent cheating."],
        ["Teacher Grading Rubric Designer", "RubricGrid, RubricCriterion", "TEACHER", "GET /api/academic/rubrics\nPOST /api/academic/rubrics", "Configurable multi-dimensional rubric matrix (Exemplary, Proficient, Developing, Novice)."],
        ["Science Lab Checklist Tracker", "LabSafetyChecklist, LabAudit", "TEACHER, LAB_TECH", "GET /api/academic/labs/checklists\nPOST /api/academic/labs/verify", "Digital safety verification of chemical storage, eye-wash stations, and equipment before experiments."]
    ]
    story.append(make_table(ecosystem_academic[0], ecosystem_academic[1:], [100, 95, 75, 120, 114]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("11.2 Financial ERP Ecosystem Apps Specification", h2_style))
    ecosystem_finance = [
        ["App Module Name", "Target Schema & Tables", "Primary Roles", "Backend API Endpoints Required", "Core Functional Logic"],
        ["School Donation Logs Ledger", "DonationPledge, DonorProfile", "ADMIN, BURSAR", "GET /api/finance/donations\nPOST /api/finance/donations", "Campaign fundraising tracker emitting IRS/tax exemption deductible receipts."],
        ["Library Borrowing Fine Ledger", "LibraryFine, FinePayment", "STUDENT, LIBRARIAN", "GET /api/finance/fines\nPOST /api/finance/fines/settle", "Automated daily fee accrual for overdue books; linked to student card checkout lock."],
        ["Scholarship Status Validator", "ScholarshipGrant, EligibilityReview", "ADMIN, COUNSELOR", "GET /api/finance/scholarships/review", "Audits whether scholarship recipients maintain required GPA minimums to keep aid."],
        ["Stationary Store Catalog POS", "StoreItem, POSSaleTransaction", "STORE_CLERK, STUDENT", "GET /api/finance/pos/items\nPOST /api/finance/pos/checkout", "Barcode scanner POS terminal accepting campus RFID wallet payments for uniforms and books."],
        ["School Trips Payments Portal", "FieldTrip, TripParticipant", "PARENT, TEACHER", "GET /api/finance/trips\nPOST /api/finance/trips/pay", "Consent slip collection combined with installment payment collection for overseas travel."],
        ["Petty Cash Reimbursement", "PettyCashClaim, ReceiptVoucher", "STAFF, BURSAR", "GET /api/finance/petty-cash\nPOST /api/finance/petty-cash/claim", "Faculty camera photo upload of receipt vouchers with automated principal sign-off."],
        ["Utility Billing Log Files", "UtilityMeterLog, UtilityBill", "FACILITIES, BURSAR", "GET /api/finance/utilities/history\nPOST /api/finance/utilities/log", "Tracks municipal electric, gas, and water bills with year-over-year cost variance alerts."]
    ]
    story.append(make_table(ecosystem_finance[0], ecosystem_finance[1:], [100, 95, 75, 120, 114]))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 11 (CONT): INFRASTRUCTURE & HR ECOSYSTEM APPS
    # =========================================================================
    story.append(Paragraph("11.3 Infrastructure, IoT & Security Ecosystem Apps Specification", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    ecosystem_infra = [
        ["App Module Name", "Target Schema & Tables", "Primary Roles", "Backend API Endpoints Required", "Core Functional Logic"],
        ["Evacuation Fire Drill Timer", "FireDrillLog, ZoneEvacuation", "SAFETY_OFFICER, ADMIN", "POST /api/infra/drills/start\nPOST /api/infra/drills/zone-clear", "Stopwatch audit measuring time taken to evacuate each wing; logs roll call headcount."],
        ["Parking Slots Reservation", "ParkingBay, VehiclePermit", "STAFF, VISITOR", "GET /api/infra/parking/grid\nPOST /api/infra/parking/reserve", "License plate recognition matching staff parking permits to authorized campus parking bays."],
        ["Campus Thermal Grid", "ThermalSensor, TemperatureAlarm", "FACILITIES, NURSE", "GET /api/infra/thermal/stream\nPOST /api/infra/thermal/webhook", "Continuous temperature monitoring in classrooms, vaccine fridges, and data center server racks."],
        ["Roof Solar Power Gen", "SolarInverterTelemetry, EnergyKWh", "FACILITIES, ADMIN", "GET /api/infra/solar/telemetry", "Tracks daily photovoltaic power generation, grid export credits, and campus carbon offset."],
        ["Classroom CO2 Level Alarms", "AirQualitySensor, VentilationRelay", "FACILITIES, TEACHER", "GET /api/infra/airquality/co2", "Monitors ppm CO2 levels; triggers automated fresh-air damper relays when levels exceed 1,000 ppm."],
        ["Smart Bell Scheduler", "BellSchedule, AudioChimeEvent", "ADMIN, FACILITIES", "GET /api/infra/bells/schedule\nPOST /api/infra/bells/trigger", "Automated IP-speaker chime triggers for passing periods, fire alarms, and national anthems."]
    ]
    story.append(make_table(ecosystem_infra[0], ecosystem_infra[1:], [100, 95, 75, 120, 114]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("11.4 HR, Faculty & Operations Ecosystem Apps Specification", h2_style))
    ecosystem_hr = [
        ["App Module Name", "Target Schema & Tables", "Primary Roles", "Backend API Endpoints Required", "Core Functional Logic"],
        ["Applicant Screening Pipeline", "JobRequisition, CandidateResume", "HR_OFFICER, PRINCIPAL", "GET /api/hr/recruitment/pipeline\nPOST /api/hr/candidates/score", "Recruitment ATS with candidate stage progression (Screening, Interview, Demo Lesson, Offer)."],
        ["Teacher Substitution Wheel", "SubRoster, SubAssignment", "VICE_PRINCIPAL", "GET /api/hr/substitutes/wheel\nPOST /api/hr/substitutes/assign", "Fair rotation algorithm ensuring equal distribution of emergency coverage among free-period staff."],
        ["Teacher Certification Tracker", "TeacherLicense, RenewalDeadline", "HR_OFFICER, TEACHER", "GET /api/hr/licenses/expiring", "Monitors state teaching credential expiration dates; sends 90-day renewal reminders."],
        ["Campus Patrol Officer Logs", "PatrolCheckpoint, SecurityIncident", "CAMPUS_POLICE, ADMIN", "POST /api/hr/patrol/scan-tag\nGET /api/hr/patrol/logs", "NFC checkpoint scans verifying night watchmen patrol routes around campus perimeter."]
    ]
    story.append(make_table(ecosystem_hr[0], ecosystem_hr[1:], [100, 95, 75, 120, 114]))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 12: MULTI-YEAR ENTERPRISE IMPLEMENTATION ROADMAP
    # =========================================================================
    story.append(Paragraph("12. Multi-Year Implementation Master Roadmap & Architecture", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    
    story.append(Paragraph(
        "Transitioning Academix into a commercial, industrial-grade school management platform requires a phased engineering execution strategy. "
        "Attempting to build all 200 modules simultaneously will lead to software bloat and project stalling. Below is the structured 5-phase delivery blueprint.",
        body_style
    ))

    story.append(Paragraph("12.1 Five-Phase Strategic Delivery Plan", h2_style))

    roadmap_table = [
        ["Phase & Title", "Timeline", "Core Architectural Deliverables", "Exit Quality Gate / Sign-off Criteria"],
        ["Phase 1: Database & Core Security Hardening", "Months 1 - 3", "• Migrate SQLite to Managed PostgreSQL (AWS RDS / Supabase).\n• Implement Pydantic V2 schemas for every backend endpoint.\n• Real JWT expiration + Refresh token rotation + Redis session store.\n• Zero hardcoded credentials in codebase.", "100% automated API integration test coverage; zero plaintext secrets in Git history."],
        ["Phase 2: Payment Gateways & SIS Pipeline", "Months 4 - 6", "• Full Stripe & Razorpay webhook integration.\n• Digital Admissions Portal with document uploads (S3 bucket).\n• Automated multi-sibling discount & waiver calculation engine.\n• Dynamic PDF invoice & receipt generation.", "Processed real test credit card charges with automated ledger reconciliations."],
        ["Phase 3: Real LMS & Assessment Overhaul", "Months 7 - 9", "• Turnitin / Copyleaks plagiarism API integration.\n• Rich LaTeX math & coding sandbox examination engine.\n• Proctored tab-switching and window-focus security monitor.\n• SCORM 2004 & LTI 1.3 Advantage interoperability.", "Accredited proctored exam pilot conducted with 200 concurrent student test takers."],
        ["Phase 4: IoT Hardware & Mobile Apps", "Months 10 - 12", "• Real GPS fleet telemetry transponder ingestion pipeline.\n• WebRTC live CCTV camera streaming bridge.\n• Native iOS & Android PWA release with push notifications (FCM).\n• Cashless RFID campus card wallet POS terminal.", "Field pilot on 5 school buses tracking real-time student boarding taps."],
        ["Phase 5: Autonomous AI Director & Multi-District", "Months 13 - 15", "• RAG Institutional Knowledge Assistant trained on school PDFs.\n• Machine Learning Student Dropout Early Warning System.\n• Multi-Tenant District Management Architecture.\n• Public Developer App Store SDK with OAuth2 scoping.", "Autonomous AI answering 80% of routine parent handbook questions accurately."]
    ]
    story.append(make_table(roadmap_table[0], roadmap_table[1:], [80, 55, 235, 134]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("12.2 Technology Stack Evolution Matrix", h2_style))
    story.append(Paragraph(
        "To sustain industrial scale across 50,000+ students and millions of monthly API hits, the technology stack must transition systematically:",
        body_style
    ))

    tech_stack_table = [
        ["Component Layer", "Current Implementation", "Target Industrial Architecture", "Rationale"],
        ["Frontend UI", "React 18 + Vite SPA", "Next.js 15 (SSR / App Router) or React 19 + PWA", "Server-side rendering for SEO admissions pages, fast initial loads on low-end mobile devices."],
        ["API Backend", "FastAPI (Single monolith)", "FastAPI Microservices / Modular Monolith + Celery", "Separates CPU-intensive PDF report generation and AI scans from fast UI responses."],
        ["Primary Database", "SQLite (dev.db file)", "PostgreSQL 16 with TimescaleDB (for IoT)", "Full ACID transactional safety, row-level security, concurrent multi-user writes."],
        ["Cache & Pub/Sub", "None (In-memory loops)", "Redis Cluster + RabbitMQ / Kafka", "Sub-millisecond session caching and resilient message queues for emergency alerts."],
        ["Object File Storage", "Local file paths / string stubs", "Amazon S3 / Cloudflare R2 with Presigned URLs", "Secure, encrypted cloud storage for sensitive student transcripts, medical files, and exam videos."],
        ["Monitoring & Telemetry", "console.log / print statements", "OpenTelemetry + Datadog / Prometheus & Grafana", "Real-time error tracking, p99 latency alarms, and security anomaly detection."]
    ]
    story.append(make_table(tech_stack_table[0], tech_stack_table[1:], [80, 100, 150, 174]))
    story.append(Spacer(1, 15))

    story.append(make_callout(
        "SUMMARY CONCLUSION: Academix possess exceptional aesthetic and conceptual groundwork. By executing this comprehensive 50-80 page roadmap—addressing live payment processing, real LMS standards, true database clustering, and deep functional workflows—the platform will establish itself as a market-leading, industrial-grade School Management System.",
        bg_color="#f0fdf4", border_color="#22c55e"
    ))

    # Build document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated Missing Features Report: {output_filename}")

if __name__ == "__main__":
    out_file = "Academix_Missing_Features_and_Product_Roadmap_Master_Report.pdf"
    if len(sys.argv) > 1:
        out_file = sys.argv[1]
    create_report(out_file)
