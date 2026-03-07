#!/usr/bin/env python3
"""Debug on-call data structure."""

import os
import asyncio
import sys
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from helpers import PagerDutyClient


async def debug_oncall():
    """Debug on-call API response."""

    api_token = os.getenv("PAGERDUTY_API_TOKEN")
    if not api_token:
        print("ERROR: PAGERDUTY_API_TOKEN not set")
        return False

    client = PagerDutyClient(api_token)

    try:
        print("Fetching on-call data...")
        oncalls = await client.get_oncalls()

        print(f"\nReceived {len(oncalls) if oncalls else 0} on-call entries")
        print(f"Type: {type(oncalls)}")

        if oncalls:
            print("\nFirst 3 entries:")
            for i, oc in enumerate(oncalls[:3], 1):
                print(f"\n--- Entry {i} ---")
                print(json.dumps(oc, indent=2))
        else:
            print("\nNo on-call entries returned!")

        return True

    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    asyncio.run(debug_oncall())
