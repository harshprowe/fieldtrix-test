# Fieldtrix - Multi-Organization Test Credentials

## 🏗️ Schema-Per-Tenant Architecture

FieldTrix implements **PostgreSQL schema-per-tenant** architecture for maximum data isolation:

- Each organization has a **dedicated PostgreSQL schema** (e.g., `cipla`, `zydus`, `sun`)
- All organization data (users, appointments, activities) stored in separate schemas
- **Physical table separation** prevents cross-org data access
- Automatic schema switching based on authenticated user's organization
- See [SCHEMA_ARCHITECTURE.md](SCHEMA_ARCHITECTURE.md) for complete technical details

**Security Guarantee:** Even with SQL injection, organizations cannot access each other's data because tables are physically separate.

---

## Test User Accounts

All test users are configured with the same password: **`password123`**

The system supports multiple pharmaceutical organizations (Cipla, Zydus, Sun Pharma, Lupin, etc.) with complete data isolation. Employees from one organization cannot view data from other organizations.

---

## Organization Structure

### Available Pharma Organizations
1. **Cipla Limited** (cipla)
2. **Zydus Pharmaceuticals** (zydus)  
3. **Sun Pharmaceutical** (sun-pharma)
4. **Lupin Pharmaceuticals** (lupin)
5. **Dr. Reddy's Laboratories** (drrl)
6. **Aurobindo Pharma** (aurobindo)
7. **Cadila Healthcare** (cadila)
8. **Intas Pharmaceuticals** (intas)

Each organization has its own:
- Independent user hierarchy and management structure
- Separate role assignments and permissions
- Isolated performance data, reports, and analytics
- Organization-specific audit logs
- Complete data separation at database and API levels

---

## Login Credentials by Organization & Role

### 🏢 CIPLA LIMITED

#### Level 1: National Sales Head
**Email:** `nsh.cipla@pharma.com`  
**Password:** `password123`  
**Organization:** Cipla Limited  
**Access:** Full system access across Cipla organization

#### Level 2: Zonal Manager  
**Email:** `zm.cipla@pharma.com`  
**Password:** `password123`  
**Organization:** Cipla Limited  
**Access:** Zone and region management within Cipla

#### Level 3: Regional Manager
**Email:** `rm.cipla@pharma.com`  
**Password:** `password123`  
**Organization:** Cipla Limited  
**Access:** Area and territory management within Cipla

#### Level 4: Area Sales Manager
**Email:** `asm.cipla@pharma.com`  
**Password:** `password123`  
**Organization:** Cipla Limited  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.cipla@pharma.com`  
**Password:** `password123`  
**Organization:** Cipla Limited  
**Access:** Personal schedule and activity recording

---

### 🏢 ZYDUS PHARMACEUTICALS

#### Level 1: National Sales Head
**Email:** `nsh.zydus@pharma.com`  
**Password:** `password123`  
**Organization:** Zydus Pharmaceuticals  
**Access:** Full system access across Zydus organization

#### Level 2: Zonal Manager
**Email:** `zm.zydus@pharma.com`  
**Password:** `password123`  
**Organization:** Zydus Pharmaceuticals  
**Access:** Zone and region management within Zydus

#### Level 3: Regional Manager
**Email:** `rm.zydus@pharma.com`  
**Password:** `password123`  
**Organization:** Zydus Pharmaceuticals  
**Access:** Area and territory management within Zydus

#### Level 4: Area Sales Manager
**Email:** `asm.zydus@pharma.com`  
**Password:** `password123`  
**Organization:** Zydus Pharmaceuticals  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.zydus@pharma.com`  
**Password:** `password123`  
**Organization:** Zydus Pharmaceuticals  
**Access:** Personal schedule and activity recording

---

### 🏢 SUN PHARMACEUTICAL

#### Level 1: National Sales Head
**Email:** `nsh.sun@pharma.com`  
**Password:** `password123`  
**Organization:** Sun Pharmaceutical  
**Access:** Full system access across Sun Pharma organization

#### Level 2: Zonal Manager
**Email:** `zm.sun@pharma.com`  
**Password:** `password123`  
**Organization:** Sun Pharmaceutical  
**Access:** Zone and region management within Sun Pharma

#### Level 3: Regional Manager
**Email:** `rm.sun@pharma.com`  
**Password:** `password123`  
**Organization:** Sun Pharmaceutical  
**Access:** Area and territory management within Sun Pharma

#### Level 4: Area Sales Manager
**Email:** `asm.sun@pharma.com`  
**Password:** `password123`  
**Organization:** Sun Pharmaceutical  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.sun@pharma.com`  
**Password:** `password123`  
**Organization:** Sun Pharmaceutical  
**Access:** Personal schedule and activity recording

---

### 🏢 LUPIN PHARMACEUTICALS

#### Level 1: National Sales Head
**Email:** `nsh.lupin@pharma.com`  
**Password:** `password123`  
**Organization:** Lupin Pharmaceuticals  
**Access:** Full system access across Lupin organization

#### Level 2: Zonal Manager
**Email:** `zm.lupin@pharma.com`  
**Password:** `password123`  
**Organization:** Lupin Pharmaceuticals  
**Access:** Zone and region management within Lupin

#### Level 3: Regional Manager
**Email:** `rm.lupin@pharma.com`  
**Password:** `password123`  
**Organization:** Lupin Pharmaceuticals  
**Access:** Area and territory management within Lupin

#### Level 4: Area Sales Manager
**Email:** `asm.lupin@pharma.com`  
**Password:** `password123`  
**Organization:** Lupin Pharmaceuticals  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.lupin@pharma.com`  
**Password:** `password123`  
**Organization:** Lupin Pharmaceuticals  
**Access:** Personal schedule and activity recording

---

### 🏢 DR. REDDY'S LABORATORIES

#### Level 1: National Sales Head
**Email:** `nsh.drrl@pharma.com`  
**Password:** `password123`  
**Organization:** Dr. Reddy's Laboratories  
**Access:** Full system access across DRRL organization

#### Level 2: Zonal Manager
**Email:** `zm.drrl@pharma.com`  
**Password:** `password123`  
**Organization:** Dr. Reddy's Laboratories  
**Access:** Zone and region management within DRRL

#### Level 3: Regional Manager
**Email:** `rm.drrl@pharma.com`  
**Password:** `password123`  
**Organization:** Dr. Reddy's Laboratories  
**Access:** Area and territory management within DRRL

#### Level 4: Area Sales Manager
**Email:** `asm.drrl@pharma.com`  
**Password:** `password123`  
**Organization:** Dr. Reddy's Laboratories  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.drrl@pharma.com`  
**Password:** `password123`  
**Organization:** Dr. Reddy's Laboratories  
**Access:** Personal schedule and activity recording

---

### 🏢 AUROBINDO PHARMA

#### Level 1: National Sales Head
**Email:** `nsh.aurobindo@pharma.com`  
**Password:** `password123`  
**Organization:** Aurobindo Pharma  
**Access:** Full system access across Aurobindo organization

#### Level 2: Zonal Manager
**Email:** `zm.aurobindo@pharma.com`  
**Password:** `password123`  
**Organization:** Aurobindo Pharma  
**Access:** Zone and region management within Aurobindo

#### Level 3: Regional Manager
**Email:** `rm.aurobindo@pharma.com`  
**Password:** `password123`  
**Organization:** Aurobindo Pharma  
**Access:** Area and territory management within Aurobindo

#### Level 4: Area Sales Manager
**Email:** `asm.aurobindo@pharma.com`  
**Password:** `password123`  
**Organization:** Aurobindo Pharma  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.aurobindo@pharma.com`  
**Password:** `password123`  
**Organization:** Aurobindo Pharma  
**Access:** Personal schedule and activity recording

---

### 🏢 CADILA HEALTHCARE

#### Level 1: National Sales Head
**Email:** `nsh.cadila@pharma.com`  
**Password:** `password123`  
**Organization:** Cadila Healthcare  
**Access:** Full system access across Cadila organization

#### Level 2: Zonal Manager
**Email:** `zm.cadila@pharma.com`  
**Password:** `password123`  
**Organization:** Cadila Healthcare  
**Access:** Zone and region management within Cadila

#### Level 3: Regional Manager
**Email:** `rm.cadila@pharma.com`  
**Password:** `password123`  
**Organization:** Cadila Healthcare  
**Access:** Area and territory management within Cadila

#### Level 4: Area Sales Manager
**Email:** `asm.cadila@pharma.com`  
**Password:** `password123`  
**Organization:** Cadila Healthcare  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.cadila@pharma.com`  
**Password:** `password123`  
**Organization:** Cadila Healthcare  
**Access:** Personal schedule and activity recording

---

### 🏢 INTAS PHARMACEUTICALS

#### Level 1: National Sales Head
**Email:** `nsh.intas@pharma.com`  
**Password:** `password123`  
**Organization:** Intas Pharmaceuticals  
**Access:** Full system access across Intas organization

#### Level 2: Zonal Manager
**Email:** `zm.intas@pharma.com`  
**Password:** `password123`  
**Organization:** Intas Pharmaceuticals  
**Access:** Zone and region management within Intas

#### Level 3: Regional Manager
**Email:** `rm.intas@pharma.com`  
**Password:** `password123`  
**Organization:** Intas Pharmaceuticals  
**Access:** Area and territory management within Intas

#### Level 4: Area Sales Manager
**Email:** `asm.intas@pharma.com`  
**Password:** `password123`  
**Organization:** Intas Pharmaceuticals  
**Access:** Area management and team oversight

#### Level 5: Territory Sales Officer
**Email:** `tso.intas@pharma.com`  
**Password:** `password123`  
**Organization:** Intas Pharmaceuticals  
**Access:** Personal schedule and activity recording

---

## 🔐 Data Isolation & Security

### Cross-Organization Access Prevention
- **API Level**: All endpoints enforce organization context from JWT token
- **Database Level**: PostgreSQL Row-Level Security (RLS) provides defense-in-depth isolation
- **Authentication**: JWT tokens include `org_id` claim that cannot be modified by client
- **Request Validation**: Any request attempting to access data from another organization is rejected with 403

### What is Isolated
✅ User data and management  
✅ Appointments and schedules  
✅ Activity logs and records  
✅ Performance metrics and analytics  
✅ Reports and dashboards  
✅ Audit trails  
✅ Organization settings

### What is Shared
- Role definitions and hierarchy (global across all orgs)
- Permission templates (global configuration)
- System-level settings

---

## 📊 Role Hierarchy & Permissions

### All Roles Available (Same across all organizations)

**Level 1: National Sales Head** - Full visibility and control  
**Level 2: Zonal Manager** - Zone and region management  
**Level 3: Regional Manager** - Region and area management  
**Level 4: Area Sales Manager** - Area and territory management  
**Level 5: Territory Sales Officer** - Front-line sales rep  

---

## ⚠️ Important Security Notes

1. **Organization Context Required**: All authenticated users have an `org_id` embedded in their JWT token
2. **Cross-Org Access Blocked**: Attempting to access resources from another organization returns 403 Forbidden
3. **Email Uniqueness**: Emails must be unique within an organization (same email can exist across different orgs)
4. **Database RLS**: Even if a user compromises an API token, database RLS policies prevent cross-org data access
5. **Audit Logging**: All actions are logged with the organization context for compliance and forensics

---

## 🔄 Testing Multi-Org Data Isolation

### Test Scenario 1: Login as Different Organizations
1. Login to Cipla NSH account: `nsh.cipla@pharma.com` / `password123`
2. View users and data (should only see Cipla data)
3. Switch tabs/sessions
4. Login to Zydus NSH account: `nsh.zydus@pharma.com` / `password123`
5. Verify you see different users and organization data

### Test Scenario 2: Attempt Cross-Organization API Access
```bash
# Get Cipla user's token
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"nsh.cipla@pharma.com","password":"password123"}'

# Try to access non-existent user from other org (should fail or return empty)
curl -X GET http://localhost:5000/api/v1/users \
  -H "Authorization: Bearer <CIPLA_TOKEN>"

# Should only return Cipla's users, not Zydus users
```

### Test Scenario 3: Role-Based Access within Organization
1. Login as Cipla Regional Manager: `rm.cipla@pharma.com`
2. Verify you can view area and territory data
3. Verify you cannot access national/zone level reports
4. Try accessing Zydus data - should be blocked

---

## 💡 API Endpoints & Organization Context

All endpoints automatically scope to the authenticated user's organization:

```
GET  /api/v1/users              → Only users from your org
POST /api/v1/users              → Create user only in your org
GET  /api/v1/organizations/me   → Your organization details
GET  /api/v1/audit              → Only audit logs from your org
GET  /api/v1/features/*         → All features scoped to your org
```

---

## Recent Security Updates

- ✅ Enhanced RBAC middleware with `require_org_access` decorator
- ✅ Organization isolation enforced at API level
- ✅ JWT claims include `org_id` for secure context
- ✅ All routes validated for org-based access
- ✅ Database RLS policies activated for all multi-tenant tables
- ✅ Multi-organization seed data with 8 pharma organizations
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
