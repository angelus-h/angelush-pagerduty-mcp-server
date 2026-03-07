"""
PagerDuty MCP Server

Model Context Protocol server providing tools for PagerDuty incident management.
"""

import os
import logging
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types

from helpers import (
    PagerDutyClient,
    INCIDENT_STATUSES,
    INCIDENT_URGENCIES,
    DEFAULT_INCIDENT_LIMIT,
    format_incident_summary,
    format_log_entry,
    format_alert,
    format_oncall,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = Server("pagerduty-mcp-server")

# Initialize PagerDuty client (will be set in run_server)
pd_client: Optional[PagerDutyClient] = None
current_user_email: Optional[str] = None


# ============================================================================
# MCP TOOLS - INCIDENT MANAGEMENT
# ============================================================================


@mcp.tool()
async def list_incidents(
    status: Optional[str] = None,
    urgency: Optional[str] = None,
    limit: int = DEFAULT_INCIDENT_LIMIT,
) -> Dict[str, Any]:
    """
    List PagerDuty incidents with optional filters.

    Args:
        status: Filter by status (triggered, acknowledged, resolved)
        urgency: Filter by urgency (high, low)
        limit: Maximum number of incidents to return (default: 25, max: 100)

    Returns:
        Dict with keys:
            - incidents: List of incident summaries
            - total: Total count
            - statuses_available: Valid status values
            - urgencies_available: Valid urgency values
    """
    try:
        logger.info(f"list_incidents called: status={status}, urgency={urgency}, limit={limit}")

        # Build filters
        statuses = [status] if status else None
        urgencies = [urgency] if urgency else None

        # API call
        data = await pd_client.list_incidents(
            statuses=statuses,
            urgencies=urgencies,
            limit=min(limit, 100),
        )

        # Format incidents
        incidents = [format_incident_summary(inc) for inc in data.get("incidents", [])]

        return {
            "incidents": incidents,
            "total": len(incidents),
            "more": data.get("more", False),
            "statuses_available": list(INCIDENT_STATUSES.keys()),
            "urgencies_available": list(INCIDENT_URGENCIES.keys()),
        }

    except Exception as e:
        logger.error(f"Error in list_incidents: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def get_incident(incident_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific incident.

    Args:
        incident_id: PagerDuty incident ID (e.g., 'Q26N8MQQHA6R0P')

    Returns:
        Dict: Full incident details including description, timeline, alerts
    """
    try:
        logger.info(f"get_incident called: incident_id={incident_id}")

        incident = await pd_client.get_incident(incident_id)

        if not incident:
            return {"error": f"Incident not found: {incident_id}"}

        return format_incident_summary(incident)

    except Exception as e:
        logger.error(f"Error in get_incident: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def get_my_incidents() -> Dict[str, Any]:
    """
    Get incidents assigned to the current user.

    Returns:
        Dict with keys:
            - incidents: List of assigned incidents
            - total: Count of assigned incidents
            - user_email: Current user email
    """
    try:
        logger.info("get_my_incidents called")

        # Get current user info
        user = await pd_client.get_current_user()
        user_id = user.get("id")
        user_email = user.get("email")

        # Get incidents assigned to user
        data = await pd_client.list_incidents(
            user_ids=[user_id],
            statuses=["triggered", "acknowledged"],
        )

        incidents = [format_incident_summary(inc) for inc in data.get("incidents", [])]

        return {
            "incidents": incidents,
            "total": len(incidents),
            "user_email": user_email,
        }

    except Exception as e:
        logger.error(f"Error in get_my_incidents: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def acknowledge_incident(
    incident_id: str,
    note: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Acknowledge an incident (mark as working on it).

    Args:
        incident_id: PagerDuty incident ID
        note: Optional acknowledgement note

    Returns:
        Dict: Updated incident information
    """
    try:
        logger.info(f"acknowledge_incident called: incident_id={incident_id}, note={note}")

        # Get current user email (required for API)
        if not current_user_email:
            user = await pd_client.get_current_user()
            email = user.get("email")
        else:
            email = current_user_email

        # Acknowledge incident
        incident = await pd_client.acknowledge_incident(
            incident_id=incident_id,
            from_email=email,
            note=note,
        )

        # Add note if provided
        if note:
            await pd_client.add_incident_note(
                incident_id=incident_id,
                from_email=email,
                note=f"Acknowledged: {note}",
            )

        return {
            "status": "success",
            "incident": format_incident_summary(incident),
            "message": f"Incident {incident_id} acknowledged",
        }

    except Exception as e:
        logger.error(f"Error in acknowledge_incident: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def resolve_incident(
    incident_id: str,
    resolution: str,
) -> Dict[str, Any]:
    """
    Resolve an incident with resolution notes.

    Args:
        incident_id: PagerDuty incident ID
        resolution: Resolution notes explaining how the incident was fixed

    Returns:
        Dict: Updated incident information
    """
    try:
        logger.info(f"resolve_incident called: incident_id={incident_id}")

        # Get current user email
        if not current_user_email:
            user = await pd_client.get_current_user()
            email = user.get("email")
        else:
            email = current_user_email

        # Resolve incident
        incident = await pd_client.resolve_incident(
            incident_id=incident_id,
            from_email=email,
            resolution=resolution,
        )

        return {
            "status": "success",
            "incident": format_incident_summary(incident),
            "message": f"Incident {incident_id} resolved",
        }

    except Exception as e:
        logger.error(f"Error in resolve_incident: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def add_incident_note(
    incident_id: str,
    note: str,
) -> Dict[str, Any]:
    """
    Add a note to an incident (for investigation updates, findings, etc.).

    Args:
        incident_id: PagerDuty incident ID
        note: Note content

    Returns:
        Dict: Created note information
    """
    try:
        logger.info(f"add_incident_note called: incident_id={incident_id}")

        # Get current user email
        if not current_user_email:
            user = await pd_client.get_current_user()
            email = user.get("email")
        else:
            email = current_user_email

        # Add note
        note_data = await pd_client.add_incident_note(
            incident_id=incident_id,
            from_email=email,
            note=note,
        )

        return {
            "status": "success",
            "note_id": note_data.get("id"),
            "content": note_data.get("content"),
            "created_at": note_data.get("created_at"),
        }

    except Exception as e:
        logger.error(f"Error in add_incident_note: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def get_incident_alerts(incident_id: str) -> Dict[str, Any]:
    """
    Get all alerts associated with an incident.

    Args:
        incident_id: PagerDuty incident ID

    Returns:
        Dict with keys:
            - alerts: List of alert details
            - total: Count of alerts
    """
    try:
        logger.info(f"get_incident_alerts called: incident_id={incident_id}")

        alerts = await pd_client.get_incident_alerts(incident_id)
        formatted_alerts = [format_alert(alert) for alert in alerts]

        return {
            "alerts": formatted_alerts,
            "total": len(formatted_alerts),
        }

    except Exception as e:
        logger.error(f"Error in get_incident_alerts: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def get_incident_timeline(incident_id: str) -> Dict[str, Any]:
    """
    Get incident activity timeline (all status changes, notes, acknowledgements).

    Args:
        incident_id: PagerDuty incident ID

    Returns:
        Dict with keys:
            - timeline: List of log entries (chronological)
            - total: Count of entries
    """
    try:
        logger.info(f"get_incident_timeline called: incident_id={incident_id}")

        log_entries = await pd_client.get_incident_log_entries(incident_id)
        formatted_entries = [format_log_entry(entry) for entry in log_entries]

        return {
            "timeline": formatted_entries,
            "total": len(formatted_entries),
        }

    except Exception as e:
        logger.error(f"Error in get_incident_timeline: {str(e)}")
        return {"error": str(e)}


@mcp.tool()
async def get_oncall() -> Dict[str, Any]:
    """
    Get current on-call schedules.

    Returns:
        Dict with keys:
            - oncalls: List of current on-call assignments
            - total: Count of on-call entries
    """
    try:
        logger.info("get_oncall called")

        oncalls = await pd_client.get_oncalls()
        formatted_oncalls = [format_oncall(oc) for oc in oncalls]

        return {
            "oncalls": formatted_oncalls,
            "total": len(formatted_oncalls),
        }

    except Exception as e:
        logger.error(f"Error in get_oncall: {str(e)}")
        return {"error": str(e)}


# ============================================================================
# SERVER INITIALIZATION
# ============================================================================


def run_server():
    """Initialize and run the MCP server with stdio transport."""
    global pd_client, current_user_email

    try:
        # Get API token from environment
        api_token = os.getenv("PAGERDUTY_API_TOKEN")
        if not api_token:
            logger.error("PAGERDUTY_API_TOKEN environment variable not set")
            raise ValueError("Missing PAGERDUTY_API_TOKEN")

        # Initialize PagerDuty client
        pd_client = PagerDutyClient(api_token)
        logger.info("PagerDuty client initialized")

        # Run server with stdio transport
        logger.info("Starting MCP server with stdio transport...")
        stdio_server()(mcp)

    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        raise
