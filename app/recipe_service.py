from app.models import count_recipes_by_owner


def get_recipe_count_for_user(db, user_id):
    return count_recipes_by_owner(db, int(user_id))

def recipe_to_dict(recipe):
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
    }