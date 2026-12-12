import hashlib
import json
import math
import random
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Body, Depends, HTTPException, Response

from app.auth import get_current_user, require_roles
from app.db import (
    create_notification,
    fetch_all,
    fetch_one,
    gen_id,
    get_db,
    get_student_with_user,
    get_teacher_with_user,
    log_audit,
    now_ms,
)

router = APIRouter()


@router.get("/api/finance/student/{student_id}/invoices")
def get_student_invoices(student_id: str, user: Dict[str, Any] = Depends(require_roles(["ADMIN", "STUDENT", "PARENT"]))):
    with get_db() as conn:
        if user.get("role") == "STUDENT":
            student = fetch_one(conn, 'SELECT "id" FROM "StudentProfile" WHERE "userId" = ?', (user["id"],))
            if not student or student["id"] != student_id:
                raise HTTPException(status_code=403, detail="Forbidden: Cannot view another student's invoices")
        elif user.get("role") == "PARENT":
            parent = fetch_one(conn, 'SELECT "id" FROM "ParentProfile" WHERE "userId" = ?', (user["id"],))
            student = fetch_one(conn, 'SELECT "parentId" FROM "StudentProfile" WHERE "id" = ?', (student_id,))
            if not parent or not student or student.get("parentId") != parent["id"]:
                raise HTTPException(status_code=403, detail="Forbidden: Cannot view invoices for this student")
        return fetch_all(conn, 'SELECT * FROM "FeeInvoice" WHERE "studentId" = ? ORDER BY "dueDate" ASC', (student_id,))


@router.post("/api/finance/pay")
def pay_invoice(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_roles(["ADMIN", "PARENT"]))):
    invoice_id = body.get("invoiceId")
    if not invoice_id:
        raise HTTPException(status_code=400, detail="Invoice ID is required")

    with get_db() as conn:
        invoice = fetch_one(conn, 'SELECT * FROM "FeeInvoice" WHERE "id" = ?', (invoice_id,))
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        if user.get("role") == "PARENT":
            parent = fetch_one(conn, 'SELECT "id" FROM "ParentProfile" WHERE "userId" = ?', (user["id"],))
            child = fetch_one(conn, 'SELECT "parentId" FROM "StudentProfile" WHERE "id" = ?', (invoice["studentId"],))
            if not parent or not child or child.get("parentId") != parent["id"]:
                raise HTTPException(status_code=403, detail="Forbidden: Cannot pay an invoice for another family's student")
        if invoice["status"] == "PAID":
            raise HTTPException(status_code=400, detail="Invoice is already paid")

        txn_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        raw_method = body.get("paymentMethod")
        if raw_method is None:
            pay_method = "CREDIT_CARD"
        elif isinstance(raw_method, str) and raw_method.strip():
            pay_method = raw_method.strip()
        else:
            raise HTTPException(status_code=400, detail="paymentMethod must be a non-empty string")
        conn.execute(
            'UPDATE "FeeInvoice" SET "status" = \'PAID\', "paidAt" = ?, "transactionId" = ? WHERE "id" = ?',
            (now_ms(), txn_id, invoice_id),
        )
        updated = fetch_one(conn, 'SELECT * FROM "FeeInvoice" WHERE "id" = ?', (invoice_id,))
        student = get_student_with_user(conn, invoice["studentId"])

        if student:
            student_name = (student.get("user") or {}).get("name") or "Student"
            create_notification(
                conn,
                student["userId"],
                "Payment Successful",
                f"Your payment of ${invoice['amount']} for {invoice['description']} was processed successfully via {pay_method} (Txn: {txn_id}).",
            )
            if student.get("parentId"):
                parent = fetch_one(conn, 'SELECT * FROM "ParentProfile" WHERE "id" = ?', (student["parentId"],))
                if parent:
                    create_notification(
                        conn,
                        parent["userId"],
                        "Payment Successful",
                        f"Fee payment of ${invoice['amount']} for student {student_name} processed successfully via {pay_method} (Txn: {txn_id}).",
                    )

        log_audit(
            conn,
            "PAY_FEE",
            user["email"],
            f"Processed payment of ${invoice['amount']} ({pay_method}) for Invoice ID {invoice['id']}. Txn: {txn_id}",
        )
        if updated:
            updated["receipt"] = {
                "receiptNumber": f"REC-{invoice['id'][:8].upper()}-{txn_id[4:10]}",
                "paymentMethod": pay_method,
                "paidAt": datetime.now(timezone.utc).isoformat(),
                "verified": True,
                "digitalSignature": hashlib.sha256(f"{txn_id}:{invoice['amount']}".encode()).hexdigest()[:16]
            }
        return updated


@router.get("/api/finance/summary")
def get_financial_summary(user: Dict[str, Any] = Depends(require_roles(["ADMIN"]))):
    with get_db() as conn:
        billed = conn.execute('SELECT COALESCE(SUM("amount"), 0) FROM "FeeInvoice"').fetchone()[0]
        paid = conn.execute('SELECT COALESCE(SUM("amount"), 0) FROM "FeeInvoice" WHERE "status" = \'PAID\'').fetchone()[0]
        unpaid = conn.execute('SELECT COALESCE(SUM("amount"), 0) FROM "FeeInvoice" WHERE "status" = \'UNPAID\'').fetchone()[0]
        overdue = conn.execute('SELECT COALESCE(SUM("amount"), 0) FROM "FeeInvoice" WHERE "status" = \'OVERDUE\'').fetchone()[0]

        invoices = fetch_all(conn, 'SELECT * FROM "FeeInvoice" ORDER BY "dueDate" DESC LIMIT 20')
        for inv in invoices:
            inv["student"] = get_student_with_user(conn, inv["studentId"])

        return {
            "summary": {
                "billed": billed or 0,
                "paid": paid or 0,
                "unpaid": unpaid or 0,
                "overdue": overdue or 0,
            },
            "invoices": invoices,
        }


@router.post("/api/finance/invoices")
def create_fee_invoice(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin access required")

    student_id = body.get("studentId")
    tuition = body.get("tuition")
    transport = body.get("transport") if body.get("transport") is not None else 0
    cafeteria = body.get("cafeteria") if body.get("cafeteria") is not None else 0
    if not isinstance(student_id, str) or not student_id.strip() or tuition is None:
        raise HTTPException(status_code=400, detail="Student ID and Tuition fee amount are required")
    student_id = student_id.strip()

    if any(isinstance(v, bool) for v in (tuition, transport, cafeteria)):
        raise HTTPException(status_code=400, detail="Fee amounts must be numeric")

    try:
        tuition_val = float(tuition)
        transport_val = float(transport)
        cafeteria_val = float(cafeteria)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Fee amounts must be numeric")

    if (
        not all(math.isfinite(v) for v in (tuition_val, transport_val, cafeteria_val))
        or tuition_val <= 0
        or transport_val < 0
        or cafeteria_val < 0
    ):
        raise HTTPException(status_code=400, detail="Tuition must be positive and optional fees must be non-negative")

    total = round(tuition_val + transport_val + cafeteria_val, 2)
    raw_desc = body.get("description")
    desc = raw_desc.strip() if isinstance(raw_desc, str) and raw_desc.strip() else "Consolidated Fees Statement (Tuition, Transit, Cafeteria)"
    due_ms = now_ms() + 30 * 24 * 60 * 60 * 1000
    inv_id = gen_id()

    with get_db() as conn:
        student = get_student_with_user(conn, student_id)
        if not student:
            raise HTTPException(status_code=404, detail="Student profile not found")
        conn.execute(
            'INSERT INTO "FeeInvoice" ("id", "studentId", "amount", "dueDate", "status", "description") VALUES (?, ?, ?, ?, ?, ?)',
            (inv_id, student_id, total, due_ms, "UNPAID", desc),
        )
        return fetch_one(conn, 'SELECT * FROM "FeeInvoice" WHERE "id" = ?', (inv_id,))


@router.post("/api/finance/waivers")
def apply_fee_waiver(body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Access denied: Administrator credentials required")

    student_id = body.get("studentId")
    amount = body.get("amount")
    raw_reason = body.get("reason")
    reason = raw_reason.strip() if isinstance(raw_reason, str) else ""
    if not isinstance(student_id, str) or not student_id.strip() or amount is None or not reason:
        raise HTTPException(status_code=400, detail="studentId, amount, and reason are required")
    student_id = student_id.strip()

    if isinstance(amount, bool):
        raise HTTPException(status_code=400, detail="Waiver amount must be numeric")
    try:
        waive_val = float(amount)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Waiver amount must be numeric")
    if not math.isfinite(waive_val) or waive_val <= 0:
        raise HTTPException(status_code=400, detail="Waiver value must be positive")

    with get_db() as conn:
        student = get_student_with_user(conn, student_id)
        if not student:
            raise HTTPException(status_code=404, detail="Student profile not found")

        invoices = fetch_all(
            conn,
            'SELECT * FROM "FeeInvoice" WHERE "studentId" = ? AND "status" IN (\'UNPAID\', \'OVERDUE\') ORDER BY "dueDate" ASC',
            (student_id,),
        )
        if not invoices:
            raise HTTPException(status_code=400, detail="No active outstanding billings found for this student.")

        remaining = waive_val
        waived_count = 0
        for inv in invoices:
            if remaining <= 0:
                break
            if inv["amount"] <= remaining:
                remaining = round(remaining - inv["amount"], 2)
                txn = f"WAIVE-{uuid.uuid4().hex[:8].upper()}"
                conn.execute(
                    'UPDATE "FeeInvoice" SET "amount" = 0, "status" = \'PAID\', "paidAt" = ?, "transactionId" = ? WHERE "id" = ?',
                    (now_ms(), txn, inv["id"]),
                )
            else:
                next_amt = round(inv["amount"] - remaining, 2)
                remaining = 0
                conn.execute('UPDATE "FeeInvoice" SET "amount" = ? WHERE "id" = ?', (next_amt, inv["id"]))
            waived_count += 1

        student_name = (student.get("user") or {}).get("name") or "Student"
        log_audit(
            conn,
            "FEE_WAIVER_APPLIED",
            user["email"],
            f'Waived ${waive_val} for student {student_name}. Reason: "{reason}". Applied to {waived_count} billings.',
        )
        return {
            "success": True,
            "message": f"Successfully applied ${waive_val} fee waiver. Oldest outstanding invoices updated.",
        }


@router.get("/api/finance/payroll")
def get_salary_payslip(user: Dict[str, Any] = Depends(get_current_user)):
    employee_name = user["name"]
    base_pay = 4500.0
    sub_hours = 8
    rate = 35.0

    with get_db() as conn:
        if user.get("role") == "TEACHER":
            teacher = fetch_one(conn, 'SELECT * FROM "TeacherProfile" WHERE "userId" = ?', (user["id"],))
            if teacher:
                full = get_teacher_with_user(conn, teacher["id"])
                if full and full.get("user"):
                    employee_name = full["user"]["name"]
                base_pay = 4800.0 if teacher.get("department") == "Mathematics" else 4500.0
        elif user.get("role") != "ADMIN":
            raise HTTPException(status_code=403, detail="Faculty role required for payroll access")

    overtime = sub_hours * rate
    gross = base_pay + overtime
    
    # Detailed dynamic tax and benefit deductions
    federal_tax = round(gross * 0.12, 2)
    state_tax = round(gross * 0.045, 2)
    social_security = round(gross * 0.062, 2)
    medicare = round(gross * 0.0145, 2)
    health_benefit = 125.00
    pension_401k = round(gross * 0.04, 2)
    
    total_deductions = round(federal_tax + state_tax + social_security + medicare + health_benefit + pension_401k, 2)
    net = round(gross - total_deductions, 2)
    
    now_utc = datetime.now(timezone.utc)
    return {
        "employeeName": employee_name,
        "basePay": base_pay,
        "substituteHours": sub_hours,
        "ratePerHour": rate,
        "overtimeSalary": overtime,
        "grossPay": gross,
        "taxDeductions": total_deductions,
        "deductionsBreakdown": {
            "federalWithholding": federal_tax,
            "stateIncomeTax": state_tax,
            "socialSecurityFICA": social_security,
            "medicare": medicare,
            "healthPlanPremium": health_benefit,
            "retirement401k": pension_401k
        },
        "netSalary": net,
        "payPeriod": now_utc.strftime("%B %Y"),
        "ytdGross": round(gross * now_utc.month, 2),
        "ytdTaxes": round(total_deductions * now_utc.month, 2),
    }


@router.get("/api/finance/assets")
def get_asset_inventory(user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Access denied")

    current_year = datetime.now(timezone.utc).year
    with get_db() as conn:
        assets = fetch_all(conn, 'SELECT * FROM "Asset"')
        out = []
        for a in assets:
            pdate = a.get("purchaseDate") or ""
            try:
                pyear = int(str(pdate)[:4])
            except ValueError:
                pyear = current_year
            years_elapsed = max(0, current_year - pyear)
            curr_val = max(0.0, round(a["cost"] * ((1 - a["depreciationRate"]) ** years_elapsed), 2))
            out.append(
                {
                    **a,
                    "yearsElapsed": years_elapsed,
                    "currentValue": curr_val,
                    "accumulatedDepreciation": round(a["cost"] - curr_val, 2),
                }
            )
        return out


@router.post("/api/finance/procurement/quote", status_code=201)
def submit_procurement_quote(body: Dict[str, Any] = Body(...)):
    raw_vendor = body.get("vendorName")
    raw_particulars = body.get("particulars")
    vendor = raw_vendor.strip() if isinstance(raw_vendor, str) else ""
    particulars = raw_particulars.strip() if isinstance(raw_particulars, str) else ""
    amount = body.get("amount")
    if not vendor or not particulars or amount is None:
        raise HTTPException(status_code=400, detail="Missing quotation details")

    if isinstance(amount, bool):
        raise HTTPException(status_code=400, detail="Quotation amount must be numeric")
    try:
        amount_val = float(amount)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Quotation amount must be numeric")
    if not math.isfinite(amount_val) or amount_val <= 0:
        raise HTTPException(status_code=400, detail="Quotation amount must be positive")

    qid = gen_id()
    with get_db() as conn:
        conn.execute(
            'INSERT INTO "ProcurementQuote" ("id", "vendorName", "particulars", "amount", "status", "createdAt") VALUES (?, ?, ?, ?, ?, ?)',
            (qid, vendor, particulars, amount_val, "PENDING", now_ms()),
        )
        return fetch_one(conn, 'SELECT * FROM "ProcurementQuote" WHERE "id" = ?', (qid,))


@router.get("/api/finance/procurement")
def get_procurement_quotes(user: Dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        return fetch_all(conn, 'SELECT * FROM "ProcurementQuote" ORDER BY "createdAt" DESC')


@router.patch("/api/finance/procurement/{quote_id}")
def update_quote_status(quote_id: str, body: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    if user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin permission required")

    status = body.get("status")
    if status not in ("PENDING", "APPROVED", "REJECTED"):
        raise HTTPException(status_code=400, detail="Invalid quote status")
    with get_db() as conn:
        conn.execute('UPDATE "ProcurementQuote" SET "status" = ? WHERE "id" = ?', (status, quote_id))
        quote = fetch_one(conn, 'SELECT * FROM "ProcurementQuote" WHERE "id" = ?', (quote_id,))
        if not quote:
            raise HTTPException(status_code=404, detail="Quote not found")
        log_audit(
            conn,
            "REVIEW_QUOTE",
            user["email"],
            f"Procurement quote from {quote['vendorName']} was {str(status).lower()}",
        )
        return quote
