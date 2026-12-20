import asyncio, time
import httpx
from flask import Blueprint, g, jsonify, request, current_app
from app.auth_service import require_auth
from app.recipe_service import recipe_to_dict
from app.models import (
    User,
    count_recipes_by_owner,
    delete_recipe_by_id, 
    get_all_recipes, 
    get_recipe_by_id, 
    insert_recipe, 
    update_recipe_fields)
from app.extensions import db as orm, cache
recipes_bp = Blueprint("recipes", __name__)
def validate_prep_time(value):
    if value is None:
        return True
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0
from sqlalchemy.exc import IntegrityError

@recipes_bp.get("")
@cache.cached(timeout=30, key_prefix="all_recipes")
def list_recipes():
    recipes = get_all_recipes()
    return jsonify([recipe_to_dict(r) for r in recipes])

@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(recipe))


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

    prep_time = data.get("prep_time_minutes")
    if not validate_prep_time(prep_time):
        return jsonify({
            "error": "prep_time_minutes must be a non-negative integer"
        }), 400

    title = data["title"].strip()
    ingredients = data["ingredients"].strip()
    instructions = data["instructions"].strip()
    is_public = 1 if data.get("is_public") else 0
    owner_id = g.user_id
    owner = User.query.filter_by(id=int(owner_id)).first()  # Ensure owner exists
    if owner is None:
        return jsonify({"error": "user no longer exists"}), 401
    
    try:
        new_id = insert_recipe(title, ingredients, instructions, is_public, owner.id, prep_time)
    except IntegrityError:
        orm.session.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409
    
    cache.delete("all_recipes")  # Clear the cache for the recipe list
    return jsonify(recipe_to_dict(get_recipe_by_id(new_id))), 201

@recipes_bp.patch("/<int:recipe_id>")
@require_auth
def update_recipe(recipe_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not any(
        field in data for field in ("title", "ingredients", "instructions", "is_public", "prep_time_minutes")
    ):
        return jsonify({
            "error": "at least one of title, ingredients, instructions, is_public, or prep_time_minutes is required"
        }), 400

    recipe = get_recipe_by_id(recipe_id)

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if str(recipe.owner.id) != g.user_id and g.role != "admin":
        return jsonify({
            "error": "you do not have permission to update this recipe"
        }), 403

    updates = {
        field: data[field]
        for field in ("title", "ingredients", "instructions", "is_public", "prep_time_minutes")
        if field in data
    }
    if "is_public" in updates:
        updates["is_public"] = 1 if updates["is_public"] else 0

    if "prep_time_minutes" in updates and not validate_prep_time(updates["prep_time_minutes"]):
        return jsonify({
            "error": "prep_time_minutes must be a non-negative integer"
        }), 400

    try:
        update_recipe_fields(recipe_id, updates)
    except IntegrityError:
        orm.session.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409
    cache.delete("all_recipes")  # Clear the cache for the recipe list
    return jsonify(recipe_to_dict(get_recipe_by_id(recipe_id)))


@recipes_bp.delete("/<int:recipe_id>")
@require_auth
def delete_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if str(recipe.owner.id) != g.user_id and g.role != "admin":
        return jsonify({
            "error": "you do not have permission to delete this recipe"
        }), 403

    delete_recipe_by_id(recipe_id)
    cache.delete("all_recipes")  # Clear the cache for the recipe list
    return "", 204

@recipes_bp.get("/count")
@require_auth
def recipe_count():
    count = count_recipes_by_owner(g.user_id)
    return jsonify({"count": count}), 200

