import csv
import os
from datetime import datetime, timedelta
from app import celery
from application.models import db, User, Booking, Trek, Notification, TrekManager

@celery.task
def export_user_bookings_csv(user_id):
    user = User.query.get(user_id)
    if not user:
        return "User not found"
        
    bookings = Booking.query.filter_by(user_id=user_id).all()
    
    # Ensure export directory exists
    export_dir = os.path.join('static', 'exports')
    os.makedirs(export_dir, exist_ok=True)
    
    filename = f"user_{user_id}_bookings.csv"
    filepath = os.path.join(export_dir, filename)
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Booking ID', 'Trek Name', 'Location', 'Start Date', 'End Date', 'Booking Date', 'Status'])
        
        for b in bookings:
            trek_name = b.trek.trek_name if b.trek else "Unknown"
            location = b.trek.location if b.trek else "Unknown"
            start_date = b.trek.start_date.strftime("%Y-%m-%d") if b.trek and b.trek.start_date else ""
            end_date = b.trek.end_date.strftime("%Y-%m-%d") if b.trek and b.trek.end_date else ""
            booking_date = b.booking_date.strftime("%Y-%m-%d %H:%M") if b.booking_date else ""
            status = "Cancelled" if b.booking_status == 0 else b.status
            
            writer.writerow([b.id, trek_name, location, start_date, end_date, booking_date, status])
            
    # Create notification for user
    notification = Notification(
        user_id=user_id,
        message=f"Your CSV export is ready. You can download it now."
    )
    db.session.add(notification)
    db.session.commit()
    
    return filepath

@celery.task
def daily_trek_reminders():
    # Find treks starting in 7 days or less
    today = datetime.utcnow().date()
    target_date = today + timedelta(days=7)
    
    treks = Trek.query.filter(Trek.start_date <= target_date, Trek.start_date >= today, Trek.status.in_(['open', 'closed', 'active'])).all()
    
    count = 0
    for trek in treks:
        # Get active bookings for this trek
        bookings = Booking.query.filter_by(trek_id=trek.id, booking_status=1).all()
        for b in bookings:
            # Calculate days left for a better message
            days_left = (trek.start_date - today).days
            day_text = "today" if days_left == 0 else "tomorrow" if days_left == 1 else f"in {days_left} days"
            
            notification = Notification(
                user_id=b.user_id,
                message=f"Reminder: Your trek '{trek.trek_name}' is starting {day_text} ({trek.start_date.strftime('%Y-%m-%d')})!"
            )
            db.session.add(notification)
            count += 1
            
    db.session.commit()
    return f"Sent {count} reminders."

@celery.task
def monthly_admin_report():
    admin = User.query.filter_by(role='Admin').first()
    if not admin:
        return "Admin not found"
        
    total_treks = Trek.query.count()
    total_participants = Booking.query.filter_by(booking_status=1).count()
    
    # Very simple popular treks logic: Treks with most bookings
    # For simplicity, we just count them in python
    treks = Trek.query.all()
    trek_stats = []
    for t in treks:
        bookings_count = Booking.query.filter_by(trek_id=t.id, booking_status=1).count()
        trek_stats.append((t.trek_name, bookings_count))
        
    # Sort by descending bookings
    trek_stats.sort(key=lambda x: x[1], reverse=True)
    popular_treks = trek_stats[:5]
    
    # Generate simple HTML
    html_content = f"""
    <html>
    <head><title>Monthly Admin Report</title></head>
    <body>
        <h1>Monthly Trekking Activity Report</h1>
        <p><strong>Total Treks Conducted:</strong> {total_treks}</p>
        <p><strong>Total Participants:</strong> {total_participants}</p>
        
        <h2>Most Popular Treks</h2>
        <ul>
    """
    for name, count in popular_treks:
        html_content += f"<li>{name} - {count} participants</li>"
        
    html_content += f"""
        </ul>

        <h2>Staff Performance Details</h2>
        <p><strong>Total Staffs:</strong> {len(User.query.filter_by(role='Manager').all())}</p>
        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; text-align: left;">
            <thead>
                <tr>
                    <th>Staff Name/Email</th>
                    <th>Total Treks Managed</th>
                    <th>Trek Details (Name: Participants)</th>
                </tr>
            </thead>
            <tbody>
    """
    staffs = User.query.filter_by(role='Manager').all()
    for s in staffs:
        tm = TrekManager.query.filter_by(user_id=s.id).first()
        managed_treks = []
        if tm:
            managed_treks = Trek.query.filter_by(trek_manager_id=tm.id).all()
            
        details = []
        for t in managed_treks:
            p_count = Booking.query.filter_by(trek_id=t.id, booking_status=1).count()
            details.append(f"{t.trek_name} ({p_count} people)")
            
        details_str = "<br>".join(details) if details else "None"
        html_content += f"""
            <tr>
                <td>{s.name or s.email}</td>
                <td>{len(managed_treks)}</td>
                <td>{details_str}</td>
            </tr>
        """

    html_content += """
            </tbody>
        </table>
        <br><br>
        <button style="padding:10px; background-color:#0d6efd; color:white; border:none; border-radius:5px; cursor:pointer;" onclick="window.location.href='/api/admin/report/download?attach=true'">Download PDF / Save As HTML</button>
        </body>
    </html>
    """
    
    report_dir = os.path.join('static', 'reports')
    os.makedirs(report_dir, exist_ok=True)
    
    filename = f"monthly_report_{datetime.utcnow().strftime('%Y_%m')}.html"
    filepath = os.path.join(report_dir, filename)
    
    with open(filepath, 'w') as f:
        f.write(html_content)
        
    # Notify admin
    notification = Notification(
        user_id=admin.id,
        message=f"Monthly report for {datetime.utcnow().strftime('%B %Y')} is generated."
    )
    db.session.add(notification)
    db.session.commit()
    
    return filepath
