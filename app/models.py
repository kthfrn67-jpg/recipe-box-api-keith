from .extensions import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user")
    recipes = db.relationship("Recipe", back_populates="owner")
    bio = db.Column(db.String, nullable=True)
    
class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    prep_time_minutes = db.Column(db.Integer, nullable=True)
    owner_id = db.Column(
    db.Integer,
    db.ForeignKey("users.id"),nullable=False,)
    owner = db.relationship("User", back_populates="recipes")

    

def get_all_recipes():
    return Recipe.query.order_by(Recipe.id).all()


def get_recipe_by_id(recipe_id):
    return Recipe.query.filter_by(id=recipe_id).first()

def update_recipe_fields(recipe_id, updates):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return
    for field, value in updates.items():
        setattr(recipe, field, value)
    db.session.commit()

def insert_recipe(title, ingredients, instructions, is_public, owner_id, prep_time_minutes=None):
    recipe = Recipe(
        title=title,
        ingredients=ingredients,
        instructions=instructions,
        is_public=is_public,
        owner_id=int(owner_id),
        prep_time_minutes=prep_time_minutes,
    )
    db.session.add(recipe)
    db.session.commit()
    return recipe.id

def delete_recipe_by_id(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is not None:
        db.session.delete(recipe)
        db.session.commit()

def count_recipes_by_owner(owner_id):
    return Recipe.query.filter_by(owner_id=int(owner_id)).count()