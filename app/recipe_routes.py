import sqlite3

from flask import Blueprint, g, jsonify, request

from app import get_db, recipe_to_dict, require_auth

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


@recipes_bp.post("")
@require_auth
def create_recipe():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not all(
        isinstance(data.get(field), str) and data[field].strip()
        for field in ("title", "ingredients", "instructions")
    ):
        return jsonify({
            "error": "title, ingredients, and instructions are required"
        }), 400

    title = data["title"].strip()
    ingredients = data["ingredients"].strip()
    instructions = data["instructions"].strip()
    is_public = 1 if data.get("is_public") else 0
    owner_id = g.user_id

    db = get_db()

    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, "
            "is_public, owner_id) VALUES (?, ?, ?, ?, ?)",
            (title, ingredients, instructions, is_public, owner_id),
        )
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201


@recipes_bp.patch("/<int:recipe_id>")
@require_auth
def update_recipe(recipe_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not any(
        field in data for field in ("title", "ingredients", "instructions", "is_public")
    ):
        return jsonify({
            "error": "at least one of title, ingredients, instructions, or is_public is required"
        }), 400

    db = get_db()

    recipe_row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

    if recipe_row is None:
        return jsonify({"error": "recipe not found"}), 404

    if str(recipe_row["owner_id"]) != g.user_id and g.role != "admin":
        return jsonify({
            "error": "you do not have permission to update this recipe"
        }), 403

    fields_to_update = []
    values = []
    for field in ("title", "ingredients", "instructions", "is_public"):
        if field in data:
            fields_to_update.append(f"{field} = ?")
            values.append(data[field])

    values.append(recipe_id)

    try:
        db.execute(
            f"UPDATE recipes SET {', '.join(fields_to_update)} WHERE id = ?",
            tuple(values)
        )
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409

    updated_row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(updated_row))


@recipes_bp.delete("/<int:recipe_id>")
@require_auth
def delete_recipe(recipe_id):
    db = get_db()

    recipe_row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

    if recipe_row is None:
        return jsonify({"error": "recipe not found"}), 404

    if str(recipe_row["owner_id"]) != g.user_id and g.role != "admin":
        return jsonify({
            "error": "you do not have permission to delete this recipe"
        }), 403

    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
    return "", 204