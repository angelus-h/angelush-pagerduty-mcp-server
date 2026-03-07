# PagerDuty → Jira Integration Design

**Created:** 2026-03-07
**Status:** Planning Phase
**Goal:** Automatically create Jira tickets from PagerDuty incidents

## 🎯 Workflow Overview

```
┌─────────────┐       ┌──────────────┐       ┌──────────────┐
│  Monitoring │──────▶│  PagerDuty   │──────▶│    Jira      │
│   System    │ Alert │   Incident   │ Auto  │   Ticket     │
└─────────────┘       └──────────────┘       └──────────────┘
     │                        │                       │
     │                        │                       │
  SignalFx            PagerDuty MCP           Jira MCP
  Prometheus          Server Tools          Server Tools
  AlertManager
```

## 📊 Available PagerDuty Data

Based on exploration of live incident data (see `incident_sample.json`):

### Core Incident Fields

| PagerDuty Field | Type | Example | Jira Mapping |
|-----------------|------|---------|--------------|
| `title` | string | "ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)" | **Summary** |
| `description` | string | Same as title | Part of **Description** |
| `incident_number` | int | 2914366 | **Description** (reference) |
| `id` | string | "INCIDENT_ID_EXAMPLE" | **Labels** (`incident-ID`) |
| `html_url` | string | https://your-company.pagerduty.com/incidents/... | **Description** (link) |
| `status` | enum | triggered, acknowledged, resolved | Track in Jira |
| `urgency` | enum | high, low | **Priority** |
| `created_at` | timestamp | "2026-02-07T12:44:03Z" | **Description** |
| `updated_at` | timestamp | "2026-02-07T12:54:04Z" | Track updates |
| `resolved_at` | timestamp | "2026-02-07T12:54:04Z" | Close Jira ticket |

### Service Information

| Field | Example | Jira Mapping |
|-------|---------|--------------|
| `service.summary` | "osdstage-maupadhytuned.mztv.s1.devshift.org-hive-cluster" | **Component** or **Labels** |
| `service.id` | "PN85OTV" | **Labels** |

### Team & Assignment

| Field | Example | Jira Mapping |
|-------|---------|--------------|
| `teams[].summary` | "Platform SRE - Non-actionable" | **Labels** or **Component** |
| `assignments[].assignee.summary` | "John Doe" | **Assignee** (map email) |
| `escalation_policy.summary` | "OpenShift Escalation Policy Automation Stage" | **Description** |

### Alert Details

Each incident can have multiple alerts with detailed monitoring data:

```json
{
  "summary": "ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)",
  "severity": "critical",
  "body": {
    "cef_details": {
      "client": "Alertmanager",
      "client_url": "https://console-openshift-console.apps...",
      "details": { /* rich monitoring data */ }
    }
  }
}
```

**Mapping:** Include in Jira **Description** as formatted code block.

### Timeline/Log Entries

Incident history (7 entries in sample):
- `resolve_log_entry` - Incident resolved
- `escalate_log_entry` - Escalated to person
- `annotate_log_entry` - Note added
- `event_rule_action_log_entry` - Urgency set
- `link_log_entry` - Alert linked

**Mapping:** Could be added as Jira **Comments** for audit trail.

## 🔧 Proposed Jira Ticket Structure

### Example Jira Ticket (from PagerDuty Incident #2914366)

```
Summary:
[PagerDuty] ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)

Description:
🚨 PagerDuty Incident #2914366
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Incident Details:**
- ID: INCIDENT_ID_EXAMPLE
- Status: resolved
- Urgency: high
- Service: osdstage-maupadhytuned.mztv.s1.devshift.org-hive-cluster
- Team: Platform SRE - Non-actionable
- Created: 2026-02-07T12:44:03Z
- Resolved: 2026-02-07T12:54:04Z

**Description:**
ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)

**Links:**
- PagerDuty Incident: https://your-company.pagerduty.com/incidents/INCIDENT_ID_EXAMPLE
- Alertmanager: https://console-openshift-console.apps.maupadhytuned.mztv.s1.devshift.org/monitoring/#/alerts

**Alert Details:**
```
Severity: critical
Client: Alertmanager
...
```

---
*This ticket was automatically created from PagerDuty incident INCIDENT_ID_EXAMPLE*

Priority: High (from PagerDuty urgency: high)
Component: [TBD - map from service name]
Labels: pagerduty, incident-INCIDENT_ID_EXAMPLE, urgency-high, team-platform-sre
Assignee: [TBD - map from PagerDuty assignment]
```

## 🛠️ Implementation Plan

### Phase 1: Read-Only Testing (CURRENT)
- ✅ PagerDuty MCP Server working with 7 read tools
- ✅ Data exploration complete
- ✅ Sample incident JSON captured
- 📝 Jira MCP Server already working (12 tools)

### Phase 2: Manual Workflow Testing
1. User receives PagerDuty incident (via Slack notification or PagerDuty web)
2. User asks Claude: "Create a Jira ticket for PagerDuty incident INCIDENT_ID_EXAMPLE"
3. Claude uses:
   - `get_incident(INCIDENT_ID_EXAMPLE)` → get full details
   - `get_incident_alerts(INCIDENT_ID_EXAMPLE)` → get alert data
   - `create_issue()` (Jira) → create ticket with mapped fields
4. Verify Jira ticket looks correct

### Phase 3: Semi-Automated Workflow
1. Add new MCP tool: `create_jira_from_pagerduty_incident(incident_id, jira_project, ...)`
2. This tool internally calls:
   - PagerDuty tools to gather data
   - Jira create_issue with formatted description
3. User command: "Create Jira ticket from PagerDuty incident X"

### Phase 4: Fully Automated (Future)
- PagerDuty webhook → trigger automation
- Auto-create Jira ticket for specific incident types
- Sync status: PagerDuty resolved → Jira closed
- Add timeline entries as Jira comments

## 🔑 Key Decisions Needed

### 1. Which Incidents Should Create Jira Tickets?

**Options:**
- **All triggered incidents** → Too noisy
- **Only high urgency + specific teams** → Better
- **Manual trigger only** → Safest for testing
- **Filtered by service/escalation policy** → Most flexible

**Recommendation:** Start with manual trigger, then filter by:
- Urgency: `high`
- Team: Not "Non-actionable"
- Service: Match specific patterns

### 2. Jira Project Mapping

**Question:** Which Jira project should tickets go to?

**Options:**
- Single project (e.g., KFLUXINFRA)
- Map by PagerDuty service → Jira project
- Map by PagerDuty team → Jira project

**Recommendation:** Start with single project, add mapping later.

### 3. Assignment Mapping

**Challenge:** PagerDuty user ≠ Jira user (different systems)

**Solutions:**
- Manual mapping table: `{"PagerDuty Email": "Jira Username"}`
- Leave unassigned, team picks up
- Assign to team lead by default

### 4. Status Synchronization

**Question:** Should PagerDuty status changes update Jira?

**Complexity:**
- PagerDuty resolved → Jira ticket closed?
- Jira closed → PagerDuty resolved? (probably not)

**Recommendation:** One-way sync for now (PagerDuty → Jira), manual Jira updates.

## 📝 Field Mapping Reference

### Priority Mapping

| PagerDuty Urgency | Jira Priority |
|-------------------|---------------|
| `high` | High |
| `low` | Normal |

### Status Mapping

| PagerDuty Status | Jira Status |
|------------------|-------------|
| `triggered` | To Do |
| `acknowledged` | In Progress |
| `resolved` | Done |

### Labels Strategy

Always add:
- `pagerduty`
- `incident-{incident_id}`
- `urgency-{urgency}`
- `service-{service_id}`

Optional:
- Team name (sanitized)
- Service name (sanitized)
- Alert severity

## 🧪 Testing Scenarios

### Test Case 1: Resolved Incident
- **Incident:** INCIDENT_ID_EXAMPLE (ClusterMonitoring)
- **Expected:** Jira ticket created with resolved status in description
- **Validation:** Check all fields populated correctly

### Test Case 2: Triggered Incident (if available)
- **Incident:** Find active triggered incident
- **Expected:** Jira ticket created, marked as To Do
- **Validation:** Verify urgency mapping

### Test Case 3: Incident with Alerts
- **Incident:** One with multiple alerts
- **Expected:** Alert details included in description
- **Validation:** Formatted code blocks readable

## 🚀 Next Steps

1. **Manual Test:** Create 1-2 Jira tickets manually from PagerDuty data
   - Use `explore_incident_data.py` output
   - Use Jira MCP `create_issue` tool
   - Validate field mapping

2. **Build Helper Function:** `create_jira_from_incident()`
   - Takes PagerDuty incident ID
   - Calls PagerDuty tools to gather data
   - Formats Jira description
   - Calls Jira create_issue
   - Returns Jira ticket key

3. **Test with Live Data:**
   - Find 3-5 representative incidents
   - Create Jira tickets
   - Review with team

4. **Iterate on Mapping:**
   - Adjust description format
   - Refine priority mapping
   - Add/remove fields

5. **Production Deployment:**
   - Document usage
   - Train team
   - Monitor for issues

## 📚 Related Files

- `incident_sample.json` - Full incident data structure
- `explore_incident_data.py` - Data exploration script
- `test_mcp_tools.py` - MCP tools test suite
- `src/server_mcp.py` - PagerDuty MCP server implementation
- `jira-mcp-server/` - Jira MCP server (sibling repo)

---

**Questions? Feedback?**
Contact: your-email@example.com
