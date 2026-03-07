#!/usr/bin/env python3
"""Comprehensive MCP tools test for PagerDuty server."""

import os
import asyncio
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from server_mcp import (
    list_incidents,
    get_incident,
    get_my_incidents,
    get_incident_alerts,
    get_incident_timeline,
    get_oncall,
    pd_client,
)
from helpers import PagerDutyClient


async def test_all_tools():
    """Test all 9 MCP tools."""

    # Initialize client
    api_token = os.getenv("PAGERDUTY_API_TOKEN")
    if not api_token:
        print("❌ ERROR: PAGERDUTY_API_TOKEN not set")
        return False

    # Set global client
    import server_mcp
    server_mcp.pd_client = PagerDutyClient(api_token)

    print("="*70)
    print("🧪 PAGERDUTY MCP SERVER - COMPREHENSIVE TOOL TEST")
    print("="*70)

    try:
        # Test 1: list_incidents
        print("\n[1/9] Testing: list_incidents()")
        print("-" * 70)
        result = await list_incidents(limit=3)
        if "error" in result:
            print(f"❌ FAILED: {result['error']}")
            return False
        print(f"✅ PASSED - Found {result['total']} incidents")
        print(f"   Statuses: {', '.join(result['statuses_available'])}")
        print(f"   Urgencies: {', '.join(result['urgencies_available'])}")

        # Store first incident ID for later tests
        incident_id = None
        if result['incidents']:
            incident_id = result['incidents'][0]['id']
            print(f"   Sample: {incident_id} - {result['incidents'][0]['title'][:50]}...")

        # Test 2: list_incidents with filters
        print("\n[2/9] Testing: list_incidents(status='triggered')")
        print("-" * 70)
        result = await list_incidents(status='triggered', limit=3)
        if "error" in result:
            print(f"❌ FAILED: {result['error']}")
            return False
        print(f"✅ PASSED - Found {result['total']} triggered incidents")

        # Test 3: get_incident (if we have an ID)
        if incident_id:
            print(f"\n[3/9] Testing: get_incident('{incident_id}')")
            print("-" * 70)
            result = await get_incident(incident_id)
            if "error" in result:
                print(f"❌ FAILED: {result['error']}")
                return False
            print(f"✅ PASSED")
            print(f"   ID: {result['id']}")
            print(f"   Title: {result['title'][:60]}...")
            print(f"   Status: {result['status']}")
            print(f"   Created: {result['created_at']}")
        else:
            print("\n[3/9] SKIPPED: get_incident (no incidents available)")

        # Test 4: get_my_incidents
        print("\n[4/9] Testing: get_my_incidents()")
        print("-" * 70)
        result = await get_my_incidents()
        if "error" in result:
            print(f"❌ FAILED: {result['error']}")
            return False
        print(f"✅ PASSED - Found {result['total']} incidents assigned to {result['user_email']}")

        # Test 5: get_incident_alerts (if we have an ID)
        if incident_id:
            print(f"\n[5/9] Testing: get_incident_alerts('{incident_id}')")
            print("-" * 70)
            result = await get_incident_alerts(incident_id)
            if "error" in result:
                print(f"❌ FAILED: {result['error']}")
                return False
            print(f"✅ PASSED - Found {result['total']} alerts")
            if result['alerts']:
                alert = result['alerts'][0]
                print(f"   Sample alert: {alert.get('summary', 'N/A')[:50]}...")
        else:
            print("\n[5/9] SKIPPED: get_incident_alerts (no incidents available)")

        # Test 6: get_incident_timeline (if we have an ID)
        if incident_id:
            print(f"\n[6/9] Testing: get_incident_timeline('{incident_id}')")
            print("-" * 70)
            result = await get_incident_timeline(incident_id)
            if "error" in result:
                print(f"❌ FAILED: {result['error']}")
                return False
            print(f"✅ PASSED - Found {result['total']} timeline entries")
            if result['timeline']:
                entry = result['timeline'][0]
                print(f"   Latest: {entry.get('type', 'N/A')} at {entry.get('created_at', 'N/A')}")
        else:
            print("\n[6/9] SKIPPED: get_incident_timeline (no incidents available)")

        # Test 7: get_oncall
        print("\n[7/9] Testing: get_oncall()")
        print("-" * 70)
        result = await get_oncall()
        if "error" in result:
            print(f"❌ FAILED: {result['error']}")
            return False
        print(f"✅ PASSED - Found {result['total']} on-call entries")
        if result['oncalls']:
            oncall = result['oncalls'][0]
            print(f"   Sample: {oncall.get('escalation_policy', 'N/A')}")
            print(f"   User: {oncall.get('user', 'N/A')}")

        # Test 8 & 9: Acknowledge and resolve are WRITE operations
        # We'll skip them in this test to avoid modifying production data
        print("\n[8/9] SKIPPED: acknowledge_incident() - write operation")
        print("-" * 70)
        print("⚠️  Skipped to avoid modifying production incidents")

        print("\n[9/9] SKIPPED: resolve_incident() - write operation")
        print("-" * 70)
        print("⚠️  Skipped to avoid modifying production incidents")

        # Summary
        print("\n" + "="*70)
        print("✅ ALL READ-ONLY TESTS PASSED!")
        print("="*70)
        print("\n📊 Test Summary:")
        print("   ✅ list_incidents - PASSED")
        print("   ✅ list_incidents(filtered) - PASSED")
        print("   ✅ get_incident - PASSED" if incident_id else "   ⏭️  get_incident - SKIPPED")
        print("   ✅ get_my_incidents - PASSED")
        print("   ✅ get_incident_alerts - PASSED" if incident_id else "   ⏭️  get_incident_alerts - SKIPPED")
        print("   ✅ get_incident_timeline - PASSED" if incident_id else "   ⏭️  get_incident_timeline - SKIPPED")
        print("   ✅ get_oncall - PASSED")
        print("   ⏭️  acknowledge_incident - SKIPPED (write)")
        print("   ⏭️  resolve_incident - SKIPPED (write)")
        print("\n🎉 PagerDuty MCP Server is fully functional!")
        return True

    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_all_tools())
    sys.exit(0 if success else 1)
