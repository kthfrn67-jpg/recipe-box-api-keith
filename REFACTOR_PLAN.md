# Refactor Plan

## Contract vs. Internal Structure

- The **public API contract** must stay the same during this refactor.
- That means: same paths, methods, required headers/body, response JSON shapes, and status codes for all endpoints.
- I am only allowed to change the **internal structure**: how code is organized into files, modules, and layers.

## Target Package Layout (Plan Only)

```text
recipe-box-api/
  app.py               # Entry point to run the server
  REFACTOR_PLAN.md     # This planning document

  recipe_box/          # Main application package (future)
    __init__.py        # Will create the Flask app (later lesson)

    config/            # Settings and configuration
      settings.py      # DB name, debug flags, etc.

    db/                # Database-related helpers
      connection.py    # get_db(), close_db(), init or helpers

    auth/              # Authentication and user-related logic
      routes.py        # /users, /login endpoints
      services.py      # high-level auth logic (register, login)
      data.py          # SQL for users and auth

    recipes/           # Recipe feature area
      routes.py        # /recipes endpoints
      services.py      # business rules (ownership, validation)
      data.py          # SQL for recipes

## Responsibility Inventory (from current app.py)
1. App creation and configuration — creates the Flask app, loads environment variables, sets the database filename, and requires `JWT_SECRET`.

2. Database connection management — opens a SQLite connection through `get_db()`, configures dictionary-style row access, and enables foreign-key enforcement -> goes to db/connection.py

3. Database connection cleanup — closes the connection after the application context ends using `close_db()` and `@app.teardown_appcontext`.

4. Authentication helper — implements `require_auth`, checks the Bearer authorization header, decodes and validates JWTs, handles invalid or expired tokens, and stores the authenticated user ID and role in `g`.

5. User registration — handles `POST /users`, validates registration fields, calls the imported password-hashing helper, inserts users, and handles duplicate usernames or emails. -> mostly auth/routes.py + auth/services.py

6. User login and token creation — handles `POST /login`, validates credentials, calls the imported password-verification helper, and issues signed JWTs with user ID, role, and a two-hour expiration.

7. Recipe routes — handles listing, retrieving, creating, updating, and deleting recipes. -> recipes/routes.py

8. Recipe authorization and ownership — assigns ownership when creating recipes and restricts updates and deletions to the owner or an admin.

9. Request validation — checks required fields and JSON bodies, selects permitted update fields, and supplies defaults for optional recipe fields.

10. Database queries and transactions — contains SQL for user and recipe operations, commits changes, and handles database integrity errors.

11. Recipe response formatting — converts database rows into response dictionaries through `recipe_to_dict()`, including converting `is_public` to a Boolean.

12. HTTP responses and error handling — builds JSON responses and returns status codes for success, invalid input, authentication failures, permission failures, missing records, and conflicts.

13. Root endpoint — handles `GET /` and returns the API name and recipes endpoint.

14. Development server startup — runs the app with debug mode enabled when the file is executed directly.

## Acceptance List (Public API Contract)

## Acceptance List (Public API Contract)

### 1. GET /recipes
- Client sends: nothing (no auth, no body).
- Success: `200` with a JSON list of recipes, ordered by id (`[]` if none).
  Each recipe: `id`, `title`, `ingredients`, `instructions`, `is_public`.
- Failure: none defined.

### 2. POST /recipes
- Client sends: `Authorization: Bearer <token>` and JSON body with `title` and
  `ingredients` (required). `instructions` is optional and defaults to "".
  `is_public` is optional and defaults to true.
- Success: `201` with the new recipe, using the same fields as above.
- Failure: `400` `{"error": "title and ingredients are required"}`.
  Also `409` `{"error": "a recipe with that title already exists"}`.

### 3. POST /login
- Client sends: JSON with non-empty string `username` and `password`.
- Success: `200` `{"id", "username", "email", "token"}`.
- Failure: `401` `{"error": "invalid credentials"}`.
  Missing fields give `400` `{"error": "username and password are required"}`.

### 4. GET /recipes/<int:recipe_id>
- Client sends: recipe id in the URL (no auth, no body).
- Success: `200` with one recipe object.
- Failure: `404` `{"error": "recipe not found"}`.

### 5. DELETE /recipes/<int:recipe_id>
- Client sends: recipe id in the URL and `Authorization: Bearer <token>`.
  The user must be the owner or an admin.
- Success: `204` with an empty body.
- Failure: `403` `{"error": "you do not have permission to delete this recipe"}`.
  A missing recipe gives `404` `{"error": "recipe not found"}`.

  ### 6. GET /
- Client sends: nothing.
- Success: `200` `{"message": "Recipe Box API", "recipes": "/recipes"}`.
- Failure: none defined.

### 7. POST /users
- Client sends: JSON with non-empty string `username`, `email`, `password`.
- Success: `201` `{"id", "username", "email"}` (no password or hash).
- Failure: `400` `{"error": "username, email, and password are required"}`.
  Duplicate username or email gives `409` `{"error": "username or email already exists"}`.

### 8. PATCH /recipes/<int:recipe_id>
- Client sends: recipe id in the URL, `Authorization: Bearer <token>`, and a
  JSON body with at least one of `title`, `ingredients`, `instructions`, `is_public`.
  The user must be the owner or an admin.
- Success: `200` with the updated recipe.
- Failure: `403` `{"error": "you do not have permission to modify this recipe"}`.
  Also `404` `{"error": "recipe not found"}`.
  An empty or missing body gives `400` `{"error": "a JSON body is required"}`.
  A body with no recognized fields gives `400` `{"error": "nothing to update"}`.
  A duplicate title gives `409` `{"error": "a recipe with that title already exists"}`.

  ## Verification (Smoke Test)

- `smoke_test.sh` checks the acceptance list against the running API.
- Run it before and after every refactor step: start the server with `flask --app wsgi run`, then run `bash smoke_test.sh` in a second terminal.
- Baseline: 21 checks, all passing, as of the app package + `wsgi.py` refactor.
- Current gaps: it checks status codes only, and it doesn't test the 403 owner-or-admin cases.

  ## Counts

- Number of distinct responsibilities in current app.py: 14
- Number of acceptance-list items: 8