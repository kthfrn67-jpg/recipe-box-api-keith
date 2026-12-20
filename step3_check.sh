#!/bin/bash
BASE=${1:-http://127.0.0.1:5000}
U="ev$(date +%s)"
TITLE="Cache proof $U"
count() { python3 -c "import sys,json; print(len(json.load(sys.stdin)))"; }
has() { python3 -c "import sys,json; print(any(r['title']=='$TITLE' for r in json.load(sys.stdin)))"; }

echo "1 register:" $(curl -s -o /dev/null -w "%{http_code}" -X POST $BASE/users -H "Content-Type: application/json" -d "{\"username\":\"$U\",\"email\":\"$U@example.com\",\"password\":\"Passw0rd!123\"}")
T=$(curl -s -X POST $BASE/login -H "Content-Type: application/json" -d "{\"username\":\"$U\",\"password\":\"Passw0rd!123\"}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('token',''))")
echo "2 login token (first 20 chars): ${T:0:20}..."

echo "3 list before (cache primed): count =" $(curl -s $BASE/recipes | count)
echo "4 create recipe:" $(curl -s -o /dev/null -w "%{http_code}" -X POST $BASE/recipes -H "Authorization: Bearer $T" -H "Content-Type: application/json" -d "{\"title\":\"$TITLE\",\"ingredients\":\"a\",\"instructions\":\"b\"}")
LIST=$(curl -s $BASE/recipes)
echo "5 list right after: count =" $(echo "$LIST" | count) ", new title present =" $(echo "$LIST" | has)