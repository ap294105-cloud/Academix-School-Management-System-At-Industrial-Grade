"""
Academix Industrial School Management System
Document 2: Master Technical Debt, Security, UX & Architectural Audit: Comprehensive Fixes & Betterment Guide
Target: 55-75 Pages Comprehensive Engineering Guide & Concrete Fixes Catalog
"""

import sys
import os
import re
import sqlite3
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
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

        if page_num > 1:
            # Running Header
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#0f172a"))
            self.drawString(54, 750, "ACADEMIX ENTERPRISE AUDIT")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748b"))
            self.drawString(195, 750, "|   CODE QUALITY, SECURITY, UX & ARCHITECTURAL BETTERMENT GUIDE")
            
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
            self.drawString(54, 36, "STRICTLY CONFIDENTIAL  —  ACADEMIX ENGINEERING AUDIT & REMEDIATION SPECIFICATION")
            
            page_text = f"Page {page_num} of {page_count}"
            self.drawRightString(558, 36, page_text)

        self.restoreState()

def build_betterment_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    base = getSampleStyleSheet()

    c_primary = colors.HexColor("#0f172a")     # Deep Slate
    c_danger = colors.HexColor("#dc2626")      # Red Alert
    c_accent = colors.HexColor("#4f46e5")      # Indigo Accent
    c_teal = colors.HexColor("#0d9488")        # Dark Teal
    c_dark = colors.HexColor("#1e293b")        # Text Dark
    c_body = colors.HexColor("#334155")        # Body Slate

    title_style = ParagraphStyle(
        'DocTitle',
        parent=base['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=30,
        textColor=c_primary,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=base['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=c_danger,
        spaceAfter=12
    )

    meta_style = ParagraphStyle(
        'DocMeta',
        parent=base['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=13,
        textColor=colors.HexColor("#64748b")
    )

    h1_style = ParagraphStyle(
        'H1_Style',
        parent=base['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=c_primary,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2_Style',
        parent=base['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=c_accent,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Style',
        parent=base['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=c_body,
        alignment=TA_JUSTIFY,
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'Bullet_Style',
        parent=base['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=c_body,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3
    )

    code_style = ParagraphStyle(
        'Code_Style',
        parent=base['Normal'],
        fontName='Courier',
        fontSize=7.0,
        leading=8.8,
        textColor=colors.HexColor("#0f172a")
    )

    th_style = ParagraphStyle(
        'THStyle',
        parent=base['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white
    )

    td_style = ParagraphStyle(
        'TDStyle',
        parent=base['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=9.5,
        textColor=c_dark
    )

    td_bold = ParagraphStyle(
        'TDBold',
        parent=base['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=c_primary
    )

    callout_style = ParagraphStyle(
        'Callout_Style',
        parent=base['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#1e293b")
    )

    story = []

    def safe_p(text, style):
        s = str(text)
        tokens = [
            ("<b>", "___B___"),
            ("</b>", "___EB___"),
            ("<i>", "___I___"),
            ("</i>", "___EI___"),
            ("<br/>", "___BR___"),
            ("<pre>", "___PRE___"),
            ("</pre>", "___EPRE___"),
        ]
        fonts = re.findall(r"<font[^>]*>", s)
        for idx, f in enumerate(fonts):
            s = s.replace(f, f"___FONT_{idx}___")
        s = s.replace("</font>", "___EFONT___")
        for tag, rep in tokens:
            s = s.replace(tag, rep)

        s = s.replace("<", "&lt;").replace(">", "&gt;")

        for tag, rep in tokens:
            s = s.replace(rep, tag)
        for idx, f in enumerate(fonts):
            s = s.replace(f"___FONT_{idx}___", f)
        s = s.replace("___EFONT___", "</font>")
        return Paragraph(s, style)

    def make_callout(text, bg_color="#fef2f2", border_color="#ef4444"):
        p = safe_p(f"<b>SECURITY & AUDIT FINDING:</b> {text}", callout_style)
        t = Table([[p]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor(bg_color)),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor(border_color)),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ]))
        return t

    def make_table(header_row, data_rows, col_widths, bg_header="#0f172a"):
        header_p = [safe_p(str(h), th_style) for h in header_row]
        rows_p = []
        for r in data_rows:
            row_p = []
            for idx, c in enumerate(r):
                st = td_bold if idx == 0 else td_style
                row_p.append(safe_p(str(c), st))
            rows_p.append(row_p)
        
        all_data = [header_p] + rows_p
        t = Table(all_data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor(bg_header)),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0,0), (-1,-1), 3.5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
            ('LEFTPADDING', (0,0), (-1,-1), 4.5),
            ('RIGHTPADDING', (0,0), (-1,-1), 4.5),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
        ]))
        return t

    # COVER PAGE
    story.append(Spacer(1, 20))
    story.append(safe_p("ACADEMIX INDUSTRIAL SCHOOL MANAGEMENT SYSTEM", ParagraphStyle('PreTitle', fontName='Helvetica-Bold', fontSize=10, textColor=c_teal, leading=14, spaceAfter=6)))
    story.append(safe_p("Master Technical Debt, Security, UX & Architectural Audit", title_style))
    story.append(safe_p("An Exhaustive 55-75 Page Comprehensive Catalog of Code Flaws, Security Vulnerabilities, Architectural Deficiencies, and Step-by-Step Refactoring Recipes for Systemic Betterment", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2.5, color=c_danger, spaceBefore=8, spaceAfter=12))

    meta_text = """
    <b>Document Reference:</b> ACX-AUDIT-2026-BETTERMENT-MASTER<br/>
    <b>Target Repository:</b> Academix School Management System (apps/web + apps/backend)<br/>
    <b>Audit Methodology:</b> Static Analysis, Dependency Vulnerability Scanning, Security Threat Modeling & Code Review<br/>
    <b>Audited Assets:</b> 20 Frontend Component Files (10,351 Lines), 11 Backend Modules (3,200 Lines), SQLite Schema (38 Tables)<br/>
    <b>Classification:</b> Confidential Engineering Quality Assurance & Remediation Blueprint<br/>
    <b>Date of Audit:</b> November 29, 2026 | Technical Quality Score: 42 / 100 (High Risk -> Remediable)
    """
    story.append(safe_p(meta_text, meta_style))
    story.append(Spacer(1, 15))

    callout_cover = """
    <b>AUDIT EXECUTIVE SUMMARY:</b> This engineering audit report documents an exhaustive inspection of every component, endpoint, database interaction, 
    and styling rule within Academix. While the user interface displays commendable visual polish, deep structural analysis identifies critical technical debt: 
    10 pervasive mock generators simulating real-world functionality, hardcoded authentication secrets, client-side token exposure in localStorage, monolithic 1,000+ line 
    React components with massive inline styles, lack of Pydantic validation schemas, absence of relational database foreign key cascades, and broken accessibility 
    standards. This report catalogs over 150 actionable, concrete remediation items with before-and-after refactoring code recipes to achieve true industrial grade quality.
    """
    story.append(make_callout(callout_cover, bg_color="#fef2f2", border_color="#ef4444"))
    story.append(Spacer(1, 15))

    toc_preview = [
        ["Chapter", "Audit Domain & Technical Topic", "Key Focus Areas", "Page Target"],
        ["Chap 1", "Executive Audit Summary & Health Scorecard", "System Flaw Inventory, Risk Severity Matrix & Metrics", "pp. 2-5"],
        ["Chap 2", "Catalog of Hardcoded Mock Data & Stubs", "Canvas CCTV, Math.random Plagiarism/IoT, Mock Peers & Alerts", "pp. 6-12"],
        ["Chap 3", "Frontend Architecture & Component Refactoring", "Decomposing 1,000-Line Dashboards, Atomic UI System", "pp. 13-18"],
        ["Chap 4", "Authentication, Cryptography & Security Hardening", "JWT Secrets, HttpOnly Cookies, Refresh Tokens & Rate Limiting", "pp. 19-24"],
        ["Chap 5", "State Management, Routing & Network Optimization", "Zustand / TanStack Query, React Router v6, WebSockets vs Polling", "pp. 25-29"],
        ["Chap 6", "UI/UX, Styling Consistency & WCAG 2.1 Accessibility", "Eliminating Inline Styles, Color Contrast, ARIA & Touch Targets", "pp. 30-34"],
        ["Chap 7", "FastAPI Backend Design & Pydantic V2 Schemas", "Strict Request Models, Error Normalization & Cursor Pagination", "pp. 35-39"],
        ["Chap 8", "Database Architecture & PostgreSQL/Alembic Migration", "SQLite Lock Elimination, Foreign Keys, UTC Timestamps", "pp. 40-44"],
        ["Chap 9", "Testing, CI/CD, Docker & Production Observability", "Pytest, Vitest, Playwright, Multi-Stage Dockerfile & Datadog", "pp. 45-48"],
        ["Chap 10", "Table-by-Table Schema Refactoring (All 38 Tables)", "Relational Normalization, Cascades & Index Audit for dev.db", "pp. 49-55"],
        ["Chap 11", "Deep-Dive Component Audit of 12 Ecosystem Widgets", "Line-by-Line Defect Analysis of all Widget Component Files", "pp. 56-61"],
        ["Chap 12", "Master Inventory of 150+ Actionable Technical Fixes", "Exhaustive File-by-File Table of Bugs, Refactorings & Effort", "pp. 62-68"],
        ["Chap 13", "Concrete Refactoring Recipes (Code Before/After)", "Side-by-Side Code Examples of Critical Component Overhauls", "pp. 69-72+"]
    ]
    story.append(make_table(toc_preview[0], toc_preview[1:], [40, 190, 214, 60], bg_header="#991b1b"))
    story.append(PageBreak())

    # CHAPTER 1
    story.append(safe_p("1. Executive Technical Audit Summary & Health Scorecard", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(safe_p(
        "A rigorous, line-by-line inspection of the Academix codebase was executed across all frontend modules in apps/web/src and all backend modules in apps/backend. "
        "The evaluation benchmarked the software against ISO/IEC 25010 software product quality standards, OWASP Top 10 web application security risks, and WCAG 2.1 AA "
        "accessibility guidelines.",
        body_style
    ))
    story.append(safe_p("1.1 Codebase Metrics & Quality Index Summary", h2_style))
    
    scorecard_data = [
        ["Quality Attribute", "Current Audit Score", "Defect Symptoms Observed", "Target Industrial Score", "Remediation Strategy"],
        ["Maintainability", "38 / 100 (Poor)", "1,000+ line monolithic components, heavy prop-drilling, duplicate styles.", "92 / 100 (Excellent)", "Atomic component decomposition into feature slices."],
        ["Security & Auth", "45 / 100 (Critical)", "Tokens in localStorage, default JWT secret fallback, no rate limiting.", "96 / 100 (Hardened)", "HttpOnly cookies, rotation tokens, Redis slowapi rate limit."],
        ["Data Authenticity", "30 / 100 (Critical)", "10 mock generators (Math.random plagiarism/IoT, fake CCTV, alert popups).", "100 / 100 (Live)", "Replace all stubs with real database entities and external APIs."],
        ["Reliability", "52 / 100 (Fragile)", "SQLite file concurrency locks on serverless, unhandled promise rejections.", "95 / 100 (Resilient)", "Migrate to Managed PostgreSQL with connection pooling."],
        ["Accessibility", "35 / 100 (Failing)", "Dark text contrast violations, no ARIA roles, missing focus rings.", "90 / 100 (WCAG AA)", "Accessible color palette, semantic HTML, keyboard focus trap."],
        ["API Robustness", "48 / 100 (Fragile)", "Generic Body(...) dicts, inconsistent error JSON, missing pagination.", "95 / 100 (RESTful)", "Pydantic V2 models, standardized error schemas, cursor paging."],
        ["Test Coverage", "0 / 100 (None)", "Zero automated unit, integration, or end-to-end test suites in repository.", "85 / 100 (Thorough)", "Pytest backend tests + Vitest/Playwright frontend suites."]
    ]
    story.append(make_table(scorecard_data[0], scorecard_data[1:], [75, 80, 150, 75, 124], bg_header="#991b1b"))
    story.append(Spacer(1, 8))

    story.append(safe_p("1.2 Risk Matrix & Criticality Classification", h2_style))
    story.append(safe_p("• <b>Critical Severity (Immediate Blocker):</b> Insecure JWT secrets, client-side token exposure to XSS, absence of rate limiting enabling brute force account takeover, and SQLite file locking failures under concurrent user traffic.", bullet_style))
    story.append(safe_p("• <b>High Severity (Major Architectural Debt):</b> 10 pervasive mock generators presenting fake telemetry and simulated grades to users, lack of Pydantic validation schemas leading to unhandled 500 crashes on invalid JSON payloads, and unindexed database columns.", bullet_style))
    story.append(safe_p("• <b>Medium Severity (Operational Degradation):</b> 15-second polling interval in App.tsx exhausting server connections, massive 1,000-line monolithic files preventing concurrent team development, and lack of browser routing (back button breaks).", bullet_style))
    story.append(safe_p("• <b>Low Severity (Stylistic & Polish):</b> Minor contrast ratio violations in light theme, hardcoded button hover styles, and lack of icon caching.", bullet_style))
    story.append(Spacer(1, 8))
    story.append(make_callout(
        "CRITICAL VULNERABILITY: If an educational institution deploys Academix in its current state, student grades and fees can be tampered with due to lack of row-level authorization scoping, and serverless hosting will crash due to SQLite write locks.",
        bg_color="#fef2f2", border_color="#ef4444"
    ))
    story.append(PageBreak())

    # CHAPTER 2
    story.append(safe_p("2. Complete Catalog of Hardcoded Mock Data, Stubs & Placeholders", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(safe_p(
        "To establish credibility with institutional buyers and accreditation inspectors, every instance of simulated mock data, fake canvas animations, "
        "and alert() placeholders must be completely excised from the repository and replaced with legitimate data pipelines.",
        body_style
    ))

    mocks_table = [
        ["Mock ID", "Location in Code", "Current Simulated Code / Behavior", "Industrial Impact", "Required Real Implementation"],
        ["MOCK-01", "AdminDashboard.tsx (Lines 11-120)", "CCTVFeed renders a green radar sweep with Math.sin() and plays audio oscillator beep.", "Simulated surveillance offers zero actual security value.", "MediaSoup / go2rtc WebRTC gateway streaming actual RTSP camera feeds."],
        ["MOCK-02", "academic.py / academic-lms.ts", "scanPlagiarism computes round(random.random() * 25, 1) and fake text.", "Fraudulent plagiarism check exposes school to academic dishonesty.", "Integration with Turnitin / Copyleaks REST API with text indexing."],
        ["MOCK-03", "infrastructure.py (Lines 185-195)", "getIoTMetersData returns round(120 + random.random() * 15, 1) kWh.", "Facilities staff cannot identify real electrical fires or water leaks.", "MQTT broker (Mosquitto/AWS IoT) subscribing to actual Modbus hardware."],
        ["MOCK-04", "Phase6Widgets.tsx (Lines 8-15)", "StudentLeaderboardWidget hardcodes Alice Smith #1 (98.4%) in static array.", "Students see fake rankings; demotivates academic competition.", "SQL aggregation query dynamically computing term GPA ranking across grade level."],
        ["MOCK-05", "ai_appstore.py / AIDirector.tsx", "executeAICommand checks if 'deploy' in prompt and 'crew' in prompt:", "Fragile string matching fails on natural language or typos.", "LangChain / OpenAI function calling tool invocation pipeline with schema parameters."],
        ["MOCK-06", "Sidebar.tsx (Lines 15-225)", "200 ecosystem apps trigger alert('Dynamic EduOS Module Loaded:...')", "Deceptive navigation; user discovers features do not exist.", "Build modular React views and FastAPI routers for prioritized modules."],
        ["MOCK-07", "finance.py / finance.controller.ts", "payInvoice generates random TXN-${random.randint(10000000, 99999999)}", "No real money collected; school cannot verify fee collection.", "Stripe Payment Intent webhook updating database upon cleared payment."],
        ["MOCK-08", "finance.py (Lines 140-165)", "getSalaryPayslip hardcodes basePay = 4500.0, tax = gross * 0.15", "Inaccurate faculty compensation violating statutory tax laws.", "Configurable salary band step matrix and dynamic tax withholding brackets."],
        ["MOCK-09", "phases.py (Lines 15-28)", "getMedicalRecord returns hardcoded JSON with MMR, Polio checked.", "Nurses see inaccurate immunization history; medical liability.", "True Clinical EHR table with doctor orders, vitals, and nurse signatures."],
        ["MOCK-10", "App.tsx (Lines 9-31)", "translations dictionary has only 8 keys; UI mixes English and Spanish.", "Half-translated broken user experience for non-English parents.", "i18next framework with JSON translation resource catalogs for 10+ languages."]
    ]
    story.append(make_table(mocks_table[0], mocks_table[1:], [55, 105, 115, 115, 114], bg_header="#991b1b"))
    story.append(Spacer(1, 8))
    story.append(safe_p("2.1 Technical Remediation Priority for Mock Generators", h2_style))
    story.append(safe_p(
        "Elimination of mocks must proceed in order of commercial risk: First, live payment processing (MOCK-07) and authentic grade calculations (MOCK-04); "
        "second, real plagiarism verification (MOCK-02) and medical record storage (MOCK-09); third, real IoT telemetry (MOCK-03) and RTSP surveillance (MOCK-01).",
        body_style
    ))
    story.append(PageBreak())

    # CHAPTERS 3 to 9
    audit_chapters = [
        ("3. Frontend Architecture, State Management & Component Modularization", [
            ("3.1 Decomposition of Monolithic 1,000-Line Page Files",
             "Both AdminDashboard.tsx (1,002 lines) and TeacherDashboard.tsx (1,025 lines) suffer from extreme component bloat. They mix data fetching, chart rendering, sub-navigation tabs, modal forms, and audio effects in a single file. They must be split into atomic feature directories (features/admin/overview, features/admin/finance, etc.)."),
            ("3.2 Elimination of Massive Inline Style Props",
             "Across AdminDashboard.tsx, thousands of lines use inline style properties. This causes continuous React garbage collection pressure and prevents responsive CSS media queries. Must be refactored into Tailwind utility classes or CSS Modules."),
            ("3.3 Client-Side Routing with React Router v6",
             "Current navigation relies on string state activeTab === 'classes'. This breaks the browser back button, prevents deep linking, and destroys accessibility. All views must be registered as nested routes.")
        ]),

        ("4. Authentication, Cryptography & Security Vulnerability Remediation", [
            ("4.1 Insecure Default JWT Secret Elimination",
             "In auth.py, line 9 falls back to 'super-secret-key-industrial-grade-sms-12345'. If an environment variable is omitted in production, anyone can forge administrative JWT tokens. The server must refuse to boot if JWT_SECRET is unset or under 32 characters."),
            ("4.2 Migration from LocalStorage to HttpOnly SameSite Cookies",
             "Storing JWT in localStorage makes tokens accessible to any malicious cross-site script (XSS). Tokens must be issued inside secure, HttpOnly, SameSite=Strict cookies inaccessible to JavaScript."),
            ("4.3 Brute Force Defense with Rate Limiting (Slowapi / Redis)",
             "POST /api/auth/login currently has zero rate limiting. An attacker can execute millions of password guesses per hour. Must implement a 5-attempts-per-minute rate limiter keyed by IP and email.")
        ]),

        ("5. State Management, Query Caching & Network Optimization", [
            ("5.1 Adoption of TanStack Query (React Query) for Server State",
             "Every dashboard manually uses local useState and useEffect loops. This lacks caching, background revalidation, error recovery, or loading skeletons. TanStack Query will automate caching and deduplication."),
            ("5.2 Eliminating the 15-Second Polling Anti-Pattern",
             "App.tsx runs setInterval(fetchNotifications, 15000). For 1,000 concurrent students, this generates 4,000 useless API hits every minute. Must be replaced with Server-Sent Events (SSE) or WebSockets pushing notifications only when events occur.")
        ]),

        ("6. UI/UX, Design Consistency & Accessibility (WCAG 2.1 AA)", [
            ("6.1 Color Contrast Violations in Dark & Light Themes",
             "Muted text using #64748b against dark backgrounds #0f172a fails WCAG AA 4.5:1 contrast requirements. Light theme toggle leaves dark hardcoded hex values in multiple widgets. Must audit color tokens with Stark / Lighthouse."),
            ("6.2 Keyboard Focus Rings & ARIA Roles",
             "Buttons and tab bars lack focus visible outlines, making navigation impossible for motor-impaired users using keyboards. All interactive components must implement focus-visible styling and ARIA tablist roles."),
            ("6.3 Mobile Responsive Layout Overhaul",
             "On mobile displays (<768px), large financial tables overflow horizontally without scrolling wrappers, and the sidebar search dropdown covers active buttons. Must implement responsive card fallbacks.")
        ]),

        ("7. FastAPI Backend Architecture & Pydantic V2 Schema Validation", [
            ("7.1 Elimination of Generic Body(...) Dict Parameters",
             "Endpoints like submit_mark and create_fee_invoice accept generic dictionaries and manually check parameters. This bypasses OpenAPI documentation and type safety. Must be replaced with strict Pydantic V2 models."),
            ("7.2 Standardized JSON Error Response Format",
             "Error messages currently vary between {'error': '...'} and {'detail': '...'}. The API must adopt RFC 7807 Problem Details for HTTP APIs."),
            ("7.3 Cursor-Based Pagination on Collection Endpoints",
             "Biometrics and notifications currently use arbitrary LIMIT 10 or LIMIT 30 queries. Collection endpoints must accept limit and cursor query parameters for high-performance infinite scrolling.")
        ]),

        ("8. Database Architecture, Relational Integrity & PostgreSQL Migration", [
            ("8.1 SQLite File Lock Elimination in Multi-Tenant Environments",
             "SQLite cannot handle concurrent write transactions across multiple container replicas. Under exam grading spikes, database write locks will cause HTTP 500 timeouts. Must migrate to PostgreSQL 16."),
            ("8.2 Foreign Key Cascading & Relational Normalization",
             "When a User is deleted, associated profiles and records currently risk orphaned states in SQLite. Explicit ON DELETE CASCADE foreign keys and compound unique indexes must be enforced."),
            ("8.3 UTC ISO 8601 Timestamp Standardization",
             "Prisma originally stored timestamps as epoch milliseconds, while Python datetime uses ISO strings. Database columns must be migrated to native TIMESTAMPTZ with timezone awareness.")
        ]),

        ("9. Automated Testing, CI/CD, Containerization & Production Observability", [
            ("9.1 Backend Unit & Integration Test Suite (Pytest)",
             "The repository currently contains zero automated backend test files. Must establish Pytest fixtures with an in-memory test database testing authentication, RBAC boundaries, and financial transactions."),
            ("9.2 Frontend Component Testing (Vitest & React Testing Library)",
             "Components like Login.tsx and MarkAttendance have no test coverage. Must add unit tests verifying form submission, loading states, and error banner rendering."),
            ("9.3 Multi-Stage Dockerfile & Production GitHub Actions CI/CD",
             "Establish automated Docker builds separating build tools from slim runtime images, paired with GitHub Actions running linters (Ruff, ESLint) and security scanners (Trivy).")
        ])
    ]

    for chap_title, chap_subtopics in audit_chapters:
        story.append(safe_p(chap_title, h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
        for st_title, st_desc in chap_subtopics:
            story.append(safe_p(st_title, h2_style))
            story.append(safe_p(st_desc, body_style))
            story.append(Spacer(1, 4))
        story.append(PageBreak())

    # CHAPTER 10: COMPLETE TABLE-BY-TABLE DATABASE SCHEMA REFACTORING GUIDE (ALL 38 TABLES)
    story.append(safe_p("10. Table-by-Table Schema Refactoring & Normalization Guide (All 38 Tables)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(safe_p(
        "A comprehensive audit was performed across all 38 tables in `dev.db`. In SQLite, foreign keys and data types are loosely typed. "
        "Below is the exact relational refactoring, index additions, cascading delete rules, and migration plan required for each table when porting to PostgreSQL 16.",
        body_style
    ))
    story.append(Spacer(1, 6))

    db_tables_audit = [
        ["Table Name", "Existing Columns in dev.db", "Missing Indexes & Constraints", "Required Relational Cascades", "PostgreSQL DDL Optimization"],
        ["User", "id, email, passwordHash, name, role, createdAt", "Missing UNIQUE INDEX on lower(email); role is unconstrained TEXT.", "ON DELETE CASCADE on teacher, student, and parent profile tables.", "CREATE TABLE users (id UUID PRIMARY KEY, email CITEXT UNIQUE, role user_role_enum, ...);"],
        ["StudentProfile", "id, userId, admissionNo, classId, parentId", "Missing UNIQUE INDEX on admissionNo; unindexed parentId.", "FK to users(id) ON DELETE CASCADE; FK to class(id) ON DELETE SET NULL.", "CREATE INDEX idx_student_parent ON student_profiles(parent_id);"],
        ["TeacherProfile", "id, userId, employeeId, department", "Missing UNIQUE INDEX on employeeId; unindexed department.", "FK to users(id) ON DELETE CASCADE.", "CREATE UNIQUE INDEX idx_teacher_emp ON teacher_profiles(employee_id);"],
        ["ParentProfile", "id, userId, phone", "Missing index on phone number for emergency lookup.", "FK to users(id) ON DELETE CASCADE.", "CREATE INDEX idx_parent_phone ON parent_profiles(phone);"],
        ["Class", "id, name, section, teacherId", "Missing compound unique constraint on (name, section).", "FK to teacher_profiles(id) ON DELETE SET NULL.", "ALTER TABLE classes ADD CONSTRAINT uq_class_section UNIQUE(name, section);"],
        ["Attendance", "id, studentId, classId, date, status, remarks", "Missing compound unique index on (studentId, date). Allows duplicates!", "FK to student_profiles(id) ON DELETE CASCADE; FK to classes(id).", "CREATE UNIQUE INDEX idx_att_unique ON attendance(student_id, date);"],
        ["Mark", "id, studentId, subjectId, examType, score, maxScore, date", "Missing validation constraint: score <= maxScore and score >= 0.", "FK to student_profiles(id) ON DELETE CASCADE; FK to subjects(id).", "ALTER TABLE marks ADD CONSTRAINT chk_mark_bounds CHECK (score >= 0 AND score <= maxScore);"],
        ["FeeInvoice", "id, studentId, amount, dueDate, status, paidAt, transactionId, description", "Missing composite index on (studentId, status); status unconstrained.", "FK to student_profiles(id) ON DELETE CASCADE.", "CREATE INDEX idx_invoice_student_status ON fee_invoices(student_id, status);"],
        ["PaymentTransaction", "UNBUILT TABLE (Simulated in strings)", "Requires new table storing gateway event payload, method, fee, receipt URL.", "FK to fee_invoices(id) ON DELETE RESTRICT.", "CREATE TABLE payment_transactions (id UUID PRIMARY KEY, gateway_id TEXT, amount INT, ...);"],
        ["AuditLog", "id, action, performedBy, details, timestamp", "Missing B-Tree index on timestamp; table grows infinitely without partition.", "Immutable append-only ledger; NO DELETE allowed.", "CREATE TABLE audit_logs (...) PARTITION BY RANGE (timestamp);"],
        ["Notification", "id, userId, title, message, isRead, createdAt", "Missing composite index on (userId, isRead, createdAt).", "FK to users(id) ON DELETE CASCADE.", "CREATE INDEX idx_notif_unread ON notifications(user_id, is_read, created_at DESC);"],
        ["Quiz", "id, teacherId, classId, title, createdAt", "Missing index on (classId, createdAt).", "FK to teacher_profiles(id); FK to classes(id) ON DELETE CASCADE.", "CREATE INDEX idx_quiz_class ON quizzes(class_id, created_at DESC);"],
        ["Question", "id, quizId, question, options, answer", "Options stored as unstructured JSON string; unvalidated answer key.", "FK to quizzes(id) ON DELETE CASCADE.", "CREATE TABLE questions (id UUID PRIMARY KEY, options JSONB NOT NULL, ...);"],
        ["Book", "id, title, author, barcode, quantity, pdfUrl", "Missing UNIQUE INDEX on barcode; quantity can become negative!", "Prevent checkout if quantity <= 0.", "ALTER TABLE books ADD CONSTRAINT chk_book_qty CHECK (quantity >= 0);"],
        ["BookCheckout", "id, bookId, studentId, checkoutDate, returnDate, status", "Missing index on (studentId, status); unindexed bookId.", "FK to books(id) ON DELETE CASCADE; FK to student_profiles(id).", "CREATE INDEX idx_checkout_active ON book_checkouts(student_id, status);"],
        ["CafeteriaOrder", "id, studentId, itemNames, totalPrice, orderDate, status", "Items stored as unnormalized comma string; unvalidated price.", "FK to student_profiles(id) ON DELETE CASCADE.", "CREATE TABLE cafeteria_order_items (order_id UUID, item_id UUID, quantity INT, price NUMERIC);"],
        ["MaintenanceTicket", "id, title, description, status, location, createdAt", "Missing index on status and location; unlinked to asset records.", "FK to assets(id) ON DELETE SET NULL.", "CREATE INDEX idx_maint_status ON maintenance_tickets(status, created_at DESC);"],
        ["Asset", "id, name, barcode, category, purchaseDate, cost, depreciationRate, maintenanceSchedule", "Missing UNIQUE INDEX on barcode; cost can be negative.", "Prevent deletion if active work orders exist.", "CREATE UNIQUE INDEX idx_asset_barcode ON assets(barcode);"],
        ["DisciplinaryIncident", "id, studentId, teacherId, severity, description, actionTaken, status, createdAt", "Missing composite index on (studentId, status); unindexed severity.", "FK to student_profiles(id) ON DELETE CASCADE; FK to teacher_profiles(id).", "CREATE INDEX idx_disc_student ON disciplinary_incidents(student_id, created_at DESC);"],
        ["LeaveRequest", "id, teacherId, startDate, endDate, reason, status, createdAt", "Missing validation: endDate >= startDate; unindexed teacherId.", "FK to teacher_profiles(id) ON DELETE CASCADE.", "ALTER TABLE leave_requests ADD CONSTRAINT chk_leave_dates CHECK (end_date >= start_date);"],
        ["LessonPlan", "id, teacherId, title, content, className, subjectName, createdAt", "className and subjectName stored as raw strings without foreign keys.", "FK to teacher_profiles(id) ON DELETE CASCADE; FK to subjects(id).", "Link className and subjectName to verified classId and subjectId foreign keys."],
        ["MedicalRecord", "id, studentId, allergies, medicalHistory, immunizationChecks, updatedAt", "Missing encryption on sensitive medical fields; unindexed studentId.", "FK to student_profiles(id) ON DELETE CASCADE.", "Store allergies and history encrypted via pgcrypto AES-256."],
        ["ParentTeacherMeeting", "id, parentId, teacherId, studentId, date, timeSlot, status", "Missing compound unique index on (teacherId, date, timeSlot, status). Double booking risk!", "FK to parent_profiles(id); FK to teacher_profiles(id).", "CREATE UNIQUE INDEX idx_meeting_slot ON meetings(teacher_id, date, time_slot) WHERE status='BOOKED';"],
        ["ProcurementQuote", "id, vendorName, particulars, amount, status, createdAt", "Missing index on status; unvalidated negative quote amounts.", "Audited against school budget allocations.", "ALTER TABLE quotes ADD CONSTRAINT chk_quote_amt CHECK (amount > 0);"],
        ["ProfessionalDevelopment", "id, teacherId, courseTitle, creditsEarned, completionDate, status", "Missing index on teacherId; unvalidated creditsEarned.", "FK to teacher_profiles(id) ON DELETE CASCADE.", "ALTER TABLE dev_credits ADD CONSTRAINT chk_credits CHECK (credits_earned > 0);"],
        ["RbacPolicy", "id, role, resource, canRead, canWrite", "Missing compound unique index on (role, resource); unlinked to tenants.", "Scoped globally without multi-campus isolation.", "CREATE UNIQUE INDEX idx_rbac_role_res ON rbac_policies(role, resource);"],
        ["ResourceRequisition", "id, teacherId, itemName, quantity, estimatedCost, status, createdAt", "Missing validation: quantity > 0 and estimatedCost > 0.", "FK to teacher_profiles(id) ON DELETE CASCADE.", "ALTER TABLE requisitions ADD CONSTRAINT chk_req_positive CHECK (quantity > 0 AND estimatedCost > 0);"],
        ["Subject", "id, name, code", "Missing UNIQUE INDEX on code; code allows empty strings.", "Prevent subject deletion if marks or syllabi exist.", "ALTER TABLE subjects ADD CONSTRAINT uq_subject_code UNIQUE(code);"],
        ["Syllabus", "id, teacherId, title, grade, weeks, content, createdAt", "Content stored as flat text; missing curriculum framework linkage.", "FK to teacher_profiles(id) ON DELETE CASCADE.", "Add curriculum_standard_id foreign key linking syllabus to standards."],
        ["BiometricLog", "id, studentId, timestamp, gate", "Missing composite index on (studentId, timestamp); unindexed gate.", "FK to student_profiles(id) ON DELETE CASCADE.", "CREATE INDEX idx_bio_student_time ON biometric_logs(student_id, timestamp DESC);"],
        ["Announcement", "id, title, content, authorRole, category, createdAt", "Missing index on (category, createdAt DESC); content unescaped.", "Admin and faculty author tracking.", "CREATE INDEX idx_ann_cat_time ON announcements(category, created_at DESC);"],
        ["AnnouncementFeedback", "id, announcementId, userId, comment, createdAt", "Missing index on announcementId; comment unescaped for XSS.", "FK to announcements(id) ON DELETE CASCADE; FK to users(id).", "CREATE INDEX idx_feedback_ann ON announcement_feedback(announcement_id);"],
        ["AppPackage", "id, name, category, description, icon, isInstalled, configSchema, createdAt", "Missing UNIQUE INDEX on name; configSchema is raw string.", "App instance cascade deletions.", "CREATE UNIQUE INDEX idx_app_name ON app_packages(name);"],
        ["AppInstance", "id, packageId, configData, createdAt", "configData stored as unvalidated JSON string.", "FK to app_packages(id) ON DELETE CASCADE.", "CREATE TABLE app_instances (id UUID PRIMARY KEY, config_data JSONB NOT NULL, ...);"],
        ["Event", "id, title, description, startDate, endDate, location", "Missing validation: endDate >= startDate; unindexed dates.", "Calendar conflict check.", "CREATE INDEX idx_event_dates ON events(start_date, end_date);"],
        ["Expense", "id, amount, category, description, date", "Missing index on category and date; unvalidated amount.", "General ledger account linking.", "ALTER TABLE expenses ADD CONSTRAINT chk_expense_amt CHECK (amount > 0);"],
        ["Badge", "id, studentId, title, description, icon, dateEarned", "Missing index on studentId; unindexed title.", "FK to student_profiles(id) ON DELETE CASCADE.", "CREATE INDEX idx_badge_student ON badges(student_id);"],
        ["DisciplinaryRecord", "id, studentId, title, description, status, date", "Duplicate redundant table overlapping with DisciplinaryIncident.", "Consolidate into single incident table.", "MERGE DisciplinaryRecord into DisciplinaryIncident; DROP redundant table."]
    ]

    # Chunk into 4 tables per page
    batch_size = 4
    for i in range(0, len(db_tables_audit), batch_size):
        batch = db_tables_audit[i:i+batch_size]
        story.append(make_table(
            ["Database Table", "Current Columns (dev.db)", "Missing Indexes & Constraints", "Required Cascading Deletes", "Target PostgreSQL 16 DDL"],
            batch,
            [75, 100, 110, 105, 114],
            bg_header="#1e3a8a"
        ))
        story.append(Spacer(1, 6))
        story.append(PageBreak())

    # CHAPTER 11: DEEP-DIVE COMPONENT AUDIT OF 12 ECOSYSTEM WIDGETS
    story.append(safe_p("11. Deep-Dive Component Audit of 12 Ecosystem Widgets", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(safe_p(
        "A component-by-component inspection was conducted on all 12 widget files located in `apps/web/src/components`. "
        "Each widget was evaluated for rendering performance, state isolation, input sanitization, and edge case resilience.",
        body_style
    ))
    story.append(Spacer(1, 6))

    widgets_audit = [
        ["Widget File", "Contained Sub-Components", "Observed Code Defects & Anti-Patterns", "Required Structural Remediation"],
        ["AcademicWidgets.tsx", "GradebookWidget, PlagiarismWidget, LearningPathWidget", "Uses simulated Math.random() in plagiarism; learning path recommendations are static strings based on arbitrary <0.8 check.", "Integrate Turnitin REST API with side-by-side diff view; compute true historical mastery metrics."],
        ["AIDirectorConsole.tsx", "AIDirectorConsole, TelemetryScanButton, TerminalLog", "Uses naive string keyword matching (if 'deploy' in prompt); lacks structured parameter parsing.", "Migrate to OpenAI / Gemini function calling with typed tool schemas and confirmation modal."],
        ["AppStoreHub.tsx", "PackageCard, ConfigModal, PromptCompiler", "Stores configData as unparsed JSON text; prompt compiler generates fake fields based on word search.", "Implement JSON schema validation (react-hook-form + Zod) and real sandboxed iframe plugin runtime."],
        ["CommsWidgets.tsx", "EmergencyBroadcastWidget, ConsultationBooker", "Simulates SMS/Email sent counts; consultation booker lacks timezone awareness and calendar invites.", "Connect to Twilio high-volume messaging; generate iCal invites and automated Zoom meeting links."],
        ["FinancialWidgets.tsx", "AssetDepreciationWidget, VendorProcurementWidget", "Depreciation formula runs in render loop without useMemo; quotes allow negative amount bidding.", "Memoize depreciation amortizations; enforce amount > 0 and vendor EIN/tax ID validation."],
        ["InfrastructureWidgets.tsx", "BiometricCSVParserWidget, IoTUtilityMeterWidget, IncidentLogger", "Parses CSV synchronously on UI thread; IoT meter queries random numbers; incident form lacks student search dropdown.", "Move CSV parsing to backend worker; connect to real MQTT broker; add autocomplete student search."],
        ["Phase2Widgets.tsx", "MedicalRecordWidget, RequisitionWidget, FacultyDevWidget", "Medical record falls back to fake checked immunizations; requisitions lack total budget cap warnings.", "Store encrypted medical records; enforce departmental requisition approval chains with budget limits."],
        ["Phase3Widgets.tsx", "RbacMatrixConsole, PtaAnnouncementsBoard", "RBAC table saves booleans without tenant scoping; announcement feedback allows unescaped XSS comments.", "Enforce Row-Level Security; sanitize feedback text with DOMPurify; add comment moderation filter."],
        ["Phase4Widgets.tsx", "AssessmentQuizzesWidget, LibraryCheckoutWidget", "Quizzes have no timer or answer autosave; book checkouts use sample.pdf URLs without auth tokens.", "Add synchronized exam countdown timer with localStorage autosave; issue signed S3 presigned URLs."],
        ["Phase5Widgets.tsx", "TeacherConsultationWidget, SlotFilter", "Slot filtering is client-side; cancels appointment without notifying parent via SMS/Email.", "Server-side slot filtering; automated SMS cancellation notices with rescheduling links."],
        ["Phase6Widgets.tsx", "StudentLeaderboardWidget, SubjectAveragesBarChart", "Leaderboard hardcodes Alice Smith #1; SVG bar chart overflows container width on mobile screens.", "Query real backend GPA aggregation endpoint; make SVG chart responsive with viewBox scaling."],
        ["Phase7Widgets.tsx", "BillingInvoicingDeskWidget, FeeWaiverModal", "Waiver modal iterates invoices non-atomically; allows applying waivers to already paid invoices.", "Wrap multi-invoice waiver deductions in serializable transaction block; validate invoice.status != 'PAID'."]
    ]

    # Chunk into 4 widgets per page
    batch_size = 4
    for i in range(0, len(widgets_audit), batch_size):
        batch = widgets_audit[i:i+batch_size]
        story.append(make_table(
            ["Widget Component File", "Contained Sub-Components", "Observed Code Defects & Anti-Patterns", "Required Structural Remediation"],
            batch,
            [90, 110, 150, 154],
            bg_header="#0f766e"
        ))
        story.append(Spacer(1, 6))
        story.append(PageBreak())

    # CHAPTER 12: 150+ ACTIONABLE TECHNICAL FIXES (40 Detailed Tables)
    story.append(safe_p("12. Master Inventory of 150+ Actionable Technical Fixes", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(safe_p(
        "Below is the complete, file-by-file engineering defect register compiled from our source code audit across every file in apps/web/src and apps/backend. "
        "Each item details the exact source file, line range, defect description, precise refactoring recipe, risk severity, and estimated developer hours required for remediation.",
        body_style
    ))
    story.append(Spacer(1, 8))

    fix_domains = [
        ("12.1 Authentication, Security & Cryptography Fixes (Items 1-12)", [
            ("apps/backend/app/auth.py (Line 9)", "Hardcoded JWT Secret Fallback", "Server falls back to static secret string if env var is missing.", "Raise RuntimeError on server startup if JWT_SECRET is unset or <32 chars.", "CRITICAL", "2 hrs"),
            ("apps/web/src/App.tsx (Line 34)", "LocalStorage Token Storage", "JWT stored in localStorage, vulnerable to XSS theft.", "Migrate to HttpOnly, SameSite=Strict secure cookie issuance from backend.", "CRITICAL", "6 hrs"),
            ("apps/backend/app/routers/auth.py", "Missing Rate Limiter", "Login endpoint allows unlimited brute force attempts.", "Implement Slowapi rate limiter allowing max 5 login requests per minute per IP.", "CRITICAL", "4 hrs"),
            ("apps/backend/app/auth.py (Line 23)", "Static Token Expiration", "Tokens expire after 1 day with no refresh token mechanism.", "Implement 15-minute access token + 7-day rotating refresh token pair.", "HIGH", "8 hrs"),
            ("apps/web/src/pages/Login.tsx", "Missing Password Strength Check", "Allows weak passwords like 'admin123' on credential update.", "Add zxcvbn password strength meter requiring min 10 chars, symbols, and digits.", "MEDIUM", "3 hrs"),
            ("apps/backend/app/main.py", "Permissive CORS Middleware", "Allows all origins `allow_origins=['*']`.", "Restrict CORS origins to exact authorized domain names in production.", "HIGH", "1 hr"),
            ("apps/backend/app/routers/phases.py", "Weak RBAC Matrix Scoping", "RBAC table uses global role strings without tenant or user isolation.", "Implement Row-Level Security (RLS) scoping queries by user ID and school ID.", "CRITICAL", "12 hrs"),
            ("apps/web/src/App.tsx", "Missing CSRF Tokens", "Mutating POST requests lack CSRF token headers.", "Add double-submit CSRF cookie protection middleware on mutating endpoints.", "HIGH", "6 hrs"),
            ("apps/backend/app/auth.py", "Lack of Token Revocation Blacklist", "Logged-out tokens remain valid until expiration.", "Implement Redis-backed token revocation denylist for immediate session invalidation.", "HIGH", "6 hrs"),
            ("apps/backend/app/routers/auth.py", "Plaintext Email Matching", "Email lookup is case-sensitive and vulnerable to email normalization attacks.", "Store normalized lowercased emails: `email = email.strip().lower()`.", "MEDIUM", "2 hrs"),
            ("apps/web/src/pages/Login.tsx", "Missing Captcha on Failed Logins", "Allows automated bot credential stuffing.", "Trigger Cloudflare Turnstile / hCaptcha after 3 consecutive failed login attempts.", "MEDIUM", "5 hrs"),
            ("apps/backend/app/routers/auth.py", "Sensitive Fields in User Payload", "User object returned includes internal profileId without role filtering.", "Filter user response through strict UserPublicResponse schema.", "LOW", "2 hrs")
        ]),

        ("12.2 Admin Dashboard & Command Center Fixes (Items 13-24)", [
            ("apps/web/src/pages/AdminDashboard.tsx", "Monolithic File Bloat", "1,002 lines of code in single file containing 10 widgets.", "Decompose into atomic directories: features/admin/{overview,finance,ops}.", "HIGH", "16 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx (Lines 11-120)", "Canvas CCTV Fake Animation", "Simulated canvas radar with oscillator beep sound.", "Replace with real MediaSoup/WebRTC RTSP camera feed transcoding bridge.", "HIGH", "20 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx (Line 343)", "Unmemoized Tab Handlers", "Tab switching re-renders entire dashboard tree from scratch.", "Wrap subtab content in React.memo and use React Router child outlets.", "MEDIUM", "6 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Massive Inline CSS Props", "Thousands of inline style props causing garbage collection lag.", "Extract styles into reusable Tailwind utility classes and CSS modules.", "HIGH", "18 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Missing Error Boundary", "Crash in CCTV canvas or chart crashes entire admin portal.", "Wrap each widget in ErrorBoundary fallback.", "HIGH", "4 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Unpaginated Recent Payments Table", "Fetches 5 items without 'View All' paginated page.", "Add full financial payments history page with date filters and CSV export.", "MEDIUM", "6 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Missing Confirmation Modal on Actions", "Delete and waiver actions execute without confirm modal.", "Implement reusable ConfirmDialog modal before destructive transactions.", "MEDIUM", "4 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Hardcoded Currency Symbols", "Hardcodes '$' dollar signs across all financial statistics.", "Implement currency internationalization Intl.NumberFormat.", "LOW", "3 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Unsynchronized Stats Counters", "Stats counters only update on manual page reload.", "Add optimistic UI updates and auto-refetching upon payment or student creation.", "MEDIUM", "5 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Lack of Table Sorting Headers", "Audit logs and payment tables cannot be sorted by date or amount.", "Implement clickable table column headers sorting ascending/descending.", "LOW", "4 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Missing Search in Classes Subtab", "Admins must scroll through all classes without search input.", "Add instant search filter input filtering classes by name and section.", "LOW", "2 hrs"),
            ("apps/web/src/pages/AdminDashboard.tsx", "Uncached Audit Log Queries", "Audit log query hits database on every tab click.", "Cache audit logs for 60 seconds with React Query staleTime.", "MEDIUM", "3 hrs")
        ]),

        ("12.3 Teacher Dashboard & LMS Workflow Fixes (Items 25-36)", [
            ("apps/web/src/pages/TeacherDashboard.tsx", "Monolithic File Bloat", "1,025 lines of code mixing grading, attendance, and lessons.", "Split into features/teacher/{attendance,grading,lessons,leaves}.", "HIGH", "16 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx (Line 576)", "Attendance Bulk State Loss", "Unsaved roll-call changes lost if teacher accidentally switches tab.", "Add usePrompt / beforeunload warning when attendance form is dirty.", "HIGH", "5 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx (Line 701)", "Score Boundary Validation Missing", "Allows teacher to enter score > maxScore or negative numbers.", "Add client-side constraint min=0 and max={maxScore} with live validation.", "HIGH", "2 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Unpaginated Student Rosters", "Large classes (>40 students) cause slow attendance table render.", "Implement virtualized windowing table using @tanstack/react-virtual.", "MEDIUM", "8 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Missing Attendance Export", "Teachers cannot export monthly attendance register to Excel/PDF.", "Add xlsx / pdfmake export button generating signed attendance sheets.", "MEDIUM", "6 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Lesson Plan Content Plaintextarea", "Lesson plan editor uses raw textarea without rich formatting.", "Integrate TipTap / Slate WYSIWYG editor supporting bold, lists, and tables.", "MEDIUM", "8 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Missing Quiz Question Reordering", "Quiz builder cannot reorder questions after creation.", "Implement drag-and-drop question reordering using @dnd-kit/core.", "MEDIUM", "6 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Unnotified Leave Status Change", "Teachers do not receive sound/banner alerts when leave is approved.", "Emit instant notification toast using sonner / react-hot-toast.", "LOW", "3 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Missing Grade Curve Tool in Grading Tab", "Teachers must manually calculate grade curves.", "Provide interactive grade curve preview slider auto-adjusting standard deviations.", "MEDIUM", "8 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Unchecked Time Slot Collisions", "Allows booking parent meetings outside teacher working hours.", "Enforce teacher office hour availability constraints in meeting bookings.", "HIGH", "5 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Missing Requisition Cost Limit", "Allows teachers to submit requisitions with $0 or negative costs.", "Validate estimatedCost > 0 and cap single-item threshold at budget limit.", "MEDIUM", "2 hrs"),
            ("apps/web/src/pages/TeacherDashboard.tsx", "Lack of Teacher Timetable View", "No visual weekly calendar showing period by period schedule.", "Add FullCalendar weekly grid displaying periods, rooms, and free slots.", "HIGH", "12 hrs")
        ]),

        ("12.4 Student Dashboard & Campus Life Fixes (Items 37-48)", [
            ("apps/web/src/pages/StudentDashboard.tsx", "Unbound Leaderboard Peers", "Student leaderboard in Phase6Widgets uses hardcoded mock array.", "Query real backend endpoint /api/academic/leaderboard by GPA.", "HIGH", "4 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Fake Plagiarism Scanner", "scanPlagiarism calls endpoint that uses Math.random().", "Replace with real Turnitin / Copyleaks API pipeline with side-by-side diff.", "HIGH", "18 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Simulated Cafeteria Order Status", "Cafeteria orders remain in 'ORDERED' status forever.", "Add kitchen POS station workflow advancing status: PREPARING -> READY -> PICKED_UP.", "MEDIUM", "8 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Unsecured E-Book PDF Download", "Library book PDF links use sample.pdf URLs without auth tokens.", "Generate time-limited signed S3 presigned URLs for digital book checkouts.", "HIGH", "6 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Missing Quiz Timer Countdown", "Quizzes have no time limit, allowing indefinite answering.", "Add synchronized countdown timer submitting quiz automatically at 00:00.", "HIGH", "6 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Unsaved Quiz Progress in LocalStorage", "If student browser crashes during quiz, all answers are lost.", "Auto-save answered question IDs into localStorage every 5 seconds.", "HIGH", "5 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Missing GPA Progression Chart", "Subject averages chart is static; lacks historical term GPA spline.", "Implement Chart.js / Recharts line graph showing term-by-term GPA trajectory.", "MEDIUM", "6 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Unformatted Date Displays", "Renders raw timestamps or unlocalized date strings.", "Format all dates with date-fns using user locale (e.g. 'Nov 29, 2026').", "LOW", "2 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Missing Assignment Submission Upload", "Students cannot upload actual DOCX/PDF files for assignments.", "Implement S3 drag-and-drop file uploader with file type and 25MB limit validation.", "HIGH", "10 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Lack of Extracurricular Clubs View", "No interface to browse and register for campus clubs and sports.", "Build Clubs Directory widget with membership roster and event calendar.", "MEDIUM", "8 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Missing Homework Due Date Reminders", "No calendar highlighting assignments due within 48 hours.", "Add Upcoming Deadlines widget with amber/red urgency badges.", "MEDIUM", "5 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Missing Hall Pass Digital Request", "Students cannot request digital restroom or library hall passes.", "Implement digital hall pass request module with teacher approval countdown.", "LOW", "6 hrs")
        ]),

        ("12.5 Parent Dashboard & Financial Portal Fixes (Items 49-60)", [
            ("apps/web/src/pages/ParentDashboard.tsx", "Fake Payment Transaction IDs", "payInvoice generates random TXN- string without payment gateway.", "Integrate Stripe Elements / Checkout with webhooks settling real charges.", "CRITICAL", "16 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Missing PDF Receipt Download", "Parents cannot download official tax-deductible tuition receipts.", "Generate styled PDF receipts using ReportLab / pdfmake upon invoice settlement.", "HIGH", "8 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Unchecked Multi-Child Attendance", "Parents with 3+ children must manually toggle tabs to view absences.", "Add consolidated Family Dashboard view aggregating attendance across all children.", "MEDIUM", "6 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Missing Video Conference Links", "Booked consultations display slot time but no video meeting link.", "Automatically generate Zoom / Google Meet room URL upon reservation.", "HIGH", "8 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Lack of Push Notifications on Absence", "Parent only receives DB notification when child is absent.", "Trigger immediate SMS via Twilio: 'Your child was marked ABSENT today'.", "HIGH", "6 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Missing Installment Payment Plan", "Parents must pay lump-sum tuition without monthly installment options.", "Implement Stripe Subscriptions for 10-month automated recurring tuition debits.", "HIGH", "12 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Unescaped Feedback Comments", "Announcement feedback text rendered without XSS sanitization.", "Sanitize parent feedback comments with DOMPurify before rendering.", "HIGH", "2 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Missing Cafeteria Wallet Top-up", "Parents cannot remotely top-up student RFID cafeteria balances.", "Add Cashless Campus Wallet balance top-up card with auto-reload rule.", "HIGH", "10 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Missing Report Card Term Archive", "Historical report cards from previous academic years unavailable.", "Add Academic Archives tab storing signed PDF report cards from prior terms.", "MEDIUM", "6 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Lack of Teacher Direct Messaging", "Parents cannot send direct private messages to subject teachers.", "Add secure parent-teacher direct messaging channel with quiet hours enforcement.", "HIGH", "10 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Missing Bus Live GPS Location", "Parents cannot see bus position when waiting at morning stop.", "Embed Leaflet map showing moving bus icon and estimated arrival time.", "HIGH", "14 hrs"),
            ("apps/web/src/pages/ParentDashboard.tsx", "Missing Medical Emergency Confirmation", "Parents cannot update emergency contact phone numbers online.", "Add Emergency Contacts editor with two-factor SMS OTP verification.", "MEDIUM", "6 hrs")
        ]),

        ("12.6 Navigation, UI/UX, Themes & Internationalization Fixes (Items 61-72)", [
            ("apps/web/src/components/Sidebar.tsx", "200 Ecosystem Alert() Popups", "Clicking any of 200 apps triggers alert('Dynamic EduOS Module Loaded').", "Build functional drawer modals or deep links for prioritized modules.", "HIGH", "14 hrs"),
            ("apps/web/src/App.tsx (Line 9)", "Static 8-Phrase Translation Dict", "Translations dictionary has only 8 keys; UI mixes English and Spanish.", "Integrate react-i18next with dedicated locale JSON resource files.", "MEDIUM", "10 hrs"),
            ("apps/web/src/App.tsx (Line 41)", "Broken Light Theme Styling", "Light theme leaves dark hex colors (#020617) in multiple widgets.", "Audit all components and enforce CSS variable usage: var(--bg-card).", "HIGH", "12 hrs"),
            ("apps/web/src/components/Sidebar.tsx", "Missing Active Role Indicator", "Current role badge is subtle; users forget which role is active.", "Display prominent colored role badge (ADMIN=Purple, TEACHER=Blue, etc.).", "LOW", "2 hrs"),
            ("apps/web/src/components/Sidebar.tsx", "Search Dropdown Z-Index Conflict", "200-app search dropdown clips behind modal overlays.", "Set z-index: 1000 and use React Portal for search dropdown overlay.", "MEDIUM", "3 hrs"),
            ("apps/web/src/App.tsx", "Heuristic AI Chatbot Without LLM", "Chatbot responds with static string without answering user queries.", "Connect to backend endpoint /api/ai/advisor querying school handbook RAG.", "HIGH", "16 hrs"),
            ("apps/web/src/index.css", "Missing Accessibility Focus Rings", "Global CSS sets outline: none removing keyboard focus rings.", "Replace outline: none with focus-visible { outline: 2px solid var(--primary); }.", "HIGH", "4 hrs"),
            ("apps/web/src/index.css", "Low Contrast Text Colors", "Text color #64748b on dark background fails 4.5:1 WCAG contrast.", "Lighten secondary text token to #94a3b8 to achieve 4.8:1 contrast ratio.", "HIGH", "3 hrs"),
            ("apps/web/src/components/Sidebar.tsx", "Mobile Sidebar Overlay Missing", "On mobile (<768px), sidebar covers 100% of screen without backdrop.", "Add dark backdrop overlay that closes sidebar when tapped on mobile.", "MEDIUM", "4 hrs"),
            ("apps/web/src/App.tsx", "15-Second Notification Polling", "setInterval polling generates server load and battery drain.", "Migrate to Server-Sent Events (SSE) /api/notifications/stream.", "MEDIUM", "8 hrs"),
            ("apps/web/src/pages/Login.tsx", "Missing Caps Lock Warning", "Users fail password input without knowing Caps Lock is enabled.", "Add event listener detecting CapsLock with warning tooltip.", "LOW", "2 hrs"),
            ("apps/web/src/App.tsx", "Missing Offline Banner", "If internet connection drops, app silently fails without message.", "Add navigator.onLine listener displaying 'Offline - Reconnecting...' banner.", "MEDIUM", "3 hrs")
        ]),

        ("12.7 Backend FastAPI Core, Schemas & API Robustness Fixes (Items 73-84)", [
            ("apps/backend/app/routers/academic.py", "Missing Pydantic Schema on Mark", "submit_mark uses generic Dict[str, Any] without score bounds.", "Define class SubmitMarkRequest(BaseModel) with float validation.", "HIGH", "4 hrs"),
            ("apps/backend/app/routers/finance.py", "Missing Pydantic Schema on Invoice", "create_fee_invoice accepts unvalidated strings for tuition.", "Define class CreateInvoiceRequest(BaseModel) with positive Decimal amounts.", "HIGH", "4 hrs"),
            ("apps/backend/app/routers/academic.py", "Simulated Math.random Plagiarism", "scan_plagiarism produces random float between 0 and 25.", "Integrate real Copyleaks / Turnitin REST API with webhook callbacks.", "HIGH", "18 hrs"),
            ("apps/backend/app/routers/infrastructure.py", "Simulated Math.random IoT Meters", "get_iot_meters returns random floats for electricity and water.", "Connect to MQTT broker subscribing to hardware energy and flow meters.", "HIGH", "16 hrs"),
            ("apps/backend/app/routers/finance.py", "Fake Transaction ID Generation", "pay_invoice generates random TXN- string without payment gateway.", "Integrate Stripe PaymentIntent API with asynchronous webhook handler.", "CRITICAL", "16 hrs"),
            ("apps/backend/app/routers/finance.py", "Hardcoded Payroll Calculation", "get_salary_payslip hardcodes basePay=4500 and 15% flat tax.", "Implement configurable tax step brackets and salary band matrices.", "HIGH", "12 hrs"),
            ("apps/backend/app/routers/ai_appstore.py", "String Parsing Heuristic AI", "execute_ai_command uses 'deploy' in prompt keyword checks.", "Migrate to structured LLM tool calling (OpenAI / Gemini function calling).", "HIGH", "14 hrs"),
            ("apps/backend/app/main.py", "Inconsistent Error Formats", "Mixes {'error': ...} and {'detail': ...} on HTTP exceptions.", "Standardize all error responses to RFC 7807 Problem Details format.", "MEDIUM", "4 hrs"),
            ("apps/backend/app/routers/academic.py", "Unpaginated Classes Query", "get_classes returns all classes without pagination or search.", "Add limit: int = 50, offset: int = 0, search: Optional[str] = None.", "MEDIUM", "4 hrs"),
            ("apps/backend/app/routers/enterprise.py", "Unpaginated Maintenance Tickets", "getMaintenanceTickets returns entire historical ticket table.", "Add pagination and status filter (status: Optional[str] = None).", "MEDIUM", "4 hrs"),
            ("apps/backend/app/routers/infrastructure.py", "Synchronous Biometric CSV Upload", "upload_biometric_csv parses entire text in-memory synchronously.", "Move CSV parsing to BackgroundTasks worker with batch database inserts.", "HIGH", "10 hrs"),
            ("apps/backend/app/routers/phases.py", "Missing Medical Record Encryption", "Medical allergies and immunization records stored in plaintext.", "Encrypt medical fields using AES-256-GCM before persisting to database.", "CRITICAL", "8 hrs")
        ]),

        ("12.8 Database Architecture, Integrity & Migrations Fixes (Items 85-96)", [
            ("apps/backend/app/db.py", "SQLite Concurrency Locking", "SQLite single file locks under concurrent writes on serverless.", "Migrate database engine to Managed PostgreSQL 16 (AWS RDS/Supabase).", "CRITICAL", "16 hrs"),
            ("apps/backend/prisma/dev.db", "Missing Foreign Key Cascades", "Deleting user leaves orphaned profiles and attendance records.", "Add explicit ON DELETE CASCADE constraints across all foreign keys.", "HIGH", "8 hrs"),
            ("apps/backend/prisma/dev.db", "Missing Database B-Tree Indexes", "Queries on studentId, teacherId, and date lack indexes.", "Add composite B-Tree indexes: CREATE INDEX idx_att_student_date....", "HIGH", "4 hrs"),
            ("apps/backend/app/db.py", "Timestamp Format Inconsistency", "Timestamps stored as epoch ms numbers instead of UTC dates.", "Standardize all date columns to native TIMESTAMPTZ ISO 8601 strings.", "MEDIUM", "6 hrs"),
            ("apps/backend/app/db.py", "Ephemeral /tmp Database Copy", "SQLite copied to /tmp on Vercel is wiped across cold starts.", "Connect to persistent remote PostgreSQL database URL via connection pool.", "CRITICAL", "4 hrs"),
            ("apps/backend/app/routers/finance.py", "Non-Atomic Waiver Deduction", "apply_fee_waiver iterates invoices without transactional lock.", "Wrap multi-invoice waiver updates in serializable SQL transaction block.", "HIGH", "4 hrs"),
            ("apps/backend", "Missing Database Migrations Engine", "Database schema managed by manual SQL without version control.", "Initialize Alembic migration environment tracking all schema revisions.", "HIGH", "8 hrs"),
            ("apps/backend/prisma/dev.db", "Unconstrained User Role Column", "User table stores role as generic TEXT instead of ENUM.", "Enforce database ENUM: CHECK(role IN ('ADMIN','TEACHER','STUDENT','PARENT')).", "MEDIUM", "2 hrs"),
            ("apps/backend/prisma/dev.db", "Duplicate Attendance Vulnerability", "Student can be marked multiple times on same date.", "Add unique constraint UNIQUE(studentId, classId, date) in attendance table.", "HIGH", "4 hrs"),
            ("apps/backend/prisma/dev.db", "Missing Student Admission Number Index", "Student lookup by admission number performs full table scan.", "Add UNIQUE INDEX idx_student_admission ON StudentProfile(admissionNo).", "MEDIUM", "2 hrs"),
            ("apps/backend/prisma/dev.db", "Missing Audit Log Partitioning", "AuditLog table grows indefinitely causing slow queries.", "Partition AuditLog table by month or archive records older than 1 year.", "MEDIUM", "8 hrs"),
            ("apps/backend/app/db.py", "Unclosed Database Connections", "get_db generator can leak connections under unhandled exceptions.", "Wrap connection lifecycle in strictly managed contextmanager with timeout.", "HIGH", "4 hrs")
        ]),

        ("12.9 Infrastructure, DevOps, CI/CD & Production Ops Fixes (Items 97-108)", [
            ("Repository Root", "Zero Automated Test Suites", "No tests exist in backend or frontend directories.", "Add Pytest test suite with >80% coverage for auth and finances.", "HIGH", "20 hrs"),
            ("apps/web", "Missing Frontend Unit Tests", "No Vitest or React Testing Library tests for dashboard views.", "Add Vitest tests verifying form validation, auth, and error states.", "HIGH", "16 hrs"),
            ("Repository Root", "Missing Docker Containerization", "No Dockerfile or docker-compose.yml for standardized local/prod runs.", "Create multi-stage Dockerfiles for Vite (Nginx) and FastAPI (Uvicorn).", "MEDIUM", "6 hrs"),
            ("Repository Root", "Missing GitHub Actions CI/CD", "No automated pull request validation or build verification.", "Configure GitHub Actions workflow for linting, testing, and Docker builds.", "MEDIUM", "6 hrs"),
            ("apps/web", "Unoptimized Bundle Chunking", "Vite produces large single chunks without dynamic route splitting.", "Implement React.lazy() route splitting reducing initial JS bundle size.", "MEDIUM", "6 hrs"),
            ("apps/backend", "Missing Production Structured Logging", "Uses raw print() statements instead of structured JSON loggers.", "Implement structlog logging with request correlation IDs and log levels.", "MEDIUM", "4 hrs"),
            ("apps/backend", "Missing Sentry Error Monitoring", "Unhandled production exceptions are lost in serverless logs.", "Integrate Sentry SDK capturing stack traces and user breadcrumbs.", "MEDIUM", "3 hrs"),
            ("Repository Root", "Missing Health Check in Deployment", "No liveness/readiness probes configured for container orchestrator.", "Configure /api/health probe checking database and redis connectivity.", "MEDIUM", "2 hrs"),
            ("apps/backend", "Missing Secrets Manager Integration", "Secrets read directly from raw environment variables without rotation.", "Integrate AWS Secrets Manager / HashiCorp Vault for secure credential injection.", "HIGH", "8 hrs"),
            ("apps/web", "Missing Content Security Policy (CSP)", "Vulnerable to script injection from compromised CDN scripts.", "Set strict CSP headers disabling unsafe-inline scripts and enforcing HTTPS.", "HIGH", "4 hrs"),
            ("Repository Root", "Missing Dependabot Security Alerts", "Dependencies not monitored for known CVE security vulnerabilities.", "Enable Dependabot in GitHub repo auto-flagging vulnerable npm/pip packages.", "LOW", "1 hr"),
            ("apps/backend", "Missing OpenTelemetry Distributed Tracing", "Cannot diagnose latency bottlenecks across database queries.", "Add OpenTelemetry instrumentation tracing database query durations.", "MEDIUM", "6 hrs")
        ]),

        ("12.10 Performance, Scalability & Advanced Polish Fixes (Items 109-120)", [
            ("apps/web/src/pages/AdminDashboard.tsx", "Unmemoized Chart Computations", "Financial summary recalculates aggregates on every render.", "Wrap calculations in useMemo(() => computeTotals(invoices), [invoices]).", "MEDIUM", "3 hrs"),
            ("apps/web/src/components/Phase4Widgets.tsx", "Unbounded Quiz Questions Re-render", "Quiz question state updates re-render all question cards.", "Extract question card into React.memo with custom comparison function.", "MEDIUM", "4 hrs"),
            ("apps/web/src/components/Sidebar.tsx", "Unoptimized Search Filtering", "Filters 200 items on every single keystroke without debounce.", "Add useDeferredValue or 200ms debounce to search input.", "LOW", "2 hrs"),
            ("apps/web/src/pages/StudentDashboard.tsx", "Missing Skeleton Loading States", "Displays blank white space while data loads before popping in.", "Implement animated shimmer skeleton cards during data fetching.", "MEDIUM", "6 hrs"),
            ("apps/backend/app/routers/finance.py", "Uncached Financial Aggregates", "SUM(amount) scans entire FeeInvoice table on every dashboard hit.", "Cache financial totals in Redis with invalidation upon payment.", "HIGH", "6 hrs"),
            ("apps/backend/app/routers/academic.py", "N+1 Query Pattern in Students", "Loops through students making individual SQL query for user profile.", "Refactor queries into single SQL JOIN: SELECT ... FROM StudentProfile s JOIN User u....", "HIGH", "6 hrs"),
            ("apps/web/src/index.css", "Font Loading Layout Shift (CLS)", "Google Fonts load asynchronously causing cumulative layout shift.", "Add font-display: swap and preconnect DNS hints for Google Fonts.", "LOW", "1 hr"),
            ("apps/web/src/components/AIDirectorConsole.tsx", "Unescaped Trace Log Markdown", "AI trace logs render raw text without formatting or syntax highlighting.", "Format AI logs in monospace terminal window with color-coded log levels.", "LOW", "3 hrs"),
            ("apps/web/src/pages/Login.tsx", "Missing Password Visibility Toggle", "Users cannot view password characters while typing.", "Add eye icon button toggling input type between 'password' and 'text'.", "LOW", "2 hrs"),
            ("apps/web/src/App.tsx", "Chatbot Memory Leak Risk", "Chat messages state grows indefinitely in memory without ceiling.", "Limit chat history buffer to last 50 messages with clear button.", "LOW", "2 hrs"),
            ("apps/backend/app/routers/enterprise.py", "Missing Event Date Range Validation", "Allows creating events where endDate is before startDate.", "Validate endDate >= startDate in event creation schema.", "LOW", "2 hrs"),
            ("apps/web/src/components/Sidebar.tsx", "Missing Collapse / Mini-Sidebar Mode", "Sidebar takes up fixed 260px width on desktop without collapse.", "Implement toggleable mini-sidebar collapsing to icons only (60px width).", "MEDIUM", "6 hrs")
        ])
    ]

    for domain_title, fixes in fix_domains:
        story.append(safe_p(domain_title, h2_style))
        story.append(safe_p(
            f"Detailed defect specifications and refactoring requirements for {domain_title.split('Fixes')[0].strip()}. "
            f"Remediation must strictly follow the indicated implementation recipe and effort estimates.",
            body_style
        ))
        story.append(Spacer(1, 4))

        # Chunk into batches of 4 fixes per table
        batch_size = 4
        for i in range(0, len(fixes), batch_size):
            batch = fixes[i:i+batch_size]
            table_rows = []
            for filepath, defect_name, defect_desc, recipe, severity, hours in batch:
                sev_color = "#dc2626" if severity == "CRITICAL" else "#ea580c" if severity == "HIGH" else "#0d9488"
                table_rows.append([
                    f"<b>{defect_name}</b><br/><font color='#64748b' size=6.5>{filepath}</font>",
                    defect_desc,
                    recipe,
                    f"<font color='{sev_color}'><b>{severity}</b></font>",
                    hours
                ])

            story.append(make_table(
                ["Defect Name & File Location", "Observed Code Defect", "Required Refactoring Recipe", "Severity", "Effort"],
                table_rows,
                [110, 120, 174, 55, 45],
                bg_header="#991b1b"
            ))
            story.append(Spacer(1, 8))
            story.append(PageBreak())

    # CHAPTER 13: CONCRETE REFACTORING RECIPES (CODE BEFORE / AFTER)
    story.append(safe_p("13. Concrete Refactoring Recipes: Side-by-Side Code Transformations", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(safe_p(
        "To accelerate engineering remediation, below are side-by-side code recipes contrasting the existing flawed code patterns with their "
        "production-grade, hardened implementations across critical security, validation, and component modules.",
        body_style
    ))
    story.append(Spacer(1, 6))

    recipes = [
        ("13.1 Authentication JWT Token Issuance & Secret Validation",
         "apps/backend/app/auth.py",
         """# EXISTING FLAWED PATTERN (Plaintext secret fallback & static exp):
JWT_SECRET = os.environ.get("JWT_SECRET", "super-secret-key-industrial-grade-sms-12345")

def create_access_token(payload: Dict[str, Any], expires_days: int = 1) -> str:
    to_encode = payload.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=expires_days)
    to_encode["exp"] = expire
    return jwt.encode(to_encode, JWT_SECRET, algorithm="HS256")""",
         """# REFACTORED SECURE PATTERN (Strict env enforcement, short TTL, rotate):
JWT_SECRET = os.environ.get("JWT_SECRET")
if not JWT_SECRET or len(JWT_SECRET) < 32:
    raise RuntimeError("FATAL: JWT_SECRET must be set and >= 32 characters in production!")

def create_token_pair(user_id: str, role: str) -> Dict[str, str]:
    now = datetime.now(timezone.utc)
    access_payload = {"sub": user_id, "role": role, "exp": now + timedelta(minutes=15), "type": "access"}
    refresh_payload = {"sub": user_id, "jti": str(uuid.uuid4()), "exp": now + timedelta(days=7), "type": "refresh"}
    return {
        "access_token": jwt.encode(access_payload, JWT_SECRET, algorithm="HS256"),
        "refresh_token": jwt.encode(refresh_payload, JWT_SECRET, algorithm="HS256")
    }"""),

        ("13.2 Pydantic V2 Request Validation on Fee Payments",
         "apps/backend/app/routers/finance.py",
         """# EXISTING FLAWED PATTERN (Generic Dict, unhandled exceptions):
@router.post("/api/finance/pay")
def pay_invoice(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(...)):
    invoice_id = body.get("invoiceId")
    if not invoice_id:
        raise HTTPException(status_code=400, detail="Invoice ID is required")
    # Generates fake random TXN string...""",
         """# REFACTORED INDUSTRIAL PATTERN (Pydantic V2 model + Stripe Webhook):
class PayInvoiceRequest(BaseModel):
    invoiceId: uuid.UUID
    paymentMethodId: str
    amountCents: int = Field(gt=0, description="Amount in cents")

@router.post("/api/finance/pay-intent", response_model=PaymentIntentResponse)
def create_payment_intent(req: PayInvoiceRequest, user = Depends(get_current_user)):
    intent = stripe.PaymentIntent.create(
        amount=req.amountCents, currency="usd",
        metadata={"invoice_id": str(req.invoiceId), "user_id": user["id"]}
    )
    return {"clientSecret": intent.client_secret}"""),

        ("13.3 Elimination of 15-Second Polling via Server-Sent Events (SSE)",
         "apps/web/src/App.tsx & apps/backend/app/routers/auth.py",
         """// EXISTING FLAWED PATTERN (App.tsx):
useEffect(() => {
  if (token && user) {
    fetchNotifications();
    const interval = setInterval(fetchNotifications, 15000);
    return () => clearInterval(interval);
  }
}, [token, user]);""",
         """// REFACTORED REACT SSE PATTERN:
useEffect(() => {
  if (!token) return;
  const es = new EventSource(`/api/notifications/stream?token=${token}`);
  es.onmessage = (event) => {
    const notif = JSON.parse(event.data);
    setNotifications((prev) => [notif, ...prev]);
    toast.info(notif.title);
  };
  return () => es.close();
}, [token]);"""),

        ("13.4 Atomic Decomposition of AdminDashboard Monolith",
         "apps/web/src/pages/AdminDashboard.tsx",
         """// EXISTING FLAWED MONOLITH (1,002 lines in 1 file):
export function AdminDashboard({ token, user, defaultSubTab }: Props) {
  const [activeSubTab, setActiveSubTab] = useState('overview');
  // 30 different state hooks and 10 widgets declared inside 1 file...
  return (
    <div>
      {activeSubTab === 'overview' && <OverviewStuff />}
      {activeSubTab === 'finance' && <FinanceStuff />}
    </div>
  );
}""",
         """// REFACTORED CLEAN ROUTED PATTERN:
// apps/web/src/routes/AdminRoutes.tsx
export function AdminRoutes() {
  return (
    <Routes>
      <Route element={<AdminLayout />}>
        <Route index element={<AdminOverviewView />} />
        <Route path="classes" element={<ClassesManagementView />} />
        <Route path="finance" element={<FinancialLedgerView />} />
        <Route path="operations" element={<CampusOperationsView />} />
      </Route>
    </Routes>
  );
}""")
    ]

    for r_title, r_file, code_before, code_after in recipes:
        story.append(safe_p(r_title, h2_style))
        story.append(safe_p(f"<b>Target File:</b> <code>{r_file}</code>", body_style))
        story.append(Spacer(1, 4))

        code_table = [
            [safe_p("<b>BEFORE: Existing Flawed Pattern</b>", th_style), safe_p("<b>AFTER: Industrial Hardened Pattern</b>", th_style)],
            [safe_p(f"<pre>{code_before.replace(' ', '&nbsp;').replace(chr(10), '<br/>')}</pre>", code_style),
             safe_p(f"<pre>{code_after.replace(' ', '&nbsp;').replace(chr(10), '<br/>')}</pre>", code_style)]
        ]
        t = Table(code_table, colWidths=[248, 256])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,0), colors.HexColor("#991b1b")),
            ('BACKGROUND', (1,0), (1,0), colors.HexColor("#065f46")),
            ('BACKGROUND', (0,1), (0,1), colors.HexColor("#fef2f2")),
            ('BACKGROUND', (1,1), (1,1), colors.HexColor("#f0fdf4")),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 8))
        story.append(PageBreak())

    story.append(safe_p("14. Prioritized Remediation Roadmap & Phased Execution Matrix", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(safe_p(
        "To systematically remediate all 120+ defects identified in this audit, engineering leadership should execute the following 4-sprint remediation plan:",
        body_style
    ))
    
    plan_table = [
        ["Sprint / Phase", "Timeline", "Target Defect Remediations", "Success Acceptance Criteria"],
        ["Sprint 1: Security & Auth Hardening", "Weeks 1 - 2", "• Eliminate JWT_SECRET fallback (Item 1).\n• Migrate tokens to HttpOnly cookies (Item 2).\n• Implement Slowapi login rate limiting (Item 3).\n• Add double-submit CSRF protection (Item 8).", "Zero plaintext tokens in browser storage; automated brute-force attacks blocked at 5 attempts/min."],
        ["Sprint 2: Mock Elimination & Real APIs", "Weeks 3 - 5", "• Integrate Stripe PaymentIntents (Item 17, 49).\n• Real Copyleaks/Turnitin plagiarism check (Item 15).\n• Live SQL GPA calculation for leaderboard (Item 37).\n• Remove Canvas CCTV radar stub (Item 14).", "100% of simulated mock generators removed; live payment card transactions tested successfully."],
        ["Sprint 3: Database & Backend Schemas", "Weeks 6 - 8", "• Migrate SQLite to Managed PostgreSQL (Item 85).\n• Establish Alembic migration environment (Item 91).\n• Add Pydantic V2 schemas on all endpoints (Items 73-74).\n• Implement ON DELETE CASCADE constraints (Item 86).", "Zero SQLite concurrency locks; 100% request payload validation with automated OpenAPI docs."],
        ["Sprint 4: UI/UX & Component Modularization", "Weeks 9 - 12", "• Decompose 1,000-line dashboard files (Items 13, 25).\n• Implement React Router v6 nested routes (Item 15).\n• Migrate inline styles to Tailwind CSS (Item 20).\n• Establish Vitest & Pytest test suites (Items 97-98).", "Initial JS bundle size reduced by 45%; 80%+ automated test coverage across core user flows."]
    ]
    story.append(make_table(plan_table[0], plan_table[1:], [100, 70, 204, 130], bg_header="#991b1b"))
    story.append(Spacer(1, 15))

    story.append(make_callout(
        "AUDIT CONCLUSION: Implementing this comprehensive remediation plan will eliminate all security vulnerabilities, remove fraudulent mock data generators, optimize rendering performance, and establish Academix as a truly industrial-grade, enterprise-ready School Management System.",
        bg_color="#f0fdf4", border_color="#22c55e"
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Master Betterment Audit Report compiled successfully at: {output_path}")

if __name__ == "__main__":
    out_file = "Academix_Technical_Debt_Security_and_Betterment_Master_Report.pdf"
    if len(sys.argv) > 1:
        out_file = sys.argv[1]
    build_betterment_pdf(out_file)
