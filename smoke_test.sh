#!/usr/bin/env bash
# Smoke test for the Recipe Box API public contract.
# Usage: bash smoke_test.sh        (server must already be running)
#        BASE=http://127.0.0.1:5001 bash smoke_test.sh

BASE="${BASE:-http://127.0.0.1:5000}"
SUFFIX=$(date +%s)
TEST_USER="smoke_$SUFFIX"
TEST_EMAIL="$TEST_USER@example.com"
TEST_PASS="TestPass123!"
TITLE="Smoke Stew $SUFFIX"
FAILS=0
BODY=$(mktemp)

# req METHOD PATH EXPECTED_STATUS [TOKEN] [JSON_BODY]
req() {
  local method=$1 path=$2 expected=$3 token=${4:-} data=${5:-}
  local args=(-s -o "$BODY" -w "%{http_code}" -X "$method" "$BASE$path")
  [ -n "$token" ] && args+=(-H "Authorization: Bearer $token")
  [ -n "$data" ] && args+=(-H "Content-Type: application/json" -d "$data")
  STATUS=$(curl "${args[@]}")
  if [ "$STATUS" = "$expected" ]; then
    echo "PASS  $method $path -> $STATUS"
  else
    echo "FAIL  $method $path -> $STATUS (expected $expected)"
    cat "$BODY"; echo
    FAILS=$((FAILS+1))
  fi
}

# json "['key']" pulls a value from the last response body
json() {
  python3 -c "import json; print(json.load(open('$BODY'))$1)" 2>/dev/null
}

echo "Testing $BASE"
echo "--- root + users + login ---"
req GET  /       200
req POST /users  201 "" "{\"username\":\"$TEST_USER\",\"email\":\"$TEST_EMAIL\",\"password\":\"$TEST_PASS\"}"
req POST /users  409 "" "{\"username\":\"$TEST_USER\",\"email\":\"$TEST_EMAIL\",\"password\":\"$TEST_PASS\"}"
req POST /users  400 "" '{}'
req POST /login  401 "" "{\"username\":\"$TEST_USER\",\"password\":\"wrong\"}"
req POST /login  400 "" '{}'
req POST /login  200 "" "{\"username\":\"$TEST_USER\",\"password\":\"$TEST_PASS\"}"
TOKEN=$(json "['token']")
OTHER_USER="smoke_other_$SUFFIX"
req POST /users 201 "" "{\"username\":\"$OTHER_USER\",\"email\":\"$OTHER_USER@example.com\",\"password\":\"$TEST_PASS\"}"
req POST /login 200 "" "{\"username\":\"$OTHER_USER\",\"password\":\"$TEST_PASS\"}"
TOKEN2=$(json "['token']")
[ -z "$TOKEN" ] && { echo "No token, stopping."; exit 1; }

echo "--- recipes ---"
req GET   /recipes 200
req POST  /recipes 401
req POST  /recipes 400 "$TOKEN" '{}'
req POST  /recipes 201 "$TOKEN" "{\"title\":\"$TITLE\",\"ingredients\":\"Beans, rice\"}"
ID=$(json "['id']")
req POST  /recipes 409 "$TOKEN" "{\"title\":\"$TITLE\",\"ingredients\":\"Beans, rice\"}"
req GET   /recipes/$ID    200
req GET   /recipes/999999 404
req PATCH /recipes/$ID    401
req PATCH /recipes/$ID    400 "$TOKEN" '{}'
req PATCH /recipes/$ID    400 "$TOKEN" '{"foo":1}'
req PATCH /recipes/$ID    200 "$TOKEN" '{"instructions":"Stir well."}'
req DELETE /recipes/$ID   401
req DELETE /recipes/$ID   204 "$TOKEN"
req PATCH  /recipes/$ID 403 "$TOKEN2" '{"instructions":"Not yours."}'
req DELETE /recipes/$ID 403 "$TOKEN2"
req GET    /recipes/$ID 200
req DELETE /recipes/$ID   404 "$TOKEN"

rm -f "$BODY"
echo "-----"
if [ "$FAILS" -eq 0 ]; then echo "ALL PASSED"; else echo "$FAILS FAILED"; exit 1; fi