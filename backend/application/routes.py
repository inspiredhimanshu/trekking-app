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
    

@app.route("/api/admin/delete_trek/<int:trek_id>", methods=["DELETE"])
@jwt_required()
def deleteAdminTrek(trek_id):
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404
    
    if trek.status and trek.status.lower() in ["active", "open"]:
        return jsonify({"message": "Cannot delete trek because it is currently open."}), 400
    if trek.trek_manager_id is not None:
        return jsonify({"message": "Cannot delete trek because a trek manager is assigned."}), 400
    
    # Delete associated bookings first
    Booking.query.filter_by(trek_id=trek_id).delete()
    db.session.delete(trek)
    db.session.commit()
    return jsonify({"message": "Trek deleted successfully"}), 200


@app.route("/api/admin/users", methods=["GET"])
@jwt_required()
def getAdminUsers():
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    
    search = request.args.get("search", "").strip()
    
    query = User.query.filter(User.role.in_(["User", "user"]))
    
    if search:
        query = query.filter(
            db.or_(
                User.name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%")
            )
        )
    
    users = query.all()
    users_data = [{
        "id": u.id,
        "name": u.name,
        "email": u.email,
        "status": u.status
    } for u in users]
    
    return jsonify({"users": users_data}), 200


@app.route("/api/admin/user/<int:user_id>/toggle_status", methods=["PUT"])
@jwt_required()
def toggleUserStatus(user_id):
    admin = current_user
    if admin.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    
    target_user = User.query.get(user_id)
    if not target_user:
        return jsonify({"message": "User not found"}), 404
    
    if target_user.role not in ["User", "user"]:
        return jsonify({"message": "Can only toggle status of regular users"}), 400
    
    target_user.status = not target_user.status
    db.session.commit()
    
    new_status = "active" if target_user.status else "blacklisted"
    return jsonify({"message": f"User {new_status} successfully", "status": target_user.status}), 200


@app.route("/api/admin/bookings", methods=["GET"])
@jwt_required()
def getAdminBookings():
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    
    bookings_data = []
    for b in bookings:
        bookings_data.append({
            "id": b.id,
            "booking_date": b.booking_date.strftime("%Y-%m-%d %H:%M") if b.booking_date else None,
            "status": b.status,
            "user_id": b.user_id,
            "user_name": b.user.name if b.user else "Unknown",
            "user_email": b.user.email if b.user else "",
            "trek_id": b.trek_id,
            "trek_name": b.trek.trek_name if b.trek else "Unknown",
            "trek_location": b.trek.location if b.trek else "",
            "trek_start_date": b.trek.start_date.strftime("%Y-%m-%d") if (b.trek and b.trek.start_date) else None,
            "trek_end_date": b.trek.end_date.strftime("%Y-%m-%d") if (b.trek and b.trek.end_date) else None,
        })
    
    return jsonify({"bookings": bookings_data}), 200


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
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403

    # Query params for filtering
    location = request.args.get("location", "").strip()
    difficulty = request.args.get("difficulty", "").strip()
    status = request.args.get("status", "").strip()
    duration = request.args.get("duration", "").strip()
    search = request.args.get("search", "").strip()

    query = Trek.query

    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if difficulty:
        query = query.filter(Trek.difficulty_level.ilike(difficulty))
    if status:
        query = query.filter(Trek.status.ilike(status))
    if duration:
        try:
            query = query.filter(Trek.duration == int(duration))
        except ValueError:
            pass
    if search:
        query = query.filter(
            db.or_(
                Trek.trek_name.ilike(f"%{search}%"),
                Trek.location.ilike(f"%{search}%"),
                Trek.description.ilike(f"%{search}%")
            )
        )

    treks = query.all()
    treks_data = [serialize_trek(t) for t in treks]

    # Unique locations and difficulty levels for filter dropdowns
    all_locations = db.session.query(Trek.location).distinct().all()
    locations = sorted(set(loc[0] for loc in all_locations if loc[0]))

    all_difficulties = db.session.query(Trek.difficulty_level).distinct().all()
    difficulties = sorted(set(d[0] for d in all_difficulties if d[0]))

    all_durations = db.session.query(Trek.duration).distinct().all()
    durations = sorted(set(d[0] for d in all_durations if d[0]))

    return jsonify({
        "treks": treks_data,
        "locations": locations,
        "difficulties": difficulties,
        "durations": durations,
        "user_name": user.name
    }), 200


@app.route('/api/user/trek/<int:trek_id>', methods=["GET"])
@jwt_required()
def getUserTrekDetail(trek_id):
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    # Check if user already booked this trek
    existing_booking = Booking.query.filter_by(user_id=user.id, trek_id=trek_id).first()

    trek_data = serialize_trek(trek)
    trek_data["already_booked"] = existing_booking is not None

    return jsonify({"trek": trek_data}), 200


@app.route('/api/user/book/<int:trek_id>', methods=["POST"])
@jwt_required()
def bookTrek(trek_id):
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    if trek.status.lower() != "active":
        return jsonify({"message": "This trek is not currently open for booking"}), 400

    if trek.available_slots <= 0:
        return jsonify({"message": "No available slots for this trek"}), 400

    existing = Booking.query.filter_by(user_id=user.id, trek_id=trek_id).first()
    if existing:
        return jsonify({"message": "You have already booked this trek"}), 400

    new_booking = Booking(user_id=user.id, trek_id=trek_id, status="Booked")
    trek.available_slots -= 1

    db.session.add(new_booking)
    db.session.commit()

    return jsonify({"message": "Trek booked successfully!"}), 201


@app.route('/api/user/bookings', methods=["GET"])
@jwt_required()
def getUserBookings():
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403

    bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.booking_date.desc()).all()

    bookings_data = []
    for b in bookings:
        bookings_data.append({
            "id": b.id,
            "booking_date": b.booking_date.strftime("%Y-%m-%d %H:%M") if b.booking_date else None,
            "status": b.status,
            "trek_id": b.trek_id,
            "trek_name": b.trek.trek_name if b.trek else "Unknown",
            "trek_location": b.trek.location if b.trek else "",
            "trek_start_date": b.trek.start_date.strftime("%Y-%m-%d") if (b.trek and b.trek.start_date) else None,
            "trek_end_date": b.trek.end_date.strftime("%Y-%m-%d") if (b.trek and b.trek.end_date) else None,
            "trek_status": b.trek.status if b.trek else "",
            "trek_difficulty": b.trek.difficulty_level if b.trek else "",
            "trek_duration": b.trek.duration if b.trek else 0,
        })

    return jsonify({"bookings": bookings_data}), 200


@app.route('/api/user/profile', methods=["GET"])
@jwt_required()
def getUserProfile():
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403

    return jsonify({
        "profile": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
        }
    }), 200


@app.route('/api/user/profile', methods=["PUT"])
@jwt_required()
def updateUserProfile():
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403

    if not request.is_json:
        return jsonify({"message": "Missing JSON in request"}), 400

    data = request.get_json()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    if not name or not email:
        return jsonify({"message": "Name and email are required"}), 400

    # Check email uniqueness
    another = User.query.filter_by(email=email).first()
    if another and another.id != user.id:
        return jsonify({"message": "Email already exists"}), 400

    user.name = name
    user.email = email
    if password:
        user.password = password

    db.session.commit()

    return jsonify({"message": "Profile updated successfully"}), 200


@app.route('/api/manager')
@jwt_required()
def getManager():

    return jsonify({"message": "This is managers page"}), 200

