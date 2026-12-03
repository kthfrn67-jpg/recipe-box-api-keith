from .extensions import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)

class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    

def get_all_recipes():
    return Recipe.query.order_by(Recipe.id).all()


def get_recipe_by_id(recipe_id):
    return Recipe.query.filter_by(id=recipe_id).first()

def update_recipe_fields(db, recipe_id, fields_to_update, values):
    sql = f"UPDATE recipes SET {', '.join(fields_to_update)} WHERE id = ?"
    db.execute(sql, (*values, recipe_id))
    db.commit()

def insert_recipe(db, title, ingredients, instructions, is_public, owner_id):
    cur = db.execute(
        "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id) "
        "VALUES (?, ?, ?, ?, ?)",
        (title, ingredients, instructions, is_public, owner_id),
    )
    db.commit()
    return cur.lastrowid


def delete_recipe_by_id(db, recipe_id):
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()

def count_recipes_by_owner(db, owner_id):
    row = db.execute(
        "SELECT COUNT(*) AS n FROM recipes WHERE owner_id = ?",
        (owner_id,),
    ).fetchone()
    return row["n"]