#!/usr/bin/env python3
"""
Explore PagerDuty incident data for Jira integration planning.

This script shows all available data fields from PagerDuty incidents
to help design the PagerDuty → Jira automation workflow.
"""

import os
import asyncio
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from helpers import PagerDutyClient


async def explore_pagerduty_data():
    """Explore all available PagerDuty data."""

    api_token = os.getenv("PAGERDUTY_API_TOKEN")
    if not api_token:
        print("❌ ERROR: PAGERDUTY_API_TOKEN not set")
        return False

    client = PagerDutyClient(api_token)

    print("="*80)
    print("🔍 PAGERDUTY DATA EXPLORATION - For Jira Integration Planning")
    print("="*80)

    try:
        # 1. Get current user
        print("\n📋 STEP 1: Current User Information")
        print("-" * 80)
        user = await client.get_current_user()
        print(f"User: {user.get('name')} ({user.get('email')})")
        print(f"Role: {user.get('role', 'N/A')}")
        print(f"User ID: {user.get('id')}")

        # 2. List recent incidents
        print("\n\n📋 STEP 2: Recent Incidents Overview")
        print("-" * 80)
        data = await client.list_incidents(limit=10)
        incidents = data.get("incidents", [])
        print(f"Found {len(incidents)} recent incidents\n")

        for i, inc in enumerate(incidents[:5], 1):
            print(f"{i}. [{inc.get('status').upper()}] {inc.get('title')[:60]}...")
            print(f"   ID: {inc.get('id')} | Urgency: {inc.get('urgency')} | Created: {inc.get('created_at')}")
            print()

        # 3. Deep dive into first triggered/acknowledged incident
        print("\n📋 STEP 3: Detailed Incident Analysis")
        print("-" * 80)

        # Try to find a triggered or acknowledged incident
        target_incident = None
        for inc in incidents:
            if inc.get('status') in ['triggered', 'acknowledged']:
                target_incident = inc
                break

        if not target_incident and incidents:
            # Fallback to first incident
            target_incident = incidents[0]

        if target_incident:
            incident_id = target_incident.get('id')
            print(f"Analyzing incident: {incident_id}")
            print()

            # Get full incident details
            full_incident = await client.get_incident(incident_id)

            print("📌 BASIC INFORMATION:")
            print(f"  Title: {full_incident.get('title')}")
            print(f"  Description: {full_incident.get('description', 'N/A')}")
            print(f"  Status: {full_incident.get('status')}")
            print(f"  Urgency: {full_incident.get('urgency')}")
            priority = full_incident.get('priority') or {}
            print(f"  Priority: {priority.get('summary', 'N/A') if priority else 'N/A'}")
            print(f"  Incident Number: #{full_incident.get('incident_number')}")
            print(f"  Created: {full_incident.get('created_at')}")
            print(f"  Updated: {full_incident.get('updated_at')}")

            print("\n📌 SERVICE INFORMATION:")
            service = full_incident.get('service', {})
            print(f"  Service: {service.get('summary', 'N/A')}")
            print(f"  Service ID: {service.get('id', 'N/A')}")

            print("\n📌 ASSIGNMENT INFORMATION:")
            assignments = full_incident.get('assignments', [])
            if assignments:
                for assignment in assignments:
                    assignee = assignment.get('assignee', {})
                    print(f"  Assigned to: {assignee.get('summary', 'Unknown')}")
            else:
                print("  No assignments")

            print("\n📌 TEAM INFORMATION:")
            teams = full_incident.get('teams', [])
            if teams:
                for team in teams:
                    print(f"  Team: {team.get('summary', 'Unknown')}")
            else:
                print("  No teams")

            print("\n📌 ESCALATION POLICY:")
            escalation_policy = full_incident.get('escalation_policy', {})
            print(f"  Policy: {escalation_policy.get('summary', 'N/A')}")

            print("\n📌 LINKS:")
            print(f"  PagerDuty URL: {full_incident.get('html_url')}")

            # Get alerts
            print("\n\n📋 STEP 4: Associated Alerts")
            print("-" * 80)
            alerts = await client.get_incident_alerts(incident_id)
            print(f"Found {len(alerts)} alerts\n")

            for i, alert in enumerate(alerts[:3], 1):
                print(f"Alert {i}:")
                print(f"  Summary: {alert.get('summary')}")
                print(f"  Status: {alert.get('status')}")
                print(f"  Severity: {alert.get('severity', 'N/A')}")
                print(f"  Created: {alert.get('created_at')}")

                # Alert body contains monitoring details
                body = alert.get('body', {})
                if body:
                    print(f"  Body details: {json.dumps(body, indent=4)[:200]}...")
                print()

            # Get timeline
            print("\n📋 STEP 5: Incident Timeline")
            print("-" * 80)
            log_entries = await client.get_incident_log_entries(incident_id)
            print(f"Found {len(log_entries)} timeline entries\n")

            for i, entry in enumerate(log_entries[:5], 1):
                print(f"{i}. [{entry.get('type')}] {entry.get('created_at')}")
                print(f"   {entry.get('summary', 'N/A')}")
                agent = entry.get('agent', {})
                print(f"   By: {agent.get('summary', 'Unknown')}")
                print()

            # Summary for Jira integration
            print("\n\n" + "="*80)
            print("💡 JIRA INTEGRATION - Available Data Mapping")
            print("="*80)

            print("\n📝 Jira Ticket Fields Mapping:\n")
            print("  Summary (Jira) ← Title (PagerDuty)")
            print(f"    Example: {full_incident.get('title')[:60]}...")

            print("\n  Description (Jira) ← Composed from:")
            print(f"    - PagerDuty Incident: #{full_incident.get('incident_number')}")
            print(f"    - Description: {full_incident.get('description', 'N/A')[:50]}...")
            print(f"    - Service: {service.get('summary', 'N/A')}")
            print(f"    - Urgency: {full_incident.get('urgency')}")
            print(f"    - Link: {full_incident.get('html_url')}")

            print("\n  Priority (Jira) ← Urgency (PagerDuty)")
            print(f"    PagerDuty Urgency: {full_incident.get('urgency')}")
            print(f"    → Jira Priority: {'High' if full_incident.get('urgency') == 'high' else 'Normal'}")

            print("\n  Component (Jira) ← Service (PagerDuty)")
            print(f"    Service: {service.get('summary', 'N/A')}")

            print("\n  Labels (Jira) ← Tags:")
            print(f"    - pagerduty")
            print(f"    - incident-{incident_id}")
            print(f"    - urgency-{full_incident.get('urgency')}")

            print("\n  Assignee (Jira) ← Assignment (PagerDuty)")
            if assignments:
                for assignment in assignments:
                    assignee = assignment.get('assignee', {})
                    print(f"    - {assignee.get('summary', 'Unknown')}")
            else:
                print("    - Unassigned")

            # Full incident JSON for reference
            print("\n\n📋 STEP 6: Full Incident JSON (for reference)")
            print("-" * 80)
            print("Saving full incident JSON to: incident_sample.json")
            with open('/home/mgreczi/repos/pagerduty-mcp-server/incident_sample.json', 'w') as f:
                json.dump(full_incident, f, indent=2)
            print("✅ Saved!")

        else:
            print("⚠️  No incidents found to analyze")

        # On-call information
        print("\n\n📋 STEP 7: Current On-Call Schedule")
        print("-" * 80)
        oncalls = await client.get_oncalls()
        print(f"Found {len(oncalls)} on-call entries\n")

        # Group by escalation policy
        policies = {}
        for oc in oncalls:
            policy = oc.get('escalation_policy', {}).get('summary', 'Unknown')
            user = oc.get('user', {}).get('summary', 'Unknown')
            level = oc.get('escalation_level', 1)

            if policy not in policies:
                policies[policy] = []
            policies[policy].append(f"Level {level}: {user}")

        for policy, users in list(policies.items())[:5]:
            print(f"🔔 {policy}")
            for user in users:
                print(f"   {user}")
            print()

        print("\n" + "="*80)
        print("✅ DATA EXPLORATION COMPLETE")
        print("="*80)
        print("\n💡 Next Steps:")
        print("   1. Review incident_sample.json for full data structure")
        print("   2. Design PagerDuty → Jira mapping logic")
        print("   3. Implement create_jira_from_incident() helper function")
        print("   4. Test automation with triggered incidents")

        return True

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(explore_pagerduty_data())
    sys.exit(0 if success else 1)
