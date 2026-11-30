import sqlite3
from flask import Blueprint, g, jsonify, request
from app.db import get_db
from app.auth_service import require_auth
from app.recipe_service import get_recipe_count_for_user, recipe_to_dict
from app.models import delete_recipe_by_id, get_all_recipes, get_recipe_by_id, insert_recipe, update_recipe_fields
recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.get("")
def list_recipes():
    db = get_db()
    rows = get_all_recipes(db)
    return jsonify([recipe_to_dict(r) for r in rows])

@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    db = get_db()
    row = get_recipe_by_id(db, recipe_id)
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
        new_id = insert_recipe(db, title, ingredients, instructions, is_public, owner_id)
    except sqlite3.IntegrityError:
        db.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe_to_dict(get_recipe_by_id(db, new_id))), 201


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
    recipe_row = get_recipe_by_id(db, recipe_id)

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

    try:
        update_recipe_fields(db, recipe_id, fields_to_update, values)
    except sqlite3.IntegrityError:
        db.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe_to_dict(get_recipe_by_id(db, recipe_id)))

@recipes_bp.delete("/<int:recipe_id>")
@require_auth
def delete_recipe(recipe_id):
    db = get_db()

    recipe_row = get_recipe_by_id(db, recipe_id)

    if recipe_row is None:
        return jsonify({"error": "recipe not found"}), 404

    if str(recipe_row["owner_id"]) != g.user_id and g.role != "admin":
        return jsonify({
            "error": "you do not have permission to delete this recipe"
        }), 403

    delete_recipe_by_id(db, recipe_id)
    return "", 204

@recipes_bp.get("/count")
@require_auth
def recipe_count():
    db = get_db()
    count = get_recipe_count_for_user(db, g.user_id)
    return jsonify({"count": count}), 200