"""Export All Vector Academy Sequence Inbound Responses to Google Docs & Local Word (.docx) File.

Matches the exact visual layout & typography of the user's RingAssist Outreach Responses template:
  - H1 Title: Vector Academy — Sports Academies & Clubs Outreach Responses
  - Header Metadata Block (Last Updated, Sending Mailbox, Campaign Subject/Sequences, Master Lead Sheet hyperlink)
  - Horizontal Divider
  - H2 Executive Summary (Sport Vertical breakdown with inline code counts & italicized company/responder rollups)
  - Chronological H2 Sections (`NEWEST INBOUND REPLIES` & `EARLIER INBOUND REPLIES`)
  - Numbered H3 Entries (`1..14`) with 5 metadata bullets (`Responder`, `Email`, `Category`, `Received`, `Gmail Thread`)
    and shaded grey left-bordered blockquote boxes holding the 100% verbatim email text of every single reply.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from composio_sync.workspace_manager import call_composio_mcp
from config.settings import CACHE_DIR, VERIFIED_BATCHES_DIR

MASTER_SHEET_URL = "https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit"
DOC_TITLE = "Vector Academy — Sports Academies & Clubs Outreach Responses"

NEWEST_REPLIES = [
    {
        "num": 1,
        "org": "House of Racquet London",
        "tag": "CLUB AUTO-ACKNOWLEDGEMENT & PLAYTOMIC MIGRATION NOTE",
        "person": "Team House of Racquet",
        "role": "Clubhouse Operations at House of Racquet, London N7",
        "email": "clubhouse@houseofracquet.com",
        "category": "Padel & Racquet Clubs (Sequence 1)",
        "received": "December 1, 2026 at 11:18 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a23169b9b82e2a3",
        "action_note": "Confirmed enquiry received by club team; auto-note reveals they are actively migrating bookings from Padel Mates to Playtomic this week.",
        "quote": (
            "Dear Guest,\n\n"
            "Thank you for your email. Our small but mighty team will come back to you as soon as they can - and in the interim, you may find our general FAQs helpful.\n"
            "We look forward to seeing you at the club soon!\n"
            "Warmly,\n"
            "Team House of Racquet\n\n"
            "___________________________________\n"
            "If you're getting in touch about our recent move to Playtomic, you may find the following information helpful. Please note for all bookings up to 8th December inclusive, nothing changes and all bookings can be made on Padel Mates.\n\n"
            "How do I download Playtomic?\n"
            "It's free to download on iPhone and Android:\n"
            "Click here to download on the App Store\n"
            "Click here to download on Google Play\n\n"
            "Still having trouble with account creation? Email the Playtomic team at hello@playtomic.io.\n\n"
            "I want to make a booking before 9 December. Where do I do this? For all bookings up to 8th December inclusive, book on Padel Mates as usual. For bookings on or after the 9th December, you'll be able to book these on Playtomic from 2nd December, within the usual 7-day advance booking window.\n\n"
            "How far in advance can I book? Our normal 7-day advance booking window will stay exactly the same within Playtomic, with availability shown on a rolling 7-day advance basis, hour by hour.\n\n"
            "How do I find you in the app? Search for House of Racquet and tap the heart to add us as a favourite. That way we're one tap away when bookings open up for members from 7am on November 25th, and for everyone else from 2nd December.\n\n"
            "--\n"
            "Many thanks,\n"
            "Team House of Racquet\n"
            "House of Racquet, 22-23 Tileyard Road, N7 9AH\n"
            "www.houseofracquet.com"
        ),
    },
    {
        "num": 2,
        "org": "Ōmokoroa Football Club",
        "tag": "HUMAN REPLY — HAPPY WITH CURRENT PROVIDER",
        "person": "Dayna Baker",
        "role": "Club Operations & Development Manager at Ōmokoroa Football Club",
        "email": "operations@omokoroafc.co.nz",
        "category": "Football Academies & Clubs (Sequence 2 · Step 2 Pricing)",
        "received": "December 1, 2026 at 05:21 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a228afb2920744b",
        "action_note": "Replied directly to Step 2 ($300/mo or $2,000/yr pricing email). Marked finished_replied in Apollo Sequence 2.",
        "quote": (
            "Thanks for getting in touch.\n\n"
            "We are happy with our current system providers and aren't looking to change.\n\n"
            "Dayna Baker\n"
            "Club Operations & Development Manager\n"
            "Ōmokoroa Football Club\n\n"
            "*Please note my hours are part time and I may not be able to respond immediately.*\n"
            "022 403 8462 | operations@omokoroafc.co.nz | omokoroafc.co.nz | Western Ave, Ōmokoroa"
        ),
    },
    {
        "num": 3,
        "org": "FC Pittsburgh Soccer Club",
        "tag": "HUMAN REPLY — NOT INTERESTED",
        "person": "Chris Karwoski",
        "role": "Chief Operating Officer & Director of Soccer Operations at FC Pittsburgh Soccer Club",
        "email": "ckarwoski@fcpsoccer.com",
        "category": "Football Academies & Clubs (Sequence 2 · Step 1)",
        "received": "November 28, 2026 at 01:54 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a21f5d924676ca6",
        "action_note": "Marked finished_replied in Apollo Sequence 2 so no further follow-ups are sent.",
        "quote": (
            "I'm not interested.\n"
            "Chris Karwoski\n"
            "FC Pittsburgh Soccer Club\n"
            "Chief Operating Officer\n"
            "Director of Soccer Operations\n"
            "cell 412-925-5951\n"
            "I am on LinkdIn\n"
            "I am on WhatsApp"
        ),
    },
    {
        "num": 4,
        "org": "CH4 Soccer Academy",
        "tag": "REQUEST RECEIVED — TICKET #437909",
        "person": "Andres / Sports Administrator",
        "role": "Sports Administrator Desk at CH4 Soccer Academy",
        "email": "ch4socceracademy@sportsoffice365.com",
        "category": "Football Academies & Clubs (Sequence 2)",
        "received": "November 27, 2026 at 23:25 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a21f5468d825606",
        "action_note": "Ticket #437909 logged with CH4 Soccer Academy administration desk for review.",
        "quote": (
            "---------------------------------------------------------------\n"
            "Thank you for contacting CH4 Soccer Academy! We are looking into your request and will respond shortly.\n\n"
            "To add additional comments, reply to this email.\n\n"
            "Check out our website at: https://www.ch4socceracademy.com/\n"
            "Follow us on Facebook: https://www.facebook.com/ch4socceracademy\n"
            "Instagram: https://www.instagram.com/ch4socceracademy/\n\n"
            "Your ticket number is (437909)\n"
            "--------------------------------\n"
            "This email is a service from Sports Administrator. [ZLMDGJ-YNMW1]"
        ),
    },
    {
        "num": 5,
        "org": "The Pollen Club Padel — Manchester",
        "tag": "EMAIL REDIRECT TO NEW TEAM INBOX",
        "person": "The Pollen Club / Treehouse Hotel Team",
        "role": "Guest Services & Padel Enquiries at Treehouse Hotel Manchester",
        "email": "hello@thepollenclubpadel.com -> MANTHMC-Guestservices@Treehousehotels.com",
        "category": "Padel & Racquet Clubs (Sequence 2)",
        "received": "November 27, 2026 at 22:23 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a21f1ba9067e732",
        "action_note": "Updated Apollo contact 6b031207a3ac53000c36d575 to MANTHMC-Guestservices@Treehousehotels.com.",
        "quote": (
            "Hi there,\n\n"
            "thank you for contacting The Pollen Club at The Treehouse Hotel, Manchester.\n\n"
            "Please note, we have moved our communications to a new email address.\n\n"
            "Please contact the Treehouse team on MANTHMC-Guestservices@Treehousehotels.com for all Pollen Club enquiries.\n\n"
            "thank you!"
        ),
    },
    {
        "num": 6,
        "org": "Randburg Football Club",
        "tag": "TICKET RECEIVED — 24H BUSINESS SLA",
        "person": "INQAKU | Mysafa Support Team",
        "role": "Club Support & Administration Desk for Randburg Football Club",
        "email": "support@inqaku.com",
        "category": "Football Academies & Clubs (Sequence 1)",
        "received": "November 27, 2026 at 06:23 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a21bacbda7bb5de",
        "action_note": "Ticket opened with Randburg FC / INQAKU support desk.",
        "quote": (
            "Dear Sales Vector,\n\n"
            "Thank you for reaching out to us! We've received your message and will get back to you within the next 24 hours during business hours. Our offices are closed during public holidays.\n\n"
            "Your patience is appreciated.\n\n"
            "Yours in sport,\n"
            "The INQAKU | Mysafa Support Team"
        ),
    },
    {
        "num": 7,
        "org": "Umina United Eagles Soccer Club",
        "tag": "OUT OF OFFICE + VP REFERRAL",
        "person": "Kristy Lowe",
        "role": "Club Secretary at Umina United Eagles SC (Refers VP Michael Murphy)",
        "email": "secretary@uminaeagles.com.au (Refers vicepresident@uminaeagles.com.au)",
        "category": "Football Academies & Clubs (Sequence 2)",
        "received": "November 27, 2026 at 01:32 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a21aa1ce58b4a77",
        "action_note": "Provided direct referral to Vice President Michael Murphy (vicepresident@uminaeagles.com.au) while Secretary recovers from surgery.",
        "quote": (
            "Hi,\n\n"
            "Thank you for your email.\n\n"
            "I am currently recovering from surgery and will have limited capacity to respond to emails during this time. As a result, responses may be delayed until late November or early December.\n\n"
            "If your enquiry is urgent, or time sensitive and cannot wait, please contact Michael Murphy, Vice President, at vicepresident@uminaeagles.com.au.\n\n"
            "Otherwise, thank you for your patience and understanding, and I will do my best to respond as soon as I am able.\n\n"
            "Kind regards,\n"
            "Kristy Lowe\n"
            "Secretary\n"
            "Umina United Eagles Soccer Club"
        ),
    },
]

EARLIER_REPLIES = [
    {
        "num": 8,
        "org": "Manly Warringah Football Association / Manly United FC",
        "tag": "EMAIL REDIRECT TO MANLY UNITED FC ADMIN",
        "person": "MWFA Communications",
        "role": "Communications Desk (Redirects to Manly United FC Administration)",
        "email": "communications@mwfa.com.au -> admin@manlyunitedfc.com.au",
        "category": "Football Academies & Clubs (Sequence 2)",
        "received": "November 23, 2026 at 23:00 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a20aa3e27f41d20",
        "action_note": "Updated Apollo contact 6b02f5bbc36b6a001c358781 to admin@manlyunitedfc.com.au.",
        "quote": (
            "Hi,\n\n"
            "This email is not being monitored at this current stage.\n\n"
            "Please send all MWFA communications enquiries to compliance@mwfa.com.au.\n\n"
            "For all Manly United FC communications enquiries, please send to our administration - admin@manlyunitedfc.com.au.\n\n"
            "Alternatively, please email admin@mwfa.com.au.\n\n"
            "Thank you!"
        ),
    },
    {
        "num": 9,
        "org": "Pāpāmoa Football Club",
        "tag": "AUTO-ACKNOWLEDGEMENT + DIRECT REFERRAL TO SIMON",
        "person": "Pāpāmoa FC Team",
        "role": "Club Administration at Pāpāmoa FC (Refers Simon)",
        "email": "hello@papamoafootballclub.co.nz (Refers simon@papamoafootbalclub.co.nz)",
        "category": "Football Academies & Clubs (Sequence 2)",
        "received": "November 23, 2026 at 22:07 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a20a73b1fc95ac6",
        "action_note": "Confirmed office hours (Mon–Thu 9:00 AM–5:30 PM) and provided direct contact Simon (simon@papamoafootbalclub.co.nz).",
        "quote": (
            "Thank you for contacting Pāpāmoa FC.\n\n"
            "This is an automated response to let you know we have received your message.\n\n"
            "In the period from 1 November to 31 January we are available Monday to Thursday from 9.00AM TO 5.30PM.\n"
            "Any emails received outside that period will be answered on the following Monday.\n\n"
            "Most of the information regarding football is on our website www.papamoafc.co.nz\n"
            "Information regarding our Term 4 summer programmes can be found here:\n"
            "Skills Hub - CLOSED for Registrations\n"
            "5 A Side - CLOSED for Registrations\n"
            "Piwakawaka - CLOSED for Registrations\n"
            "School Holiday Programme (December): https://www.papamoafc.co.nz/holiday-programme-december\n"
            "School Holiday Programme (January): https://www.papamoafc.co.nz/holiday-programme-1\n"
            "Development Football 11-13 - Head to www.fctm.co.nz\n\n"
            "If you cannot find the answer to your question on the website, please forward your inquiry directly to Simon via email simon@papamoafootbalclub.co.nz Monday to Thursday.\n\n"
            "Best regards,\n"
            "Pāpāmoa FC Team\n"
            "Gordon Spratt Reserve, Papamoa 3118"
        ),
    },
    {
        "num": 10,
        "org": "Queensland Soccer Academy",
        "tag": "AUTO-ACKNOWLEDGEMENT — 24H RESPONSE SLA",
        "person": "Queensland Soccer Academy Coaching Desk",
        "role": "Academy Administration at Queensland Soccer Academy",
        "email": "coach@queenslandsocceracademy.com",
        "category": "Football Academies & Clubs (Sequence 1)",
        "received": "November 23, 2026 at 21:05 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a20a3ad066d9546",
        "action_note": "Commercial private football academy; confirmed email is their preferred contact channel with a 24h weekday SLA.",
        "quote": (
            "Thank you for your enquiry!\n\n"
            "We are experiencing a high number of messages at this time. We aim to get back to you within 24hrs, during normal weekday working hours. Please note email is the preferred contact method. Phone line is monitored during session times for urgent enquiries only.\n\n"
            "Thank you for your support,\n"
            "Queensland Soccer Academy"
        ),
    },
    {
        "num": 11,
        "org": "Tauranga City AFC",
        "tag": "QUERY RECEIVED — VOLUNTEER TREASURER AUTO-REPLY",
        "person": "TCAFC Treasurer",
        "role": "Club Treasurer at Tauranga City AFC",
        "email": "treasurer@tcafc.co.nz",
        "category": "Football Academies & Clubs (Sequence 1)",
        "received": "November 23, 2026 at 00:41 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a205d9c3f6708bb",
        "action_note": "Volunteer community club paused in Apollo via prioritize_commercial_academies.py.",
        "quote": (
            "Kia ora,\n\n"
            "We are volunteers so there might be a delay responding.\n\n"
            "Statements and overdue notices are sent automatically by our billing system. Sometimes, payments received haven't been reconciled against your account, and you will therefore still receive a notice of unpaid fees.\n\n"
            "Some tips for common questions are below. If this doesn't solve your query, please reply and we will try to get back to you soon.\n\n"
            "Overdue Fees: Details of fees can be found by checking your account www.tcafc.co.nz\n"
            "Refunds: https://forms.gle/P3WQV8QXX1EnYiHK6\n"
            "Payment Plans / Hardship Applications: forms.gle/HjGX9ABpUyUtnSZe6"
        ),
    },
    {
        "num": 12,
        "org": "Ranui Swanson Football Club",
        "tag": "VOLUNTEER CLUB AUTO-ACKNOWLEDGEMENT",
        "person": "Lisa James",
        "role": "Club Secretary at Ranui Swanson Football Club",
        "email": "secretary@ranuiswansonfc.co.nz",
        "category": "Football Academies & Clubs (Sequence 1)",
        "received": "November 23, 2026 at 00:30 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a205d002b5938df",
        "action_note": "Volunteer community club paused in Apollo via prioritize_commercial_academies.py.",
        "quote": (
            "Thank you for reaching out to us.\n\n"
            "Ranui Swanson FC is run by a dedicated team of volunteers, most of which also have full time jobs. Your email is important to us, we will respond as soon as we can."
        ),
    },
    {
        "num": 13,
        "org": "Dunedin City Royals AFC",
        "tag": "HUMAN REPLY — UNSUBSCRIBE",
        "person": "Matthew Bray",
        "role": "Club Contact at Dunedin City Royals AFC",
        "email": "mattbray@dcrfc.nz",
        "category": "Football Academies & Clubs (Sequence 2)",
        "received": "November 23, 2026 at 00:18 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a20582263707553",
        "action_note": "Immediately marked unsubscribed in Apollo Sequence 2 (contact 6b02f5c7c36b6a001c358caf).",
        "quote": "Unsubscribe.",
    },
    {
        "num": 14,
        "org": "Lakes Squash Rotorua",
        "tag": "HUMAN SECRETARY REPLY — DEMO VIDEOS SENT IN-THREAD",
        "person": "Wai Kameta",
        "role": "Club Secretary at Lakes Squash Rotorua",
        "email": "secretary@lakessquashrotorua.org",
        "category": "Padel & Racquet Clubs (Sequence 1)",
        "received": "November 22, 2026 at 21:20 UTC",
        "thread_url": "https://mail.google.com/mail/u/0/#inbox/1a205222bed69b5d",
        "action_note": "Sent direct in-thread reply (msgId: 1a208c6550c7f15d) to Wai Kameta on Nov 23 with the Vector Academy Demo Videos Google Drive Folder (https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link) + $300/mo or $2,000/yr pricing.",
        "quote": (
            "Nāku noa, nā\n\n"
            "Wai Kameta\n"
            "Club Secretary\n"
            "Lakes Squash Rotorua\n"
            "secretary@lakessquashrotorua.org"
        ),
    },
]


def _format_entry_md(entry: dict) -> str:
    quoted = "\n".join(f"> {ln}" if ln else ">" for ln in entry["quote"].split("\n"))
    return (
        f"### {entry['num']}. {entry['org']} ({entry['tag']}) — {entry['person']} ({entry['role'].split(' at ')[0]})\n\n"
        f"- **Responder:** **{entry['person']}** (`{entry['role']}`)\n"
        f"- **Email:** `{entry['email']}`\n"
        f"- **Category:** `{entry['category']}`\n"
        f"- **Received:** `{entry['received']}`\n"
        f"- **Action / Status:** {entry['action_note']}\n"
        f"- **Gmail Thread:** {entry['thread_url']}\n\n"
        f"{quoted}\n"
    )


def build_markdown_chunks() -> list[str]:
    header_and_summary = (
        f"# {DOC_TITLE}\n\n"
        f"**Last Updated:** December 1, 2026  \n"
        f"**Sending Mailbox:** `sales@sportsvector.co`  \n"
        f"**Campaign Sequences:** `Seq 1: Brand New Sports Academies (Cold 6-Step)` & `Seq 2: Contacted 1x Follow-Up & Demo Video Offer (6-Step)`  \n"
        f"**Master Lead Sheet (Sport & Sequence Tabs):** [Vector Academy — Master Outreach & Deduplicated Leads (Google Sheet)]({MASTER_SHEET_URL})\n\n"
        f"---\n\n"
        f"## Executive Summary\n\n"
        f"- **Total Verified Leads Contacted:** `246` unique academies delivered (`1,322` verified leads enrolled across 3 core sport verticals):\n"
        f"  1. `Football Academies & Clubs` (`1,141` verified leads) — **11 Inbound Messages across 11 Organizations** *(Ōmokoroa Football Club [1 — Dayna Baker], FC Pittsburgh Soccer Club [1 — Chris Karwoski], CH4 Soccer Academy [1 — Andres / Ticket #437909], Randburg Football Club [1 — INQAKU Support], Umina United Eagles SC [1 — Kristy Lowe, refers VP Michael Murphy], Manly Warringah FA / Manly United FC [1 — Redirect to admin@manlyunitedfc.com.au], Pāpāmoa FC [1 — Refers Simon], Queensland Soccer Academy [1], Tauranga City AFC [1 — Treasurer], Ranui Swanson FC [1 — Lisa James], Dunedin City Royals AFC [1 — Matthew Bray])*\n"
        f"  2. `Padel & Racquet Clubs` (`117` verified leads) — **3 Inbound Messages across 3 Organizations** *(House of Racquet London [1 — Team House of Racquet / Playtomic migration note], The Pollen Club Padel Manchester [1 — Redirect to MANTHMC-Guestservices@Treehousehotels.com], Lakes Squash Rotorua [1 — Wai Kameta, Club Secretary — Demo Videos Google Drive Folder sent in-thread])*\n"
        f"  3. `Cricket Academies & Boards` (`64` verified leads) — **0 replies** so far *(newly prioritized at the front of the 90/day commercial queue)*\n"
        f"- **Total Inbound Messages Received: 14 Inbound Messages across 14 Organizations** *(4 Direct Human Replies, 3 Email / Executive Redirects, 1 Out-of-Office w/ VP Referral, and 6 Club / Helpdesk Auto-Acknowledgements)*\n\n"
        f"---\n\n"
        f"## NEWEST INBOUND REPLIES (Nov 27 – Dec 1, 2026)\n\n"
    )

    chunk1 = header_and_summary + "\n".join(_format_entry_md(e) for e in NEWEST_REPLIES[:4])
    chunk2 = "\n".join(_format_entry_md(e) for e in NEWEST_REPLIES[4:]) + "\n---\n\n## EARLIER INBOUND REPLIES (Nov 22 – Nov 23, 2026)\n\n" + "\n".join(_format_entry_md(e) for e in EARLIER_REPLIES[:3])
    chunk3 = "\n".join(_format_entry_md(e) for e in EARLIER_REPLIES[3:])
    return [chunk1, chunk2, chunk3]


def _add_hyperlink(paragraph, text: str, url: str):
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    c = OxmlElement("w:color")
    c.set(qn("w:val"), "1155CC")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "21")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Arial")
    rFonts.set(qn("w:hAnsi"), "Arial")
    rPr.extend([rFonts, c, u, sz])
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _add_code_run(paragraph, text: str, size_pt: float = 9.5):
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(size_pt)
    run.font.color.rgb = RGBColor(0x20, 0x21, 0x24)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F3F4"/>')
    run._r.get_or_add_rPr().append(shd)
    return run


def _add_hr(doc: Document):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(10)
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def _add_quote_box(doc: Document, quote_text: str):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.autofit = True
    cell = tbl.cell(0, 0)
    tcPr = cell._tc.get_or_add_tcPr()
    tcShd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="18" w:space="0" w:color="CCCCCC"/>'
        f'<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="140" w:type="dxa"/><w:bottom w:w="140" w:type="dxa"/>'
        f'<w:left w:w="200" w:type="dxa"/><w:right w:w="160" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.extend([tcShd, tcBorders, tcMar])
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(quote_text)
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)


def build_local_docx(docx_path: Path):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Arial"
    style_normal.font.size = Pt(10.5)

    # H1 Title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(10)
    r_t = p_title.add_run(DOC_TITLE)
    r_t.bold = True
    r_t.font.name = "Arial"
    r_t.font.size = Pt(21)
    r_t.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    # Metadata Lines
    meta_items = [
        ("Last Updated: ", "December 1, 2026", False),
        ("Sending Mailbox: ", "sales@sportsvector.co", True),
        ("Campaign Sequences: ", "Seq 1: Brand New Sports Academies (Cold 6-Step) & Seq 2: Contacted 1x Follow-Up (6-Step)", True),
    ]
    for lbl, val, is_code in meta_items:
        pm = doc.add_paragraph()
        pm.paragraph_format.space_before = Pt(1)
        pm.paragraph_format.space_after = Pt(2)
        rl = pm.add_run(lbl)
        rl.bold = True
        rl.font.name = "Arial"
        rl.font.size = Pt(10.5)
        if is_code:
            _add_code_run(pm, val, 9.5)
        else:
            rv = pm.add_run(val)
            rv.font.name = "Arial"
            rv.font.size = Pt(10.5)

    pm_link = doc.add_paragraph()
    pm_link.paragraph_format.space_before = Pt(1)
    pm_link.paragraph_format.space_after = Pt(6)
    rl_sheet = pm_link.add_run("Master Lead Sheet (Sport & Sequence Tabs): ")
    rl_sheet.bold = True
    rl_sheet.font.name = "Arial"
    rl_sheet.font.size = Pt(10.5)
    _add_hyperlink(pm_link, "Vector Academy — Master Outreach & Deduplicated Leads (Google Sheet)", MASTER_SHEET_URL)

    _add_hr(doc)

    # H2 Executive Summary
    p_exec = doc.add_paragraph()
    p_exec.paragraph_format.space_before = Pt(6)
    p_exec.paragraph_format.space_after = Pt(8)
    r_ex = p_exec.add_run("Executive Summary")
    r_ex.bold = True
    r_ex.font.name = "Arial"
    r_ex.font.size = Pt(15.5)

    b1 = doc.add_paragraph(style="List Bullet")
    b1.paragraph_format.space_after = Pt(4)
    rb1 = b1.add_run("Total Verified Leads Contacted: ")
    rb1.bold = True
    _add_code_run(b1, "246", 9.5)
    b1.add_run(" unique academies delivered (")
    _add_code_run(b1, "1,322", 9.5)
    b1.add_run(" verified across 3 core sport verticals):")

    sub_cats = [
        (
            "1. ",
            "Football Academies & Clubs",
            "1,141",
            " — 11 Inbound Messages across 11 Organizations\n",
            "(Ōmokoroa Football Club [1 — Dayna Baker], FC Pittsburgh Soccer Club [1 — Chris Karwoski], CH4 Soccer Academy [1 — Andres / Ticket #437909], Randburg Football Club [1 — INQAKU Support], Umina United Eagles SC [1 — Kristy Lowe, refers VP Michael Murphy], Manly Warringah FA / Manly United FC [1 — Redirect to admin@manlyunitedfc.com.au], Pāpāmoa FC [1 — Refers Simon], Queensland Soccer Academy [1], Tauranga City AFC [1], Ranui Swanson FC [1 — Lisa James], Dunedin City Royals AFC [1 — Matthew Bray])",
        ),
        (
            "2. ",
            "Padel & Racquet Clubs",
            "117",
            " — 3 Inbound Messages across 3 Organizations\n",
            "(House of Racquet London [1 — Team House of Racquet / Playtomic migration note], The Pollen Club Padel Manchester [1 — Redirect to MANTHMC-Guestservices@Treehousehotels.com], Lakes Squash Rotorua [1 — Wai Kameta, Club Secretary — Demo Videos Google Drive Folder sent in-thread])",
        ),
        (
            "3. ",
            "Cricket Academies & Boards",
            "64",
            " — 0 replies so far ",
            "(newly prioritized at the front of the 90/day commercial queue)",
        ),
    ]
    for prefix, cat_name, cnt, bold_tail, ital_list in sub_cats:
        ps = doc.add_paragraph()
        ps.paragraph_format.left_indent = Inches(0.55)
        ps.paragraph_format.space_after = Pt(4)
        ps.add_run(prefix)
        _add_code_run(ps, cat_name, 9.5)
        ps.add_run(" (")
        _add_code_run(ps, cnt, 9.5)
        ps.add_run(" leads)")
        rbt = ps.add_run(bold_tail)
        rbt.bold = True
        rit = ps.add_run(ital_list)
        rit.italic = True

    b2 = doc.add_paragraph(style="List Bullet")
    b2.paragraph_format.space_before = Pt(4)
    b2.paragraph_format.space_after = Pt(6)
    rb2 = b2.add_run("Total Inbound Messages Received: 14 Inbound Messages across 14 Organizations")
    rb2.bold = True

    _add_hr(doc)

    for section_heading, entries in (
        ("NEWEST INBOUND REPLIES (Nov 27 – Dec 1, 2026)", NEWEST_REPLIES),
        ("EARLIER INBOUND REPLIES (Nov 22 – Nov 23, 2026)", EARLIER_REPLIES),
    ):
        ph = doc.add_paragraph()
        ph.paragraph_format.space_before = Pt(10)
        ph.paragraph_format.space_after = Pt(8)
        rh = ph.add_run(section_heading)
        rh.bold = True
        rh.font.name = "Arial"
        rh.font.size = Pt(15)

        for e in entries:
            p3 = doc.add_paragraph()
            p3.paragraph_format.space_before = Pt(8)
            p3.paragraph_format.space_after = Pt(4)
            r3 = p3.add_run(f"{e['num']}. {e['org']} ({e['tag']}) — {e['person']} ({e['role'].split(' at ')[0]})")
            r3.bold = True
            r3.font.name = "Arial"
            r3.font.size = Pt(12.5)
            r3.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

            bullets = [
                ("Responder: ", e["person"], f" ({e['role']})", "responder"),
                ("Email: ", e["email"], "", "code"),
                ("Category: ", e["category"], "", "code"),
                ("Received: ", e["received"], "", "code"),
                ("Action / Status: ", e["action_note"], "", "plain"),
                ("Gmail Thread: ", e["thread_url"], "", "link"),
            ]
            for bl_lbl, bl_val, bl_extra, mode in bullets:
                pb = doc.add_paragraph(style="List Bullet")
                pb.paragraph_format.space_before = Pt(1)
                pb.paragraph_format.space_after = Pt(1.5)
                rlb = pb.add_run(bl_lbl)
                rlb.bold = True
                rlb.font.size = Pt(10)
                if mode == "responder":
                    rp = pb.add_run(bl_val)
                    rp.bold = True
                    rp.font.size = Pt(10)
                    pb.add_run(" (")
                    _add_code_run(pb, e["role"], 9)
                    pb.add_run(")")
                elif mode == "code":
                    _add_code_run(pb, bl_val, 9.5)
                elif mode == "link":
                    _add_hyperlink(pb, bl_val, bl_val)
                else:
                    rpl = pb.add_run(bl_val)
                    rpl.font.size = Pt(10)

            _add_quote_box(doc, e["quote"])

    doc.save(docx_path)


def create_live_google_doc(chunks: list[str]) -> dict:
    # Step 1: Create Google Doc with chunk 1
    r1 = call_composio_mcp(
        "COMPOSIO_MULTI_EXECUTE_TOOL",
        {
            "tools": [
                {
                    "tool_slug": "GOOGLEDOCS_CREATE_DOCUMENT_MARKDOWN",
                    "arguments": {
                        "title": DOC_TITLE,
                        "markdown_text": chunks[0],
                    },
                }
            ],
            "sync_response_to_workbench": False,
        },
    )
    res0 = ((r1.get("data") or {}).get("results") or [{}])[0].get("response") or {}
    d0 = res0.get("data") or res0.get("data_preview") or {}
    doc_id = (
        d0.get("documentId")
        or d0.get("document_id")
        or d0.get("id")
        or (d0.get("document") or {}).get("documentId")
    )
    if not doc_id:
        raise RuntimeError(f"Failed to get documentId from GOOGLEDOCS_CREATE_DOCUMENT_MARKDOWN: {json.dumps(r1)[:600]}")

    # Step 2: Append chunks 2 & 3 sequentially
    for c_idx, md_chunk in enumerate(chunks[1:], 2):
        call_composio_mcp(
            "COMPOSIO_MULTI_EXECUTE_TOOL",
            {
                "tools": [
                    {
                        "tool_slug": "GOOGLEDOCS_UPDATE_DOCUMENT_SECTION_MARKDOWN",
                        "arguments": {
                            "document_id": doc_id,
                            "markdown_text": "\n\n" + md_chunk,
                        },
                    }
                ],
                "sync_response_to_workbench": False,
            },
        )

    doc_url = f"https://docs.google.com/document/d/{doc_id}/edit"
    return {"document_id": doc_id, "document_url": doc_url}


def main():
    chunks = build_markdown_chunks()
    md_path = VERIFIED_BATCHES_DIR / "Vector_Academy_Outreach_Responses.md"
    md_path.write_text("\n\n".join(chunks), encoding="utf-8")

    docx_path = VERIFIED_BATCHES_DIR / "Vector_Academy_Outreach_Responses.docx"
    build_local_docx(docx_path)

    gdoc_info = create_live_google_doc(chunks)
    out = {
        "google_doc_title": DOC_TITLE,
        **gdoc_info,
        "local_docx_path": str(docx_path),
        "local_markdown_path": str(md_path),
        "total_responses_logged": len(NEWEST_REPLIES) + len(EARLIER_REPLIES),
    }
    (CACHE_DIR / "outreach_responses_doc_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
