from flask import current_app as app, jsonify, request,abort
from .models import *
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, current_user, verify_jwt_in_request

@app.before_request
def check_blacklisted_user():
    if request.path.startswith("/api/"):
        if request.path in ["/api/login", "/api/register", "/api/logout"]:
            return
        try:
            verify_jwt_in_request(optional=True)
            if current_user:
                if current_user.status != True:
                    return jsonify({"message": "u r blacklisted contact admin"}), 403
        except Exception:
            pass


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
    if user.status != True or (user.role and user.role.lower() in ["manager", "staff"] and user.trek_manager and user.trek_manager.tmstatus == "blacklisted"):
        return jsonify({"message": "User account is Blocked. Please Contact Admin"}), 403
    access_token = create_access_token(identity=user)
    return jsonify({ "message" : "Login successful","token" : access_token, "user_id" : user.id,"role" : user.role, "name": user.name }), 200


@app.route('/api/register', methods=['POST'])
def register():
    
    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400
    data = request.get_json()
    
    email = data['email'] if 'email' in data else None
    password = data['password'] if 'password' in data else None
    name = data['name'] if 'name' in data else None
    
    if not email or not password or not name:
        return jsonify({"message": "Missing required Information"}), 400
    
    if User.query.filter_by(email = email).first():
        return jsonify({"message": "Email already exists"}),400
    
    new_user = User(email = email, password = password, name = name)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User registered successfully, Redirecting to Login"}), 201

@app.route("/api/logout")
def logout():
    return jsonify({"message": "Logout successful"}), 200

from datetime import datetime

def serialize_trek(t):
    return {
        "id": t.id,
        "trek_name": t.trek_name,
        "description": t.description,
        "location": t.location,
        "duration": t.duration,
        "status": t.status,
        "difficulty_level": t.difficulty_level,
        "available_slots": t.available_slots,
        "total_slots": t.total_slots,
        "start_date": t.start_date.strftime("%Y-%m-%d") if t.start_date else None,
        "end_date": t.end_date.strftime("%Y-%m-%d") if t.end_date else None,
        "trek_manager_id": t.trek_manager_id,
        "trek_manager_name": t.trek_manager.user.name if (t.trek_manager and t.trek_manager.user) else "Unassigned"
    }

@app.route("/api/admin/trek")
@jwt_required()
def getAdminTrek():
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    treks = Trek.query.all()
    treks_data = [serialize_trek(t) for t in treks]
    return jsonify({"treks": treks_data}), 200

@app.route("/api/admin/trek/<int:trek_id>", methods=["GET"])
@jwt_required()
def getAdminTrekDetails(trek_id):
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404
    return jsonify({"trek": serialize_trek(trek)}), 200

@app.route("/api/admin/trek_managers", methods=["GET"])
@jwt_required()
def getTrekManagers():
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    
    status_filter = request.args.get("status")
    if status_filter:
        managers = TrekManager.query.filter_by(tmstatus=status_filter).all()
    else:
        managers = TrekManager.query.all()

    managers_data = [{
        "id": m.id,
        "name": m.user.name,
        "email": m.user.email,
        "phone_number": m.phone_number,
        "status": m.tmstatus
    } for m in managers]
    return jsonify({"managers": managers_data}), 200

@app.route("/api/admin/trek_manager/<int:manager_id>", methods=["GET"])
@jwt_required()
def getTrekManagerDetails(manager_id):
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    manager = TrekManager.query.get(manager_id)
    if not manager:
        return jsonify({"message": "Manager not found"}), 404
    return jsonify({
        "manager": {
            "id": manager.id,
            "name": manager.user.name,
            "email": manager.user.email,
            "phone_number": manager.phone_number,
            "status": manager.tmstatus
        }
    }), 200

@app.route("/api/admin/add_trek_manager", methods=["POST"])
@jwt_required()
def addTrekManager():
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400
    
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    phone_number = data.get('phone_number')

    if not all([name, email, password, phone_number]):
        return jsonify({"message": "Missing required Information"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already exists"}), 400

    new_user = User(email=email, password=password, role="Manager", name=name, status=True)
    db.session.add(new_user)
    db.session.flush()

    new_manager = TrekManager(phone_number=phone_number, user_id=new_user.id, tmstatus="active")
    db.session.add(new_manager)
    db.session.commit()

    return jsonify({"message": "Trek Manager added successfully"}), 201

@app.route("/api/admin/edit_trek_manager/<int:manager_id>", methods=["PUT"])
@jwt_required()
def editTrekManager(manager_id):
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400
    
    manager = TrekManager.query.get(manager_id)
    if not manager:
        return jsonify({"message": "Manager not found"}), 404

    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    phone_number = data.get('phone_number')
    status = data.get('status')

    if not all([name, email, phone_number, status]):
        return jsonify({"message": "Missing required Information"}), 400

    another_user = User.query.filter_by(email=email).first()
    if another_user and another_user.id != manager.user_id:
        return jsonify({"message": "Email already exists"}), 400

    if status == "blacklisted":
        active_trek = Trek.query.filter_by(trek_manager_id=manager_id, status="active").first()
        if active_trek:
            return jsonify({"message": "Cannot blacklist manager as they are currently on an active trek: " + active_trek.trek_name}), 400
        manager.user.status = False
    else:
        manager.user.status = True

    manager.user.name = name
    manager.user.email = email
    if password:
        manager.user.password = password
    manager.phone_number = phone_number
    manager.tmstatus = status

    db.session.commit()
    return jsonify({"message": "Trek Manager updated successfully"}), 200

@app.route("/api/admin/add_trek", methods=["POST"])
@jwt_required()
def addAdminTrek():
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400
    
    data = request.get_json()
    trek_name = data.get('trek_name')
    location = data.get('location')
    description = data.get('description')
    duration = data.get('duration')
    difficulty_level = data.get('difficulty_level')
    total_slots = data.get('total_slots')
    available_slots = data.get('available_slots')
    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    trek_manager_id = data.get('trek_manager_id')

    if not all([trek_name, location, description, duration, difficulty_level, total_slots, available_slots, start_date_str, end_date_str]):
        return jsonify({"message": "Missing required Information"}), 400

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"message": "Invalid date format, use YYYY-MM-DD"}), 400

    if trek_manager_id:
        status = "active"
        manager = TrekManager.query.get(trek_manager_id)
        if not manager:
            return jsonify({"message": "Selected Trek Manager does not exist"}), 404
    else:
        status = "inactive"
        trek_manager_id = None

    new_trek = Trek(
        trek_name=trek_name,
        location=location,
        description=description,
        duration=int(duration),
        difficulty_level=difficulty_level,
        total_slots=int(total_slots),
        available_slots=int(available_slots),
        start_date=start_date,
        end_date=end_date,
        trek_manager_id=trek_manager_id,
        status=status
    )
    db.session.add(new_trek)
    db.session.commit()
    return jsonify({"message": "Trek added successfully"}), 201

@app.route("/api/admin/edit_trek/<int:trek_id>", methods=["PUT"])
@jwt_required()
def editAdminTrek(trek_id):
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400
    
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    data = request.get_json()
    trek_name = data.get('trek_name')
    location = data.get('location')
    description = data.get('description')
    duration = data.get('duration')
    difficulty_level = data.get('difficulty_level')
    total_slots = data.get('total_slots')
    available_slots = data.get('available_slots')
    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    trek_manager_id = data.get('trek_manager_id')

    if not all([trek_name, location, description, duration, difficulty_level, total_slots, available_slots, start_date_str, end_date_str]):
        return jsonify({"message": "Missing required Information"}), 400

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"message": "Invalid date format, use YYYY-MM-DD"}), 400

    if trek_manager_id:
        status = "active"
        manager = TrekManager.query.get(trek_manager_id)
        if not manager:
            return jsonify({"message": "Selected Trek Manager does not exist"}), 404
        trek.trek_manager_id = trek_manager_id
    else:
        status = "inactive"
        trek.trek_manager_id = None

    trek.trek_name = trek_name
    trek.location = location
    trek.description = description
    trek.duration = int(duration)
    trek.difficulty_level = difficulty_level
    trek.total_slots = int(total_slots)
    trek.available_slots = int(available_slots)
    trek.start_date = start_date
    trek.end_date = end_date
    trek.status = status

    db.session.commit()
    return jsonify({"message": "Trek updated successfully"}), 200
    

@app.route('/api/admin')
@jwt_required()
def getAdmin():
    # we will check role of user
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    totalUsers = User.query.filter(User.role.in_(["user", "User"])).count()
    totalStaff = User.query.filter(User.role.in_(["manager", "Manager", "Staff"])).count()
    totalTreks = Trek.query.count()
    totalBookings = Booking.query.count()
    print("totalUsers:", totalUsers)
    print("totalStaff:", totalStaff)
    print("totalTreks:", totalTreks)
    print("totalBookings:", totalBookings)
    return jsonify({
        "message": "This is admins page", 
        "total_users": totalUsers, 
        "total_staff": totalStaff, 
        "total_treks": totalTreks, 
        "total_bookings": totalBookings,
        "user_name" : current_user.name
    }), 200

@app.route('/api/user')
@jwt_required()
def getUser():

    return jsonify({"message": "This is users page"}), 200
    

@app.route('/api/manager')
@jwt_required()
def getManager():

    return jsonify({"message": "This is managers page"}), 200

