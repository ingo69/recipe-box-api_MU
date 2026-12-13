"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3
from flask import Flask, g, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from sqlite3 import IntegrityError # checks for duplicates
import os
import jwt
from datetime import datetime, timedelta, timezone 
from jwt import ExpiredSignatureError


DATABASE = "recipes.db"

app = Flask(__name__)

# JWT_SECRET = os.environ.get("JWT_SECRET")
JWT_SECRET = "lso93hf9ah3n5nfa009u09u2n39nca04nikk" # temp test ode



# HELPERS =======================================
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


# GETS =====================================
@app.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


@app.get("/recipes")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@app.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


# POSTS ===========================================
@app.route("/users", methods=["POST"])
def register_user():
    data = request.get_json() or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
   
    # Basic validation: all required fields present and non-empty
    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    # PW HASH security ,conversion .............................
    password_hash = generate_password_hash(password)
    
    # insert new user into database...................
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        db.commit()
    except IntegrityError: 
        # username or email already exists...
        return jsonify({"error": "username or email already exists"}), 409
    new_user_id = cursor.lastrowid
    
    # return response.....................
    return (
        jsonify(
            {
                "id": new_user_id,
                "username": username,
                "email": email,
            }
        ),
        201,
    )


@app.post("/login")
def login():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return {"error": "Username and password are required"}, 400

    db = get_db()
    user = db.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if user is None:
        # generic failure – don't say if username or password is wrong
        return {"error": "Invalid credentials"}, 401

     # ✅ user was found: now verify the password against the stored hash
    if not check_password_hash(user["password_hash"], password):
        # generic failure again – same message/status as unknown user
        return {"error": "Invalid credentials"}, 401

    # ✅ success: issue a signed JWT carrying the authenticated identity ...
    if JWT_SECRET is None:
        # fail safely if the signing secret isn't configured
        return {"error": "Server misconfiguration"}, 500

    payload = {
        "sub": str(user["id"]),  # subject = user id as a string
        "role": user["role"], # <-- carry role in the token
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),  # 1hr from now limit
    }

    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    return {
        "token": token,
        "id": user["id"],
        "username": user["username"],
        "role": user["role"]
    }, 200


@app.post("/recipes")
def create_recipe():

    auth_header = request.headers.get("Authorization")
    
    # If missing authorization or Bearer keyword → return 401 with a JSON error
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "authorization problem"}), 401
        
    # If it’s okay, extract the token string (the part after "Bearer "). For now, just store it in a variable; we’ll verify it with PyJWT next.
    token = auth_header.split(" ", 1)[1] # split on "", split only once, store second item

    try:
        # decode and verify the signature.
        payload = jwt.decode(  
            token,
            JWT_SECRET,  # or whatever config key you used
            algorithms=["HS256"],      # match your login algorithm
        )
    except ExpiredSignatureError:       # if token expired
        return jsonify({"error": "token expired"}), 401
    except jwt.InvalidTokenError:       # if invalid or tampered token
        return jsonify({"error": "invalid token"}), 401
    
    # ✅ Now payload is verified; we can safely read payload["sub"] later
    user_id = payload["sub"]
    
    # --------- CREATE RECIPE -----------
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,
                user_id,
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201


# PATCHES ========================================
@app.patch("/recipes/<int:recipe_id>")
def update_recipe(recipe_id):
    # ------ authentication -------
    auth_header = request.headers.get("Authorization")
        
    # If missing authorization or Bearer keyword → return 401 with a JSON error
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "authorization problem"}), 401
            
    # If it’s okay, extract the token string (the part after "Bearer "). For now, just store it in a variable; we’ll verify it with PyJWT next.
    token = auth_header.split(" ", 1)[1] # split on "", split only once, store second item
    
    try:
        # decode and verifie the signature.
        payload = jwt.decode(  
            token,
            JWT_SECRET,  # or whatever config key you used
            algorithms=["HS256"],      # match your login algorithm
        )
    except ExpiredSignatureError:       # if token expired
        return jsonify({"error": "token expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401
    
    # ✅ Now payload is verified; we can safely read payload["sub"] later    
    user_id = payload["sub"]
    role = payload.get("role", "user")

    db = get_db()

	# ----- ownership check -----
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
	    # recipe["owner_id"] will be an int, user_id is a string from the token
    if str(recipe["owner_id"]) != str(user_id) and role != "admin":
        return jsonify({"error": "forbidden: not the owner or admin"}), 403

    # ✅ if we get here, the user owns the recipe

    # ----- updata the data -----
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400
    values.append(recipe_id)
  
    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(row))


# DELETES ==============================================
@app.delete("/recipes/<int:recipe_id>")
def delete_recipe(recipe_id):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "authorization problem"}), 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=["HS256"],
        )
    except ExpiredSignatureError:
        return jsonify({"error": "token expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401

    user_id = payload["sub"]
    role = payload.get("role", "user")

    db = get_db()

    # Load recipe first
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    # Enforce ownership
    # owner OR admin can delete
    if str(recipe["owner_id"]) != str(user_id) and role != "admin":
        return jsonify({"error": "forbidden: not the owner or admin"}), 403

    # Owner may delete
    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)
     