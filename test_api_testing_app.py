import os

from app import create_app
from app.extensions import db

app = create_app("testing")

path = app.config["DB_PATH"]
if os.path.exists(path):
    os.remove(path)

with app.app_context():
    db.create_all()

client = app.test_client()

body = {
    "username": "tester",
    "email": "tester@example.com",
    "password": "password123",
}

resp = client.post("/users", json=body)
print("register:", resp.status_code, resp.get_json())

resp = client.post("/login", json={
    "username": "tester",
    "password": "password123",
})
print("login:", resp.status_code, resp.get_json())

token = resp.get_json()["token"]
headers = {"Authorization": f"Bearer {token}"}

resp = client.post("/users", json=body)
print("duplicate register:", resp.status_code, resp.get_json())

resp = client.post("/login", json={"username": "tester", "password": "wrong"})
print("wrong password:", resp.status_code, resp.get_json())

resp = client.post("/login", json={"username": "nobody", "password": "password123"})
print("unknown user:", resp.status_code, resp.get_json())

resp = client.get("/recipes", headers=headers)
print("list:", resp.status_code, resp.get_json())

resp = client.post("/recipes", headers=headers, json={
    "title": "Test Stew",
    "ingredients": "beans",
    "instructions": "simmer",
})
print("create:", resp.status_code, resp.get_json())

recipe_id = resp.get_json()["id"]

resp = client.patch(f"/recipes/{recipe_id}", headers=headers,
                    json={"title": "Updated Stew"})
print("patch:", resp.status_code, resp.get_json())

resp = client.get("/recipes", headers=headers)
print("list after:", resp.status_code, resp.get_json())

resp = client.post("/recipes", headers=headers, json={
    "title": "Second Stew",
    "ingredients": "x",
    "instructions": "y",
})
print("create 2:", resp.status_code, resp.get_json())

other = {"username": "other", "email": "other@example.com", "password": "password123"}
client.post("/users", json=other)
resp = client.post("/login", json={"username": "other", "password": "password123"})
other_headers = {"Authorization": f"Bearer {resp.get_json()['token']}"}

resp = client.patch("/recipes/2", headers=other_headers, json={"title": "Hijacked"})
print("non-owner patch:", resp.status_code, resp.get_json())

resp = client.delete("/recipes/2", headers=other_headers)
print("non-owner delete:", resp.status_code, resp.get_json())

resp = client.patch(f"/recipes/{recipe_id}", headers=headers,
                    json={"title": "Second Stew"})
print("duplicate title patch:", resp.status_code, resp.get_json())

resp = client.delete(f"/recipes/{recipe_id}", headers=headers)
print("delete:", resp.status_code)

resp = client.get(f"/recipes/{recipe_id}")
print("get after delete:", resp.status_code, resp.get_json())

print("no token:", client.post("/recipes", json={}).status_code)
print("bad token:", client.post("/recipes", json={}, headers={"Authorization": "Bearer nope"}).status_code)

from app.extensions import db
from app.models import User

with app.app_context():
    User.query.filter_by(username="other").delete()
    db.session.commit()

resp = client.post("/recipes", headers=other_headers, json={
    "title": "Ghost Stew",
    "ingredients": "x",
    "instructions": "y",
})
print("deleted-user create:", resp.status_code, resp.get_json())

resp = client.get("/recipes/count", headers=headers)
print("count:", resp.status_code, resp.get_json())
print("count no token:", client.get("/recipes/count").status_code)

with app.app_context():
    from app.models import Recipe, User
    r = Recipe.query.first()

h = {"Authorization": f"Bearer {token}"}

r = client.post("/recipes", json={"title": "Timed", "ingredients": "a", "instructions": "b", "prep_time_minutes": 20}, headers=h)
print("create with prep:", r.status_code, r.get_json().get("prep_time_minutes"))
rid = r.get_json()["id"]

r = client.patch(f"/recipes/{rid}", json={"prep_time_minutes": 35}, headers=h)
print("patch prep:", r.status_code, r.get_json().get("prep_time_minutes"))

r = client.patch(f"/recipes/{rid}", json={"prep_time_minutes": -5}, headers=h)
print("negative prep:", r.status_code)

r = client.patch(f"/recipes/{rid}", json={"prep_time_minutes": "ten"}, headers=h)
print("string prep:", r.status_code)
