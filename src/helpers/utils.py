"""
PagerDuty MCP Server - Utilities

Helper functions for formatting, parsing, and data transformation.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


def format_incident_summary(incident: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format incident data for summary display.

    Args:
        incident: Raw incident data from API

    Returns:
        Dict: Formatted incident with key fields
    """
    return {
        "id": incident.get("id"),
        "incident_number": incident.get("incident_number"),
        "title": incident.get("title"),
        "description": incident.get("description"),
        "status": incident.get("status"),
        "urgency": incident.get("urgency"),
        "created_at": incident.get("created_at"),
        "updated_at": incident.get("updated_at"),
        "last_status_change_at": incident.get("last_status_change_at"),
        "service": format_service(incident.get("service", {})),
        "assigned_to": format_assignments(incident.get("assignments", [])),
        "teams": format_teams(incident.get("teams", [])),
        "html_url": incident.get("html_url"),
        "alert_count": incident.get("alert_counts", {}).get("all", 0),
    }


def format_service(service: Dict[str, Any]) -> Optional[str]:
    """Format service reference."""
    if not service:
        return None
    return f"{service.get('summary', 'Unknown')} ({service.get('id', 'N/A')})"


def format_assignments(assignments: List[Dict[str, Any]]) -> List[str]:
    """Format assignment list."""
    result = []
    for assignment in assignments:
        assignee = assignment.get("assignee", {})
        name = assignee.get("summary", "Unknown")
        result.append(name)
    return result


def format_teams(teams: List[Dict[str, Any]]) -> List[str]:
    """Format team list."""
    return [team.get("summary", "Unknown") for team in teams]


def format_log_entry(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Format log entry for display."""
    return {
        "id": entry.get("id"),
        "type": entry.get("type"),
        "created_at": entry.get("created_at"),
        "summary": entry.get("summary"),
        "agent": format_agent(entry.get("agent", {})),
        "channel": entry.get("channel", {}).get("type"),
    }


def format_agent(agent: Dict[str, Any]) -> Optional[str]:
    """Format agent (user/service) reference."""
    if not agent:
        return None
    return f"{agent.get('summary', 'Unknown')} ({agent.get('type', 'unknown')})"


def format_alert(alert: Dict[str, Any]) -> Dict[str, Any]:
    """Format alert data."""
    return {
        "id": alert.get("id"),
        "summary": alert.get("summary"),
        "status": alert.get("status"),
        "severity": alert.get("severity"),
        "created_at": alert.get("created_at"),
        "resolved_at": alert.get("resolved_at"),
        "body": alert.get("body", {}),
    }


def format_oncall(oncall: Dict[str, Any]) -> Dict[str, Any]:
    """Format on-call information."""
    user = oncall.get("user") or {}
    escalation_policy = oncall.get("escalation_policy") or {}
    schedule = oncall.get("schedule") or {}

    return {
        "user": user.get("summary", "Unknown"),
        "user_id": user.get("id"),
        "escalation_policy": escalation_policy.get("summary", "Unknown"),
        "schedule": schedule.get("summary", "N/A") if schedule else "N/A",
        "escalation_level": oncall.get("escalation_level", 1),
        "start": oncall.get("start"),
        "end": oncall.get("end"),
    }


def parse_datetime(dt_string: Optional[str]) -> Optional[str]:
    """
    Parse ISO8601 datetime string to human-readable format.

    Args:
        dt_string: ISO8601 datetime string

    Returns:
        str: Formatted datetime or None
    """
    if not dt_string:
        return None

    try:
        dt = datetime.fromisoformat(dt_string.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    except Exception as e:
        logger.warning(f"Failed to parse datetime '{dt_string}': {e}")
        return dt_string


def calculate_duration(start: Optional[str], end: Optional[str]) -> Optional[str]:
    """
    Calculate duration between two timestamps.

    Args:
        start: ISO8601 start datetime
        end: ISO8601 end datetime

    Returns:
        str: Duration (e.g., "2h 30m") or None
    """
    if not start or not end:
        return None

    try:
        dt_start = datetime.fromisoformat(start.replace("Z", "+00:00"))
        dt_end = datetime.fromisoformat(end.replace("Z", "+00:00"))
        delta = dt_end - dt_start

        hours, remainder = divmod(delta.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        parts = []
        if delta.days > 0:
            parts.append(f"{delta.days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")

        return " ".join(parts) if parts else "<1m"
    except Exception as e:
        logger.warning(f"Failed to calculate duration: {e}")
        return None


def build_incident_filter_params(
    status: Optional[str] = None,
    urgency: Optional[str] = None,
    team_ids: Optional[List[str]] = None,
    user_ids: Optional[List[str]] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Build query parameters for incident filtering.

    Args:
        status: Incident status filter
        urgency: Urgency filter
        team_ids: Team ID filters
        user_ids: User ID filters
        since: Since timestamp
        until: Until timestamp

    Returns:
        Dict: Query parameters
    """
    params = {}

    if status:
        params["statuses"] = [status]
    if urgency:
        params["urgencies"] = [urgency]
    if team_ids:
        params["team_ids"] = team_ids
    if user_ids:
        params["user_ids"] = user_ids
    if since:
        params["since"] = since
    if until:
        params["until"] = until

    return params
