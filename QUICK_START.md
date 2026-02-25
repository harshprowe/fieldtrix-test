# 🚀 Quick Start Guide - Fieldtrix

## Getting Started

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

## 🔐 Test Accounts

| Role | Email | Password |
|------|-------|----------|
| **National Sales Head (L1)** | national@camco.com | pass@123 |
| **Zonal Manager (L2)** | zonal@camco.com | pass@123 |
| **Regional Manager (L3)** | regional@camco.com | pass@123 |
| **Area Sales Manager (L4)** | area@camco.com | pass@123 |
| **Territory Sales Officer (L5)** | sales@camco.com | pass@123 |

---

## ✨ Key Features by Role

### 👨‍💼 Sales Representative (L5)
- ✅ View own schedule
- ✅ Book appointments
- ✅ Record activities/logs
- ❌ Cannot see team data

### 🏢 Area Manager (L4)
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
