"""
Chatbot API Routes
Natural language interface for querying analytics data with role-based access control
"""
from flask import Blueprint, jsonify, request
from app.middleware.rbac import require_active_user, get_current_user
from app.extensions import db
from sqlalchemy import text
import re

bp = Blueprint("chatbot", __name__, url_prefix="/api/v1/chatbot")

def get_current_schema():
    """Get current organization schema from request context"""
    from flask import g
    org = getattr(g, 'current_org', None)
    if org and hasattr(org, 'schema_name'):
        return org.schema_name
    return 'public'

def get_org_seed(schema_name):
    """Generate consistent seed for organization"""
    return sum(ord(c) for c in schema_name) % 100


# Intent patterns for query understanding
INTENT_PATTERNS = {
    'total_users': [
        r'how many (users|people|employees|representatives|reps)',
        r'total (users|people|employees|representatives|reps)',
        r'count (users|people|employees)',
        r'number of (users|people|employees)'
    ],
    'sales_performance': [
        r'(sales|revenue|performance)',
        r'how much (revenue|sales)',
        r'total (revenue|sales)',
        r'sales (data|figures|numbers)'
    ],
    'activities': [
        r'(activities|activity)',
        r'calls (made|completed)',
        r'visits (made|completed)',
        r'(how many|total) (calls|visits)'
    ],
    'appointments': [
        r'(appointments|meetings|schedule)',
        r'today.*(schedule|meetings)',
        r'(how many|total) (appointments|meetings)'
    ],
    'team_info': [
        r'(team|hierarchy|organization structure)',
        r'who (reports|works)',
        r'my (team|subordinates|reportees)'
    ],
    'personal_stats': [
        r'my (stats|statistics|performance|data)',
        r'(show|get|display) my',
        r'what is my'
    ]
}

# Role hierarchy levels
ROLE_HIERARCHY = {
    1: "National Sales Head",    # Can see everything
    2: "Zonal Manager",          # Can see zone data
    3: "Regional Manager",       # Can see region data
    4: "Area Sales Manager",     # Can see area data
    5: "Territory Sales Officer" # Can see only own data
}


def detect_intent(query):
    """Detect user intent from query using pattern matching"""
    query_lower = query.lower()
    
    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, query_lower):
                return intent
    
    return None


def detect_scope(query):
    """Detect if query is asking for personal/team/zone/region/area/org scope"""
    query_lower = query.lower()
    
    # Check for hierarchical scope indicators
    if re.search(r'\b(my|in my)\s+(zone|zonal)\b', query_lower):
        return 'zone'
    if re.search(r'\b(my|in my)\s+(region|regional)\b', query_lower):
        return 'region'
    if re.search(r'\b(my|in my)\s+(area)\b', query_lower):
        return 'area'
    if re.search(r'\b(my|in my)\s+(team|subordinates|reportees)\b', query_lower):
        return 'team'
    if re.search(r'\b(my personal|my own|just my|just me)\b', query_lower):
        return 'personal'
    if re.search(r'\b(organization|company|entire|all|total)\b', query_lower):
        return 'organization'
    
    # Default to organization for general queries
    return None


def check_permission(user_level, required_level):
    """Check if user has permission to access data (lower number = higher access)"""
    return user_level <= required_level


def format_currency(amount):
    """Format amount to Indian rupee notation"""
    if amount >= 10000000:  # 1 crore
        return f"₹{amount/10000000:.1f}Cr"
    elif amount >= 100000:  # 1 lakh
        return f"₹{amount/100000:.1f}L"
    elif amount >= 1000:  # 1 thousand
        return f"₹{amount/1000:.1f}K"
    else:
        return f"₹{amount}"


@bp.route("/query", methods=["POST"])
@require_active_user
def process_query():
    """
    Process natural language query and return appropriate data
    """
    try:
        user = get_current_user()
        schema = get_current_schema()
        seed = get_org_seed(schema)
        
        data = request.get_json()
        query = data.get("query", "").strip()
        
        if not query:
            return jsonify({
                "ok": False,
                "message": "Please enter a query"
            }), 400
        
        # Detect intent and scope
        intent = detect_intent(query)
        scope = detect_scope(query)
        
        if not intent:
            return jsonify({
                "ok": True,
                "response": "I'm sorry, I can't answer that. I can only help with questions about users, sales performance, activities, appointments, team information, and personal statistics.",
                "type": "error"
            })
        
        # Handle different intents
        if intent == "total_users":
            return handle_total_users(user, schema, seed, scope, query)
        elif intent == "sales_performance":
            return handle_sales_performance(user, schema, seed, scope)
        elif intent == "activities":
            return handle_activities(user, schema, seed, scope)
        elif intent == "appointments":
            return handle_appointments(user, schema, seed)
        elif intent == "team_info":
            return handle_team_info(user, schema)
        elif intent == "personal_stats":
            return handle_personal_stats(user, schema, seed)
            
    except Exception as e:
        print(f"Chatbot error: {str(e)}")  # Debug logging
        import traceback
        traceback.print_exc()
        return jsonify({
            "ok": False,
            "message": f"Error processing query: {str(e)}"
        }), 500


def handle_total_users(user, schema, seed, scope=None, query=""):
    """Handle total users query with hierarchical scope support"""
    user_level = user.role.level
    
    # Determine effective scope based on user's role and query
    if scope in ['zone', 'region', 'area', 'team']:
        # Validate that user has permission for this scope
        if scope == 'zone' and user_level > 2:
            return jsonify({
                "ok": True,
                "response": "I'm sorry, only National Sales Head and Zonal Managers can view zone-level data.",
                "type": "permission_denied"
            })
        if scope == 'region' and user_level > 3:
            return jsonify({
                "ok": True,
                "response": "I'm sorry, only Regional Managers and above can view region-level data.",
                "type": "permission_denied"
            })
        if scope == 'area' and user_level > 4:
            return jsonify({
                "ok": True,
                "response": "I'm sorry, only Area Sales Managers and above can view area-level data.",
                "type": "permission_denied"
            })
        
        # For hierarchical queries, count subordinates
        try:
            # Build recursive CTE to find all subordinates
            result = db.session.execute(db.text("""
                WITH RECURSIVE subordinate_tree AS (
                    -- Base case: start with the user
                    SELECT id, manager_id, role_id, email, first_name, last_name
                    FROM users
                    WHERE id = :user_id AND is_active = TRUE
                    
                    UNION ALL
                    
                    -- Recursive case: find all subordinates
                    SELECT u.id, u.manager_id, u.role_id, u.email, u.first_name, u.last_name
                    FROM users u
                    INNER JOIN subordinate_tree st ON u.manager_id = st.id
                    WHERE u.is_active = TRUE
                )
                SELECT COUNT(*) as total FROM subordinate_tree WHERE id != :user_id
            """), {"user_id": str(user.id)}).fetchone()
            
            total = result[0] if result else 0
            
            # Get breakdown by role for subordinates
            breakdown = db.session.execute(db.text("""
                WITH RECURSIVE subordinate_tree AS (
                    SELECT id, manager_id, role_id
                    FROM users
                    WHERE id = :user_id AND is_active = TRUE
                    
                    UNION ALL
                    
                    SELECT u.id, u.manager_id, u.role_id
                    FROM users u
                    INNER JOIN subordinate_tree st ON u.manager_id = st.id
                    WHERE u.is_active = TRUE
                )
                SELECT r.name, COUNT(*) as count
                FROM subordinate_tree st
                JOIN public.roles r ON st.role_id = r.id
                WHERE st.id != :user_id
                GROUP BY r.name, r.level
                ORDER BY r.level
            """), {"user_id": str(user.id)}).fetchall()
            
            breakdown_text = "\n".join([f"  • {row[0]}: {row[1]}" for row in breakdown]) if breakdown else "  • No team members yet"
            
            scope_label = {
                'zone': 'Zone',
                'region': 'Region', 
                'area': 'Area',
                'team': 'Team'
            }.get(scope, 'Team')
            
            response = f"📊 **Your {scope_label}**\n\n"
            response += f"Total Active Team Members: **{total}**\n\n"
            if breakdown:
                response += f"Breakdown by Role:\n{breakdown_text}"
            
            return jsonify({
                "ok": True,
                "response": response,
                "type": "success",
                "data": {"total": total, "breakdown": [{"role": row[0], "count": row[1]} for row in breakdown]}
            })
            
        except Exception as e:
            print(f"Error in hierarchical user query: {str(e)}")
            import traceback
            traceback.print_exc()
            return jsonify({
                "ok": False,
                "message": f"Error retrieving team data: {str(e)}"
            }), 500
    
    # Organization-wide query (original behavior)
    # L5 (TSO) cannot view organization-wide users
    if user_level >= 5:
        return jsonify({
            "ok": True,
            "response": "I'm sorry, I can't answer that. Organization-wide user statistics are only available to managers and above.",
            "type": "permission_denied"
        })
    
    # Query total users in org
    result = db.session.execute(db.text("""
        SELECT COUNT(*) as total FROM users WHERE is_active = TRUE
    """)).fetchone()
    
    total = result[0] if result else 0
    
    # Get breakdown by role
    breakdown = db.session.execute(db.text("""
        SELECT r.name, COUNT(*) as count
        FROM users u
        JOIN public.roles r ON u.role_id = r.id
        WHERE u.is_active = TRUE
        GROUP BY r.name, r.level
        ORDER BY r.level
    """)).fetchall()
    
    breakdown_text = "\n".join([f"  • {row[0]}: {row[1]}" for row in breakdown])
    
    response = f"📊 **Total Users in Your Organization**\n\n"
    response += f"Total Active Users: **{total}**\n\n"
    response += f"Breakdown by Role:\n{breakdown_text}"
    
    return jsonify({
        "ok": True,
        "response": response,
        "type": "success",
        "data": {"total": total, "breakdown": [{"role": row[0], "count": row[1]} for row in breakdown]}
    })


def handle_sales_performance(user, schema, seed, scope=None):
    """Handle sales performance query"""
    user_level = user.role.level
    
    # Generate org-specific mock data
    multiplier = 1 + (seed / 100)
    
    if user_level <= 2:  # NSH or ZM - can see organization data
        monthly_revenue = int(5000000 * multiplier)  # ₹50L base
        quarterly_revenue = int(15000000 * multiplier)  # ₹1.5Cr base
        
        response = f"📈 **Sales Performance Overview**\n\n"
        response += f"This Month: **{format_currency(monthly_revenue)}**\n"
        response += f"This Quarter: **{format_currency(quarterly_revenue)}**\n"
        response += f"Target Achievement: **{int(85 + (seed % 20))}%**"
        
        return jsonify({
            "ok": True,
            "response": response,
            "type": "success",
            "data": {
                "monthly": monthly_revenue,
                "quarterly": quarterly_revenue,
                "target_pct": int(85 + (seed % 20))
            }
        })
    
    elif user_level <= 4:  # RM or ASM - can see team data
        team_revenue = int(1000000 * multiplier)  # ₹10L base
        
        response = f"📈 **Your Team's Sales Performance**\n\n"
        response += f"This Month: **{format_currency(team_revenue)}**\n"
        response += f"Target Achievement: **{int(80 + (seed % 25))}%**"
        
        return jsonify({
            "ok": True,
            "response": response,
            "type": "success",
            "data": {
                "team_revenue": team_revenue,
                "target_pct": int(80 + (seed % 25))
            }
        })
    
    else:  # L5 TSO - only personal data
        personal_revenue = int(300000 * multiplier)  # ₹3L base
        
        response = f"📈 **Your Sales Performance**\n\n"
        response += f"This Month: **{format_currency(personal_revenue)}**\n"
        response += f"Target: **{format_currency(400000)}**\n"
        response += f"Achievement: **{int((personal_revenue/400000)*100)}%**"
        
        return jsonify({
            "ok": True,
            "response": response,
            "type": "success",
            "data": {
                "personal_revenue": personal_revenue,
                "target": 400000,
                "achievement_pct": int((personal_revenue/400000)*100)
            }
        })


def handle_activities(user, schema, seed, scope=None):
    """Handle activities query"""
    user_level = user.role.level
    
    if user_level <= 2:  # NSH or ZM - organization-wide
        total_calls = int(500 * (1 + seed/50))
        total_visits = int(150 * (1 + seed/50))
        
        response = f"📞 **Activity Summary (Organization-wide)**\n\n"
        response += f"Total Calls This Week: **{total_calls}**\n"
        response += f"Total Visits This Week: **{total_visits}**\n"
        response += f"Total Activities: **{total_calls + total_visits}**"
        
        return jsonify({
            "ok": True,
            "response": response,
            "type": "success"
        })
    
    elif user_level <= 4:  # RM or ASM - team data
        team_calls = int(80 * (1 + seed/100))
        team_visits = int(25 * (1 + seed/100))
        
        response = f"📞 **Your Team's Activities**\n\n"
        response += f"Calls This Week: **{team_calls}**\n"
        response += f"Visits This Week: **{team_visits}**"
        
        return jsonify({
            "ok": True,
            "response": response,
            "type": "success"
        })
    
    else:  # L5 TSO - personal
        calls = 6 + (seed % 5)
        visits = 2 + (seed % 3)
        
        response = f"📞 **Your Activities Today**\n\n"
        response += f"Calls Made: **{calls}**\n"
        response += f"Visits Completed: **{visits}**\n"
        response += f"Total Activities: **{calls + visits}**"
        
        return jsonify({
            "ok": True,
            "response": response,
            "type": "success"
        })


def handle_appointments(user, schema, seed):
    """Handle appointments query"""
    # Everyone can see their own appointments
    response = f"📅 **Your Schedule Today**\n\n"
    response += f"You have **4 appointments** scheduled.\n"
    response += f"Next meeting: **09:00 AM**\n"
    response += f"Completed: **2** | Upcoming: **2**"
    
    return jsonify({
        "ok": True,
        "response": response,
        "type": "success"
    })


def handle_team_info(user, schema):
    """Handle team hierarchy query"""
    user_level = user.role.level
    
    if user_level >= 5:  # TSO - no team to manage
        return jsonify({
            "ok": True,
            "response": "You currently don't have any team members reporting to you.",
            "type": "info"
        })
    
    # Use consistent mock data calculation (same as personal_stats)
    team_size = int(10 * (6 - user_level))  # Higher level = more team
    
    # Determine typical roles in team based on level
    if user_level == 1:  # NSH
        roles = "Zonal Manager, Regional Manager, Area Sales Manager, Territory Sales Officer"
    elif user_level == 2:  # ZM
        roles = "Regional Manager, Area Sales Manager, Territory Sales Officer"
    elif user_level == 3:  # RM
        roles = "Area Sales Manager, Territory Sales Officer"
    elif user_level == 4:  # ASM
        roles = "Territory Sales Officer"
    else:
        roles = "None"
    
    response = f"👥 **Your Team**\n\n"
    response += f"Total Team Members: **{team_size}**\n"
    response += f"Roles: {roles}"
    
    return jsonify({
        "ok": True,
        "response": response,
        "type": "success"
    })


def handle_personal_stats(user, schema, seed):
    """Handle personal statistics query"""
    user_level = user.role.level
    
    if user_level == 5:  # TSO
        calls = 6 + (seed % 5)
        visits = 2 + (seed % 3)
        proposals = 1 + (seed % 4)
        orders = 3 + (seed % 6)
        
        response = f"📊 **Your Statistics Today**\n\n"
        response += f"Calls Made: **{calls}**\n"
        response += f"Visits Completed: **{visits}**\n"
        response += f"Proposals Sent: **{proposals}**\n"
        response += f"Orders This Week: **{orders}**"
        
    else:  # Managers
        team_size = int(10 * (6 - user_level))  # Higher level = more team
        performance = 85 + (seed % 15)
        
        response = f"📊 **Your Statistics**\n\n"
        response += f"Team Size: **{team_size}**\n"
        response += f"Team Performance: **{performance}%**\n"
        response += f"Role: **{user.role.name}**"
    
    return jsonify({
        "ok": True,
        "response": response,
        "type": "success"
    })


@bp.route("/suggestions", methods=["GET"])
@require_active_user
def get_suggestions():
    """
    Get role-based query suggestions for user
    """
    user = get_current_user()
    user_level = user.role.level
    
    common_suggestions = [
        "What are my stats today?",
        "Show me my schedule",
        "How many appointments do I have?"
    ]
    
    if user_level <= 2:  # NSH or ZM
        suggestions = [
            "Show me total users in the organization",
            "What is our sales performance this month?",
            "How many activities were completed this week?",
            "Show me team hierarchy",
        ] + common_suggestions
    elif user_level <= 4:  # RM or ASM
        suggestions = [
            "Show me my team's performance",
            "How many activities did my team complete?",
            "Who is in my team?",
        ] + common_suggestions
    else:  # TSO
        suggestions = [
            "What are my activities today?",
            "Show me my sales performance",
            "How many calls did I make?",
        ] + common_suggestions
    
    return jsonify({
        "ok": True,
        "data": suggestions
    })
