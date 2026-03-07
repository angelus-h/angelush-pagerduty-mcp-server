# PagerDuty → Jira Integráció - Elméleti Lépések

**Készítette:** 2026-03-07
**Cél:** Megérteni, hogyan hozhatunk létre automatikusan Jira ticketet PagerDuty incidensből

---

## 📋 1. ALAPÖTLET

### Mi a cél?

```
PagerDuty Incident (triggered/acknowledged)
           ↓
    [Adat gyűjtés]
           ↓
    [Formázás/Mapping]
           ↓
    Jira Ticket (létrehozva)
```

**Egyszerűen:** Amikor PagerDuty-ban történik valami (incident), automatikusan készüljön Jira ticket, hogy a csapat dolgozhasson rajta.

---

## 🔄 2. MUNKAFOLYAMAT TÍPUSOK

### Option A: Manuális (Kipróbáláshoz)

```
1. User látja a PagerDuty incident-et
2. User kéri Claude-ot: "Create Jira ticket for incident INCIDENT_ID_EXAMPLE"
3. Claude:
   a) Lekéri PagerDuty adatokat (get_incident)
   b) Formázza a Jira description-t
   c) Létrehozza a Jira ticket-et (create_issue)
4. User megkapja a Jira ticket linket
```

**Előnyök:**
- ✅ Egyszerű, biztonságos
- ✅ User kontrollálja, melyik incident kap ticket-et
- ✅ Nincs automatizmus (nem kell webhook)

**Hátrányok:**
- ❌ Minden incidenshez külön kell kérni
- ❌ Nem skálázható

---

### Option B: Semi-Automated (MCP Tool)

```
1. User kéri: "Create Jira from PagerDuty INCIDENT_ID_EXAMPLE"
2. Új MCP tool fut: create_jira_from_pagerduty()
3. Ez a tool:
   a) get_incident(incident_id)
   b) get_incident_alerts(incident_id)
   c) get_incident_timeline(incident_id)
   d) format_jira_description(collected_data)
   e) jira.create_issue(formatted_data)
4. Return: Jira ticket key (pl. KFLUXINFRA-1234)
```

**Előnyök:**
- ✅ Egy parancs
- ✅ Konzisztens formázás
- ✅ User még mindig kontrollálja

**Hátrányok:**
- ❌ Még mindig manuális trigger

---

### Option C: Full Automation (Webhook)

```
1. PagerDuty webhook →  HTTP endpoint
2. Endpoint:
   a) Validálja a webhook signature-t
   b) Szűri az incidenseket (csak high urgency?)
   c) create_jira_from_pagerduty(incident_id)
3. Jira ticket automatikusan létrejön
```

**Előnyök:**
- ✅ Teljesen automatikus
- ✅ Skálázható
- ✅ Nincs manuális munka

**Hátrányok:**
- ❌ Komplexebb (webhook infrastruktúra)
- ❌ Több zaj (túl sok ticket?)
- ❌ Nehezebb debuggolni

---

## 🔧 3. TECHNIKAI LÉPÉSEK (Option B - Semi-Automated)

### Lépés 1: Adat Gyűjtés PagerDuty-ból

**MCP Tool Calls:**

```python
# 1.1 Alapadatok lekérése
incident = await get_incident("INCIDENT_ID_EXAMPLE")

# Visszaadja:
{
  "id": "INCIDENT_ID_EXAMPLE",
  "incident_number": 2914366,
  "title": "ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)",
  "description": "ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)",
  "status": "resolved",
  "urgency": "high",
  "service": {
    "summary": "osdstage-maupadhytuned.mztv.s1.devshift.org-hive-cluster",
    "id": "PN85OTV"
  },
  "teams": [
    {"summary": "Platform SRE - Non-actionable"}
  ],
  "html_url": "https://your-company.pagerduty.com/incidents/INCIDENT_ID_EXAMPLE",
  "created_at": "2026-02-07T12:44:03Z",
  ...
}
```

```python
# 1.2 Alert részletek lekérése
alerts = await get_incident_alerts("INCIDENT_ID_EXAMPLE")

# Visszaadja:
[
  {
    "summary": "ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)",
    "severity": "critical",
    "status": "resolved",
    "body": {
      "cef_details": {
        "client": "Alertmanager",
        "client_url": "https://console-openshift-console.apps...",
        "details": { ... }
      }
    }
  }
]
```

```python
# 1.3 Timeline lekérése (opcionális)
timeline = await get_incident_timeline("INCIDENT_ID_EXAMPLE")

# Visszaadja:
[
  {
    "type": "resolve_log_entry",
    "created_at": "2026-02-07T12:54:04Z",
    "summary": "Resolved through the API.",
    "agent": {"summary": "V4 Alertmanager"}
  },
  ...
]
```

---

### Lépés 2: Jira Mezők Összeállítása

**Mapping Table:**

| Jira Mező | PagerDuty Forrás | Transzformáció |
|-----------|------------------|----------------|
| **summary** | `incident.title` | Prefix: "[PagerDuty] " |
| **description** | Kompozit (lásd alább) | ADF formátum |
| **priority** | `incident.urgency` | high → High, low → Normal |
| **labels** | Kompozit | ["pagerduty", "incident-{id}", "urgency-{urgency}"] |
| **components** | `incident.service.summary` | Service név → Component név mapping |
| **assignee** | `incident.assignments[0]` | Email mapping (opcionális) |

---

### Lépés 3: Jira Description Formázása (ADF)

**Atlassian Document Format (ADF) JSON:**

```python
def format_jira_description(incident, alerts, timeline):
    """Format PagerDuty data into Jira ADF description."""

    # ADF structure
    description = {
        "version": 1,
        "type": "doc",
        "content": [
            # Header
            {
                "type": "heading",
                "attrs": {"level": 2},
                "content": [{"type": "text", "text": "🚨 PagerDuty Incident Details"}]
            },

            # Basic Info
            {
                "type": "paragraph",
                "content": [
                    {"type": "text", "text": "Incident ID: ", "marks": [{"type": "strong"}]},
                    {"type": "text", "text": incident['id']}
                ]
            },
            {
                "type": "paragraph",
                "content": [
                    {"type": "text", "text": "Incident Number: ", "marks": [{"type": "strong"}]},
                    {"type": "text", "text": f"#{incident['incident_number']}"}
                ]
            },
            {
                "type": "paragraph",
                "content": [
                    {"type": "text", "text": "Status: ", "marks": [{"type": "strong"}]},
                    {"type": "text", "text": incident['status']}
                ]
            },
            {
                "type": "paragraph",
                "content": [
                    {"type": "text", "text": "Urgency: ", "marks": [{"type": "strong"}]},
                    {"type": "text", "text": incident['urgency']}
                ]
            },

            # Service Info
            {
                "type": "heading",
                "attrs": {"level": 3},
                "content": [{"type": "text", "text": "Service Information"}]
            },
            {
                "type": "paragraph",
                "content": [
                    {"type": "text", "text": "Service: ", "marks": [{"type": "strong"}]},
                    {"type": "text", "text": incident['service']['summary']}
                ]
            },

            # Links
            {
                "type": "heading",
                "attrs": {"level": 3},
                "content": [{"type": "text", "text": "Links"}]
            },
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": "PagerDuty Incident",
                        "marks": [
                            {
                                "type": "link",
                                "attrs": {"href": incident['html_url']}
                            }
                        ]
                    }
                ]
            },

            # Alert Details (if available)
            {
                "type": "heading",
                "attrs": {"level": 3},
                "content": [{"type": "text", "text": "Alert Details"}]
            },
            {
                "type": "codeBlock",
                "attrs": {"language": "json"},
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(alerts[0] if alerts else {}, indent=2)
                    }
                ]
            },

            # Footer
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": f"This ticket was automatically created from PagerDuty incident {incident['id']}",
                        "marks": [{"type": "em"}]
                    }
                ]
            }
        ]
    }

    return description
```

---

### Lépés 4: Jira Ticket Létrehozása

**Jira MCP Tool Call:**

```python
# Jira create_issue hívás
jira_ticket = await jira.create_issue(
    project="KFLUXINFRA",  # vagy dinamikusan választva
    summary=f"[PagerDuty] {incident['title']}",
    description=format_jira_description(incident, alerts, timeline),
    issuetype="Task",  # vagy "Bug" ha kritikus
    priority={
        "name": "High" if incident['urgency'] == 'high' else "Normal"
    },
    labels=[
        "pagerduty",
        f"incident-{incident['id']}",
        f"urgency-{incident['urgency']}",
        f"service-{incident['service']['id']}"
    ]
)

# Visszaadja:
{
  "key": "KFLUXINFRA-1234",
  "self": "https://your-jira-instance.com/rest/api/2/issue/123456",
  "fields": { ... }
}
```

---

## 🔀 4. DÖNTÉSI PONTOK

### Döntés 1: Melyik Incidensek Kapnak Jira Ticketet?

**Opciók:**

**A) Minden triggered incident**
```python
if incident['status'] == 'triggered':
    create_jira_ticket()
```
- ❌ Túl sok ticket (sok false positive)

**B) Csak high urgency**
```python
if incident['urgency'] == 'high' and incident['status'] == 'triggered':
    create_jira_ticket()
```
- ✅ Kevesebb zaj
- ⚠️  Lehet, hogy low urgency is fontos

**C) Service/Team alapján szűrés**
```python
if incident['service']['summary'] in MONITORED_SERVICES:
    if incident['teams'][0]['summary'] not in EXCLUDED_TEAMS:
        create_jira_ticket()
```
- ✅ Precíz kontroll
- ❌ Konfigurálni kell a service listát

**Javaslat:** Kezdjük **manuálissal**, majd **high urgency + service filter**.

---

### Döntés 2: Melyik Jira Projectbe Menjen?

**Opciók:**

**A) Fix project (KFLUXINFRA)**
```python
project = "KFLUXINFRA"
```
- ✅ Egyszerű
- ❌ Nem skálázható több csapatnak

**B) Service → Project mapping**
```python
SERVICE_TO_PROJECT = {
    "osdstage-maupadhytuned": "KFLUXINFRA",
    "konflux-production": "KONFLUX",
    "default": "KFLUXINFRA"
}

service_name = incident['service']['summary']
project = SERVICE_TO_PROJECT.get(service_name, SERVICE_TO_PROJECT['default'])
```
- ✅ Rugalmas
- ⚠️  Konfigurálni kell

**C) Team → Project mapping**
```python
TEAM_TO_PROJECT = {
    "Platform SRE": "KFLUXINFRA",
    "Application SRE": "APPSRE",
    "default": "KFLUXINFRA"
}

team_name = incident['teams'][0]['summary']
project = TEAM_TO_PROJECT.get(team_name, TEAM_TO_PROJECT['default'])
```
- ✅ Team-based ownership
- ⚠️  Mi van, ha több team?

**Javaslat:** Kezdjük **fix projecttel**, később **service mapping**.

---

### Döntés 3: Assignment Kezelés

**Kihívás:** PagerDuty user email ≠ Jira username

**Opciók:**

**A) Unassigned (legegyszerűbb)**
```python
# Ne állítsunk be assignee-t
assignee = None
```
- ✅ Működik mindig
- ❌ Csapatnak ki kell választani

**B) Email → Jira username mapping**
```python
EMAIL_TO_JIRA = {
    "your-email@example.com": "mgreczi",
    "john.doe@your-company.com": "jdoe",
    # ...
}

pd_email = incident['assignments'][0]['assignee']['email']
jira_username = EMAIL_TO_JIRA.get(pd_email)

if jira_username:
    assignee = {"name": jira_username}
```
- ✅ Auto-assign működik
- ❌ Karbantartani kell a mapping táblát

**C) Default assignee (team lead)**
```python
DEFAULT_ASSIGNEES = {
    "Platform SRE": "mgreczi",
    "Application SRE": "team-lead-2"
}

team = incident['teams'][0]['summary']
assignee = {"name": DEFAULT_ASSIGNEES.get(team, "mgreczi")}
```
- ✅ Mindig van felelős
- ⚠️  Lehet, hogy nem a megfelelő személy

**Javaslat:** Kezdjük **unassigned**-del, később **default assignee**.

---

### Döntés 4: Status Szinkronizáció

**Kérdés:** PagerDuty status változás → Jira status változás?

**Forgatókönyv:**
```
1. PagerDuty incident: triggered → Jira: To Do
2. PagerDuty: acknowledged → Jira: In Progress?
3. PagerDuty: resolved → Jira: Done?
```

**Opciók:**

**A) Egyszeri létrehozás, no sync**
- ✅ Egyszerű
- ❌ Jira és PagerDuty eltérhet

**B) One-way sync (PagerDuty → Jira)**
```python
# Webhook on PagerDuty status change
if pagerduty_status == 'resolved':
    jira.transition_issue(ticket_key, transition='Done')
```
- ✅ Jira tükrözi a PagerDuty-t
- ❌ Komplexebb

**C) Two-way sync (mindkét irány)**
- ❌ Túl komplex, conflict potential

**Javaslat:** Kezdjük **egyszeri létrehozással**, no sync.

---

## 🧪 5. PÉLDA IMPLEMENTÁCIÓ (Pseudo-code)

```python
@mcp.tool()
async def create_jira_from_pagerduty(
    incident_id: str,
    jira_project: str = "KFLUXINFRA",
    include_alerts: bool = True,
    include_timeline: bool = False
) -> Dict[str, Any]:
    """
    Create Jira ticket from PagerDuty incident.

    Args:
        incident_id: PagerDuty incident ID (e.g., INCIDENT_ID_EXAMPLE)
        jira_project: Jira project key (default: KFLUXINFRA)
        include_alerts: Include alert details in description
        include_timeline: Include incident timeline in description

    Returns:
        Dict with keys:
            - jira_key: Created Jira ticket key
            - jira_url: Jira ticket URL
            - pagerduty_url: Original PagerDuty incident URL
    """
    try:
        # Step 1: Gather PagerDuty data
        logger.info(f"Fetching PagerDuty incident: {incident_id}")
        incident = await pd_client.get_incident(incident_id)

        alerts = []
        if include_alerts:
            alerts = await pd_client.get_incident_alerts(incident_id)

        timeline = []
        if include_timeline:
            timeline = await pd_client.get_incident_log_entries(incident_id)

        # Step 2: Format Jira fields
        summary = f"[PagerDuty] {incident['title']}"

        description = format_jira_description_adf(
            incident=incident,
            alerts=alerts,
            timeline=timeline
        )

        priority_name = "High" if incident['urgency'] == 'high' else "Normal"

        labels = [
            "pagerduty",
            f"incident-{incident_id}",
            f"urgency-{incident['urgency']}"
        ]

        # Step 3: Create Jira ticket
        logger.info(f"Creating Jira ticket in project: {jira_project}")

        jira_result = await jira_client.create_issue(
            project=jira_project,
            summary=summary,
            description=description,
            issuetype="Task",
            priority={"name": priority_name},
            labels=labels
        )

        # Step 4: Return result
        return {
            "status": "success",
            "jira_key": jira_result['key'],
            "jira_url": f"https://your-jira-instance.com/browse/{jira_result['key']}",
            "pagerduty_incident_id": incident_id,
            "pagerduty_url": incident['html_url'],
            "summary": summary,
            "priority": priority_name
        }

    except Exception as e:
        logger.error(f"Error creating Jira from PagerDuty: {str(e)}")
        return {"error": str(e)}
```

---

## 📊 6. TESZTELÉSI TERV

### Fázis 1: Manuális Teszt (1-2 ticket)

```bash
# Claude-ban:
> Create Jira ticket from PagerDuty incident INCIDENT_ID_EXAMPLE in project KFLUXINFRA

# Ellenőrzés:
1. Jira ticket létrejött?
2. Summary helyes?
3. Description formázás olvasható?
4. Priority mapping helyes?
5. Labels megfelelőek?
6. PagerDuty link működik?
```

### Fázis 2: Batch Teszt (5-10 ticket)

```python
# Különböző incidensek:
- High urgency + triggered
- Low urgency + resolved
- Multiple alerts
- No alerts
- Different services
- Different teams
```

### Fázis 3: Production Rollout

```
1. Dokumentáció készítés
2. Team training
3. Monitor first 20 tickets
4. Gather feedback
5. Iterate on mapping
```

---

## ✅ 7. ÖSSZEFOGLALÁS

### Egyszerű Válasz (TL;DR):

**Hogyan integrálnánk a Jira-t?**

1. **Lekérjük** a PagerDuty incident adatait (MCP toolok)
2. **Átmappeljük** a mezőket (urgency → priority, stb.)
3. **Formázzuk** a Jira description-t (ADF formátum)
4. **Létrehozzuk** a Jira ticket-et (Jira MCP create_issue)
5. **Visszaadjuk** a Jira ticket linket

**Első lépés:**
Manuális teszt - Claude-nak mondjuk: "Create Jira ticket for PagerDuty INCIDENT_ID_EXAMPLE"

**Második lépés:**
MCP tool - `create_jira_from_pagerduty(incident_id)` egy parancs

**Harmadik lépés (opcionális):**
Webhook - teljesen automatikus

---

## 🚀 8. KÖVETKEZŐ LÉPÉSEK

1. **Most:** Megértettük az elméletet ✅
2. **Következő:** Kipróbáljuk manuálisan (1 Jira ticket létrehozás)
3. **Azután:** Implementáljuk a `create_jira_from_pagerduty()` toolt
4. **Végül:** Production használat, feedback, iteráció

---

**Kérdések?** Bármelyik lépésről szeretnél mélyebbre menni?
