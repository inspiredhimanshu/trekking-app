from datetime import datetime

from .database import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    email = db.Column(db.Text, unique = True, nullable = False)
    password = db.Column(db.Text,nullable = False)
    role = db.Column(db.Text,nullable = False ,default = 'User')
    name = db.Column(db.Text, nullable = False)
    status = db.Column(db.Boolean, nullable = False, default = True)
    
    def __repr__(self):
        return f'<User {self.id}>'
    
class TrekManager(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    
    phone_number = db.Column(db.Text, nullable = False)
    tmstatus = db.Column(db.Text, nullable = False, default = 'unassigned')

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable = False)
    user = db.relationship('User', backref = db.backref('trek_manager', uselist = False))
    
    
    def __repr__(self):
        return f'<TrekManager {self.id}>'
    
    
class Trek(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    trek_name = db.Column(db.Text, nullable = False)
    description = db.Column(db.Text, nullable = False)
    location = db.Column(db.Text, nullable = False)
    duration = db.Column(db.Integer, nullable = False)
    status = db.Column(db.Text, nullable = False, default = 'Pending')
    difficulty_level = db.Column(db.Text, nullable = False)
    
    available_slots = db.Column(db.Integer, nullable = False)
    total_slots = db.Column(db.Integer, nullable = False)
    
    start_date = db.Column(db.Date, nullable = False)
    end_date = db.Column(db.Date, nullable = False)

    trek_manager_id = db.Column(db.Integer, db.ForeignKey('trek_manager.id'))
    trek_manager = db.relationship('TrekManager', backref = db.backref('treks', lazy=True))
    
    def __repr__(self):
        return f'<Trek {self.id}>'
    
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow , nullable=False)
    status = db.Column(db.Text, nullable = False, default = 'Booked')
    booking_status = db.Column(db.Integer, nullable = False, default = 1) # 0: cancelled, 1: applicable
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable = False)
    user = db.relationship('User', backref = db.backref('bookings', lazy=True , cascade = 'all, delete-orphan'))
    
    trek_id = db.Column(db.Integer, db.ForeignKey('trek.id'), nullable = False)
    trek = db.relationship('Trek', backref = db.backref('bookings', lazy=True, cascade = 'all, delete-orphan'))
    
    def __repr__(self):
        return f'<Booking {self.id}>'

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    user = db.relationship('User', backref=db.backref('notifications', lazy=True, cascade='all, delete-orphan'))
    
    def __repr__(self):
        return f'<Notification {self.id}>'