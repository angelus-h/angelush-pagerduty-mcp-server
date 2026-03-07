# PagerDuty Navigációs és Koncepcionális Útmutató

**Készítette:** 2026-03-07
**Célközönség:** Akik most ismerkednek a PagerDuty-val
**Red Hat PagerDuty:** https://your-company.pagerduty.com

---

## 📚 Tartalomjegyzék

1. [Mi az a PagerDuty?](#1-mi-az-a-pagerduty)
2. [Alapfogalmak](#2-alapfogalmak)
3. [PagerDuty UI Felépítése](#3-pagerduty-ui-felépítése)
4. [Navigáció - Hol Mit Találsz?](#4-navigáció---hol-mit-találsz)
5. [Incident Életciklus](#5-incident-életciklus)
6. [Incident Részletek Oldal](#6-incident-részletek-oldal)
7. [Szűrés és Keresés](#7-szűrés-és-keresés)
8. [On-Call Schedules](#8-on-call-schedules)
9. [Gyakorlati Példák](#9-gyakorlati-példák)
10. [Gyakori Kérdések](#10-gyakori-kérdések)

---

## 1. MI AZ A PAGERDUTY?

### Röviden
PagerDuty = **Incident Management Platform**

**Célja:** Amikor valami elromlik (monitoring alert), a megfelelő emberek értesítést kapnak, és kezelni tudják a problémát.

### Workflow
```
Monitoring Rendszer (Prometheus, AlertManager, SignalFx)
           ↓
      [ALERT]
           ↓
    PagerDuty Incident létrejön
           ↓
    Értesítés → On-call Engineer
           ↓
    Engineer: Acknowledge → Megoldja → Resolve
```

---

## 2. ALAPFOGALMAK

### 🚨 Incident (Incidens)
**Mi ez?** Egy probléma/riasztás, amit kezelni kell.

**Példa:**
- "ClusterMonitoringErrorBudgetBurnSRE CRITICAL"
- "KubeAPIServerRestartingFrequently"
- "CPUThrottlingHigh"

**Státuszok:**
- **Triggered** 🔴 - Új, még senki nem foglalkozik vele
- **Acknowledged** 🟡 - Valaki dolgozik rajta
- **Resolved** 🟢 - Megoldva, lezárva

---

### 📢 Alert (Riasztás)
**Mi ez?** A monitoring rendszer által küldött nyers adat.

**Kapcsolat:**
- **1 Incident** tartalmazhat **több Alert-et**
- PagerDuty automatikusan csoportosítja a hasonló alert-eket

**Példa:**
```
Incident: "KubeAPIServerRestartingFrequently"
  ├─ Alert 1: KubeAPIServer crashed at 13:20
  ├─ Alert 2: KubeAPIServer crashed at 13:22
  └─ Alert 3: KubeAPIServer crashed at 13:25
```

---

### 🔧 Service (Szolgáltatás)
**Mi ez?** Egy rendszer/komponens, amit monitorozol.

**Példák (Red Hat):**
- "osd-hypershift-silent-default"
- "Service Lifecycle Soaking"
- "ACS Cloud Service Stage & Integration"

**Gondolkodj így:**
- Service = Egy cluster, egy alkalmazás, egy komponens
- Minden Incident egy Service-hez tartozik

---

### 📊 Escalation Policy (Eszkalációs Szabály)
**Mi ez?** Ha senki nem reagál az incident-re, ki kapja meg legközelebb?

**Példa Escalation Policy:**
```
Level 1: Engineer A (azonnali értesítés)
  ↓ (5 perc múlva, ha nincs válasz)
Level 2: Engineer B
  ↓ (10 perc múlva)
Level 3: Team Lead
```

---

### 👷 On-Call (Ügyeletes)
**Mi ez?** Aki most "szolgálatban van" és értesítést kap, ha incident történik.

**On-call Schedule:**
```
Hétfő 9:00 - Kedd 9:00: John Doe
Kedd 9:00 - Szerda 9:00: Jane Smith
```

**On-call engineer kap:**
- Email értesítést
- SMS-t
- Push notification-t (PagerDuty app)
- Telefon hívást (ha nem válaszol)

---

### ⚡ Urgency (Sürgősség)
**Típusok:**
- **High** 🔴 - Kritikus probléma, azonnali intézkedés kell
- **Low** 🟡 - Fontos, de nem azonnali

**Hatás:**
- High urgency → Agresszívebb értesítések (SMS, telefon hívás)
- Low urgency → Email, push notification

---

## 3. PAGERDUTY UI FELÉPÍTÉSE

### Főmenü (Bal oldali navigáció)

```
┌─────────────────────────────────────┐
│ 🏠 Home                             │ ← Dashboard
│ 📋 Incidents                        │ ← Összes incident
│ 🔔 Alerts                           │ ← Nyers alert-ek
│ 👷 On-Call                          │ ← Ki van ügyeletes?
│ 🔧 Services                         │ ← Service-ek listája
│ 📊 Analytics & Reports              │ ← Statisztikák
│ ⚙️  Configuration                   │ ← Beállítások
└─────────────────────────────────────┘
```

---

## 4. NAVIGÁCIÓ - HOL MIT TALÁLSZ?

### 📋 Incidents Oldal (Legfontosabb!)

**URL:** https://your-company.pagerduty.com/incidents

**Mit látsz itt?**
- Összes incident (triggered, acknowledged, resolved)
- Szűrési lehetőségek
- Keresés

**Nézet:**
```
┌──────────────────────────────────────────────────────────────┐
│ Incidents                                   [+ New Incident] │
│                                                               │
│ Filters: [All] [Triggered] [Acknowledged] [Resolved]        │
│ Service: [All Services ▼]  Urgency: [All ▼]                 │
│                                                               │
│ ┌────────────────────────────────────────────────────────┐  │
│ │ 🔴 #2914366 - ClusterMonitoringErrorBudgetBurnSRE    │  │
│ │    High | osdstage-maupadhytuned | 2h ago            │  │
│ │    Status: Resolved                                   │  │
│ └────────────────────────────────────────────────────────┘  │
│                                                               │
│ ┌────────────────────────────────────────────────────────┐  │
│ │ 🟡 #2914367 - KubeAPIServerRestartingFrequently      │  │
│ │    High | osd-hypershift-silent | 1h ago             │  │
│ │    Assigned to: John Doe                              │  │
│ └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

**Hogyan használd?**
1. **Triggered tab** - Nézd meg, milyen új problemák vannak
2. **Acknowledged tab** - Min dolgozik valaki
3. **Kattints egy incident-re** → Részletek

---

### 🔍 Incident Részletek Oldal

**Amikor rákattintasz egy incident-re:**

**URL példa:** https://your-company.pagerduty.com/incidents/INCIDENT_ID_EXAMPLE

**Mit látsz?**

```
┌─────────────────────────────────────────────────────────────┐
│ #2914366 - ClusterMonitoringErrorBudgetBurnSRE CRITICAL    │
│ Status: Resolved | Urgency: High                            │
│                                                              │
│ [Acknowledge] [Reassign] [Resolve] [Snooze]                │
│                                                              │
│ ┌─────────────┬─────────────────────────────────────────┐  │
│ │  Details    │  Alerts  │  Timeline  │  Notes  │ ...   │  │
│ ├─────────────┴─────────────────────────────────────────┤  │
│ │                                                         │  │
│ │ 📊 Service: osdstage-maupadhytuned.mztv.s1...          │  │
│ │ 👷 Assigned to: Unassigned                             │  │
│ │ 🏢 Team: Platform SRE - Non-actionable                 │  │
│ │ ⏰ Created: 2026-02-07 12:44:03 UTC                    │  │
│ │ ✅ Resolved: 2026-02-07 12:54:04 UTC (10 min)         │  │
│ │                                                         │  │
│ │ 📝 Description:                                        │  │
│ │ ClusterMonitoringErrorBudgetBurnSRE CRITICAL (1)      │  │
│ │                                                         │  │
│ │ 🔗 Links:                                              │  │
│ │ - Alertmanager: https://console-openshift...          │  │
│ │                                                         │  │
│ └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. INCIDENT ÉLETCIKLUS

### Hogyan halad egy incident?

```
1. TRIGGERED (Új)
   ↓
   [Valaki rákattint "Acknowledge" gombra]
   ↓
2. ACKNOWLEDGED (Dolgozunk rajta)
   ↓
   [Probléma megoldva, "Resolve" gomb]
   ↓
3. RESOLVED (Kész)
```

### Műveletek

#### 🟢 Acknowledge (Elismerés)
**Mit jelent?** "Látom, dolgozom rajta"

**Hogyan?**
1. Nyisd meg az incident-et
2. Kattints **[Acknowledge]** gombra
3. (Opcionális) Írj jegyzetet: "Investigating cluster logs..."

**Hatás:**
- Incident státusz: Triggered → Acknowledged
- Értesítések leállnak (nem eszkalálódik tovább)
- Látszódik, hogy foglalkozol vele

---

#### ✅ Resolve (Megoldás)
**Mit jelent?** "Probléma megoldva, lezárom"

**Hogyan?**
1. Nyisd meg az incident-et
2. Kattints **[Resolve]** gombra
3. (Opcionális) Írj resolution note-ot: "Fixed by restarting pod XYZ"

**Hatás:**
- Incident státusz: Acknowledged/Triggered → Resolved
- Incident archiválódik (de kereshető marad)

---

#### 📝 Add Note (Jegyzet hozzáadás)
**Mit jelent?** Információ hozzáadása az incident-hez

**Példák mire használd:**
- "Checked logs, found error: XYZ"
- "Escalated to networking team"
- "Temporary workaround applied"
- "Root cause: Disk full on node-123"

**Hogyan?**
1. Incident részletek oldal → **Notes** tab
2. Írj jegyzetet
3. **[Add Note]**

---

#### 🔁 Reassign (Átadás másnak)
**Mit jelent?** "Ez nem az én felelősségem, másnak adom"

**Hogyan?**
1. **[Reassign]** gomb
2. Válassz személyt vagy escalation policy-t
3. Érkezik értesítés az új felelősnek

---

#### 😴 Snooze (Szundi)
**Mit jelent?** "Foglalkozom vele később (X perc múlva emlékeztess)"

**Hogyan?**
1. **[Snooze]** gomb
2. Válassz időtartamot (15 min, 30 min, 1 óra)
3. Incident "elalszik" → Újra triggeredlik X perc múlva

---

## 6. INCIDENT RÉSZLETEK OLDAL

### Tab-ok (Fülek)

#### 📄 Details
**Mit látsz?**
- Incident alapadatok
- Service, Team, Urgency
- Created/Resolved timestamps
- Description
- Linkek (Alertmanager, Grafana, stb.)

---

#### 🚨 Alerts
**Mit látsz?**
- Összes alert, ami ezt az incident-et kiváltotta
- Alert severity (critical, warning, info)
- Alert body (monitoring rendszer nyers adat)

**Példa:**
```
Alert #1:
  Summary: ClusterMonitoringErrorBudgetBurnSRE
  Severity: critical
  Status: resolved
  Created: 2026-02-07 12:44:03

  Body:
  {
    "client": "Alertmanager",
    "client_url": "https://console-openshift-console.apps...",
    "details": {
      "alertname": "ClusterMonitoringErrorBudgetBurnSRE",
      "severity": "critical",
      ...
    }
  }
```

**Mire használd?**
- Részletes monitoring adatok
- Link a monitoring dashboardokra
- Alert history (hányszor triggeredlett)

---

#### ⏱️ Timeline
**Mit látsz?**
- Incident történet időrendben
- Ki mit csinált, mikor

**Példa:**
```
⏱️ 12:54:04 - Resolved through the API (V4 Alertmanager)
⏱️ 12:44:16 - Escalated to Silent Test
⏱️ 12:44:15 - Note added: "Investigating cluster health"
⏱️ 12:44:03 - Incident triggered
```

**Mire használd?**
- Audit trail (ki mit csinált)
- Probléma diagnosztizálása
- Post-mortem jegyzőkönyv

---

#### 📝 Notes
**Mit látsz?**
- Összes jegyzet az incident-hez
- Ki írta, mikor

**Mire használd?**
- Kollaboráció (több ember dolgozik rajta)
- Dokumentálás (mi történt, mit próbáltunk)
- Későbbi elemzés (post-mortem)

---

#### 📎 Related Incidents
**Mit látsz?**
- Hasonló/kapcsolódó incident-ek
- PagerDuty automatikusan sugározza

**Mire használd?**
- Pattern detection (ugyanaz a probléma többször?)
- Kapcsolódó issue-k (cascade failure)

---

## 7. SZŰRÉS ÉS KERESÉS

### Incidents oldal szűrői

#### Status Filter
```
[All] [Triggered] [Acknowledged] [Resolved]
```
**Használat:**
- **Triggered** - Mi vár rám most?
- **Acknowledged** - Min dolgozik valaki?
- **Resolved** - Mi oldódott meg ma?

---

#### Service Filter
```
Service: [All Services ▼]
  ├─ osd-hypershift-silent-default
  ├─ Service Lifecycle Soaking
  └─ ACS Cloud Service Stage & Integration
```
**Használat:**
- Csak egy service incident-jeit lásd
- Példa: "Csak a konflux-production incident-ek"

---

#### Urgency Filter
```
Urgency: [All ▼] [High] [Low]
```
**Használat:**
- **High** - Kritikus problémák
- **Low** - Információs alert-ek

---

#### Team Filter
```
Team: [All Teams ▼]
  ├─ Platform SRE
  ├─ Platform SRE - Non-actionable
  └─ Application SRE
```
**Használat:**
- Csak a saját csapatod incident-jei

---

#### Date Range
```
Created: [Last 24 hours ▼]
  ├─ Last 24 hours
  ├─ Last 7 days
  ├─ Last 30 days
  └─ Custom range
```

---

### Keresés (Search Box)

**Keresési mezők:**
```
🔍 Search incidents...
```

**Mit tudsz keresni?**
- Incident ID: `INCIDENT_ID_EXAMPLE`
- Incident Number: `#2914366`
- Kulcsszó: `KubeAPIServer`
- Service név: `hypershift`

**Példák:**
```
"KubeAPIServer"           → Minden incident, amiben ez a szó szerepel
"#2914366"                → Konkrét incident szám alapján
"osd-hypershift"          → Service neve alapján
"status:triggered"        → Keresési filter (advanced)
```

---

## 8. ON-CALL SCHEDULES

### On-Call Oldal

**URL:** https://your-company.pagerduty.com/oncall

**Mit látsz?**
```
┌────────────────────────────────────────────────────────┐
│ Current On-Call                                        │
│                                                         │
│ 🔔 [DIS DNS] Global Policy                            │
│    └─ Level 2: Tommy Williams                         │
│                                                         │
│ 🔔 [LP-SRE] Red Hat OpenShift Data Science            │
│    └─ Level 1: Silent Test                            │
│                                                         │
│ 🔔 [Platform SRE] OpenShift Escalation Policy         │
│    └─ Level 1: Andrew Pantuso                         │
│    └─ Level 2: Miklos Greczi                          │
└────────────────────────────────────────────────────────┘
```

**Mire használd?**
- Ki van most ügyeletes?
- Kit kell eszkalálni, ha probléma van?
- Mikor van a következő on-call váltás?

---

### My On-Call Schedule

**Személyes ügyelet:**
```
User Icon (jobb felső sarok) → My Profile → On-Call Schedule
```

**Mit látsz?**
```
Your On-Call Schedule:
  📅 Tue Mar 11, 9:00 AM - Wed Mar 12, 9:00 AM (Platform SRE)
  📅 Tue Mar 18, 9:00 AM - Wed Mar 19, 9:00 AM (Platform SRE)
```

---

## 9. GYAKORLATI PÉLDÁK

### Példa 1: "Van egy új triggered incident, mit csináljak?"

**Lépések:**
1. **Menj az Incidents oldalra** → https://your-company.pagerduty.com/incidents
2. **Kattints a Triggered tab-ra**
3. **Válassz egy incident-et** → Kattints rá
4. **Incident részletek oldal megnyílik**
5. **Nézd meg:**
   - Title - Mi a probléma?
   - Service - Melyik komponens?
   - Alerts tab - Részletes monitoring adat
   - Timeline - Mi történt eddig?
6. **Acknowledge-old az incident-et** (ha te foglalkozol vele)
   - [Acknowledge] gomb → "I'm working on it"
7. **Add Note** - Írd le, mit találtál
   - "Checking cluster logs..."
8. **Megoldás után: Resolve**
   - [Resolve] gomb → "Fixed by restarting pod xyz"

---

### Példa 2: "Keresek egy múltbeli incident-et"

**Lépések:**
1. **Incidents oldal** → https://your-company.pagerduty.com/incidents
2. **Date Range:** Last 7 days (vagy Custom)
3. **Status:** All vagy Resolved
4. **Search box:** Írj kulcsszót
   - Példa: "KubeAPIServer"
5. **Kattints az incident-re** → Nézd meg a Timeline-t és Notes-ot

---

### Példa 3: "Ki van most on-call?"

**Lépések:**
1. **On-Call oldal** → https://your-company.pagerduty.com/oncall
2. **Nézd meg a listát** → Ki van szolgálatban most
3. **Keress egy konkrét service-re** (Filter by Escalation Policy)

---

### Példa 4: "Ugyanaz a probléma többször is előfordult, keresem a pattern-t"

**Lépések:**
1. **Incidents oldal**
2. **Search:** A probléma kulcsszava (pl. "KubeAPIServerRestartingFrequently")
3. **Date Range:** Last 30 days
4. **Nézd meg a találatokat** → Hányszor történt? Milyen időközönként?
5. **Analytics & Reports** → Incident Frequency by Service (statisztika)

---

## 10. GYAKORI KÉRDÉSEK

### Q: Mi a különbség Incident és Alert között?
**A:**
- **Alert** = Nyers riasztás a monitoring rendszerből
- **Incident** = PagerDuty "ügy", ami tartalmazhat több alert-et

Analógia: Incident = Jira ticket, Alert = Email-ek arról a problémáról

---

### Q: Hogyan tudom, hogy melyik incident fontos?
**A:** Nézd a **Urgency** mezőt:
- **High** = Azonnali intézkedés kell
- **Low** = Fontos, de nem sürgős

Valamint a **Service** - ha kritikus service-ben van (pl. production), akkor fontosabb.

---

### Q: Mi történik, ha nem acknowledge-olok egy triggered incident-et?
**A:**
- PagerDuty eszkalál → A következő on-call ember kap értesítést (Escalation Policy szerint)
- Folyamatosan értesít (email, SMS, telefon hívás)

---

### Q: Hogyan látom, hogy egy incident-tel ki foglalkozik?
**A:**
- Incident részletek oldal → **Assigned to** mező
- Ha "Unassigned" → Senki
- Ha látod valakinek a nevét → Ő foglalkozik vele

---

### Q: Hogyan tudom, hogy egy incident tényleg megoldódott?
**A:**
- Status: **Resolved**
- Timeline-ban látszik: "Resolved through the API" vagy "Resolved by [user]"
- Resolved timestamp látható

---

### Q: Mi van, ha véletlenül resolve-olok egy incident-et?
**A:**
- Meg tudod nyitni újra!
- Incident részletek oldal → **More actions** → **Re-open incident**

---

### Q: Hogyan nézem meg egy service összes incident-jét?
**A:**
- **Services** oldal → Válassz egy service-t → **Incidents** tab
- Vagy: **Incidents** oldal → Service filter

---

### Q: Hogyan tudom, hogy milyen monitoring link van az incident-hez?
**A:**
- Incident részletek → **Alerts** tab
- Alert body-ban van a `client_url` (pl. Alertmanager, Grafana)

---

### Q: Lehet automatikusan Jira ticketet csinálni PagerDuty incident-ből?
**A:**
- **Igen!** Ezt készítjük most :)
- Manuálisan: Claude parancs
- Semi-auto: MCP tool
- Full auto: Webhook

---

## 📚 ÖSSZEFOGLALÁS - Gyors Útmutató

### Ha új vagy PagerDuty-ban:

**1. Napi rutin:**
```
1. Nyisd meg: https://your-company.pagerduty.com/incidents
2. Nézd meg a Triggered tab-ot → Van új incident?
3. Ha igen:
   - Kattints rá → Részletek
   - Acknowledge (ha te foglalkozol vele)
   - Nézd meg az Alerts tab-ot (monitoring adat)
   - Megoldás után: Resolve + Note
```

**2. Keresés:**
```
Search box → Írj kulcsszót vagy incident ID-t
Filters → Status, Service, Urgency, Date Range
```

**3. On-Call Check:**
```
On-Call oldal → Ki van most szolgálatban?
```

**4. Incident Részletek:**
```
Details tab → Alapadatok
Alerts tab → Monitoring adat
Timeline tab → Mi történt eddig
Notes tab → Dokumentáció
```

---

**Kérdésed van?** Bármelyik részhez kérhetsz részletesebb magyarázatot! 😊
