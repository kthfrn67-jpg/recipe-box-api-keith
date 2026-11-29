BASE=http://127.0.0.1:5000
read "U?Username: "
read -s "P?Password: "
echo
TOKEN=$(curl -s -X POST $BASE/login -H "Content-Type: application/json" -d "{\"username\":\"$U\",\"password\":\"$P\"}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('token',''))")
echo "token length: ${#TOKEN}"
curl -s -w "\nSTATUS: %{http_code}\n" -X PATCH $BASE/recipes/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"title":"Updated by blueprint test"}'
curl -s -w "\nSTATUS: %{http_code}\n" $BASE/recipes
