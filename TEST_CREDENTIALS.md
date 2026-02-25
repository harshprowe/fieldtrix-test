# Fieldtrix - Role-Based Test Credentials

## Test User Accounts

All test users are configured with the same password: **`pass@123`**

Each user has a different role level with specific permissions and data access patterns.

---

## Login Credentials by Role

### 📊 Level 1: National Sales Head (Admin)
**Email:** `national@camco.com`  
**Password:** `pass@123`  
**Permissions:**
- Full system access
- View all zones, regions, areas, and employees
- Create, update, delete users
- Manage organization settings
- View all analytics, reports, and performance metrics
- Global audit log access

**Dashboard Features:**
- System-wide analytics and reports
- Complete organization management
- User administration
- Full performance visibility across all teams

---

### 🗺️ Level 2: Zonal Manager
**Email:** `zonal@camco.com`  
**Password:** `pass@123`  
**Permissions:**
- Manage one or more regions within the zone
- View and manage regional managers and their teams
- View zone-level analytics and reports
- Track team locations and performance
- Oversee activities within the zone

**Dashboard Features:**
- Zone-wide performance metrics
- Regional team management
- Zone daily/weekly reports
- Team member tracking and analytics

---

### 🏢 Level 3: Regional Manager
**Email:** `regional@camco.com`  
**Password:** `pass@123`  
**Permissions:**
- Manage multiple areas in a region
- View and manage area managers and their sales teams
- View region-level analytics and reports
- Track team activities and locations
- Record and view team activities

**Dashboard Features:**
- Regional performance analytics
- Area management and tracking
- Daily and weekly region reports
- Team performance visibility for direct reports

---

### 📍 Level 4: Area Sales Manager
**Email:** `area@camco.com`  
**Password:** `pass@123`  
**Permissions:**
- Manage a set of territories in an area
- View and manage sales representatives
- Book appointments for team members
- View team locations and track activities
- Monitor team performance and analytics

**Dashboard Features:**
- Team member management interface
- Sales rep activity tracking
- Team location map
- Team performance metrics and KPIs
- Appointment scheduling for team
- Activity logging visibility

---

### 👤 Level 5: Territory Sales Officer (Sales Rep)
**Email:** `sales@camco.com`  
**Password:** `pass@123`  
**Permissions:**
- View own schedule
- Book own appointments
- Record own activities/logs
- View own performance

**Dashboard Features:**
- Personal schedule and appointments
- Activity/log recording interface
- Own appointment history
- Personal performance metrics

---

## Hierarchy Structure

```
National Sales Head (L1: national@camco.com)
└── Zonal Manager (L2: zonal@camco.com)
    └── Regional Manager (L3: regional@camco.com)
        └── Area Sales Manager (L4: area@camco.com)
            └── Territory Sales Officer (L5: sales@camco.com)
```

Each level reports to the level above, creating a hierarchical reporting structure.

---

## Key Features by Role

| Feature | L1 | L2 | L3 | L4 | L5 |
|---------|:--:|:--:|:--:|:--:|:--:|
| View Own Schedule | ✓ | ✓ | ✓ | ✓ | ✓ |
| Book Appointments | ✓ | ✓ | ✓ | ✓ | ✓ |
| View Own Activities | ✓ | ✓ | ✓ | ✓ | ✓ |
| Record Activities | ✓ | ✓ | ✓ | ✓ | ✓ |
| View Team Activities | ✓ | ✓ | ✓ | ✓ | ✗ |
| View Team Locations | ✓ | ✓ | ✓ | ✓ | ✗ |
| Team Performance Analytics | ✓ | ✓ | ✓ | ✓ | ✗ |
| Regional Analytics | ✓ | ✓ | ✓ | ✗ | ✗ |
| Zone Analytics | ✓ | ✓ | ✗ | ✗ | ✗ |
| Team Daily Reports | ✓ | ✓ | ✓ | ✓ | ✗ |
| Regional Reports | ✓ | ✓ | ✓ | ✗ | ✗ |
| Zone Reports | ✓ | ✓ | ✗ | ✗ | ✗ |
| Manage Users | ✓ | ✗ | ✗ | ✗ | ✗ |
| Manage Organization | ✓ | ✗ | ✗ | ✗ | ✗ |

---

## Testing the System

### 1. Access the Frontend
Navigate to: **http://localhost:5173**

### 2. Log in with Different Roles
- Try each test account to see role-specific dashboards
- Observe different permissions and features available

### 3. Test Data Access Boundaries
- Log in as L4 (Area Manager) and verify you can only see L5 reports
- Log in as L2 (Zonal Manager) and verify you see regional data but not system-wide settings
- Log in as L1 (National Sales Head) and verify access to all data

### 4. Test API Endpoints
Sample API requests that respect role-based access:

**View Own Actions/Permissions:**
```bash
curl -H "Authorization: Bearer <JWT>" \
  http://localhost:5000/api/v1/features/my-actions
```

**Record Activity (L5+):**
```bash
curl -X POST -H "Authorization: Bearer <JWT>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Client Meeting",
    "activity_type": "call",
    "logged_date": "2024-02-24",
    "customer_name": "Acme Corp"
  }' \
  http://localhost:5000/api/v1/features/logs/record
```

**View Team Performance (L4+):**
```bash
curl -H "Authorization: Bearer <JWT>" \
  "http://localhost:5000/api/v1/features/analytics/team-performance?days=30"
```

---

## Data Isolation

### What Each Role Can See

- **L1 (National Sales Head):** All organization data
- **L2 (Zonal Manager):** Only data from their zone and subordinates
- **L3 (Regional Manager):** Only data from their region and subordinates
- **L4 (Area Manager):** Only data from their area and direct reports (L5)
- **L5 (Sales Rep):** Only their own data

### What Each Role CANNOT See

- **L1:** Cannot see anything (has all permissions)
- **L2:** Cannot see other zones, cannot access system settings
- **L3:** Cannot see other regions, cannot access zone settings
- **L4:** Cannot see other areas, cannot view regional analytics
- **L5:** Cannot see team data, cannot view manager analytics

---

## Organization Information

**Organization Name:** Camco  
**Organization Slug:** myco  
**Environment:** Development (localhost)

---

## Password Policy

All test accounts use the same password for demonstration purposes: **`pass@123`**

In production, each user should have a unique, strong password following your organization's security policies.

---

## Resetting Credentials

To reset test user credentials or recreate them, run:

```bash
cd backend
python create_test_users.py
```

This will either create new users (if they don't exist) or list existing users.

---

## Support & Troubleshooting

- **Forgot Password:** Contact the National Sales Head (admin)
- **API Issues:** Check the Flask server logs at `backend/run.py`
- **Permission Issues:** The user's role level determines all accessible features
- **Database Issues:** Check PostgreSQL connection in `.env` file

---

**Last Updated:** February 24, 2026  
**Status:** Active ✅
