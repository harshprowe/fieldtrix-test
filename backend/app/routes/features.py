"""
Role-specific features and actions.
Each role has different operations available based on their permissions.
Implements actual database queries for appointments, activity logs, team tracking, analytics, and reports.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity
from datetime import datetime, timezone, timedelta, date
from sqlalchemy import and_, or_, func

from app.extensions import db
from app.models.user import User
from app.models.features import Appointment, ActivityLog, Location, PerformanceMetric, Report
from app.middleware.rbac import require_active_user, require_permission, require_level
from app.utils.responses import success, error
from app.utils.audit import log_action

features_bp = Blueprint("features", __name__)


def _current_user():
    """Get current authenticated user from JWT."""
    return db.session.get(User, get_jwt_identity())


def _org_id():
    """Get organization ID from JWT claims."""
    return get_jwt().get("org_id")


def get_team_members(user_id):
    """
    Get all users who report directly or indirectly to the given user.
    Used for managers to scope data to their hierarchy.
    """
    from sqlalchemy import func
    
    # Find all direct reports (manager_id = user_id)
    direct_reports = db.session.query(User.id).filter(
        User.manager_id == user_id
    ).all()
    
    direct_ids = [r[0] for r in direct_reports]
    all_ids = set([user_id] + direct_ids)
    
    # Recursively find their reports (simplified - could use recursive CTE for depth)
    for user_in_hierarchy in direct_ids:
        indirect_reports = db.session.query(User.id).filter(
            User.manager_id == user_in_hierarchy
        ).all()
        all_ids.update([r[0] for r in indirect_reports])
    
    return list(all_ids)


# =====================================================================
# ACTIONS ENDPOINT - List available actions for the current user
# =====================================================================
@features_bp.get("/my-actions")
@require_active_user
def my_actions():
    """Return list of actions available to the current user based on permissions."""
    user = _current_user()
    if not user:
        return error("User not found.", 404)

    perms = [p.name for p in user.role.permissions] if user.role else []
    
    # Group permissions into user-friendly categories
    categories = {}
    for perm in perms:
        parts = perm.split(":")
        if len(parts) == 2:
            category, action = parts
            if category not in categories:
                categories[category] = []
            categories[category].append(action)
    
    return success(data={
        "role": user.role.name,
        "level": user.role.level,
        "permissions": perms,
        "actions_by_category": categories
    })


# =====================================================================
# SCHEDULE ENDPOINTS
# =====================================================================
@features_bp.get("/schedule/today")
@require_active_user
def view_schedule_today():
    """View appointments scheduled for today (L5+)."""
    user = _current_user()
    org_id = _org_id()
    
    today = date.today()
    
    # L5 can only see their own appointments; higher levels see their team's
    if user.role.level == 5:
        user_ids = [user.id]
    else:
        user_ids = get_team_members(user.id)
    
    appointments = db.session.query(Appointment).filter(
        and_(
            Appointment.org_id == org_id,
            Appointment.user_id.in_(user_ids),
            Appointment.scheduled_date == today,
            Appointment.status != "cancelled"
        )
    ).all()
    
    return success(data={
        "date": today.isoformat(),
        "appointments": [a.to_dict() for a in appointments],
        "count": len(appointments)
    })


@features_bp.get("/schedule/week")
@require_active_user
def view_schedule_week():
    """View appointments for the current week (L5+)."""
    user = _current_user()
    org_id = _org_id()
    
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    
    if user.role.level == 5:
        user_ids = [user.id]
    else:
        user_ids = get_team_members(user.id)
    
    appointments = db.session.query(Appointment).filter(
        and_(
            Appointment.org_id == org_id,
            Appointment.user_id.in_(user_ids),
            Appointment.scheduled_date.between(week_start, week_end),
            Appointment.status != "cancelled"
        )
    ).order_by(Appointment.scheduled_date).all()
    
    return success(data={
        "week_start": week_start.isoformat(),
        "week_end": week_end.isoformat(),
        "appointments": [a.to_dict() for a in appointments],
        "count": len(appointments)
    })


# =====================================================================
# APPOINTMENT ENDPOINTS
# =====================================================================
@features_bp.post("/appointments/book")
@require_permission("appointment:book")
def book_appointment():
    """Create a new appointment (L5+)."""
    user = _current_user()
    org_id = _org_id()
    
    data = request.get_json() or {}
    
    # Validation
    if not data.get("title"):
        return error("Title is required.", 400)
    if not data.get("scheduled_date"):
        return error("scheduled_date is required.", 400)
    if not data.get("scheduled_time"):
        return error("scheduled_time is required.", 400)
    
    # L5 can only book for themselves; managers can book for their team
    target_user_id = data.get("user_id", user.id)
    if user.role.level == 5 and target_user_id != user.id:
        return error("Cannot book appointments for others at your level.", 403)
    
    if user.role.level > 5:
        # Should not happen, but safety check
        return error("Insufficient permissions.", 403)
    
    try:
        appointment = Appointment(
            org_id=org_id,
            user_id=target_user_id,
            created_by_id=user.id,
            title=data.get("title"),
            description=data.get("description", ""),
            scheduled_date=datetime.strptime(data.get("scheduled_date"), "%Y-%m-%d").date(),
            scheduled_time=datetime.strptime(data.get("scheduled_time"), "%H:%M").time(),
            duration_minutes=data.get("duration_minutes", 30),
            location=data.get("location", ""),
            contact_name=data.get("contact_name", ""),
            contact_phone=data.get("contact_phone", ""),
            contact_email=data.get("contact_email", ""),
            status="scheduled"
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        log_action(
            user_id=user.id,
            org_id=org_id,
            action="CREATE",
            entity_type="Appointment",
            entity_id=str(appointment.id),
            new_data=appointment.to_dict(),
            request_obj=request
        )
        
        return success(data=appointment.to_dict(), status_code=201)
    except Exception as e:
        db.session.rollback()
        return error(f"Failed to create appointment: {str(e)}", 500)


@features_bp.get("/appointments/my-appointments")
@require_permission("appointment:view_own")
def my_appointments():
    """View own appointments (L5+)."""
    user = _current_user()
    org_id = _org_id()
    
    # Query parameters for filtering
    status = request.args.get("status")  # Optional: scheduled, completed, cancelled
    start_date = request.args.get("start_date")  # YYYY-MM-DD
    end_date = request.args.get("end_date")
    
    query = db.session.query(Appointment).filter(
        and_(
            Appointment.org_id == org_id,
            Appointment.user_id == user.id
        )
    )
    
    if status:
        query = query.filter(Appointment.status == status)
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            query = query.filter(Appointment.scheduled_date >= start)
        except ValueError:
            pass
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            query = query.filter(Appointment.scheduled_date <= end)
        except ValueError:
            pass
    
    appointments = query.order_by(Appointment.scheduled_date.desc()).all()
    
    return success(data={
        "appointments": [a.to_dict() for a in appointments],
        "count": len(appointments)
    })


@features_bp.get("/appointments/team-appointments")
@require_permission("appointment:view_team")
def team_appointments():
    """View team members' appointments (L4+)."""
    user = _current_user()
    org_id = _org_id()
    
    user_ids = get_team_members(user.id)
    
    appointments = db.session.query(Appointment).filter(
        and_(
            Appointment.org_id == org_id,
            Appointment.user_id.in_(user_ids)
        )
    ).order_by(Appointment.scheduled_date.desc()).all()
    
    return success(data={
        "appointments": [a.to_dict() for a in appointments],
        "count": len(appointments)
    })


# =====================================================================
# ACTIVITY LOG ENDPOINTS
# =====================================================================
@features_bp.post("/logs/record")
@require_permission("log:record")
def record_activity():
    """Record a new activity/log entry (L5+)."""
    user = _current_user()
    org_id = _org_id()
    
    data = request.get_json() or {}
    
    # Validation
    if not data.get("title"):
        return error("Title is required.", 400)
    if not data.get("activity_type"):
        return error("activity_type is required.", 400)
    if not data.get("logged_date"):
        return error("logged_date is required.", 400)
    
    try:
        log = ActivityLog(
            org_id=org_id,
            user_id=user.id,
            activity_type=data.get("activity_type"),
            title=data.get("title"),
            description=data.get("description", ""),
            logged_date=datetime.strptime(data.get("logged_date"), "%Y-%m-%d").date(),
            duration_minutes=data.get("duration_minutes", 0),
            customer_name=data.get("customer_name", ""),
            customer_phone=data.get("customer_phone", ""),
            customer_email=data.get("customer_email", ""),
            outcome=data.get("outcome", ""),
            amount=data.get("amount"),
            custom_metadata=data.get("custom_metadata", {})
        )
        
        db.session.add(log)
        db.session.commit()
        
        log_action(
            user_id=user.id,
            org_id=org_id,
            action="CREATE",
            entity_type="ActivityLog",
            entity_id=str(log.id),
            new_data=log.to_dict(),
            request_obj=request
        )
        
        return success(data=log.to_dict(), status_code=201)
    except Exception as e:
        db.session.rollback()
        return error(f"Failed to record activity: {str(e)}", 500)


@features_bp.get("/logs/my-logs")
@require_permission("log:view_own")
def my_logs():
    """View own activity logs (L5+)."""
    user = _current_user()
    org_id = _org_id()
    
    activity_type = request.args.get("type")  # Optional filter
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    
    query = db.session.query(ActivityLog).filter(
        and_(
            ActivityLog.org_id == org_id,
            ActivityLog.user_id == user.id
        )
    )
    
    if activity_type:
        query = query.filter(ActivityLog.activity_type == activity_type)
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            query = query.filter(ActivityLog.logged_date >= start)
        except ValueError:
            pass
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            query = query.filter(ActivityLog.logged_date <= end)
        except ValueError:
            pass
    
    logs = query.order_by(ActivityLog.logged_date.desc()).all()
    
    return success(data={
        "logs": [l.to_dict() for l in logs],
        "count": len(logs)
    })


@features_bp.get("/logs/team-logs")
@require_permission("log:view_team")
def team_logs():
    """View team activity logs (L4+)."""
    user = _current_user()
    org_id = _org_id()
    
    user_ids = get_team_members(user.id)
    
    logs = db.session.query(ActivityLog).filter(
        and_(
            ActivityLog.org_id == org_id,
            ActivityLog.user_id.in_(user_ids)
        )
    ).order_by(ActivityLog.logged_date.desc()).all()
    
    return success(data={
        "logs": [l.to_dict() for l in logs],
        "count": len(logs)
    })


# =====================================================================
# TEAM MANAGEMENT ENDPOINTS (L4+)
# =====================================================================
@features_bp.get("/team/members")
@require_permission("team:view_members")
def view_team_members():
    """Get list of team members under this manager (L4+)."""
    user = _current_user()
    org_id = _org_id()
    
    team_members = db.session.query(User).filter(
        and_(
            User.org_id == org_id,
            User.manager_id == user.id,
            User.is_active == True
        )
    ).all()
    
    return success(data={
        "team_members": [
            {
                "id": m.id,
                "name": m.name,
                "email": m.email,
                "role": m.role.name,
                "level": m.role.level,
                "is_active": m.is_active,
                "last_login_at": m.last_login_at.isoformat() if m.last_login_at else None
            }
            for m in team_members
        ],
        "count": len(team_members)
    })


@features_bp.get("/team/locations")
@require_permission("team:view_locations")
def track_team_locations():
    """Get real-time locations of team members (L4+)."""
    user = _current_user()
    org_id = _org_id()
    
    user_ids = get_team_members(user.id)
    
    # Get latest location for each team member
    subquery = db.session.query(
        Location.user_id,
        func.max(Location.timestamp).label("latest_time")
    ).filter(
        Location.user_id.in_(user_ids)
    ).group_by(Location.user_id).subquery()
    
    locations = db.session.query(Location).join(
        subquery,
        and_(
            Location.user_id == subquery.c.user_id,
            Location.timestamp == subquery.c.latest_time
        )
    ).all()
    
    return success(data={
        "locations": [l.to_dict() for l in locations],
        "count": len(locations),
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


# =====================================================================
# ANALYTICS ENDPOINTS
# =====================================================================
@features_bp.get("/analytics/team-performance")
@require_permission("analytics:view_team")
def team_performance_analytics():
    """Team performance metrics (L4+)."""
    user = _current_user()
    org_id = _org_id()
    
    days = int(request.args.get("days", 30))
    start_date = date.today() - timedelta(days=days)
    
    user_ids = get_team_members(user.id)
    
    # Get metrics for team members
    metrics = db.session.query(PerformanceMetric).filter(
        and_(
            PerformanceMetric.org_id == org_id,
            PerformanceMetric.user_id.in_(user_ids),
            PerformanceMetric.metric_date >= start_date
        )
    ).all()
    
    # Group and summarize
    summary_by_user = {}
    for m in metrics:
        if m.user_id not in summary_by_user:
            summary_by_user[m.user_id] = {}
        if m.metric_type not in summary_by_user[m.user_id]:
            summary_by_user[m.user_id][m.metric_type] = 0
        summary_by_user[m.user_id][m.metric_type] += m.value
    
    # Calculate actual stats from logs if metrics table empty
    if not metrics:
        for member_id in user_ids:
            logs = db.session.query(ActivityLog).filter(
                and_(
                    ActivityLog.user_id == member_id,
                    ActivityLog.logged_date >= start_date
                )
            ).all()
            
            summary_by_user[member_id] = {
                "total_activities": len(logs),
                "total_revenue": sum([l.amount or 0 for l in logs]),
                "calls": len([l for l in logs if l.activity_type == "call"]),
                "visits": len([l for l in logs if l.activity_type == "visit"]),
                "orders": len([l for l in logs if l.activity_type == "order"])
            }
    
    return success(data={
        "period_days": days,
        "start_date": start_date.isoformat(),
        "end_date": date.today().isoformat(),
        "team_performance": summary_by_user,
        "team_count": len(user_ids)
    })


@features_bp.get("/analytics/region-performance")
@require_permission("analytics:view_region")
def region_performance_analytics():
    """Regional performance metrics (L3+)."""
    user = _current_user()
    org_id = _org_id()
    
    if user.role.level > 3:
        return error("Insufficient permissions.", 403)
    
    # Get all users at level 4 and 5 in the organization (simplified)
    all_users = db.session.query(User).filter(
        and_(
            User.org_id == org_id,
            User.is_active == True
        )
    ).all()
    
    days = int(request.args.get("days", 30))
    start_date = date.today() - timedelta(days=days)
    
    # Aggregate all logs in period
    logs = db.session.query(ActivityLog).filter(
        and_(
            ActivityLog.org_id == org_id,
            ActivityLog.logged_date >= start_date
        )
    ).all()
    
    return success(data={
        "period_days": days,
        "start_date": start_date.isoformat(),
        "total_activities": len(logs),
        "total_revenue": sum([l.amount or 0 for l in logs]),
        "calls": len([l for l in logs if l.activity_type == "call"]),
        "visits": len([l for l in logs if l.activity_type == "visit"]),
        "orders": len([l for l in logs if l.activity_type == "order"]),
        "total_users_active": len(all_users),
        "avg_activities_per_user": len(logs) / max(len(all_users), 1)
    })


@features_bp.get("/analytics/zone-performance")
@require_permission("analytics:view_zone")
def zone_performance_analytics():
    """Zone-wide performance metrics (L2+)."""
    user = _current_user()
    org_id = _org_id()
    
    if user.role.level > 2:
        return error("Insufficient permissions.", 403)
    
    # Get system-wide stats
    all_logs = db.session.query(ActivityLog).filter(
        ActivityLog.org_id == org_id
    ).all()
    
    days = int(request.args.get("days", 30))
    start_date = date.today() - timedelta(days=days)
    
    recent_logs = [l for l in all_logs if l.logged_date >= start_date]
    
    return success(data={
        "period_days": days,
        "total_activities_all_time": len(all_logs),
        "total_activities_period": len(recent_logs),
        "total_revenue": sum([l.amount or 0 for l in recent_logs]),
        "calls": len([l for l in recent_logs if l.activity_type == "call"]),
        "visits": len([l for l in recent_logs if l.activity_type == "visit"]),
        "orders": len([l for l in recent_logs if l.activity_type == "order"])
    })


# =====================================================================
# REPORTS ENDPOINTS
# =====================================================================
@features_bp.get("/reports/team-daily")
@require_permission("report:view_team")
def team_daily_report():
    """Generate or retrieve daily team report (L3+)."""
    user = _current_user()
    org_id = _org_id()
    
    report_date = request.args.get("date", date.today().isoformat())
    try:
        report_date = datetime.strptime(report_date, "%Y-%m-%d").date()
    except ValueError:
        return error("Invalid date format. Use YYYY-MM-DD.", 400)
    
    # Check if report exists in DB
    report = db.session.query(Report).filter(
        and_(
            Report.org_id == org_id,
            Report.report_type == "team_daily",
            Report.report_date == report_date,
            Report.scope_id == user.id
        )
    ).first()
    
    if report:
        return success(data=report.to_dict())
    
    # Generate report on-the-fly from logs
    user_ids = get_team_members(user.id)
    logs = db.session.query(ActivityLog).filter(
        and_(
            ActivityLog.org_id == org_id,
            ActivityLog.user_id.in_(user_ids),
            ActivityLog.logged_date == report_date
        )
    ).all()
    
    return success(data={
        "report_date": report_date.isoformat(),
        "report_type": "team_daily",
        "total_activities": len(logs),
        "total_revenue": sum([l.amount or 0 for l in logs]),
        "calls": len([l for l in logs if l.activity_type == "call"]),
        "visits": len([l for l in logs if l.activity_type == "visit"]),
        "orders": len([l for l in logs if l.activity_type == "order"]),
        "team_count": len(user_ids),
        "generated_at": datetime.now(timezone.utc).isoformat()
    })


@features_bp.get("/reports/region-daily")
@require_permission("report:view_region")
def region_daily_report():
    """Generate regional daily report (L3+)."""
    user = _current_user()
    org_id = _org_id()
    
    if user.role.level > 3:
        return error("Insufficient permissions.", 403)
    
    report_date = request.args.get("date", date.today().isoformat())
    try:
        report_date = datetime.strptime(report_date, "%Y-%m-%d").date()
    except ValueError:
        return error("Invalid date format. Use YYYY-MM-DD.", 400)
    
    # Get all logs for the region
    logs = db.session.query(ActivityLog).filter(
        and_(
            ActivityLog.org_id == org_id,
            ActivityLog.logged_date == report_date
        )
    ).all()
    
    return success(data={
        "report_date": report_date.isoformat(),
        "report_type": "region_daily",
        "total_activities": len(logs),
        "total_revenue": sum([l.amount or 0 for l in logs]),
        "calls": len([l for l in logs if l.activity_type == "call"]),
        "visits": len([l for l in logs if l.activity_type == "visit"]),
        "orders": len([l for l in logs if l.activity_type == "order"]),
        "generated_at": datetime.now(timezone.utc).isoformat()
    })


@features_bp.get("/reports/zone-daily")
@require_permission("report:view_zone")
def zone_daily_report():
    """Generate zone-wide daily report (L2+)."""
    user = _current_user()
    org_id = _org_id()
    
    if user.role.level > 2:
        return error("Insufficient permissions.", 403)
    
    report_date = request.args.get("date", date.today().isoformat())
    try:
        report_date = datetime.strptime(report_date, "%Y-%m-%d").date()
    except ValueError:
        return error("Invalid date format. Use YYYY-MM-DD.", 400)
    
    # Get all logs for the zone/organization
    logs = db.session.query(ActivityLog).filter(
        and_(
            ActivityLog.org_id == org_id,
            ActivityLog.logged_date == report_date
        )
    ).all()
    
    users = db.session.query(User).filter(User.org_id == org_id).all()
    
    return success(data={
        "report_date": report_date.isoformat(),
        "report_type": "zone_daily",
        "total_activities": len(logs),
        "total_revenue": sum([l.amount or 0 for l in logs]),
        "calls": len([l for l in logs if l.activity_type == "call"]),
        "visits": len([l for l in logs if l.activity_type == "visit"]),
        "orders": len([l for l in logs if l.activity_type == "order"]),
        "total_team_members": len(users),
        "generated_at": datetime.now(timezone.utc).isoformat()
    })

