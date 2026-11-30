from app.models import count_recipes_by_owner


def get_recipe_count_for_user(db, user_id):
    return count_recipes_by_owner(db, int(user_id))

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }
