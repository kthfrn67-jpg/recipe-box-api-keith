keithfranks@Keiths-MacBook-Air recipe-box-api %  source /Users
/keithfranks/projects/recipe-bo
x-api/venv/bin/activate
(venv) keithfranks@Keiths-MacBook-Air recipe-box-api % curl -i -X POST http://127.0.0.1:5000/recipes \
  -H "Content-Type: application/json" \
  -d '{"title": "Evil test", "instructions": "hack"}'
HTTP/1.1 401 UNAUTHORIZED
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Thu, 19 Nov 2026 13:53:10 GMT
Content-Type: application/json
Content-Length: 49
Connection: close

{
  "error": "Authorization header is missing"
}
(venv) keithfranks@Keiths-MacBook-Air recipe-box-api % curl -i -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"keith","password":"KeithTest123!"}'
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Thu, 19 Nov 2026 13:57:38 GMT
Content-Type: application/json
Content-Length: 223
Connection: close

{
  "email": "keith@example.com",
  "id": 1,
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzk1MTAzODU4fQ.BfZCzQluNW2AGUYzECrghsE5VzJ9Lt5Xy9vXIe37coQ",
  "username": "keith"
}
(venv) keithfranks@Keiths-MacBook-Air recipe-box-api % curl -i -X POST http://127.0.0.1:5000/recipes \
  -H "Content-Type: application/json" \
  -H "Authorization: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzk1MTAzODU4fQ.BfZCzQluNW2AGUYzECrghsE5VzJ9Lt5Xy9vXIe37coQ" \
  -d '{"title": "Auth test recipe", "instructions": "ju <....
HTTP/1.1 401 UNAUTHORIZED
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Thu, 19 Nov 2026 14:02:18 GMT
Content-Type: application/json
Content-Length: 62
Connection: close

{
  "error": "Authorization header must use Bearer <token>"
}
(venv) keithfranks@Keiths-MacBook-Air recipe-box-api % curl -i -X POST http://127.0.0.1:5000/recipes \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzk1MTAzODU4fQ.BfZCzQluNW2AGUYzECrghsE5VzJ9Lt5Xy9vXIe37coQ" \
  -d '{"title": "Auth test recipe", "instructions": "ju <....
HTTP/1.1 400 BAD REQUEST
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Thu, 19 Nov 2026 14:04:49 GMT
Content-Type: application/json
Content-Length: 52
Connection: close

{
  "error": "title and ingredients are required"
}
(venv) keithfranks@Keiths-MacBook-Air recipe-box-api % >....  
recipes \  -H "Content-Type: application/json" \  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzk1MTAzODU4fQ.BfZCzQluNW2AGUYzECrghsE5VzJ9Lt5Xy9vXIe37coQ" \  -d '{"title": "Auth test recipe", "ingredients": "just testing"}' 
HTTP/1.1 201 CREATED
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Thu, 19 Nov 2026 14:08:16 GMT
Content-Type: application/json
Content-Length: 121
Connection: close

{
  "id": 2,
  "ingredients": "just testing",
  "instructions": "",
  "is_public": true,
  "title": "Auth test recipe"
}
(venv) keithfranks@Keiths-MacBook-Air recipe-box-api % 