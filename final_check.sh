#!/bin/bash
BASE=${1:-http://127.0.0.1:5000}
U="final$(date +%s)"

R=$(curl -s -o /dev/null -w "%{http_code}" -X POST $BASE/users \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"$U\",\"email\":\"$U@example.com\",\"password\":\"Passw0rd!123\"}")
[ "$R" = "201" ] && echo "PASS register ($R)" || echo "FAIL register ($R)"

L=$(curl -s -X POST $BASE/login -H "Content-Type: application/json" \
  -d "{\"username\":\"$U\",\"password\":\"Passw0rd!123\"}")
T=$(echo "$L" | python3 -c "import sys,json; print(json.load(sys.stdin).get('token',''))")
[ -n "$T" ] && echo "PASS login (token received)" || echo "FAIL login: $L"

R=$(curl -s -o /dev/null -w "%{http_code}" $BASE/recipes -H "Authorization: Bearer $T")
[ "$R" = "200" ] && echo "PASS list recipes ($R)" || echo "FAIL list recipes ($R)"