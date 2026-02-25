"""
SQLAlchemy models — import all here so Flask-Migrate autodiscovers them.
"""
from .organization  import Organization                                      # noqa: F401
from .role          import Role, Permission, RolePermission                  # noqa: F401
from .user          import User                                              # noqa: F401
from .refresh_token import RefreshToken                                      # noqa: F401
from .audit_log     import AuditLog                                          # noqa: F401
from .features      import Appointment, ActivityLog, Location, PerformanceMetric, Report  # noqa: F401

