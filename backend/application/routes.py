from flask import current_app as app, jsonify, request,abort
from .models import *
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, current_user


@app.route('/api/login', methods=['POST'])
def login():
    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400

    data = request.get_json()
    
    email = data['email'] if 'email' in data else None
    password = data['password'] if 'password' in data else None

    if not email:
        return jsonify({"message": "Missing email parameter"}), 400
    if not password:
        return jsonify({"message": "Missing password parameter"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or user.password != password:
        return jsonify({"message": "Bad email or password"}), 401
    if user.status != True:
        return jsonify({"message": "User account is Blocked. Please Contact Admin"}), 403
    access_token = create_access_token(identity=user)
    return jsonify({ "message" : "Login successful","token" : access_token, "user_id" : user.id,"role" : user.role }), 200


@app.route('/api/register', methods=['POST'])
def register():
    
    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400
    data = request.get_json()
    
    email = data['email'] if 'email' in data else None
    password = data['password'] if 'password' in data else None
    location = data['location'] if 'location' in data else None
    name = data['name'] if 'name' in data else None
    
    if not email or not password or not location or not name:
        return jsonify({"message": "Missing required Information"}), 400
    
    if User.query.filter_by(email = email).first():
        return jsonify({"message": "Email already exists"}),400
    
    new_user = User(email = email, password = password,location = location, name = name)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User registered successfully, Redirecting to Login"}), 201
    