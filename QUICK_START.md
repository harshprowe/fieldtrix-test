# 🚀 Quick Start Guide - Fieldtrix

## 🔧 Initial Setup (First Time Only)

### Prerequisites
- PostgreSQL 12+ installed and running
- Python 3.9+ installed
- Node.js 16+ installed

### 1. Create Database
```bash
# In PostgreSQL shell (psql)
CREATE DATABASE fieldtrix;
```

### 2. Setup Schema-Per-Tenant Architecture
```bash
cd backend
python setup_schema_tenancy.py
```

This automated script will:
- ✅ Run all database migrations
- ✅ Create PostgreSQL schemas for 8 pharmaceutical organizations
- ✅ Create test users for each organization (40 total accounts)

**What is Schema-Per-Tenant?**
Each pharmaceutical organization gets its own dedicated PostgreSQL schema (like a namespace) containing all their data tables. This ensures **complete data isolation** — organizations cannot access each other's data even with SQL injection attacks. See [SCHEMA_ARCHITECTURE.md](SCHEMA_ARCHITECTURE.md) for details.

---

## 🏃 Running the Application

### 1. Start the Backend
```bash
cd backend
python run.py
```
Backend runs on: **http://localhost:5000**

### 2. Start the Frontend
```bash
cd frontend
npm run dev
```
Frontend runs on: **http://localhost:5173**

### 3. Access the Application
Open **http://localhost:5173** in your browser

---

## 🔐 Test Accounts (Multi-Organization)

### 🏢 Organization: Cipla

| Role | Email | Password |
|------|-------|----------|
| **National Sales Head (L1)** | nsh.cipla@pharma.com | password123 |
| **Zonal Manager (L2)** | zm.cipla@pharma.com | password123 |
| **Regional Manager (L3)** | rm.cipla@pharma.com | password123 |
| **Area Sales Manager (L4)** | asm.cipla@pharma.com | password123 |
| **Territory Sales Officer (L5)** | tso.cipla@pharma.com | password123 |

### 🏢 Organization: Zydus

| Role | Email | Password |
|------|-------|----------|
| **National Sales Head (L1)** | nsh.zydus@pharma.com | password123 |
| **Zonal Manager (L2)** | zm.zydus@pharma.com | password123 |
| **Regional Manager (L3)** | rm.zydus@pharma.com | password123 |
| **Area Sales Manager (L4)** | asm.zydus@pharma.com | password123 |
| **Territory Sales Officer (L5)** | tso.zydus@pharma.com | password123 |

### 📋 All Available Organizations
- **Cipla** (cipla)
- **Zydus** (zydus)
- **Sun Pharma** (sun)
- **Lupin** (lupin)
- **Dr. Reddy's** (drrl)
- **Aurobindo** (aurobindo)
- **Cadila** (cadila)
- **Intas** (intas)

**Email Pattern:** `{role}.{org}@pharma.com`  
**Password:** `password123` (for all accounts)

---

## 🔬 Testing Data Isolation

Verify that organizations cannot see each other's data:

```bash
cd backend
python test_schema_isolation.py
```

This test confirms:
- ✅ Cipla users can only see Cipla data
- ✅ Zydus users can only see Zydus data
- ✅ No data overlap between organizations
- ✅ Complete physical separation at database level

---

## ✨ Key Features by Role

### 👨‍💼 Territory Sales Officer (L5)
- ✅ View own schedule
- ✅ Book appointments
- ✅ Record activities/logs
- ❌ Cannot see team data

### 🏢 Area Sales Manager (L4)
- ✅ Everything sales reps can do
- ✅ View team members
- ✅ Track team locations
- ✅ View team performance
- ❌ Cannot see regional analytics

### 🗺️ Regional Manager (L3)
- ✅ Everything area managers can do
- ✅ View regional analytics
- ✅ Generate regional reports
- ❌ Cannot access zone settings

### 📊 Zonal Manager (L2)
- ✅ Everything regional managers can do
- ✅ View zone analytics
- ✅ Generate zone reports
- ❌ Cannot manage system settings

### 🔑 National Sales Head (L1)
- ✅ **Full system access**
- ✅ All features and data
- ✅ User management
- ✅ Organization settings

---

## 📡 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh token
- `POST /api/v1/auth/logout` - Logout
- `GET /api/v1/auth/me` - Get current user

### Features (Role-Based)
- `GET /api/v1/features/my-actions` - View available actions
- `GET /api/v1/features/schedule/today` - View today's schedule
- `POST /api/v1/features/appointments/book` - Book appointment
- `GET /api/v1/features/appointments/my-appointments` - View own appointments
- `POST /api/v1/features/logs/record` - Record activity
- `GET /api/v1/features/logs/my-logs` - View own logs
- `GET /api/v1/features/team/members` - View team members (L4+)
- `GET /api/v1/features/team/locations` - Track locations (L4+)
- `GET /api/v1/features/analytics/team-performance` - Team analytics (L4+)
- `GET /api/v1/features/reports/team-daily` - Team reports (L3+)

---

## 🗄️ Database

**Type:** PostgreSQL 18  
**Container:** fieldtrix-db (Docker)  
**Connection:** 127.0.0.1:5432  
**Database:** fieldtrix  
**Admin User:** postgres  

---

## 🧪 Testing Different Roles

### Test as Sales Rep (L5)
1. Log in with `sales@camco.com / pass@123`
2. You'll only see your own data
3. Try to access team analytics - should be blocked

### Test as Area Manager (L4)
1. Log in with `area@camco.com / pass@123`
2. You can see team members and their data
3. Try to access zone reports - should be blocked

### Test as National Head (L1)
1. Log in with `national@camco.com / pass@123`
2. Full system access
3. Can manage all users and organization

---

## 📚 Documentation

- **System Architecture:** See `IMPLEMENTATION_SUMMARY.md`
- **Database Schema:** See `backend/migrations/001_initial_schema.sql`
- **API Reference:** See `IMPLEMENTATION_SUMMARY.md` under "API Response Format"
- **Detailed Credentials:** See `TEST_CREDENTIALS.md`

---

## 🛠️ Troubleshooting

### Flask Server Won't Start
```bash
# Make sure dependencies are installed
pip install -r requirements.txt

# Check if port 5000 is in use
netstat -ano | findstr :5000
```

### Database Connection Failed
```bash
# Verify Docker container is running
docker ps | findstr fieldtrix-db

# Check database existence
docker exec fieldtrix-db psql -U postgres -d fieldtrix -c "SELECT 1"
```

### Can't Login
- Verify credentials in `TEST_CREDENTIALS.md`
- Check if users were created: `python backend/create_test_users.py`

### CORS Errors
- Frontend proxy should be configured in `vite.config.js`
- Ensure backend is running on port 5000

---

## 🔄 Workflow Example

1. **Login as Sales Rep (L5)**
   - View own schedule
   - Record an activity
   - See your appointment history

2. **Switch to Area Manager (L4)**
   - View your team members
   - See team locations
   - View team performance metrics
   - Check team daily report

3. **Switch to Regional Manager (L3)**
   - View all your area managers
   - See regional analytics
   - Generate regional reports

4. **Switch to National Head (L1)**
   - Access everything
   - Manage users
   - View organization settings

---

## 📝 Creating New Users

```bash
cd backend
python create_test_users.py
```

---

**Version:** 1.0  
**Last Updated:** February 24, 2026  
**Status:** ✅ Active
