"""
Models for role-specific features: appointments, logs, locations, and analytics.
"""
from datetime import datetime, timezone
from app.extensions import db
from sqlalchemy import Index, func


class Appointment(db.Model):
    """
    Represents a scheduled appointment for a sales representative.
    Appointments can be created by L5 users (Sales Reps) or higher levels for their team.
    """
    __tablename__ = "appointments"
    __table_args__ = (
        Index("idx_appointments_user_org", "user_id", "org_id"),
        Index("idx_appointments_date", "scheduled_date"),
        Index("idx_appointments_status", "status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    org_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_by_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id"), nullable=False)
    
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    scheduled_date = db.Column(db.Date, nullable=False)
    scheduled_time = db.Column(db.Time, nullable=False)
    duration_minutes = db.Column(db.Integer, default=30)  # Default 30 mins
    location = db.Column(db.String(255))
    contact_name = db.Column(db.String(255))
    contact_phone = db.Column(db.String(20))
    contact_email = db.Column(db.String(255))
    
    status = db.Column(
        db.String(50),
        default="scheduled",
        nullable=False
    )  # scheduled, completed, cancelled, rescheduled
    
    notes = db.Column(db.Text)
    outcome = db.Column(db.String(255))  # e.g., "Order placed for $5000", "Meeting rescheduled"
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    # Relationships
    user = db.relationship("User", foreign_keys=[user_id], backref="appointments")
    created_by = db.relationship("User", foreign_keys=[created_by_id])
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "scheduled_date": self.scheduled_date.isoformat() if self.scheduled_date else None,
            "scheduled_time": self.scheduled_time.isoformat() if self.scheduled_time else None,
            "duration_minutes": self.duration_minutes,
            "location": self.location,
            "contact_name": self.contact_name,
            "contact_phone": self.contact_phone,
            "contact_email": self.contact_email,
            "status": self.status,
            "notes": self.notes,
            "outcome": self.outcome,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "user": {"id": self.user.id, "name": self.user.name, "email": self.user.email},
            "created_by": {"id": self.created_by.id, "name": self.created_by.name},
        }


class ActivityLog(db.Model):
    """
    Represents a recorded activity/log entry by a sales representative.
    L5 can log their own activities; managers can view team logs.
    """
    __tablename__ = "activity_logs"
    __table_args__ = (
        Index("idx_activity_logs_user_org", "user_id", "org_id"),
        Index("idx_activity_logs_date", "logged_date"),
        Index("idx_activity_logs_type", "activity_type"),
    )

    id = db.Column(db.Integer, primary_key=True)
    org_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    activity_type = db.Column(
        db.String(50),
        nullable=False
    )  # call, visit, proposal, order, follow_up, email, other
    
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    logged_date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, default=0)
    customer_name = db.Column(db.String(255))
    customer_phone = db.Column(db.String(20))
    customer_email = db.Column(db.String(255))
    
    outcome = db.Column(db.String(255))  # e.g., "Qualified lead", "Order confirmed", "Follow-up needed"
    amount = db.Column(db.Float)  # For order/sales transactions
    
    custom_metadata = db.Column(db.JSON, default={})  # Store flexible additional data
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    # Relationships
    user = db.relationship("User", backref="activity_logs")
    
    def to_dict(self):
        return {
            "id": self.id,
            "activity_type": self.activity_type,
            "title": self.title,
            "description": self.description,
            "logged_date": self.logged_date.isoformat() if self.logged_date else None,
            "duration_minutes": self.duration_minutes,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "customer_email": self.customer_email,
            "outcome": self.outcome,
            "amount": self.amount,
            "custom_metadata": self.custom_metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "user": {"id": self.user.id, "name": self.user.name, "email": self.user.email},
        }


class Location(db.Model):
    """
    Represents GPS location tracking for field employees.
    Continuously updated as team members move throughout the day.
    Managers can view current and historical locations of their team.
    """
    __tablename__ = "locations"
    __table_args__ = (
        Index("idx_locations_user_org", "user_id", "org_id"),
        Index("idx_locations_timestamp", "timestamp"),
    )

    id = db.Column(db.Integer, primary_key=True)
    org_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    accuracy = db.Column(db.Float)  # GPS accuracy in meters
    
    address = db.Column(db.String(500))  # Reverse-geocoded address
    
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    user = db.relationship("User", backref="locations")
    
    def to_dict(self):
        return {
            "id": self.id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "accuracy": self.accuracy,
            "address": self.address,
            "timestamp": self.timestamp.isoformat(),
            "user": {"id": self.user.id, "name": self.user.name},
        }


class PerformanceMetric(db.Model):
    """
    Aggregated daily/weekly performance metrics for sales representatives and managers.
    Used for analytics and reporting. Created by scheduled tasks or on-demand calculations.
    """
    __tablename__ = "performance_metrics"
    __table_args__ = (
        Index("idx_metrics_user_org_period", "user_id", "org_id", "metric_date"),
        Index("idx_metrics_metric_type", "metric_type"),
    )

    id = db.Column(db.Integer, primary_key=True)
    org_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    metric_date = db.Column(db.Date, nullable=False)  # Date for which metric is calculated
    period = db.Column(db.String(20), default="daily")  # daily, weekly, monthly
    
    metric_type = db.Column(
        db.String(50),
        nullable=False
    )  # calls_made, visits, proposals, orders, revenue, conversion_rate, avg_deal_size, etc
    
    value = db.Column(db.Float, nullable=False)
    target = db.Column(db.Float)  # Target value if applicable
    
    # Breakdown data (e.g., calls by type, revenue by product)
    breakdown = db.Column(db.JSON, default={})
    
    calculated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    user = db.relationship("User", backref="performance_metrics")
    
    def to_dict(self):
        pct_of_target = None
        if self.target and self.target > 0:
            pct_of_target = (self.value / self.target) * 100
        
        return {
            "id": self.id,
            "user_id": self.user_id,
            "metric_date": self.metric_date.isoformat(),
            "period": self.period,
            "metric_type": self.metric_type,
            "value": self.value,
            "target": self.target,
            "pct_of_target": pct_of_target,
            "breakdown": self.breakdown,
            "calculated_at": self.calculated_at.isoformat(),
        }


class Report(db.Model):
    """
    Generated reports for teams, regions, or zones.
    Can be daily, weekly, monthly snapshots aggregating performance data.
    """
    __tablename__ = "reports"
    __table_args__ = (
        Index("idx_reports_org_date", "org_id", "report_date"),
        Index("idx_reports_level", "level"),
    )

    id = db.Column(db.Integer, primary_key=True)
    org_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    
    report_type = db.Column(
        db.String(50),
        nullable=False
    )  # team_daily, team_weekly, region_daily, region_weekly, zone_daily, etc
    
    level = db.Column(db.Integer)  # 2=Zone, 3=Region, 4=Area, 5=Rep (or null for full org)
    
    scope_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey("users.id"))  # Manager for whom report is generated
    report_date = db.Column(db.Date, nullable=False)
    period_start = db.Column(db.Date)
    period_end = db.Column(db.Date)
    
    # Summary metrics
    total_calls = db.Column(db.Integer, default=0)
    total_visits = db.Column(db.Integer, default=0)
    total_proposals = db.Column(db.Integer, default=0)
    total_orders = db.Column(db.Integer, default=0)
    total_revenue = db.Column(db.Float, default=0)
    
    # Details
    summary = db.Column(db.JSON, default={})  # Flexible summary object
    team_performance = db.Column(db.JSON, default={})  # Top/bottom performers
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    scope_user = db.relationship("User", foreign_keys=[scope_id], backref="generated_reports")
    
    def to_dict(self):
        return {
            "id": self.id,
            "report_type": self.report_type,
            "level": self.level,
            "report_date": self.report_date.isoformat(),
            "period_start": self.period_start.isoformat() if self.period_start else None,
            "period_end": self.period_end.isoformat() if self.period_end else None,
            "total_calls": self.total_calls,
            "total_visits": self.total_visits,
            "total_proposals": self.total_proposals,
            "total_orders": self.total_orders,
            "total_revenue": self.total_revenue,
            "summary": self.summary,
            "team_performance": self.team_performance,
            "created_at": self.created_at.isoformat(),
        }
