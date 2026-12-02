# Registry: Calendly Booking Links & Product CTAs (`registries/calendly-and-links.md`)

> **Canonical Links & Calendly Registry:** Tracks all Calendly scheduling links, Google Calendar integrations, and Vector Academy product URLs embedded inside Apollo sequence steps and prospect replies.

---

## 1. Official Vector Academy & Sports Vector Product URLs

| Link Alias | Destination Name | Canonical URL | When to Use |
| :--- | :--- | :--- | :--- |
| `vector_academy_home` | Vector Academy Main Platform & Product Tour | `https://academy.sportsvector.co/` | Primary product link in all Vector Academy sequence steps (`$300/month` or `$2,000/year`) |
| `vector_academy_demo_videos_drive` | **Vector Academy Demo Videos (Google Drive Folder)** | `https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link` | **Primary Interested-Reply Asset (`ADR-008`):** Sent immediately whenever a lead replies *"Yes"* / *"Send demo video"* to Sequence 1 or Sequence 2 |
| `vector_academy_subsidy` | Vector Academy Subsidy Program | `https://academy.sportsvector.co/subsidy-program` | High-converting pricing & subsidy hook in Seq 1 Step 3 and Seq 2 Step 2 |
| `vector_academy_features` | Vector Academy 3 Pillars (Communication, Finance, General Management) | `https://academy.sportsvector.co/#features` | Feature deep-dive link for Operations/Academy Directors |
| `sports_vector_parent` | Sports Vector (Parent AI Sports Intelligence Company) | `https://sportsvector.co/` | Parent company credibility reference in signature or authority steps |
| `crictier_platform` | Crictier (Cricket Strategy & Analytics Suite) | `https://crictier.com/` | Ecosystem cross-reference when emailing elite Cricket Academies |
| `padel_connect` | Padel Connect (Padel Tracking & Analytics) | `https://padelconnect.sportsvector.co/` | Ecosystem cross-reference when emailing Padel Academies & Clubs |
| `vector_vision` | Vector Vision (AI Technique & Movement Analysis) | `https://vision.sportsvector.co/` | Ecosystem cross-reference for coaching technique breakdown |

---

## 2. Registered Calendly Booking Links (`calendly`)

| Calendly Alias | Event Type / Rep | Booking URL | Composio Calendly `account_id` | Target Audience / Region | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `primary_demo_link` | Vector Academy — 15-Min Product Tour & Subsidy Review | *Sync via Composio Calendly (`workspace_manager.py --status`) or paste link* | *Pending Composio Calendly OAuth* | All Sports Academy Owners & Directors (MENA & Global) | `Pending Calendly OAuth` |
| `regional_rep_demo` | Secondary / Regional Rep Calendly Link | *Add secondary Calendly link here* | *Pending* | Secondary Mailbox / Region | `Slot Ready` |

---

## 3. How to Connect & Sync Calendly via Composio MCP

```powershell
python pipelines/composio_sync/workspace_manager.py --connect calendly googlecalendar
```
Once connected, the agent automatically pulls active scheduling URLs (`scheduling_url`) from the Calendly account and populates the table above.
