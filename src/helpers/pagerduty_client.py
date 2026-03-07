"""
PagerDuty MCP Server - API Client

Async HTTP client for PagerDuty REST API v2.
"""

import logging
from typing import Any, Dict, List, Optional
import aiohttp

from .constants import (
    PAGERDUTY_API_BASE,
    ENDPOINTS,
    API_TIMEOUT_SECONDS,
    get_headers,
)

logger = logging.getLogger(__name__)


class PagerDutyClient:
    """Async client for PagerDuty REST API v2."""

    def __init__(self, api_token: str):
        """
        Initialize PagerDuty client.

        Args:
            api_token: PagerDuty API User Token (starts with 'u+' or 'y1_')
        """
        self.api_token = api_token
        self.base_url = PAGERDUTY_API_BASE
        self.headers = get_headers(api_token)
        self.timeout = aiohttp.ClientTimeout(total=API_TIMEOUT_SECONDS)

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Make HTTP request to PagerDuty API.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint path
            params: Query parameters
            json_data: JSON body for POST/PUT

        Returns:
            Dict: API response data

        Raises:
            aiohttp.ClientError: On HTTP errors
        """
        url = f"{self.base_url}{endpoint}"

        logger.debug(f"{method} {url} - params: {params}")

        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            async with session.request(
                method=method,
                url=url,
                headers=self.headers,
                params=params,
                json=json_data,
            ) as response:
                response.raise_for_status()
                data = await response.json()
                logger.debug(f"Response status: {response.status}")
                return data

    async def get_current_user(self) -> Dict[str, Any]:
        """
        Get current user information.

        Returns:
            Dict: User details (name, email, teams, etc.)
        """
        endpoint = ENDPOINTS["users_me"]
        data = await self._request("GET", endpoint)
        return data.get("user", {})

    async def list_incidents(
        self,
        statuses: Optional[List[str]] = None,
        urgencies: Optional[List[str]] = None,
        team_ids: Optional[List[str]] = None,
        user_ids: Optional[List[str]] = None,
        service_ids: Optional[List[str]] = None,
        since: Optional[str] = None,
        until: Optional[str] = None,
        limit: int = 25,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """
        List incidents with filters.

        Args:
            statuses: Filter by status (triggered, acknowledged, resolved)
            urgencies: Filter by urgency (high, low)
            team_ids: Filter by team IDs
            user_ids: Filter by assigned user IDs
            service_ids: Filter by service IDs
            since: ISO8601 timestamp (incidents created after this)
            until: ISO8601 timestamp (incidents created before this)
            limit: Number of results (max 100)
            offset: Pagination offset

        Returns:
            Dict: {incidents: [...], limit: int, offset: int, more: bool, total: int}
        """
        endpoint = ENDPOINTS["incidents"]
        params = {"limit": min(limit, 100), "offset": offset}

        # Add filters
        if statuses:
            for i, status in enumerate(statuses):
                params[f"statuses[{i}]"] = status
        if urgencies:
            for i, urgency in enumerate(urgencies):
                params[f"urgencies[{i}]"] = urgency
        if team_ids:
            for i, team_id in enumerate(team_ids):
                params[f"team_ids[{i}]"] = team_id
        if user_ids:
            for i, user_id in enumerate(user_ids):
                params[f"user_ids[{i}]"] = user_id
        if service_ids:
            for i, service_id in enumerate(service_ids):
                params[f"service_ids[{i}]"] = service_id
        if since:
            params["since"] = since
        if until:
            params["until"] = until

        return await self._request("GET", endpoint, params=params)

    async def get_incident(self, incident_id: str) -> Dict[str, Any]:
        """
        Get incident details by ID.

        Args:
            incident_id: Incident ID (e.g., 'Q26N8MQQHA6R0P')

        Returns:
            Dict: Incident details
        """
        endpoint = ENDPOINTS["incident"].format(id=incident_id)
        data = await self._request("GET", endpoint)
        return data.get("incident", {})

    async def acknowledge_incident(
        self, incident_id: str, from_email: str, note: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Acknowledge an incident.

        Args:
            incident_id: Incident ID
            from_email: Email of user acknowledging
            note: Optional acknowledgement note

        Returns:
            Dict: Updated incident
        """
        endpoint = ENDPOINTS["incident"].format(id=incident_id)
        json_data = {
            "incident": {
                "type": "incident_reference",
                "status": "acknowledged",
            }
        }

        headers = self.headers.copy()
        headers["From"] = from_email

        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            async with session.put(
                f"{self.base_url}{endpoint}",
                headers=headers,
                json=json_data,
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data.get("incident", {})

    async def resolve_incident(
        self, incident_id: str, from_email: str, resolution: str
    ) -> Dict[str, Any]:
        """
        Resolve an incident.

        Args:
            incident_id: Incident ID
            from_email: Email of user resolving
            resolution: Resolution note

        Returns:
            Dict: Updated incident
        """
        endpoint = ENDPOINTS["incident"].format(id=incident_id)
        json_data = {
            "incident": {
                "type": "incident_reference",
                "status": "resolved",
                "resolution": resolution,
            }
        }

        headers = self.headers.copy()
        headers["From"] = from_email

        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            async with session.put(
                f"{self.base_url}{endpoint}",
                headers=headers,
                json=json_data,
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data.get("incident", {})

    async def add_incident_note(
        self, incident_id: str, from_email: str, note: str
    ) -> Dict[str, Any]:
        """
        Add note to incident.

        Args:
            incident_id: Incident ID
            from_email: Email of user adding note
            note: Note content

        Returns:
            Dict: Created note
        """
        endpoint = ENDPOINTS["incident_notes"].format(id=incident_id)
        json_data = {"note": {"content": note}}

        headers = self.headers.copy()
        headers["From"] = from_email

        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            async with session.post(
                f"{self.base_url}{endpoint}",
                headers=headers,
                json=json_data,
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data.get("note", {})

    async def get_incident_alerts(self, incident_id: str) -> List[Dict[str, Any]]:
        """
        Get all alerts for an incident.

        Args:
            incident_id: Incident ID

        Returns:
            List[Dict]: Alert details
        """
        endpoint = ENDPOINTS["incident_alerts"].format(id=incident_id)
        data = await self._request("GET", endpoint)
        return data.get("alerts", [])

    async def get_incident_log_entries(
        self, incident_id: str, limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get incident timeline/activity log.

        Args:
            incident_id: Incident ID
            limit: Number of entries

        Returns:
            List[Dict]: Log entries (status changes, notes, etc.)
        """
        endpoint = ENDPOINTS["incident_log_entries"].format(id=incident_id)
        params = {"limit": min(limit, 100)}
        data = await self._request("GET", endpoint, params=params)
        return data.get("log_entries", [])

    async def get_oncalls(
        self,
        escalation_policy_ids: Optional[List[str]] = None,
        user_ids: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get current on-call schedules.

        Args:
            escalation_policy_ids: Filter by escalation policy IDs
            user_ids: Filter by user IDs

        Returns:
            List[Dict]: On-call information
        """
        endpoint = ENDPOINTS["oncalls"]
        params = {}

        if escalation_policy_ids:
            for i, ep_id in enumerate(escalation_policy_ids):
                params[f"escalation_policy_ids[{i}]"] = ep_id
        if user_ids:
            for i, user_id in enumerate(user_ids):
                params[f"user_ids[{i}]"] = user_id

        data = await self._request("GET", endpoint, params=params)
        return data.get("oncalls", [])
