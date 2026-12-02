# Registry: Sender Mailboxes (`registries/mailboxes.md`)

> **Canonical Mailbox Registry:** Tracks every email account used for Vector Academy outreach, reply monitoring, and operations across **Apollo MCP** and **Composio Gmail MCP** (`${VECTOR_ACADEMY_COMPOSIO_KEY}`).
> **Rule:** Never guess or fabricate an Apollo `email_account_id` or Composio `account_id`. Always populate/verify IDs using `apollo_email_accounts_index` and `python pipelines/composio_sync/workspace_manager.py --status`.

---

## 1. Active & Planned Mailboxes

| Mailbox Alias | Email Address | Owner / Sender Name | Apollo `email_account_id` | Composio Gmail `account_id` | Daily Send Cap | Bounce Rate (Target `<2%`) | Assigned Sequences / Verticals | Status |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `primary_vector` | `sales@sportsvector.co` | Sales Vector (`user_id: 6b0175cdab5430002048013e` / `team_id: 6b0175ccab5430002047ffed`) | **`6b0175ccab5430002047ffec`** (`ca_ituR79yS29D9` via Composio Apollo + `vector-academy-mcp_apollo-vector-academy`) | `gmail_urson-deride` (**ACTIVE**) | **`90 / day`** (`12/hr`, `300s` spacing; `55/day` Seq 1 + `55/day` Seq 2) | `4.5%` *(Deliverability `88/100`)* | **Exclusive Sender (`ADR-008` / `ADR-009`):** Sequence 1 (`6b02f52f9d50b10018d555e1`) & Sequence 2 (`6b02f52e67a65f000c264494`) across Football, Padel & Cricket | **ACTIVE & EXCLUSIVE SENDER (Apollo + Composio Connected)** |

---

## 2. How to Connect & Register a New Mailbox

1. **In Apollo:** Connect the mailbox under Apollo Settings > Mailboxes, then run the `apollo_email_accounts_index` MCP tool and paste the returned `id` into the **Apollo `email_account_id`** column above.
2. **In Composio (Repo-Scoped Key `${VECTOR_ACADEMY_COMPOSIO_KEY}`):**
   ```powershell
   python pipelines/composio_sync/workspace_manager.py --connect gmail --alias primary_vector
   ```
   Complete the OAuth link in your browser, then run `python pipelines/composio_sync/workspace_manager.py --status` and record the `account_id` in the **Composio Gmail `account_id`** column above.
