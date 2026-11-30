def get_all_recipes(db):
    return db.execute("SELECT * FROM recipes ORDER BY id").fetchall()

def get_recipe_by_id(db, recipe_id):
    return db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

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