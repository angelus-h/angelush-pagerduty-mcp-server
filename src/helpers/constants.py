"""
PagerDuty MCP Server - Constants

API endpoints, field mappings, and configuration constants.
"""

# PagerDuty API Configuration
PAGERDUTY_API_BASE = "https://api.pagerduty.com"
PAGERDUTY_API_VERSION = "2"

# API Endpoints
ENDPOINTS = {
    "users_me": "/users/me",
    "incidents": "/incidents",
    "incident": "/incidents/{id}",
    "incident_alerts": "/incidents/{id}/alerts",
    "incident_log_entries": "/incidents/{id}/log_entries",
    "incident_notes": "/incidents/{id}/notes",
    "oncalls": "/oncalls",
    "escalation_policies": "/escalation_policies",
    "services": "/services",
    "teams": "/teams",
}

# Incident Statuses
INCIDENT_STATUSES = {
    "triggered": "New incident, not yet acknowledged",
    "acknowledged": "Someone is working on it",
    "resolved": "Incident resolved",
}

# Incident Urgencies
INCIDENT_URGENCIES = {
    "high": "High urgency (pages on-call)",
    "low": "Low urgency (notification only)",
}

# Default Query Limits
DEFAULT_INCIDENT_LIMIT = 25
MAX_INCIDENT_LIMIT = 100

# Timeout Settings
API_TIMEOUT_SECONDS = 30

# Header Templates
def get_headers(api_token: str) -> dict:
    """Generate API request headers."""
    return {
        "Authorization": f"Token token={api_token}",
        "Accept": f"application/vnd.pagerduty+json;version={PAGERDUTY_API_VERSION}",
        "Content-Type": "application/json",
    }

# Field Mappings for Incident Display
INCIDENT_SUMMARY_FIELDS = [
    "id",
    "incident_number",
    "title",
    "status",
    "urgency",
    "created_at",
    "updated_at",
    "service",
    "assignments",
    "html_url",
]

INCIDENT_DETAIL_FIELDS = INCIDENT_SUMMARY_FIELDS + [
    "description",
    "escalation_policy",
    "teams",
    "priority",
    "alert_counts",
    "last_status_change_at",
    "resolved_at",
]
