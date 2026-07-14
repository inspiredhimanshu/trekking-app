from flask import current_app as app, jsonify, request
from .models import *
from flask_jwt_extended import create_access_token, jwt_required, current_user, verify_jwt_in_request
from app import cache

@app.before_request
def check_blacklisted_user():
    if request.path.startswith("/api/"):
        if request.path in ["/api/login", "/api/register", "/api/logout"]:
            return
        try:
            verify_jwt_in_request(optional=True)
            if current_user:
                if current_user.status != True:
                    return jsonify({"message": "Your account is Blocked. Please Contact Admin"}), 403
        except Exception:
            pass

@app.after_request
def clear_cache_on_mutation(response):
    if request.method in ['POST', 'PUT', 'DELETE']:
        if response.status_code in [200, 201]:
            # Don't clear cache for login, export, or profile updates
            if request.path not in ["/api/login", "/api/user/export", "/api/logout"]:
                cache.clear()
    return response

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
        return jsonify({"message": "Your account is Blocked. Please Contact Admin"}), 403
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
    #Logout Happens in front-end as i will delete the userstore in vue, and since jwt is stateless and we have current_user and jwt_required() it will automatically logout the user when the token is expired or not present 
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
    include_manager_id = request.args.get("include_manager_id")
    
    if status_filter:
        # Match 'unassigned' (and 'active' for compatibility)
        if status_filter in ["active", "unassigned"]:
            managers = TrekManager.query.filter(TrekManager.tmstatus.in_(["unassigned"])).all()
        else:
            managers = TrekManager.query.filter_by(tmstatus=status_filter).all()
    else:
        managers = TrekManager.query.all()

    if include_manager_id:
        try:
            inc_id = int(include_manager_id)
            inc_manager = TrekManager.query.get(inc_id)
            if inc_manager and inc_manager not in managers:
                # Need to convert list or append
                if not isinstance(managers, list):
                    managers = list(managers)
                managers.append(inc_manager)
        except ValueError:
            pass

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

    new_manager = TrekManager(phone_number=phone_number, user_id=new_user.id, tmstatus="unassigned")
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
        # Can only blacklist if manager is not assigned to any non-done trek
        non_done_trek = Trek.query.filter(
            Trek.trek_manager_id == manager_id,
            ~Trek.status.in_(["done", "inactive"])
        ).first()
        if non_done_trek:
            return jsonify({"message": "Cannot blacklist manager as they are assigned to trek: " + non_done_trek.trek_name + " (status: " + non_done_trek.status + ")"}), 400
        manager.user.status = False
        manager.tmstatus = "blacklisted"
    else:
        manager.user.status = True
        # Check if they have any non-done treks to determine tmstatus
        has_active_treks = Trek.query.filter(
            Trek.trek_manager_id == manager_id,
            ~Trek.status.in_(["done", "inactive"])
        ).first()
        manager.tmstatus = "assigned" if has_active_treks else "unassigned"

    manager.user.name = name
    manager.user.email = email
    if password:
        manager.user.password = password
    manager.phone_number = phone_number

    db.session.commit()
    return jsonify({"message": "Trek Manager updated successfully"}), 200

@app.route("/api/admin/trek_manager/<int:manager_id>/toggle_blacklist", methods=["PUT"])
@jwt_required()
def toggleManagerBlacklist(manager_id):
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    
    manager = TrekManager.query.get(manager_id)
    if not manager:
        return jsonify({"message": "Manager not found"}), 404

    if manager.tmstatus != "blacklisted":
        # Trying to blacklist — check if assigned to any non-done trek
        non_done_trek = Trek.query.filter(
            Trek.trek_manager_id == manager_id,
            ~Trek.status.in_(["done", "inactive"])
        ).first()
        if non_done_trek:
            return jsonify({"message": f"Cannot blacklist: assigned to '{non_done_trek.trek_name}' (status: {non_done_trek.status})"}), 400
        manager.tmstatus = "blacklisted"
        manager.user.status = False
    else:
        # Un-blacklisting
        has_active_treks = Trek.query.filter(
            Trek.trek_manager_id == manager_id,
            ~Trek.status.in_(["done", "inactive"])
        ).first()
        manager.tmstatus = "assigned" if has_active_treks else "unassigned"
        manager.user.status = True
    
    db.session.commit()
    new_status = manager.tmstatus
    return jsonify({"message": f"Manager status changed to '{new_status}'", "status": new_status}), 200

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
        manager = TrekManager.query.get(trek_manager_id)
        if not manager:
            return jsonify({"message": "Selected Trek Manager does not exist"}), 404
        # Check for date overlap with manager's existing treks
        overlapping = Trek.query.filter(
            Trek.trek_manager_id == trek_manager_id,
            ~Trek.status.in_(["done", "inactive"]),
            Trek.start_date <= end_date,
            Trek.end_date >= start_date
        ).first()
        if overlapping:
            return jsonify({"message": f"Manager is already assigned to '{overlapping.trek_name}' ({overlapping.start_date} to {overlapping.end_date}) which overlaps with these dates."}), 400
        status = "open"
        manager.tmstatus = "assigned"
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

    old_manager_id = trek.trek_manager_id

    if trek_manager_id:
        manager = TrekManager.query.get(trek_manager_id)
        if not manager:
            return jsonify({"message": "Selected Trek Manager does not exist"}), 404
        # Check for date overlap (exclude current trek)
        overlapping = Trek.query.filter(
            Trek.trek_manager_id == trek_manager_id,
            Trek.id != trek_id,
            ~Trek.status.in_(["done", "inactive"]),
            Trek.start_date <= end_date,
            Trek.end_date >= start_date
        ).first()
        if overlapping:
            return jsonify({"message": f"Manager is already assigned to '{overlapping.trek_name}' ({overlapping.start_date} to {overlapping.end_date}) which overlaps with these dates."}), 400
        status = "open"
        trek.trek_manager_id = trek_manager_id
        manager.tmstatus = "assigned"
    else:
        status = "inactive"
        trek.trek_manager_id = None

    # If old manager was unassigned, check if they should become "active" (free)
    if old_manager_id and old_manager_id != trek_manager_id:
        old_manager = TrekManager.query.get(old_manager_id)
        if old_manager:
            has_other_treks = Trek.query.filter(
                Trek.trek_manager_id == old_manager_id,
                Trek.id != trek_id,
                ~Trek.status.in_(["done", "inactive"])
            ).first()
            if not has_other_treks:
                old_manager.tmstatus = "unassigned"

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
    
    if trek.status and trek.status.lower() in ["closed","active"]:
        return jsonify({"message": "Cannot delete trek because it is currently open or active."}), 400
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
    
    # If user is being blacklisted, cancel their bookings for open/closed treks and restore slots
    if not target_user.status:
        bookings_to_cancel = Booking.query.filter_by(user_id=user_id, booking_status=1).all()
        for booking in bookings_to_cancel:
            trek = Trek.query.get(booking.trek_id)
            if trek and trek.status in ["open", "closed"]:
                if booking.status == "Booked":
                    trek.available_slots += 1
                # If trek was closed due to full slots, reopen it
                if trek.status == "closed" and trek.available_slots > 0:
                    trek.status = "open"
                booking.booking_status = 0
    
    db.session.commit()
    
    new_status = "active" if target_user.status else "blacklisted"
    return jsonify({"message": f"User {new_status} successfully", "status": target_user.status}), 200


@app.route("/api/admin/bookings", methods=["GET"])
@jwt_required()
def getAdminBookings():
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
    
    # Sort: Booked (incomplete) first, then Completed, each by booking_date desc
    from sqlalchemy import case
    bookings = Booking.query.order_by(
        case(
            (Booking.status == "Booked", 0),
            else_=1
        ),
        Booking.booking_date.desc()
    ).all()
    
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
            "trek_status": b.trek.status.lower() if b.trek else "",
            "booking_status": b.booking_status,
        })
    
    return jsonify({"bookings": bookings_data}), 200


@app.route('/api/admin')
@jwt_required()
def adminDashboard():
    # we will check role of user
    user = current_user
    if user.role != "Admin":
        return jsonify({"message": "You are not authorized to access this page"}), 403
        
    cache_key = f"admin_dashboard_{user.id}"
    cached_data = cache.get(cache_key)
    if cached_data:
        return jsonify(cached_data), 200
    totalUsers = User.query.filter(User.role.in_(["user", "User"])).count()
    activeUsers = User.query.filter(User.role.in_(["user", "User"]), User.status == True).count()
    blacklistedUsers = User.query.filter(User.role.in_(["user", "User"]), User.status == False).count()

    totalStaff = TrekManager.query.count()
    assignedStaff = TrekManager.query.filter_by(tmstatus="assigned").count()
    unassignedStaff = TrekManager.query.filter_by(tmstatus="unassigned").count()
    blacklistedStaff = TrekManager.query.filter_by(tmstatus="blacklisted").count()

    totalTreks = Trek.query.count()
    totalBookings = Booking.query.count()

    # Trek status breakdown
    trek_status_counts = {
        "inactive": Trek.query.filter_by(status="inactive").count(),
        "open": Trek.query.filter_by(status="open").count(),
        "closed": Trek.query.filter_by(status="closed").count(),
        "active": Trek.query.filter_by(status="active").count(),
        "done": Trek.query.filter_by(status="done").count(),
    }


    # Treks with lowest availability (open treks with few slots left)
    low_availability = Trek.query.filter(
        Trek.status.in_(["open"]),
        Trek.available_slots <= 5
    ).order_by(Trek.available_slots.asc()).limit(5).all()
    low_availability_treks = [{
        "id": t.id,
        "trek_name": t.trek_name,
        "location": t.location,
        "available_slots": t.available_slots,
        "total_slots": t.total_slots,
        "status": t.status
    } for t in low_availability]

    # Booking status breakdown
    booked_count = Booking.query.filter_by(status="Booked").count()
    completed_count = Booking.query.filter_by(status="Completed").count()


    # Top 5 most booked treks (calculated in Python using relationships)
    all_treks = Trek.query.all()
    treks_with_booking_counts = []
    for t in all_treks:
        booking_count = len(t.bookings)
        if booking_count > 0:
            treks_with_booking_counts.append({
                "id": t.id,
                "trek_name": t.trek_name,
                "location": t.location,
                "status": t.status,
                "booking_count": booking_count
            })
    
    # Sort by booking_count descending and take the top 5
    treks_with_booking_counts.sort(key=lambda x: x["booking_count"], reverse=True)
    top_booked_treks = treks_with_booking_counts[:5]

    response_data = {
        "message": "Admin dashboard",
        "user_name": current_user.name,
        "total_users": totalUsers,
        "active_users": activeUsers,
        "blacklisted_users": blacklistedUsers,
        "total_staff": totalStaff,
        "assigned_staff": assignedStaff,
        "unassigned_staff": unassignedStaff,
        "blacklisted_staff": blacklistedStaff,
        "total_treks": totalTreks,
        "total_bookings": totalBookings,
        "trek_status_counts": trek_status_counts,
        "low_availability_treks": low_availability_treks,
        "booked_count": booked_count,
        "completed_count": completed_count,
        "top_booked_treks": top_booked_treks
    }
    cache.set(cache_key, response_data, timeout=300)
    return jsonify(response_data), 200

@app.route('/api/user')
@jwt_required()
def getUser():
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403

    cache_key = f"user_treks_{request.query_string.decode('utf-8')}"
    cached_data = cache.get(cache_key)
    if cached_data:
        cached_data["user_name"] = user.name
        return jsonify(cached_data), 200

    # Query params for filtering
    location = request.args.get("location", "").strip()
    difficulty = request.args.get("difficulty", "").strip()
    status = request.args.get("status", "").strip()
    duration = request.args.get("duration", "").strip()
    search = request.args.get("search", "").strip()

    # Base query with optional filters
    base_query = Trek.query

    if location:
        base_query = base_query.filter(Trek.location.ilike(f"%{location}%"))
    if difficulty:
        base_query = base_query.filter(Trek.difficulty_level.ilike(difficulty))
    if duration:
        try:
            base_query = base_query.filter(Trek.duration == int(duration))
        except ValueError:
            pass
    if search:
        base_query = base_query.filter(
            db.or_(
                Trek.trek_name.ilike(f"%{search}%"),
                Trek.location.ilike(f"%{search}%"),
                Trek.description.ilike(f"%{search}%")
            )
        )

    # If a specific status filter is applied, return flat list
    if status:
        query_filter = base_query.filter(Trek.status.ilike(status))
        if status.lower() == "inactive":
            query_filter = query_filter.filter(Trek.trek_manager_id.is_not(None))
        treks = query_filter.all()
        treks_data = [serialize_trek(t) for t in treks]
    else:
        treks_data = None  # Will use categorized view

    # Categorized treks for the dashboard (exclude inactive treks that are unassigned)
    upcoming_treks = [serialize_trek(t) for t in base_query.filter(Trek.status == "inactive", Trek.trek_manager_id.is_not(None)).all()]
    open_treks = [serialize_trek(t) for t in base_query.filter(Trek.status == "open").all()]
    closed_treks = [serialize_trek(t) for t in base_query.filter(Trek.status == "closed").all()]

    # Unique locations and difficulty levels for filter dropdowns
    all_locations = db.session.query(Trek.location).distinct().all()
    locations = sorted(set(loc[0] for loc in all_locations if loc[0]))

    all_difficulties = db.session.query(Trek.difficulty_level).distinct().all()
    difficulties = sorted(set(d[0] for d in all_difficulties if d[0]))

    all_durations = db.session.query(Trek.duration).distinct().all()
    durations = sorted(set(d[0] for d in all_durations if d[0]))

    response = {
        "upcoming_treks": upcoming_treks,
        "open_treks": open_treks,
        "closed_treks": closed_treks,
        "locations": locations,
        "difficulties": difficulties,
        "durations": durations,
    }
    if treks_data is not None:
        response["treks"] = treks_data
        
    cache.set(cache_key, response, timeout=300)
    
    response["user_name"] = user.name
    return jsonify(response), 200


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
    existing_booking = Booking.query.filter_by(user_id=user.id, trek_id=trek_id, booking_status=1).first()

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

    if trek.status.lower() != "open":
        return jsonify({"message": "This trek is not currently open for booking"}), 400

    if trek.available_slots <= 0:
        return jsonify({"message": "No available slots for this trek"}), 400

    existing = Booking.query.filter_by(user_id=user.id, trek_id=trek_id, booking_status=1).first()
    if existing:
        return jsonify({"message": "You have already booked this trek"}), 400

    new_booking = Booking(user_id=user.id, trek_id=trek_id, status="Booked")
    trek.available_slots -= 1

    # Auto-close trek when all slots are filled
    if trek.available_slots == 0:
        trek.status = "closed"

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
            "booking_status": b.booking_status,
        })

    return jsonify({"bookings": bookings_data}), 200

@app.route('/api/user/booking/<int:booking_id>/cancel', methods=["PUT"])
@jwt_required()
def userCancelBooking(booking_id):
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403
        
    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({"message": "Booking not found"}), 404
        
    if booking.user_id != user.id:
        return jsonify({"message": "You can only cancel your own bookings"}), 403
        
    if booking.booking_status == 0:
        return jsonify({"message": "Booking is already cancelled"}), 400
        
    trek = Trek.query.get(booking.trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404
        
    if trek.status.lower() != "open":
        return jsonify({"message": "You can only cancel your booking if the trek is open"}), 400
        
    # If active booking ("Booked"), restore slot on the trek
    if booking.status == "Booked":
        if trek.available_slots < trek.total_slots:
            trek.available_slots += 1
        if trek.status.lower() == "closed" and trek.available_slots > 0:
            trek.status = "open"
            
    booking.booking_status = 0
    db.session.commit()
    
    return jsonify({"message": "Your booking has been cancelled successfully"}), 200

@app.route('/api/user/export', methods=["POST"])
@jwt_required()
def triggerCSVExport():
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403
        
    from application.tasks import export_user_bookings_csv
    task = export_user_bookings_csv.delay(user.id)
    
    return jsonify({"message": "Export started", "task_id": task.id}), 200

@app.route('/api/user/export/download', methods=["GET"])
@jwt_required()
def downloadCSVExport():
    user = current_user
    if user.role not in ["User", "user"]:
        return jsonify({"message": "Not authorized"}), 403
        
    import os
    from flask import send_file
    filepath = os.path.join('static', 'exports', f'user_{user.id}_bookings.csv')
    if not os.path.exists(filepath):
        return jsonify({"message": "No export found. Please request an export first."}), 404
        
    return send_file(filepath, as_attachment=True)

@app.route('/api/admin/report/download', methods=["GET"])
@jwt_required()
def downloadAdminReport():
    user = current_user
    if user.role.lower() != "admin":
        return jsonify({"message": "Not authorized"}), 403
        
    import os
    from datetime import datetime
    from flask import send_file
    
    filename = f"monthly_report_{datetime.utcnow().strftime('%Y_%m')}.html"
    filepath = os.path.join('static', 'reports', filename)
    
    if not os.path.exists(filepath):
        return jsonify({"message": "Report for this month has not been generated yet."}), 404
        
    attach = request.args.get('attach', 'false').lower() == 'true'
    return send_file(filepath, as_attachment=attach)
@app.route('/api/notifications', methods=["GET"])
@jwt_required()
def getNotifications():
    user = current_user
    from application.models import Notification
    
    notifs = Notification.query.filter_by(user_id=user.id).order_by(Notification.created_at.desc()).all()
    data = []
    for n in notifs:
        data.append({
            "id": n.id,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at.strftime("%Y-%m-%d %H:%M") if n.created_at else ""
        })
        n.is_read = True # Mark as read upon fetching
        
    from application.models import db
    db.session.commit()
    
    return jsonify({"notifications": data}), 200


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
def managerDashboard():
    user = current_user
    if user.role not in ["Manager", "manager", "Staff"]:
        return jsonify({"message": "Not authorized"}), 403
        
    cache_key = f"manager_dashboard_{user.id}"
    cached_data = cache.get(cache_key)
    if cached_data:
        return jsonify(cached_data), 200

    manager = TrekManager.query.filter_by(user_id=user.id).first()
    if not manager:
        return jsonify({"message": "Manager profile not found"}), 404

    assigned_treks = Trek.query.filter_by(trek_manager_id=manager.id).all()
    treks_data = []
    for t in assigned_treks:
        trek_data = serialize_trek(t)
        trek_data["total_bookings"] = Booking.query.filter_by(trek_id=t.id).count()
        treks_data.append(trek_data)

    response_data = {
        "message": "Manager dashboard",
        "manager_name": user.name,
        "manager_id": manager.id,
        "tmstatus": manager.tmstatus,
        "treks": treks_data
    }
    cache.set(cache_key, response_data, timeout=300)
    return jsonify(response_data), 200


@app.route('/api/manager/trek/<int:trek_id>/status', methods=["PUT"])
@jwt_required()
def updateTrekStatus(trek_id):
    user = current_user
    if user.role not in ["Manager", "manager", "Staff"]:
        return jsonify({"message": "Not authorized"}), 403

    manager = TrekManager.query.filter_by(user_id=user.id).first()
    if not manager:
        return jsonify({"message": "Manager profile not found"}), 404

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404
    if trek.trek_manager_id != manager.id:
        return jsonify({"message": "You are not assigned to this trek"}), 403

    data = request.get_json()
    new_status = data.get("status", "").lower()

    # Allowed transitions
    allowed = {
        "open": ["closed"],
        "closed": ["open", "active"],
        "active": ["done"]
    }
    current = trek.status.lower()
    if new_status not in allowed.get(current, []):
        return jsonify({"message": f"Cannot change status from '{current}' to '{new_status}'"}), 400

    # Reopening check: if reopening when available slots is 0, they MUST specify and increase total slots
    if new_status == "open":
        if trek.available_slots == 0:
            new_total_slots = data.get("total_slots")
            if not new_total_slots:
                return jsonify({"message": "Trek has 0 available slots. You must specify and increase total slots to reopen."}), 400
            try:
                new_total_slots = int(new_total_slots)
            except ValueError:
                return jsonify({"message": "Invalid total slots value"}), 400
                
            if new_total_slots <= trek.total_slots:
                return jsonify({"message": f"New total slots must be greater than current total slots ({trek.total_slots}) to reopen."}), 400
            
            # Dynamically increase slots by the difference
            diff = new_total_slots - trek.total_slots
            trek.available_slots += diff
            trek.total_slots = new_total_slots

    trek.status = new_status

    # If marking as done, update all bookings to Completed and check manager tmstatus
    if new_status == "done":
        bookings = Booking.query.filter_by(trek_id=trek_id, status="Booked").all()
        for b in bookings:
            b.status = "Completed"
        # Check if manager has any other non-done treks
        other_treks = Trek.query.filter(
            Trek.trek_manager_id == manager.id,
            Trek.id != trek_id,
            ~Trek.status.in_(["done", "inactive"])
        ).first()
        if not other_treks:
            manager.tmstatus = "unassigned"  # free

    db.session.commit()
    return jsonify({"message": f"Trek status updated to '{new_status}'"}), 200


@app.route('/api/manager/trek/<int:trek_id>/slots', methods=["PUT"])
@jwt_required()
def updateTrekSlots(trek_id):
    user = current_user
    if user.role not in ["Manager", "manager", "Staff"]:
        return jsonify({"message": "Not authorized"}), 403

    manager = TrekManager.query.filter_by(user_id=user.id).first()
    if not manager:
        return jsonify({"message": "Manager profile not found"}), 404

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404
    if trek.trek_manager_id != manager.id:
        return jsonify({"message": "You are not assigned to this trek"}), 403

    data = request.get_json()
    total_slots = data.get("total_slots")

    if total_slots is None:
        return jsonify({"message": "Total slots is required"}), 400

    try:
        new_total = int(total_slots)
    except ValueError:
        return jsonify({"message": "Invalid total slots value"}), 400

    # Count active/non-cancelled bookings
    active_bookings = Booking.query.filter_by(trek_id=trek_id, booking_status=1).count()

    if new_total < active_bookings:
        return jsonify({"message": f"Total slots cannot be less than the number of active bookings ({active_bookings})"}), 400

    trek.total_slots = new_total
    trek.available_slots = new_total - active_bookings

    # Auto reopen if slots are now available
    if trek.status == "closed" and trek.available_slots > 0:
        trek.status = "open"

    db.session.commit()
    return jsonify({"message": "Trek slots updated successfully"}), 200


@app.route('/api/manager/trek/<int:trek_id>/bookings', methods=["GET"])
@jwt_required()
def getManagerTrekBookings(trek_id):
    user = current_user
    if user.role not in ["Manager", "manager", "Staff"]:
        return jsonify({"message": "Not authorized"}), 403

    manager = TrekManager.query.filter_by(user_id=user.id).first()
    if not manager:
        return jsonify({"message": "Manager profile not found"}), 404

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404
    if trek.trek_manager_id != manager.id:
        return jsonify({"message": "You are not assigned to this trek"}), 403

    bookings = Booking.query.filter_by(trek_id=trek_id).order_by(Booking.booking_date.desc()).all()
    bookings_data = []
    for b in bookings:
        bookings_data.append({
            "id": b.id,
            "booking_date": b.booking_date.strftime("%Y-%m-%d %H:%M") if b.booking_date else None,
            "status": b.status,
            "user_name": b.user.name if b.user else "Unknown",
            "user_email": b.user.email if b.user else "",
            "trek_status": trek.status.lower(),
            "booking_status": b.booking_status
        })

    return jsonify({
        "trek_name": trek.trek_name,
        "bookings": bookings_data
    }), 200

@app.route('/api/booking/<int:booking_id>', methods=["DELETE"])
@jwt_required()
def deleteBooking(booking_id):
    user = current_user
    allowed_roles = ["admin", "manager", "staff"]
    if not user.role or user.role.lower() not in allowed_roles:
        return jsonify({"message": "Not authorized"}), 403

    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({"message": "Booking not found"}), 404

    trek = Trek.query.get(booking.trek_id)
    if not trek:
        return jsonify({"message": "Trek not found"}), 404

    # If the user is a trek staff / manager, check if they are assigned to this trek
    if user.role.lower() in ["manager", "staff"]:
        manager = TrekManager.query.filter_by(user_id=user.id).first()
        if not manager or trek.trek_manager_id != manager.id:
            return jsonify({"message": "You are not authorized to manage bookings for this trek"}), 403

    if trek.status.lower() not in ["open", "closed"]:
        return jsonify({"message": f"Cannot cancel booking because the trek is currently {trek.status}"}), 400

    # If booking was active ("Booked") and not already cancelled, restore slot on the trek
    if booking.booking_status == 1 and booking.status == "Booked":
        if trek.available_slots < trek.total_slots:
            trek.available_slots += 1
        if trek.status.lower() == "closed" and trek.available_slots > 0:
            trek.status = "open"

    booking.booking_status = 0
    db.session.commit()

    return jsonify({"message": "Booking cancelled successfully"}), 200
