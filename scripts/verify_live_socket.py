import urllib.request
import json

req = urllib.request.Request(
    'http://127.0.0.1:5000/api/auth/login',
    data=json.dumps({'email': 'admin@school.com', 'password': 'admin123'}).encode(),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode())
    token = data['token']
    print(f"✓ Live Auth Token received for: {data['user']['name']} ({data['user']['role']})")

req2 = urllib.request.Request('http://127.0.0.1:5000/api/academic/leaderboard')
with urllib.request.urlopen(req2) as resp2:
    board = json.loads(resp2.read().decode())
    print(f"✓ Live Leaderboard retrieved: {len(board)} ranked students")
    for b in board:
        print(f"   #{b['rank']}: {b['name']} - {b['score']}% ({b['badge']})")

req3 = urllib.request.Request(
    'http://127.0.0.1:5000/api/ecosystem/module-data?name=Grade%20Curve%20Auto-Adjuster&category=ACADEMIC',
    headers={'Authorization': f'Bearer {token}'}
)
with urllib.request.urlopen(req3) as resp3:
    mod = json.loads(resp3.read().decode())
    print(f"✓ Live Ecosystem App loaded: {mod['name']} | Uptime: {mod['uptime']} | Records: {len(mod['records'])}")
