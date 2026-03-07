#!/usr/bin/env python3
"""Quick test script for PagerDuty API connectivity."""

import os
import asyncio
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from helpers import PagerDutyClient, format_incident_summary


async def test_pagerduty_api():
    """Test PagerDuty API access."""

    # Get API token
    api_token = os.getenv("PAGERDUTY_API_TOKEN")
    if not api_token:
        print("ERROR: PAGERDUTY_API_TOKEN not set")
        return False

    print(f"✓ API Token found: {api_token[:10]}...")

    # Initialize client
    client = PagerDutyClient(api_token)
    print("✓ PagerDuty client initialized")

    try:
        # Test 1: Get current user
        print("\n--- Test 1: Get Current User ---")
        user = await client.get_current_user()
        print(f"✓ Authenticated as: {user.get('email')} ({user.get('name')})")

        # Test 2: List incidents
        print("\n--- Test 2: List Incidents ---")
        data = await client.list_incidents(limit=5)
        incidents = data.get("incidents", [])
        print(f"✓ Found {len(incidents)} incidents")

        for i, inc in enumerate(incidents[:3], 1):
            summary = format_incident_summary(inc)
            print(f"\n  {i}. {summary['id']}")
            print(f"     Title: {summary['title']}")
            print(f"     Status: {summary['status']}")
            print(f"     Urgency: {summary['urgency']}")

        # Test 3: Get on-call
        print("\n--- Test 3: Get On-Call Schedules ---")
        oncalls = await client.get_oncalls()
        print(f"✓ Found {len(oncalls)} on-call entries")

        for oc in oncalls[:2]:
            print(f"  - {oc.get('escalation_policy', {}).get('summary', 'Unknown')}")
            user = oc.get('user', {})
            print(f"    On-call: {user.get('summary', 'Unknown')}")

        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED - PagerDuty API is working!")
        print("="*60)
        return True

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_pagerduty_api())
    sys.exit(0 if success else 1)
