# AI Chatbot Sample Prompts by Role

This document contains sample prompts and expected responses for the AI chatbot assistant, organized by role hierarchy.

---

## Level 1: National Sales Head (NSH)

**Access Level**: Full organization-wide access

### Sample Prompts

#### 1. User Statistics
**Prompt**: `"How many users are in my organization?"`

**Expected Response**:
```
📊 Total Users in Your Organization

Total Active Users: 46

Breakdown by Role:
  • National Sales Head: 1
  • Zonal Manager: 5
  • Regional Manager: 8
  • Area Sales Manager: 12
  • Territory Sales Officer: 20
```

---

#### 2. Sales Performance
**Prompt**: `"What is our sales performance this month?"`

**Expected Response**:
```
📈 Sales Performance Overview

This Month: ₹52.5L
This Quarter: ₹1.6Cr
Target Achievement: 89%
```

---

#### 3. Activities Overview
**Prompt**: `"Show me total activities this week"`

**Expected Response**:
```
📞 Activity Summary (Organization-wide)

Total Calls This Week: 524
Total Visits This Week: 157
Total Activities: 681
```

---

#### 4. Team Hierarchy
**Prompt**: `"Show me my team structure"`

**Expected Response**:
```
👥 Your Team

Total Team Members: 45
Roles: Zonal Manager, Regional Manager, Area Sales Manager, Territory Sales Officer
```

---

#### 5. Personal Stats
**Prompt**: `"What are my stats?"`

**Expected Response**:
```
📊 Your Statistics

Team Size: 50
Team Performance: 92%
Role: National Sales Head
```

---

## Level 2: Zonal Manager (ZM)

**Access Level**: Zone-wide data access

### Sample Prompts

#### 1. User Statistics
**Prompt**: `"How many people work in my zone?"`

**Expected Response**:
```
📊 Total Users in Your Organization

Total Active Users: 46

Breakdown by Role:
  • National Sales Head: 1
  • Zonal Manager: 5
  • Regional Manager: 8
  • Area Sales Manager: 12
  • Territory Sales Officer: 20
```

---

#### 2. Sales Performance
**Prompt**: `"Show me sales revenue"`

**Expected Response**:
```
📈 Sales Performance Overview

This Month: ₹51.2L
This Quarter: ₹1.55Cr
Target Achievement: 87%
```

---

#### 3. Activities
**Prompt**: `"How many activities were completed?"`

**Expected Response**:
```
📞 Activity Summary (Organization-wide)

Total Calls This Week: 510
Total Visits This Week: 153
Total Activities: 663
```

---

#### 4. Team Info
**Prompt**: `"Who reports to me?"`

**Expected Response**:
```
👥 Your Team

Total Team Members: 8
Roles: Regional Manager, Area Sales Manager
```

---

#### 5. Personal Performance
**Prompt**: `"Show my performance stats"`

**Expected Response**:
```
📊 Your Statistics

Team Size: 40
Team Performance: 88%
Role: Zonal Manager
```

---

## Level 3: Regional Manager (RM)

**Access Level**: Team data only (no organization-wide access)

### Sample Prompts

#### 1. User Statistics (DENIED)
**Prompt**: `"How many total users are there?"`

**Expected Response**:
```
❌ I'm sorry, I can't answer that. User statistics are only available to managers and above.
```

---

#### 2. Sales Performance
**Prompt**: `"What is my team's sales performance?"`

**Expected Response**:
```
📈 Your Team's Sales Performance

This Month: ₹10.5L
Target Achievement: 84%
```

---

#### 3. Activities
**Prompt**: `"Show me my team's activities"`

**Expected Response**:
```
📞 Your Team's Activities

Calls This Week: 84
Visits This Week: 26
```

---

#### 4. Team Info
**Prompt**: `"Show me my team hierarchy"`

**Expected Response**:
```
👥 Your Team

Total Team Members: 4
Roles: Area Sales Manager, Territory Sales Officer
```

---

#### 5. Personal Stats
**Prompt**: `"What are my statistics?"`

**Expected Response**:
```
📊 Your Statistics

Team Size: 30
Team Performance: 85%
Role: Regional Manager
```

---

## Level 4: Area Sales Manager (ASM)

**Access Level**: Team data only (smaller team than RM)

### Sample Prompts

#### 1. Organization Stats (DENIED)
**Prompt**: `"How many employees are in the company?"`

**Expected Response**:
```
❌ I'm sorry, I can't answer that. User statistics are only available to managers and above.
```

---

#### 2. Team Performance
**Prompt**: `"Show me my team's revenue"`

**Expected Response**:
```
📈 Your Team's Sales Performance

This Month: ₹10.2L
Target Achievement: 82%
```

---

#### 3. Activities
**Prompt**: `"How many calls did my team make?"`

**Expected Response**:
```
📞 Your Team's Activities

Calls This Week: 81
Visits This Week: 25
```

---

#### 4. Team Members
**Prompt**: `"Who is in my team?"`

**Expected Response**:
```
👥 Your Team

Total Team Members: 5
Roles: Territory Sales Officer
```

---

#### 5. Personal Performance
**Prompt**: `"Display my stats"`

**Expected Response**:
```
📊 Your Statistics

Team Size: 20
Team Performance: 86%
Role: Area Sales Manager
```

---

## Level 5: Territory Sales Officer (TSO)

**Access Level**: Personal data only (no team access)

### Sample Prompts

#### 1. Organization Stats (DENIED)
**Prompt**: `"How many users are in my organization?"`

**Expected Response**:
```
❌ I'm sorry, I can't answer that. User statistics are only available to managers and above.
```

---

#### 2. Team Performance (DENIED)
**Prompt**: `"Show me team sales performance"`

**Expected Response**:
```
📈 Your Sales Performance

This Month: ₹3.15L
Target: ₹4L
Achievement: 78%
```
*(Returns personal performance, not team)*

---

#### 3. Personal Activities
**Prompt**: `"What are my activities today?"`

**Expected Response**:
```
📞 Your Activities Today

Calls Made: 8
Visits Completed: 3
Total Activities: 11
```

---

#### 4. Schedule
**Prompt**: `"Show me my appointments"`

**Expected Response**:
```
📅 Your Schedule Today

You have 4 appointments scheduled.
Next meeting: 09:00 AM
Completed: 2 | Upcoming: 2
```

---

#### 5. Personal Stats
**Prompt**: `"What are my stats today?"`

**Expected Response**:
```
📊 Your Statistics Today

Calls Made: 8
Visits Completed: 3
Proposals Sent: 2
Orders This Week: 4
```

---

#### 6. Team Info (N/A)
**Prompt**: `"Who reports to me?"`

**Expected Response**:
```
ℹ️ You currently don't have any team members reporting to you.
```

---

## Cross-Role Queries

### Valid for All Roles

#### 1. Personal Schedule
**Prompt**: `"What's on my schedule today?"`
- ✅ All roles can view their own schedule

---

#### 2. Personal Stats
**Prompt**: `"Show my performance"`
- ✅ All roles get personalized stats

---

#### 3. Appointments
**Prompt**: `"How many meetings do I have?"`
- ✅ Everyone can see their appointments

---

### Invalid Queries (All Roles)

#### 1. Out of Scope
**Prompt**: `"What's the weather today?"`

**Response**:
```
❌ I'm sorry, I can't answer that. I can only help with questions about users, sales performance, activities, appointments, team information, and personal statistics.
```

---

#### 2. Non-work Related
**Prompt**: `"Tell me a joke"`

**Response**:
```
❌ I'm sorry, I can't answer that. I can only help with questions about users, sales performance, activities, appointments, team information, and personal statistics.
```

---

#### 3. Unrelated Business
**Prompt**: `"Show me customer complaints"`

**Response**:
```
❌ I'm sorry, I can't answer that. I can only help with questions about users, sales performance, activities, appointments, team information, and personal statistics.
```

---

## Intent Detection Keywords

The chatbot detects intent using these keyword patterns:

### Total Users
- "how many users"
- "total employees"
- "count of people"
- "number of representatives"

### Sales Performance
- "sales performance"
- "revenue"
- "how much sales"
- "target achievement"

### Activities
- "activities"
- "calls made"
- "visits completed"
- "total calls"

### Appointments
- "appointments"
- "meetings"
- "schedule"
- "today's schedule"

### Team Info
- "team"
- "hierarchy"
- "who reports to me"
- "my subordinates"

### Personal Stats
- "my stats"
- "my performance"
- "show my data"
- "what is my"

---

## Permission Matrix

| Query Type | L1 (NSH) | L2 (ZM) | L3 (RM) | L4 (ASM) | L5 (TSO) |
|------------|----------|---------|---------|----------|----------|
| Organization Users | ✅ | ✅ | ❌ | ❌ | ❌ |
| Organization Sales | ✅ | ✅ | ❌ | ❌ | ❌ |
| Organization Activities | ✅ | ✅ | ❌ | ❌ | ❌ |
| Team Sales | ✅ | ✅ | ✅ | ✅ | ❌ |
| Team Activities | ✅ | ✅ | ✅ | ✅ | ❌ |
| Team Hierarchy | ✅ | ✅ | ✅ | ✅ | ❌ |
| Personal Stats | ✅ | ✅ | ✅ | ✅ | ✅ |
| Personal Schedule | ✅ | ✅ | ✅ | ✅ | ✅ |
| Personal Appointments | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## Organization-Specific Data

All responses are **organization-specific**:

- **Cipla TSO** querying "my activities" sees different numbers than **Zydus TSO**
- **Sun NSH** querying "total users" sees Sun's user count, not Cipla's
- **Lupin RM** querying "team sales" sees Lupin's team data only

### Example:
**Cipla TSO**: "What are my activities today?"
```
Calls Made: 8
Visits Completed: 3
```

**Zydus TSO**: "What are my activities today?"
```
Calls Made: 10
Visits Completed: 4
```

**Complete data isolation maintained!** ✅

---

## Tips for Using the Chatbot

1. **Use natural language** - The bot understands conversational queries
2. **Try suggestions first** - Suggested prompts are role-appropriate
3. **Be specific** - "Show my team's sales" is better than just "sales"
4. **Check permissions** - Lower roles have restricted access (by design)
5. **Ask about your data** - Personal queries always work
6. **Stay in scope** - Only business analytics queries are supported

---

## Technical Notes

- All queries require authentication
- Role-based access control enforced server-side
- Pattern matching for intent detection
- Seed-based data generation ensures consistency
- Markdown-style formatting in responses (**bold** text)
- Currency formatting: ₹1.5Cr, ₹50L, ₹3K

---

*Last Updated: March 12, 2026*
