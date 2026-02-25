"""
Permissions and role-specific actions for Fieldtrix.
Each role has its own set of capabilities tied to their hierarchy level.
"""

ROLE_PERMISSIONS = {
    # Level 5: Territory Sales Officer / Sales Representative
    5: [
        # Own schedule & appointments
        ("schedule:view_own", "Schedule", "View own schedule for today"),
        ("appointment:book", "Appointments", "Book new appointments"),
        ("appointment:view_own", "Appointments", "View own appointments"),
        ("log:record", "Activity Logs", "Record daily activity logs"),
        ("log:view_own", "Activity Logs", "View own activity history"),
    ],
    
    # Level 4: Area Sales Manager
    4: [
        # All Level 5 permissions (inherited concept via role hierarchy)
        ("schedule:view_own", "Schedule", "View own schedule for today"),
        ("appointment:book", "Appointments", "Book new appointments"),
        ("appointment:view_own", "Appointments", "View own appointments"),
        ("log:record", "Activity Logs", "Record daily activity logs"),
        ("log:view_own", "Activity Logs", "View own activity history"),
        
        # Team management
        ("team:view_members", "Team", "View sales reps in my area"),
        ("team:track_location", "Team", "Track team member locations (real-time)"),
        ("analytics:team_performance", "Analytics", "View top/worst performing reps in area"),
        ("report:team_daily", "Reports", "Daily team performance report"),
        ("report:team_weekly", "Reports", "Weekly team performance report"),
    ],
    
    # Level 3: Regional Manager
    3: [
        # All Level 4 permissions
        ("schedule:view_own", "Schedule", "View own schedule for today"),
        ("appointment:book", "Appointments", "Book new appointments"),
        ("appointment:view_own", "Appointments", "View own appointments"),
        ("log:record", "Activity Logs", "Record daily activity logs"),
        ("log:view_own", "Activity Logs", "View own activity history"),
        ("team:view_members", "Team", "View team members"),
        ("team:track_location", "Team", "Track team member locations"),
        ("analytics:team_performance", "Analytics", "View team performance"),
        ("report:team_daily", "Reports", "Daily team performance report"),
        ("report:team_weekly", "Reports", "Weekly team performance report"),
        
        # Regional management
        ("area:view_all", "Area Management", "View all areas in region"),
        ("analytics:region_performance", "Analytics", "Regional performance analytics"),
        ("report:region_daily", "Reports", "Daily regional report"),
        ("report:region_weekly", "Reports", "Weekly regional report"),
        ("audit:view", "Audit", "View audit logs"),
    ],
    
    # Level 2: Zonal Manager
    2: [
        # All Level 3 permissions
        ("schedule:view_own", "Schedule", "View own schedule for today"),
        ("appointment:book", "Appointments", "Book new appointments"),
        ("appointment:view_own", "Appointments", "View own appointments"),
        ("log:record", "Activity Logs", "Record daily activity logs"),
        ("log:view_own", "Activity Logs", "View own activity history"),
        ("team:view_members", "Team", "View team members"),
        ("team:track_location", "Team", "Track team member locations"),
        ("analytics:team_performance", "Analytics", "View team performance"),
        ("report:team_daily", "Reports", "Daily team performance report"),
        ("report:team_weekly", "Reports", "Weekly team performance report"),
        ("area:view_all", "Area Management", "View all areas"),
        ("analytics:region_performance", "Analytics", "View region performance"),
        ("report:region_daily", "Reports", "Daily regional report"),
        ("report:region_weekly", "Reports", "Weekly regional report"),
        ("audit:view", "Audit", "View audit logs"),
        
        # Zone / National level
        ("region:view_all", "Region Management", "View all regions in zone"),
        ("analytics:zone_performance", "Analytics", "Zone performance analytics"),
        ("report:zone_daily", "Reports", "Daily zone report"),
        ("report:zone_weekly", "Reports", "Weekly zone report"),
        ("user:create", "User Management", "Create new users"),
        ("user:edit", "User Management", "Edit users"),
    ],
    
    # Level 1: National Sales Head
    1: [
        # Full system access
        ("schedule:view_own", "Schedule", "View own schedule for today"),
        ("appointment:book", "Appointments", "Book new appointments"),
        ("appointment:view_own", "Appointments", "View own appointments"),
        ("log:record", "Activity Logs", "Record daily activity logs"),
        ("log:view_own", "Activity Logs", "View own activity history"),
        ("team:view_members", "Team", "View team members"),
        ("team:track_location", "Team", "Track team member locations"),
        ("analytics:team_performance", "Analytics", "View team performance"),
        ("report:team_daily", "Reports", "Daily team performance report"),
        ("report:team_weekly", "Reports", "Weekly team performance report"),
        ("area:view_all", "Area Management", "View all areas"),
        ("analytics:region_performance", "Analytics", "View region performance"),
        ("report:region_daily", "Reports", "Daily regional report"),
        ("report:region_weekly", "Reports", "Weekly regional report"),
        ("audit:view", "Audit", "View audit logs"),
        ("region:view_all", "Region Management", "View all regions"),
        ("analytics:zone_performance", "Analytics", "View zone performance"),
        ("report:zone_daily", "Reports", "Daily zone report"),
        ("report:zone_weekly", "Reports", "Weekly zone report"),
        ("user:create", "User Management", "Create new users"),
        ("user:edit", "User Management", "Edit users"),
        ("user:delete", "User Management", "Delete users"),
        ("org:edit", "Organisation", "Edit organisation settings"),
    ],
}
