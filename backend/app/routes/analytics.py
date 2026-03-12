"""
Analytics API endpoints - Returns organization-specific dashboard data
Queries data from the authenticated user's organization schema
"""
from flask import Blueprint, jsonify
from app.extensions import db
from app.middleware.rbac import require_active_user
from app.utils.schema_context import get_current_schema

bp = Blueprint("analytics", __name__, url_prefix="/api/v1/analytics")


def get_org_seed(schema_name):
    """Generate a consistent seed number from schema name for mock data variation"""
    return sum(ord(c) for c in schema_name) % 100


@bp.route("/dashboard", methods=["GET"])
@require_active_user
def get_dashboard_stats():
    """
    Get dashboard statistics for the authenticated user's organization
    Returns counts of users, activities, appointments by role level
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Count users in org schema
    user_count = db.session.execute(db.text("""
        SELECT COUNT(*) FROM users WHERE is_active = TRUE
    """)).scalar()
    
    # Generate org-specific mock activity/appointment counts
    activity_count = (seed * 5) + 120  # Different per org
    appointment_count = (seed * 2) + 45
    
    return jsonify({
        "ok": True,
        "data": {
            "schema": schema,
            "users": user_count,
            "activities_30d": activity_count,
            "appointments_30d": appointment_count
        }
    })


@bp.route("/users/distribution", methods=["GET"])
@require_active_user
def get_user_distribution():
    """
    Get user distribution by role for pie/donut charts
    """
    result = db.session.execute(db.text("""
        SELECT r.name as role_name, COUNT(u.id) as count
        FROM users u
        JOIN public.roles r ON u.role_id = r.id
        WHERE u.is_active = TRUE
        GROUP BY r.name
        ORDER BY COUNT(u.id) DESC
    """)).fetchall()
    
    data = [{"name": row[0], "value": row[1]} for row in result]
    
    return jsonify({
        "ok": True,
        "data": data
    })


@bp.route("/users/by-role", methods=["GET"])
@require_active_user
def get_users_by_role():
    """
    Get list of users grouped by role
    """
    result = db.session.execute(db.text("""
        SELECT 
            u.id,
            u.email,
            u.first_name,
            u.last_name,
            r.name as role_name,
            r.level as role_level
        FROM users u
        JOIN public.roles r ON u.role_id = r.id
        WHERE u.is_active = TRUE
        ORDER BY r.level, u.email
    """)).fetchall()
    
    users = [{
        "id": str(row[0]),
        "email": row[1],
        "first_name": row[2],
        "last_name": row[3],
        "role": row[4],
        "level": row[5]
    } for row in result]
    
    return jsonify({
        "ok": True,
        "data": users
    })


@bp.route("/activities/recent", methods=["GET"])
@require_active_user
def get_recent_activities():
    """
    Get recent activity logs for the organization
    """
    try:
        result = db.session.execute(db.text("""
            SELECT 
                al.id,
                al.activity_type,
                al.client_name,
                al.notes,
                al.created_at,
                u.first_name || ' ' || u.last_name as user_name
            FROM activity_logs al
            JOIN users u ON al.user_id = u.id
            ORDER BY al.created_at DESC
            LIMIT 50
        """)).fetchall()
        
        activities = [{
            "id": str(row[0]),
            "type": row[1],
            "client": row[2],
            "notes": row[3],
            "timestamp": row[4].isoformat() if row[4] else None,
            "user": row[5]
        } for row in result]
        
        return jsonify({
            "ok": True,
            "data": activities
        })
    except:
        # Table might not exist yet
        return jsonify({
            "ok": True,
            "data": []
        })


@bp.route("/activities/breakdown", methods=["GET"])
@require_active_user
def get_activity_breakdown():
    """
    Get activity breakdown by type for charts
    Generates org-specific mock data based on schema
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Generate org-specific activity counts
    data = [
        {"name": "Calls", "value": 150 + (seed * 3)},
        {"name": "Visits", "value": 80 + (seed * 2)},
        {"name": "Proposals", "value": 45 + seed},
        {"name": "Orders", "value": 25 + (seed // 2)},
    ]
    
    return jsonify({
        "ok": True,
        "data": data
    })


@bp.route("/revenue/quarterly", methods=["GET"])
@require_active_user
def get_quarterly_revenue():
    """
    Get quarterly revenue trend (org-specific mock data)
    Each organization has different performance
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Base revenue varies by org
    base = 5.0 + (seed * 0.05)
    
    data = [
        {"name": "Q1", "revenue": round(base + 0.2, 2), "target": 6.5},
        {"name": "Q2", "revenue": round(base + 0.9, 2), "target": 6.5},
        {"name": "Q3", "revenue": round(base + 0.6, 2), "target": 6.5},
        {"name": "Q4", "revenue": round(base + 1.2, 2), "target": 6.5},
    ]
    
    return jsonify({
        "ok": True,
        "data": data,
        "schema": schema
    })


@bp.route("/zones/comparison", methods=["GET"])
@require_active_user  
def get_zone_comparison():
    """
    Get zone comparison data (org-specific)
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Different zones perform differently per org
    multiplier = 1 + (seed / 100)
    
    data = [
        {"name": "West", "revenue": round(74.5 * multiplier, 1), "orders": 248 + seed, "target": 90},
        {"name": "North", "revenue": round(81.2 * multiplier, 1), "orders": 268 + seed, "target": 90},
        {"name": "South", "revenue": round(58.7 * multiplier, 1), "orders": 195 + (seed // 2), "target": 90},
    ]
    
    return jsonify({
        "ok": True,
        "data": data
    })


@bp.route("/team/hierarchy", methods=["GET"])
@require_active_user
def get_team_hierarchy():
    """
    Get team hierarchy (manager-reportee relationships)
    """
    result = db.session.execute(db.text("""
        SELECT 
            u.id,
            u.first_name || ' ' || u.last_name as name,
            u.email,
            r.name as role,
            r.level,
            m.first_name || ' ' || m.last_name as manager_name
        FROM users u
        JOIN public.roles r ON u.role_id = r.id
        LEFT JOIN users m ON u.manager_id = m.id
        WHERE u.is_active = TRUE
        ORDER BY r.level, u.email
    """)).fetchall()
    
    team = [{
        "id": str(row[0]),
        "name": row[1],
        "email": row[2],
        "role": row[3],
        "level": row[4],
        "manager": row[5]
    } for row in result]
    
    return jsonify({
        "ok": True,
        "data": team
    })


@bp.route("/rep/my-stats", methods=["GET"])
@require_active_user
def get_rep_stats():
    """
    Get sales rep personal statistics (org-specific)
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Each org's reps have different performance metrics
    data = {
        "calls_today": 6 + (seed % 5),
        "visits_today": 2 + (seed % 3),
        "proposals_sent": 1 + (seed % 4),
        "orders_this_week": 3 + (seed % 6),
    }
    
    return jsonify({
        "ok": True,
        "data": data
    })


@bp.route("/rep/weekly-activity", methods=["GET"])
@require_active_user
def get_rep_weekly_activity():
    """
    Get weekly activity trend for sales rep (org-specific)
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    base_calls = [8, 9, 7, 10, 6]
    base_visits = [2, 3, 2, 3, 2]
    
    data = [
        {"name": "Mon", "calls": base_calls[0] + (seed % 3), "visits": base_visits[0] + (seed % 2)},
        {"name": "Tue", "calls": base_calls[1] + (seed % 4), "visits": base_visits[1] + (seed % 2)},
        {"name": "Wed", "calls": base_calls[2] + (seed % 3), "visits": base_visits[2] + (seed % 2)},
        {"name": "Thu", "calls": base_calls[3] + (seed % 5), "visits": base_visits[3] + (seed % 2)},
        {"name": "Fri", "calls": base_calls[4] + (seed % 3), "visits": base_visits[4] + (seed % 2)},
    ]
    
    return jsonify({
        "ok": True,
        "data": data
    })


@bp.route("/rep/monthly-performance", methods=["GET"])
@require_active_user
def get_rep_monthly_performance():
    """
    Get monthly performance for sales rep (org-specific)
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    multiplier = 1 + (seed / 150)  # Small variation
    base_target = 100000  # ₹1L per week base target
    
    data = [
        {"name": "Week 1", "revenue": int(120000 * multiplier), "target": base_target},
        {"name": "Week 2", "revenue": int(140000 * multiplier), "target": base_target},
        {"name": "Week 3", "revenue": int(110000 * multiplier), "target": base_target},
        {"name": "Week 4", "revenue": int(150000 * multiplier), "target": base_target},
    ]
    
    return jsonify({
        "ok": True,
        "data": data
    })


@bp.route("/rep/activity-breakdown", methods=["GET"])
@require_active_user
def get_rep_activity_breakdown():
    """
    Get activity breakdown for sales rep (org-specific)
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    data = [
        {"name": "Calls", "value": 19 + (seed % 10)},
        {"name": "Visits", "value": 7 + (seed % 5)},
        {"name": "Proposals", "value": 4 + (seed % 3)},
        {"name": "Orders", "value": 2 + (seed % 4)},
    ]
    
    return jsonify({
        "ok": True,
        "data": data
    })


@bp.route("/rep/today-schedule", methods=["GET"])
@require_active_user
def get_rep_today_schedule():
    """
    Get today's schedule for sales rep (org-specific)
    Uses seed-based data generation to ensure different schedules per org
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Different client names per org
    client_base_names = [
        ["Gupta Medicals", "Singh Distributors", "Kumar & Sons", "Patel Pharma"],
        ["Agarwal Enterprises", "Sharma Healthcare", "Verma Trading", "Raj Medical Store"],
        ["Mehta Supplies", "Jain Pharmaceuticals", "Reddy Medical", "Shah Distributors"],
        ["Khan Medical Store", "Ahmed Healthcare", "Ali Enterprises", "Hassan Pharma"],
        ["Chopra Medicals", "Malhotra Distributors", "Kapoor Trading", "Bhatia Pharmacy"],
        ["Rao Medical", "Iyer Distributors", "Nair Enterprises", "Krishna Pharma"],
        ["Das Medicals", "Banerjee Healthcare", "Mukherjee Trading", "Sen Distributors"],
        ["Desai Pharmacy", "Thakur Medicals", "Kulkarni Healthcare", "Bhosale Trading"]
    ]
    
    org_index = seed % len(client_base_names)
    clients = client_base_names[org_index]
    
    times = ["09:00 AM", "11:30 AM", "02:00 PM", "04:30 PM"]
    types = ["Visit", "Call", "Visit", "Follow-up"]
    
    schedule = []
    for i, client in enumerate(clients):
        schedule.append({
            "time": times[i],
            "client": client,
            "type": types[i],
            "priority": "high" if i % 2 == 0 else "medium",
            "location": f"Zone {(seed + i) % 5 + 1}"
        })
    
    return jsonify({
        "ok": True,
        "data": schedule
    })


@bp.route("/rep/recent-activities", methods=["GET"])
@require_active_user
def get_rep_recent_activities():
    """
    Get recent activity log for sales rep (org-specific)
    Shows today's logged activities
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Different client names per org (matching schedule)
    client_base_names = [
        ["Gupta Medicals", "Singh Distributors", "Kumar & Sons"],
        ["Agarwal Enterprises", "Sharma Healthcare", "Verma Trading"],
        ["Mehta Supplies", "Jain Pharmaceuticals", "Reddy Medical"],
        ["Khan Medical Store", "Ahmed Healthcare", "Ali Enterprises"],
        ["Chopra Medicals", "Malhotra Distributors", "Kapoor Trading"],
        ["Rao Medical", "Iyer Distributors", "Nair Enterprises"],
        ["Das Medicals", "Banerjee Healthcare", "Mukherjee Trading"],
        ["Desai Pharmacy", "Thakur Medicals", "Kulkarni Healthcare"]
    ]
    
    activity_types = [
        ["📞 Call", "🚗 Visit", "📄 Proposal"],
        ["🚗 Visit", "📞 Call", "🤝 Meeting"],
        ["📄 Proposal", "🚗 Visit", "📞 Call"],
        ["📞 Call", "📄 Proposal", "🚗 Visit"],
    ]
    
    notes = [
        ["Discussed bulk order for Q2", "Demo completed, follow-up scheduled", "Sent product catalog with pricing"],
        ["Site inspection completed", "Product requirements discussed", "Contract terms finalized"],
        ["Quotation submitted", "New product demo arranged", "Order processing initiated"],
        ["Follow-up on payment", "Customer feedback collected", "Delivery schedule confirmed"]
    ]
    
    org_index = seed % len(client_base_names)
    clients = client_base_names[org_index]
    types = activity_types[seed % len(activity_types)]
    notes_set = notes[seed % len(notes)]
    
    times = ["9:15 AM", "11:10 AM", "12:30 PM"]
    
    activities = []
    for i in range(3):
        activities.append({
            "type": types[i],
            "client": clients[i],
            "time": times[i],
            "note": notes_set[i]
        })
    
    return jsonify({
        "ok": True,
        "data": activities
    })


@bp.route("/rep/monthly-performance-detailed", methods=["GET"])
@require_active_user
def get_rep_monthly_performance_detailed():
    """
    Get detailed monthly performance metrics for sales rep (org-specific)
    """
    schema = get_current_schema()
    seed = get_org_seed(schema)
    
    # Variation based on org
    multiplier = 1 + (seed / 100)
    
    target = 400000  # ₹4L base target
    achieved = int(target * 0.75 * multiplier)
    target_pct = int((achieved / target) * 100)
    
    calls_made = int(84 * multiplier)
    calls_target = 100
    calls_pct = int((calls_made / calls_target) * 100)
    
    visits_made = int(21 * multiplier)
    visits_target = 25
    visits_pct = int((visits_made / visits_target) * 100)
    
    orders = int(11 * (1 + seed % 5 / 10))
    
    data = {
        "target_vs_achieved": {
            "achieved": achieved,
            "target": target,
            "pct": target_pct
        },
        "calls": {
            "made": calls_made,
            "target": calls_target,
            "pct": calls_pct
        },
        "visits": {
            "made": visits_made,
            "target": visits_target,
            "pct": visits_pct
        },
        "orders_closed": orders
    }
    
    return jsonify({
        "ok": True,
        "data": data
    })

