#!/bin/bash

API_URL="http://localhost:8000"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🧪 TESTING DEVOPS AI COACH REST API"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Test 1: Health Check
echo "1️⃣  Testing Health Check..."
curl -s "$API_URL/health" | python3 -m json.tool
echo ""

# Test 2: Login
echo "2️⃣  Testing Login..."
TOKEN_RESPONSE=$(curl -s -X POST "$API_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}')

TOKEN=$(echo $TOKEN_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

if [ -z "$TOKEN" ]; then
    echo "❌ Login failed!"
    exit 1
fi

echo "✅ Login successful! Token obtained."
echo ""

# Test 3: Get Current User
echo "3️⃣  Testing Get Current User..."
curl -s -X GET "$API_URL/auth/me" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
echo ""

# Test 4: List Devices
echo "4️⃣  Testing List Devices..."
curl -s -X GET "$API_URL/api/devices" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
echo ""

# Test 5: Get Metrics
echo "5️⃣  Testing Get Metrics (last 6 hours)..."
curl -s -X GET "$API_URL/api/metrics?hours=6&page=1&page_size=5" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
echo ""

# Test 6: Get Alerts
echo "6️⃣  Testing Get Alerts (last 24 hours)..."
curl -s -X GET "$API_URL/api/alerts?hours=24&page=1&page_size=5" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
echo ""

# Test 7: Get Alerts Summary
echo "7️⃣  Testing Alerts Summary..."
curl -s -X GET "$API_URL/api/alerts/stats/summary?hours=24" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ ALL API TESTS COMPLETE!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🎯 Your JWT Token (valid for 24 hours):"
echo "$TOKEN"
echo ""
echo "📚 Open Swagger UI to explore all endpoints:"
echo "   http://localhost:8000/docs"
echo ""
