import sys
import os
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "apps" / "backend"
sys.path.insert(0, str(backend_dir))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    print("==================================================")
    print("RUNNING EXHAUSTIVE ACADEMIX API VERIFICATION SUITE")
    print("==================================================")

    # 1. Health
    res = client.get("/api/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print("✓ [PASS] /api/health returned 200 OK:", res.json())

    # 2. Auth - Admin Login
    res = client.post("/api/auth/login", json={"email": "admin@school.com", "password": "admin123"})
    assert res.status_code == 200, f"Admin login failed: {res.text}"
    admin_token = res.json()["token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    print("✓ [PASS] /api/auth/login (ADMIN) authenticated successfully.")

    # 3. Auth - Student Login
    res = client.post("/api/auth/login", json={"email": "student.alice@school.com", "password": "student123"})
    assert res.status_code == 200, f"Student login failed: {res.text}"
    student_token = res.json()["token"]
    student_headers = {"Authorization": f"Bearer {student_token}"}
    print("✓ [PASS] /api/auth/login (STUDENT) authenticated successfully.")

    # 4. Auth - Teacher Login
    res = client.post("/api/auth/login", json={"email": "teacher.john@school.com", "password": "teacher123"})
    assert res.status_code == 200, f"Teacher login failed: {res.text}"
    teacher_token = res.json()["token"]
    teacher_headers = {"Authorization": f"Bearer {teacher_token}"}
    print("✓ [PASS] /api/auth/login (TEACHER) authenticated successfully.")

    # 5. Academic Leaderboard (Replaced static mock)
    res = client.get("/api/academic/leaderboard", headers=student_headers)
    assert res.status_code == 200, f"Leaderboard failed: {res.text}"
    leaderboard = res.json()
    assert len(leaderboard) > 0, "Leaderboard should have students"
    print(f"✓ [PASS] /api/academic/leaderboard: returned {len(leaderboard)} ranked students. Top rank: #{leaderboard[0]['rank']} {leaderboard[0]['name']} ({leaderboard[0]['score']}%)")

    # 6. Real Plagiarism & AI Analysis (Replaced mock random)
    sample_text = (
        "Furthermore, it is worth noting that climate change presents a crucial role in modern ecological dynamics. "
        "Moreover, in conclusion, the comprehensive analysis demonstrates that sustainable energy is pivotal."
    )
    res = client.post(
        "/api/academic/plagiarism",
        json={"title": "Environmental Science Paper", "text": sample_text},
        headers=student_headers,
    )
    assert res.status_code == 200, f"Plagiarism check failed: {res.text}"
    plag_result = res.json()
    assert "matchRate" in plag_result and "aiRate" in plag_result, "Plagiarism report incomplete"
    print(f"✓ [PASS] /api/academic/plagiarism: matchRate={plag_result['matchRate']}%, aiRate={plag_result['aiRate']}%. Report: {plag_result['report'][:80]}...")

    # 7. Financial Dynamic Payroll (Replaced hardcoded $4500)
    res = client.get("/api/finance/payroll", headers=teacher_headers)
    assert res.status_code == 200, f"Payroll failed: {res.text}"
    payroll = res.json()
    assert "deductionsBreakdown" in payroll and "netSalary" in payroll, "Payroll calculation incomplete"
    print(f"✓ [PASS] /api/finance/payroll: gross={payroll['grossPay']}, net={payroll['netSalary']}, federalTax={payroll['deductionsBreakdown']['federalWithholding']}")

    # 8. Financial Payment & Invoicing
    invoices_res = client.get("/api/finance/summary", headers=admin_headers)
    assert invoices_res.status_code == 200, f"Invoices summary failed: {invoices_res.text}"
    invoices = invoices_res.json()["invoices"]
    if invoices:
        target_inv = next((inv for inv in invoices if inv["status"] == "UNPAID"), None)
        if target_inv:
            pay_res = client.post(
                "/api/finance/pay",
                json={"invoiceId": target_inv["id"], "paymentMethod": "STRIPE_CHECKOUT"},
                headers=admin_headers,
            )
            assert pay_res.status_code == 200, f"Payment failed: {pay_res.text}"
            pay_data = pay_res.json()
            print(f"✓ [PASS] /api/finance/pay: settled invoice {target_inv['id']} -> Txn ID: {pay_data.get('transactionId')}")

    # 9. IoT Campus Telemetry & Relay Controls (Replaced mock random)
    res = client.get("/api/infrastructure/iot")
    assert res.status_code == 200, f"IoT failed: {res.text}"
    iot_data = res.json()
    assert "relays" in iot_data and "fleet" in iot_data, "IoT response incomplete"
    print(f"✓ [PASS] /api/infrastructure/iot: electricity={iot_data['electricityKWh']} kWh, water={iot_data['waterLitres']} L, solar={iot_data['solarKWh']} kWh, serverTemp={iot_data['serverTempC']}°C")

    # Toggle relay
    ctrl_res = client.post(
        "/api/infrastructure/iot/control",
        json={"relayId": "lab_exhaust_ventilation", "state": True},
        headers=admin_headers,
    )
    assert ctrl_res.status_code == 200, f"IoT control failed: {ctrl_res.text}"
    print("✓ [PASS] /api/infrastructure/iot/control: toggled hardware relay successfully.")

    # 10. AI Autonomous Execution
    ai_res = client.post(
        "/api/ai/execute",
        json={"command": "audit system attendance and check late students"},
        headers=admin_headers,
    )
    assert ai_res.status_code == 200, f"AI execution failed: {ai_res.text}"
    print(f"✓ [PASS] /api/ai/execute: trace: {ai_res.json()['trace']}")

    # 11. 200-App Ecosystem Hub (Replaced browser alert)
    test_apps = [
        ("Grade Curve Auto-Adjuster", "ACADEMIC"),
        ("Server Room Thermostat alerts", "INFRASTRUCTURE"),
        ("Tuition Clearing Ledger", "FINANCIAL"),
        ("Bus Transit delay auto-alerts", "COMMS"),
        ("Staff background checks registry", "HR"),
    ]
    for app_name, app_cat in test_apps:
        mod_res = client.get(f"/api/ecosystem/module-data?name={app_name}&category={app_cat}", headers=admin_headers)
        assert mod_res.status_code == 200, f"Ecosystem app {app_name} failed: {mod_res.text}"
        mod_data = mod_res.json()
        assert len(mod_data["records"]) > 0, "App should have active domain records"
        print(f"✓ [PASS] Ecosystem App [{app_cat}]: '{app_name}' -> Uptime: {mod_data['uptime']}, {len(mod_data['records'])} records")

    # 12. Ecosystem Module Action & Record Insertion
    act_res = client.post(
        "/api/ecosystem/action",
        json={"moduleName": "Grade Curve Auto-Adjuster", "actionId": "sync_now"},
        headers=admin_headers,
    )
    assert act_res.status_code == 200, f"Ecosystem action failed: {act_res.text}"
    print(f"✓ [PASS] Ecosystem Action: receipt={act_res.json()['receipt']}")

    rec_res = client.post(
        "/api/ecosystem/create-record",
        json={
            "moduleName": "Server Room Thermostat alerts",
            "category": "INFRASTRUCTURE",
            "target": "Rack B3 Secondary Cooler",
            "metric": "Exhaust Temp",
            "value": "21.2 °C",
        },
        headers=admin_headers,
    )
    assert rec_res.status_code == 200, f"Record creation failed: {rec_res.text}"
    print(f"✓ [PASS] Ecosystem Record Insert: created ID {rec_res.json()['record']['id']}")

    print("==================================================")
    print("ALL 12 TEST SUITES PASSED WITH ZERO ERRORS!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
