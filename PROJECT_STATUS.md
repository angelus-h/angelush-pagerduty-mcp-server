# PagerDuty MCP Server - Project Status

**Last Updated:** 2026-03-07
**Repository:** `/home/mgreczi/repos/pagerduty-mcp-server/`
**Status:** ✅ **PRODUCTION READY** (Read-Only Tools)

---

## 📊 Current State

### ✅ Completed Features

| Feature | Status | Details |
|---------|--------|---------|
| **PagerDuty API Client** | ✅ Complete | Async HTTP client with aiohttp |
| **MCP Server** | ✅ Complete | FastMCP-based, stdio transport |
| **Read-Only Tools (7)** | ✅ Tested | All working with live data |
| **Write Tools (2)** | ⚠️ Implemented | Not tested (production safety) |
| **Error Handling** | ✅ Complete | Null-safe, structured errors |
| **Testing Suite** | ✅ Complete | 3 test scripts, all passing |
| **Documentation** | ✅ Complete | README, API docs, integration planning |

### 🧪 Test Results

**Last Test Run:** 2026-03-07 14:30 UTC

```
✅ 7/7 Read-Only Tools - PASSED
⚠️  2/2 Write Tools - SKIPPED (production safety)

Test Coverage:
- API Authentication: PASSED
- list_incidents: PASSED
- list_incidents(filtered): PASSED
- get_incident: PASSED
- get_my_incidents: PASSED
- get_incident_alerts: PASSED
- get_incident_timeline: PASSED
- get_oncall: PASSED
```

**Live Data Tested:**
- 10 incidents analyzed
- 25 on-call entries retrieved
- 1 incident fully explored (INCIDENT_ID_EXAMPLE)
- All Red Hat PagerDuty production data

---

## 🛠️ Available MCP Tools

### Read-Only Tools (Safe to Use)

1. **`list_incidents(status?, urgency?, limit?)`**
   - List incidents with optional filters
   - Returns: incidents array, total count, available filters

2. **`get_incident(incident_id)`**
   - Get full incident details
   - Returns: title, description, status, urgency, service, team, assignments, timeline

3. **`get_my_incidents()`**
   - Get incidents assigned to current user
   - Returns: personal incident queue with user email

4. **`get_incident_alerts(incident_id)`**
   - Get all alerts for an incident
   - Returns: alert summary, severity, status, monitoring details

5. **`get_incident_timeline(incident_id)`**
   - Get incident activity log
   - Returns: chronological events (escalations, notes, status changes)

6. **`get_oncall()`**
   - Get current on-call schedules
   - Returns: on-call users by escalation policy and level

7. **`list_incidents(status='triggered')`**
   - Filtered query example
   - Returns: only triggered incidents

### Write Tools (Use with Caution)

8. **`acknowledge_incident(incident_id, note?)`**
   - Mark incident as acknowledged
   - **Production Impact:** Changes incident state

9. **`resolve_incident(incident_id, resolution)`**
   - Resolve incident with notes
   - **Production Impact:** Closes incident

---

## 📁 Repository Structure

```
pagerduty-mcp-server/
├── main.py                             # Entry point (stdio transport)
├── src/
│   ├── server_mcp.py                   # MCP server with 9 tools
│   └── helpers/
│       ├── pagerduty_client.py         # Async API client
│       ├── utils.py                    # Formatting functions
│       └── constants.py                # API endpoints, defaults
├── tests/
│   ├── test_api.py                     # API connectivity test
│   ├── test_mcp_tools.py               # Full MCP tools test
│   └── debug_oncall.py                 # On-call data debug
├── explore_incident_data.py            # Data exploration for Jira integration
├── incident_sample.json                # Real incident data sample
├── PAGERDUTY_TO_JIRA_INTEGRATION.md   # Integration planning doc
├── README.md                           # User guide
├── LICENSE                             # MIT License
├── pyproject.toml                      # Python project config
└── uv.lock                             # Dependency lock file
```

---

## 🔧 Configuration

### Environment Variables

```bash
export PAGERDUTY_API_TOKEN="u+your-token-here"
export PYTHONUNBUFFERED="1"  # Required for MCP
```

### MCP Configuration

**File:** `~/.config/mcp/mcpServers.json`

```json
{
  "mcpServers": {
    "pagerduty": {
      "command": "uv",
      "args": [
        "--directory",
        "/home/mgreczi/repos/pagerduty-mcp-server",
        "run",
        "python",
        "main.py"
      ],
      "env": {
        "PAGERDUTY_API_TOKEN": "${PAGERDUTY_API_TOKEN}",
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

---

## 🚀 Usage Examples

### Example 1: List Recent High-Urgency Incidents

**User Command:**
> "List all high-urgency PagerDuty incidents from the last 24 hours"

**MCP Tool Call:**
```python
list_incidents(urgency='high', limit=10)
```

**Response:**
- 10 high-urgency incidents
- Status, service, team, created timestamp
- PagerDuty links for each

### Example 2: Investigate Specific Incident

**User Command:**
> "Show me details for PagerDuty incident INCIDENT_ID_EXAMPLE"

**MCP Tool Calls:**
```python
get_incident('INCIDENT_ID_EXAMPLE')
get_incident_alerts('INCIDENT_ID_EXAMPLE')
get_incident_timeline('INCIDENT_ID_EXAMPLE')
```

**Response:**
- Full incident details
- Associated alerts with monitoring data
- Timeline of all actions and escalations

### Example 3: Check On-Call

**User Command:**
> "Who is on-call right now for Platform SRE?"

**MCP Tool Call:**
```python
get_oncall()
```

**Response:**
- 25 on-call entries
- Grouped by escalation policy
- Shows user names and escalation levels

---

## 🔗 Integration Planning

### Slack Integration (Read-Only)

**Status:** Pending PIA approval
**Use Case:** Monitor alerts in Slack channels
**Workflow:** Slack → Read alerts → No action needed in Slack

**Repo:** `/home/mgreczi/repos/slack-mcp-setup/`

### Jira Integration (Future)

**Status:** Planning phase
**Documentation:** [PAGERDUTY_TO_JIRA_INTEGRATION.md](PAGERDUTY_TO_JIRA_INTEGRATION.md)

**Workflow:**
```
PagerDuty Incident (triggered)
  ↓
get_incident() + get_incident_alerts()
  ↓
Format Jira ticket description
  ↓
create_issue() (Jira MCP)
  ↓
Jira ticket created with:
  - Summary from PagerDuty title
  - Description with incident details
  - Priority from urgency mapping
  - Labels: pagerduty, incident-ID, urgency-*
```

**Key Decisions Needed:**
- Which incidents auto-create tickets?
- Jira project mapping (service → project)
- Assignment mapping (PagerDuty user → Jira user)
- Status sync strategy

**Next Steps:**
1. Manual test: Create 1-2 Jira tickets from PagerDuty data
2. Build helper function: `create_jira_from_incident()`
3. Test with 5 representative incidents
4. Iterate on field mapping

---

## 🐛 Known Issues

### Fixed Issues

1. ✅ **Query parameter format** - Fixed `statuses[]=value` vs `statuses[0]=value`
2. ✅ **Null schedule handling** - Fixed `format_oncall()` null safety
3. ✅ **Null priority field** - Fixed null-safe priority access
4. ✅ **FastMCP migration** - Switched from `Server` to `FastMCP`

### Current Limitations

1. **Write operations not tested** - Acknowledge/resolve tools exist but not tested against production (safety)
2. **No pagination** - Limited to 100 incidents per query
3. **No webhook support** - Manual/CLI only (no auto-trigger)
4. **Single user context** - Uses API token owner's permissions

---

## 📈 Metrics

### Development Timeline

- **2026-03-07 13:38** - Initial implementation started
- **2026-03-07 14:05** - FastMCP fix applied
- **2026-03-07 14:12** - API fixes committed
- **2026-03-07 14:30** - All read tools passing tests
- **2026-03-07 14:43** - Jira integration planning complete

**Total Development Time:** ~1 hour
**Lines of Code:** ~2,000 (including tests and docs)

### Test Statistics

- **Test Files:** 3
- **Test Functions:** 15+
- **API Calls Tested:** 20+
- **Live Incidents Analyzed:** 10
- **Success Rate:** 100% (read-only tools)

---

## 🎯 Next Actions

### Immediate (Today)

- ✅ Complete read-only tool testing
- ✅ Document Jira integration plan
- ✅ Commit all changes to git
- ⏳ **Next:** Test PagerDuty MCP tools from Claude Desktop/Code

### Short-Term (This Week)

- [ ] Manual Jira ticket creation from PagerDuty data (1-2 examples)
- [ ] Build `create_jira_from_incident()` helper function
- [ ] Test write operations in non-production environment
- [ ] Document team usage patterns

### Medium-Term (Next 2 Weeks)

- [ ] Implement PagerDuty → Jira automation (semi-automated)
- [ ] Test with 10+ real incidents
- [ ] Gather team feedback
- [ ] Refine field mapping based on usage

### Long-Term (Next Month)

- [ ] Full automation (webhook-triggered)
- [ ] Status synchronization (PagerDuty → Jira)
- [ ] Analytics dashboard integration
- [ ] Team training and rollout

---

## 📚 Related Repositories

| Repository | Status | Purpose |
|------------|--------|---------|
| `jira-mcp-server` | ✅ Production | Jira integration (12 tools) |
| `slack-mcp-setup` | ⏳ PIA Review | Slack alert monitoring |
| `lumino-mcp-server` | ✅ Production | Kubernetes/Tekton monitoring (37 tools) |

---

## 📞 Support

**Developer:** Miklos Greczi (your-email@example.com)
**Team:** Platform SRE
**Documentation:** See README.md and PAGERDUTY_TO_JIRA_INTEGRATION.md
**Issues:** Use git repository issue tracker (when public)

---

**Last Commit:** `0f90e25` - docs: Add PagerDuty to Jira integration planning documentation
**Branch:** `main`
**Git Status:** Clean working tree
