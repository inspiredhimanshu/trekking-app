from app import app
from application.tasks import export_user_bookings_csv, daily_trek_reminders, monthly_admin_report
from application.models import db, User

with app.app_context():
    print("Testing Daily Reminders Task...")
    print(daily_trek_reminders.apply())
    
    print("Testing Monthly Admin Report Task...")
    print(monthly_admin_report.apply())
    
    # Trigger export for a random user if exists
    user = User.query.filter_by(role='User').first()
    if user:
        print(f"Testing CSV Export for User {user.id}...")
        print(export_user_bookings_csv.apply(args=[user.id]))
    else:
        print("No user found to test export.")
