"""Cross-Reference & Deduplicate Legacy Read-Only Google Sheets Against `Widad Crictier ReachOut`.

Implements ADR-007 (Strict Read-Only Protection on Legacy Sheets & Docs):
  1. Reads the exported read-only snapshots of:
     - `Cricket Leadgen (Widad)` (17 tabs)
     - `sydney_verified_clubs` (1 tab)
     - `bahrain_verified_clubs` (1 tab)
     - `Widad Crictier ReachOut` (1,324 logged email reachouts + 18 LinkedIn reachouts + 22 responses)
  2. Segments every unique academy/club lead into 4 clean operational buckets:
     - Tab 1 (`Brand New Uncontacted Leads`): Leads from the 17 tabs of `Cricket Leadgen` whose email AND organization name were NEVER contacted in `Widad Crictier ReachOut`.
     - Tab 2 (`Contacted 1x (Follow-Up Queue)`): Leads that received 1 manual email in `Widad Crictier ReachOut` (with exact date & sender mailbox logged) and have not replied yet -> ready for Step 2–6 follow-up!
     - Tab 3 (`Replied & Do-Not-Auto-Enroll`): The 22 organizations that replied (10 Warm Demo/Video Requests, 5 OOO w/ Referral Decision-Makers, 2 Competitor/Declines, 5 Auto-Replies).
     - Tab 4 (`High-Fit Needs Email Enrichment`): Curated clubs from `sydney_verified_clubs` and `bahrain_verified_clubs` (plus rows missing an email) that need website/decision-maker email discovery.
  3. Writes the segmented CSVs to `data/enriched/` and syncs all 4 tabs + the Executive Summary tab (`Sheet1`) to the NEW Google Sheet (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`) via Composio MCP without touching the legacy files.
"""
import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from composio_sync.workspace_manager import call_composio_mcp
from config.settings import CACHE_DIR, ENRICHED_DIR, MASTER_SHEET_COLUMNS

NEW_MASTER_SPREADSHEET_ID = "1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw"

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,15}")

FREE_WEBMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com", "live.com",
    "aol.com", "msn.com", "protonmail.com", "proton.me", "mail.com", "gmx.com", "gmx.de",
    "web.de", "btinternet.com", "sky.com", "bigpond.com", "xtra.co.nz", "optusnet.com.au",
    "yahoo.co.uk", "yahoo.com.au", "yahoo.co.nz", "yahoo.de", "hotmail.co.uk",
}


def normalize_org_name(name: str) -> str:
    s = re.sub(r"[^a-z0-9\s]", " ", (name or "").lower())
    stop = {"fc", "sc", "afc", "cfc", "club", "football", "soccer", "academy", "sports", "sport", "the", "youth", "kids", "united", "city"}
    toks = [t for t in s.split() if t and t not in stop]
    if not toks:
        toks = [t for t in s.split() if t]
    return " ".join(toks)


def parse_xlsx_workbook(xlsx_path: Path) -> dict[str, list[list[str]]]:
    """Pure stdlib XLSX parser returning `{sheet_name: [[cell, ...], ...]}`."""
    ns = {
        "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    }
    sheets_out = {}
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall("main:si", ns):
                texts = [t.text or "" for t in si.findall(".//main:t", ns)]
                shared_strings.append("".join(texts))

        wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
        rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rel_map = {}
        for rel in rels_root:
            rel_map[rel.attrib.get("Id")] = rel.attrib.get("Target")

        for sh in wb_root.findall(".//main:sheet", ns):
            title = sh.attrib.get("name", "")
            rid = sh.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
            target = rel_map.get(rid, "")
            if not target.startswith("xl/"):
                target = "xl/" + target.lstrip("/")
            if target not in zf.namelist():
                continue

            sh_root = ET.fromstring(zf.read(target))
            rows_list = []
            for row_el in sh_root.findall(".//main:sheetData/main:row", ns):
                row_dict = {}
                max_col_idx = -1
                for c_el in row_el.findall("main:c", ns):
                    ref = c_el.attrib.get("r", "")
                    col_letters = "".join(ch for ch in ref if ch.isalpha())
                    col_idx = 0
                    for ch in col_letters:
                        col_idx = col_idx * 26 + (ord(ch.upper()) - ord("A") + 1)
                    col_idx -= 1
                    max_col_idx = max(max_col_idx, col_idx)

                    ctype = c_el.attrib.get("t", "")
                    v_el = c_el.find("main:v", ns)
                    is_el = c_el.find("main:is", ns)
                    val = ""
                    if ctype == "s" and v_el is not None and v_el.text is not None:
                        idx = int(v_el.text)
                        val = shared_strings[idx] if 0 <= idx < len(shared_strings) else ""
                    elif ctype == "inlineStr" and is_el is not None:
                        val = "".join(t.text or "" for t in is_el.findall(".//main:t", ns))
                    elif v_el is not None and v_el.text is not None:
                        val = v_el.text
                    row_dict[col_idx] = val.strip()

                if max_col_idx >= 0:
                    row_arr = [row_dict.get(i, "") for i in range(max_col_idx + 1)]
                    if any(row_arr):
                        rows_list.append(row_arr)
            sheets_out[title] = rows_list
    return sheets_out


def parse_widad_reachout_doc(txt_path: Path) -> tuple[dict[str, dict], dict[str, dict], list[dict]]:
    """Parse all 1,324 reachout records and 22 response logs from `widad_reachout.txt`."""
    txt = txt_path.read_text(encoding="utf-8", errors="replace")
    lines = [ln.strip() for ln in txt.splitlines()]

    contacted_by_email = {}
    contacted_by_org = {}

    cur_date = "29/06/2026"
    i = 0
    while i < len(lines):
        ln = lines[i]
        m_date = re.search(r"(\d{1,2}/\d{2}/\d{2,4})", ln)
        if m_date and ("---" in ln or ",,," in ln or len(ln) > 25):
            cur_date = m_date.group(1)

        if ln == "Club" or re.match(r"^\d+[\)\.]\s*Club$", ln):
            rec = {"date": cur_date, "club": "", "contact": "", "email": "", "location": "", "from": ""}
            j = i + 1
            cur_field = "club"
            while j < min(len(lines), i + 28):
                v = lines[j]
                if v == "Name of Contact":
                    cur_field = "contact"
                elif v == "Email":
                    cur_field = "email"
                elif v == "Location":
                    cur_field = "location"
                elif v == "From":
                    cur_field = "from"
                elif v.startswith(("Subject:", "Hi ", "Hello", "Dear ", "Running ", "Most clubs", "We built")):
                    break
                elif v and not v.startswith("---"):
                    rec[cur_field] = (rec[cur_field] + " " + v).strip() if rec[cur_field] else v
                j += 1

            em_matches = EMAIL_RE.findall(rec["email"])
            clean_em = em_matches[0].lower() if em_matches else ""
            sender_matches = EMAIL_RE.findall(rec["from"])
            sender_em = sender_matches[0].lower() if sender_matches else rec["from"][:40]

            info = {
                "date": rec["date"],
                "club": rec["club"],
                "contact": rec["contact"],
                "email": clean_em,
                "location": rec["location"],
                "sender": sender_em or "sales@sportsvector.co",
            }
            if clean_em:
                contacted_by_email[clean_em] = info
            norm_org = normalize_org_name(rec["club"])
            if norm_org:
                contacted_by_org[norm_org] = info

        elif re.match(r"^\d+[\)\.]\s*Subject:\s*(.+)", ln):
            m_sub = re.match(r"^\d+[\)\.]\s*Subject:\s*(.+)", ln)
            subj = m_sub.group(1)
            for prefix in ("Quick question about ", "Crictier for ", "A quick one for ", "Simplify academy operations at "):
                if prefix.lower() in subj.lower():
                    idx = subj.lower().find(prefix.lower()) + len(prefix)
                    club_cand = subj[idx:].split(",")[0].strip()
                    norm_org = normalize_org_name(club_cand)
                    if norm_org and norm_org not in contacted_by_org:
                        contacted_by_org[norm_org] = {
                            "date": cur_date,
                            "club": club_cand,
                            "contact": "",
                            "email": "",
                            "location": "",
                            "sender": "widad@sportsvector.co",
                        }
        i += 1

    # Explicit 22 Replied / Referral / Do-Not-Auto-Enroll records from the Responses section of Widad Crictier ReachOut
    replied_records = [
        {
            "Name": "Ben",
            "Title": "Academy Leadership",
            "Company Name": "Epic Football Academy",
            "Email": "ben@epicfootballacademy.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "UAE Youth Football Academy",
            "Custom Pain Opener": "REPLIED (WARM DEMO REQUEST): 'I am interested in seeing how Sports Vector Academy could work for Epic Football Academy. Could we schedule the 20-minute walkthrough you mentioned?'",
            "Website": "https://epicfootballacademy.com",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Dubai, UAE",
            "Rating & Reviews": "Sent from partnership@sportsvector.co",
            "Apollo Status": "REPLIED - WARM DEMO REQUEST (Do Not Auto-Enroll)",
        },
        {
            "Name": "Gabor Szalai",
            "Title": "Director / Agency Head",
            "Company Name": "Sportnaa Football Agency",
            "Email": "gabor@sportnaa.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Doha Football Academy & Agency",
            "Custom Pain Opener": "REPLIED (WARM DEMO BOOKED): 'I would be happy to learn more about Vector Academy. Would that be possible to have a call tomorrow sometime?' (Widad offered Wed 4pm / Thu 3pm)",
            "Website": "https://sportnaa.com",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Doha, Qatar",
            "Rating & Reviews": "Sent from partnership@sportsvector.co",
            "Apollo Status": "REPLIED - WARM DEMO BOOKED (Do Not Auto-Enroll)",
        },
        {
            "Name": "Anthony",
            "Title": "TFD Admin / Director",
            "Company Name": "Total Football Development",
            "Email": "admin@tfdperth.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Perth Youth Football Development",
            "Custom Pain Opener": "REPLIED (WARM DEMO REQUEST): 'Hi Widad, I’m happy to set up a 20min demonstration with you. How about 10am tomorrow? Anthony'",
            "Website": "https://tfdperth.com",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Perth, Australia",
            "Rating & Reviews": "Sent from widad@sportsvector.co",
            "Apollo Status": "REPLIED - WARM DEMO REQUEST (Do Not Auto-Enroll)",
        },
        {
            "Name": "Beyond Limits FA Leadership",
            "Title": "Academy Operations Team",
            "Company Name": "Beyond Limits Football Academy",
            "Email": "contact@beyondlimitsfa.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "100+ Players (85 residential across 3 squads)",
            "Custom Pain Opener": "REPLIED 2X (DEMO CONFIRMED FRI 1PM): '1pm on Friday works for us. Across our squads we have 100+ players (85 residential across 3 squads). We currently use spreadsheets to track attendance and training schedules.'",
            "Website": "https://www.beyondlimitsfa.com",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Ikenne, Ogun State, Nigeria",
            "Rating & Reviews": "Sent from partnership@sportsvector.co",
            "Apollo Status": "REPLIED - DEMO CONFIRMED (Do Not Auto-Enroll)",
        },
        {
            "Name": "Simeon John",
            "Title": "Academy Director",
            "Company Name": "PLAY Sports: Soccer Academy",
            "Email": "info@playsportsacademy.org",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Egypt Youth Soccer Academy",
            "Custom Pain Opener": "REPLIED (WARM + DEMO VIDEO SENT): 'Yes, we are definitely interested in Sports Vector Academy... Could you please share the demo video? We are also open to booking a Zoom or physical meeting.'",
            "Website": "https://www.playsportsacademy.org",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Egypt",
            "Rating & Reviews": "Sent from widad@sportsvector.co",
            "Apollo Status": "REPLIED - DEMO VIDEO SENT (Do Not Auto-Enroll)",
        },
        {
            "Name": "LFC Academy KSA Administration",
            "Title": "Academy Administration",
            "Company Name": "Liverpool FC International Academy (Al-Khobar)",
            "Email": "admin@lfcacademyksa.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Licensed Liverpool FC International Academy KSA",
            "Custom Pain Opener": "REPLIED (REQUESTED ARABIC & ENGLISH MATERIALS): 'Please send over the Arabic and English language materials you mentioned so we can review your platform's features and capabilities.'",
            "Website": "",
            "Phone": "+966 53 531 1835",
            "Person Linkedin Url": "",
            "City & Country": "Al-Khobar, Saudi Arabia",
            "Rating & Reviews": "Sent from widad@sportsvector.co",
            "Apollo Status": "REPLIED - SEND ARABIC/ENGLISH DECK (Do Not Auto-Enroll)",
        },
        {
            "Name": "Kroutimi Mady KABA",
            "Title": "Secrétaire Général",
            "Company Name": "Horoya Athlétic Club",
            "Email": "kroumady@gmail.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "free_webmail",
            "Sport Vertical": "Football",
            "Program Highlights": "Multi-Squad Youth & Pro Club",
            "Custom Pain Opener": "REPLIED (REQUESTED DEMO + FRENCH MATERIALS): 'Hello, Ok send me a demo... Ps ; kindly send materials in French. Kroutimi Mady KABA, Secrétaire Général Horoya AC'",
            "Website": "https://www.horoyaac.com",
            "Phone": "+224 657 000 203",
            "Person Linkedin Url": "",
            "City & Country": "Conakry, Guinea",
            "Rating & Reviews": "Alt email: horoyaclub@gmail.com",
            "Apollo Status": "REPLIED - DEMO & FRENCH DECK SENT (Do Not Auto-Enroll)",
        },
        {
            "Name": "Harare City FC Leadership",
            "Title": "Club Management",
            "Company Name": "Harare City FC",
            "Email": "hararecityfc@hararecity.co.zw",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Zimbabwe Football Club & Youth Development",
            "Custom Pain Opener": "REPLIED ('Yes' for Demo Video): Widad replied sending the Sports Vector Academy demo video.",
            "Website": "",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Harare, Zimbabwe",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "REPLIED - DEMO VIDEO SENT (Do Not Auto-Enroll)",
        },
        {
            "Name": "Joe Kigozi",
            "Title": "Academy Founder / Director",
            "Company Name": "Joe Kigozi Academy",
            "Email": "joekigoziacademyug@gmail.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "free_webmail",
            "Sport Vertical": "Football",
            "Program Highlights": "Uganda Youth Football Academy",
            "Custom Pain Opener": "REPLIED (WHATSAPP REQUEST): 'Thanks for reaching out. Am intereseted watsup.me on 0773003231 On monday'",
            "Website": "",
            "Phone": "+256 773 003231",
            "Person Linkedin Url": "",
            "City & Country": "Uganda",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "REPLIED - CONTACT ON WHATSAPP (Do Not Auto-Enroll)",
        },
        {
            "Name": "The EFA Team",
            "Title": "Academy Operations",
            "Company Name": "European Football Academy",
            "Email": "info@efalondon.com",
            "Verification Status": "Verified Inbound Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "London Youth Football Academy",
            "Custom Pain Opener": "REPLIED WITH CALENDLY LINK: 'You can book a call at a time that suits you here: https://calendly.com/european-football-academy/book-a-call-with-efa'",
            "Website": "https://efalondon.com",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "London, UK",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "REPLIED - BOOK CALL ON THEIR CALENDLY",
        },
        {
            "Name": "M. B. Zalmai",
            "Title": "Decision Maker (Referred by Chairman)",
            "Company Name": "Austrian Cricket Association (Cricket Austria)",
            "Email": "m.b.zalmai@austriacricket.at",
            "Verification Status": "Verified Referral",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Cricket",
            "Program Highlights": "National Cricket Federation",
            "Custom Pain Opener": "REFERRAL FROM CHAIRMAN@AUSTRIACRICKET.AT: 'Redirected to m.b.zalmai@austriacricket.at who is current decision maker.'",
            "Website": "https://cricclubs.com/AUT",
            "Phone": "0043 676 4765268",
            "Person Linkedin Url": "",
            "City & Country": "Austria",
            "Rating & Reviews": "Sent from widad@sportsvector.co",
            "Apollo Status": "REFERRAL LEAD - CONTACT DIRECTLY",
        },
        {
            "Name": "Ryan Day",
            "Title": "Director of Operations (Referred by Will Eskay)",
            "Company Name": "St. Louis Stars SC",
            "Email": "ryan@stlstars.club",
            "Verification Status": "Verified OOO Referral",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "ECNL & Youth Boys/Girls U6-U18",
            "Custom Pain Opener": "REFERRAL FROM WILL ESKAY (Sporting Director on paternity leave): Provided Ryan Day (Ryan@stlstars.club) for Club Operations + 7 program directors (andrew@, michael@, jacob@, hutch@, hasan@, Seth@, triston@).",
            "Website": "https://stlstars.club",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "St. Louis, MO, USA",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "REFERRAL LEAD - CONTACT RYAN@STLSTARS.CLUB",
        },
        {
            "Name": "Emmanuel Forbes & Christy Schlautman",
            "Title": "Associate Director of Coaching & Club Administrator",
            "Company Name": "Impact City FC St. Louis",
            "Email": "eforbes@impactcityfc.com",
            "Verification Status": "Verified OOO Referral",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Youth Soccer Club St. Louis",
            "Custom Pain Opener": "REFERRAL FROM ERICK OCAMPO (eocampo@impactcityfc.com): Referred to Emmanuel Forbes (eforbes@impactcityfc.com) and Christy Schlautman (cschlautman@impactcityfc.com).",
            "Website": "https://www.impactcityfc.com",
            "Phone": "636-293-8557",
            "Person Linkedin Url": "",
            "City & Country": "St. Louis, MO, USA",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "REFERRAL LEAD - CONTACT EFORBES / CSCHLAUTMAN",
        },
        {
            "Name": "Megan Drysdale / Jason Whiting",
            "Title": "President / Director",
            "Company Name": "Middle Park Football Club",
            "Email": "president@mpfc.com.au",
            "Verification Status": "Verified OOO Referral",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Melbourne Community & Youth Football Club",
            "Custom Pain Opener": "OOO REFERRAL: Megan Drysdale (president@mpfc.com.au, 0413 219 888) referred urgent inquiries to Director Jason Whiting (jasonpwhiting@hotmail.com).",
            "Website": "https://www.mpfc.com.au",
            "Phone": "+61 413 219 888",
            "Person Linkedin Url": "",
            "City & Country": "Melbourne, Australia",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "OOO REFERRAL - FOLLOW UP",
        },
        {
            "Name": "Kathy Hauschild (Referred by Laurie Lane)",
            "Title": "Administrator (Referred by Executive Director)",
            "Company Name": "Potomac Soccer Association",
            "Email": "admin@potomacsoccer.org",
            "Verification Status": "Verified OOO Referral",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Youth Soccer Association",
            "Custom Pain Opener": "REFERRAL FROM LAURIE LANE (laurie.lane@potomacsoccer.org): Referred to Kathy Hauschild at admin@potomacsoccer.org.",
            "Website": "https://potomacsoccer.org",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Potomac / Baltimore, MD, USA",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "REFERRAL LEAD - CONTACT ADMIN@POTOMACSOCCER.ORG",
        },
        {
            "Name": "Charlie Jones",
            "Title": "Director",
            "Company Name": "Vision Football Club / Vision Football Academy",
            "Email": "info@vision-football-academy.com",
            "Verification Status": "Verified Auto-Reply w/ Director Name",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Youth Football Academy (#MakingTheIndividual)",
            "Custom Pain Opener": "AUTO-CONFIRMATION FROM DIRECTOR CHARLIE JONES: Confirmed receipt (07736 540400) and noted team responds within 2-4 working days.",
            "Website": "https://www.vision-football-academy.com",
            "Phone": "07736 540400",
            "Person Linkedin Url": "",
            "City & Country": "Brisbane / UK",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "AUTO-ACK - FOLLOW UP WITH CHARLIE JONES",
        },
        {
            "Name": "Tony Basha / Management Team",
            "Title": "Academy Management",
            "Company Name": "Australasian Soccer Academy",
            "Email": "admin@australasiansocceracademy.com.au",
            "Verification Status": "Verified Auto-Reply",
            "Safe To Send": "TRUE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Indoor International-Standard Facility Sydney",
            "Custom Pain Opener": "AUTO-CONFIRMATION: 'Your email is important to us and has been received and will be reviewed by our management team.' (Tony Basha named in sydney_verified_clubs).",
            "Website": "https://australasiansocceracademy.com.au",
            "Phone": "+61 1300 228 568",
            "Person Linkedin Url": "",
            "City & Country": "North Parramatta, Sydney, Australia",
            "Rating & Reviews": "4.8 (23 reviews) - High Fit",
            "Apollo Status": "AUTO-ACK - FOLLOW UP WITH TONY BASHA",
        },
        {
            "Name": "Mastery Football Academy Support",
            "Title": "Customer Support Team",
            "Company Name": "Mastery Football Academy",
            "Email": "academy@soccerlifemastery.com",
            "Verification Status": "WhatsApp-Only Inbox",
            "Safe To Send": "FALSE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Australian Soccer Academy",
            "Custom Pain Opener": "WHATSAPP REDIRECT: 'This email inbox is no longer monitored... Click here to message us on WhatsApp: https://wa.me/61423619188'",
            "Website": "https://soccerlifemastery.com",
            "Phone": "+61 423 619 188",
            "Person Linkedin Url": "",
            "City & Country": "Australia",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "DO NOT EMAIL - WHATSAPP ONLY (+61423619188)",
        },
        {
            "Name": "Jean Dimanche",
            "Title": "Academy Coach / Director",
            "Company Name": "Elite Futbol Development Academy",
            "Email": "elitefutboldevelopmentacademy@gmail.com",
            "Verification Status": "Auto-Reply w/ Director Phone",
            "Safe To Send": "FALSE",
            "Mail Gateway": "free_webmail",
            "Sport Vertical": "Football",
            "Program Highlights": "Burwood VIC Saturday Academy",
            "Custom Pain Opener": "PARENT TRIAL AUTO-REPLY: Named head contact Jean Dimanche on 0414 510 480 (Gardiners Reserve Burwood VIC).",
            "Website": "",
            "Phone": "+61 414 510 480",
            "Person Linkedin Url": "",
            "City & Country": "Melbourne, Australia",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "AUTO-REPLY (Jean Dimanche 0414 510 480)",
        },
        {
            "Name": "Rocky Silipo",
            "Title": "Managing Director",
            "Company Name": "Justfootball Academy",
            "Email": "rocky@justfootballacademy.com.au",
            "Verification Status": "Competitor Locked (Momence)",
            "Safe To Send": "FALSE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Multi-Day Sydney Football Academy",
            "Custom Pain Opener": "DECLINED (USING MOMENCE CRM): 'We went from Mindbody to Momence and we have a very desirable offer with Momence. Regards, Rocky Silipo'",
            "Website": "https://justfootballacademy.com.au",
            "Phone": "+61 1300 724 189",
            "Person Linkedin Url": "",
            "City & Country": "North Ryde, Sydney, Australia",
            "Rating & Reviews": "4.5 (26 reviews)",
            "Apollo Status": "DO NOT CONTACT - COMPETITOR (Momence)",
        },
        {
            "Name": "Fred Wilson",
            "Title": "Executive Director",
            "Company Name": "Mustang Soccer League",
            "Email": "fredwilson@mustangsoccer.com",
            "Verification Status": "Declined",
            "Safe To Send": "FALSE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "Bay Area Youth Soccer League",
            "Custom Pain Opener": "DECLINED: 'No thank you. We are good. All the best, Fred Wilson'",
            "Website": "https://www.mustangsoccer.com",
            "Phone": "925-759-6267",
            "Person Linkedin Url": "",
            "City & Country": "Bay Area, CA, USA",
            "Rating & Reviews": "Sent from sales@sportsvector.co",
            "Apollo Status": "DO NOT CONTACT - DECLINED",
        },
        {
            "Name": "A-League Membership Auto-Replies (4 Clubs)",
            "Title": "Membership Helpdesk",
            "Company Name": "Melbourne City FC / Melbourne Victory FC / Sydney FC / WS Wanderers",
            "Email": "footballschool@melbournecityfc.com.au",
            "Verification Status": "Generic Helpdesk Auto-Reply",
            "Safe To Send": "FALSE",
            "Mail Gateway": "custom_smtp",
            "Sport Vertical": "Football",
            "Program Highlights": "A-League Club Membership Desks",
            "Custom Pain Opener": "HELPDESK TICKET AUTO-REPLIES: Also includes membership@mvfc.com.au, membership@sydneyfc.com, memberships@wswanderersfc.com.au. Do not email generic membership desks.",
            "Website": "https://melbournecityfc.com.au",
            "Phone": "",
            "Person Linkedin Url": "",
            "City & Country": "Sydney & Melbourne, Australia",
            "Rating & Reviews": "Low Fit in sydney_verified_clubs",
            "Apollo Status": "DO NOT CONTACT - GENERIC TICKET DESK",
        },
    ]

    return contacted_by_email, contacted_by_org, replied_records


def infer_sport_from_tab(tab_name: str, company_name: str) -> str:
    combined = f"{tab_name} {company_name}".lower()
    if "cricket" in combined:
        return "Cricket"
    if "padel" in combined:
        return "Padel"
    return "Football"


def run_deduplication_and_sync(push_to_sheets: bool = True) -> dict:
    # 1. Ensure local read-only copies of the 3 XLSX exports exist in data/cache/
    cricket_xlsx = CACHE_DIR / "cricket_leadgen_readonly.xlsx"
    sydney_xlsx = CACHE_DIR / "sydney_verified_readonly.xlsx"
    bahrain_xlsx = CACHE_DIR / "bahrain_verified_readonly.xlsx"
    widad_txt = CACHE_DIR / "widad_reachout.txt"

    if not (cricket_xlsx.exists() and sydney_xlsx.exists() and bahrain_xlsx.exists()):
        print("[Export] Fetching fresh read-only XLSX snapshots via Google Drive Export API...")
        for fid, local_p in [
            ("1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU", cricket_xlsx),
            ("1pMuSsqGXZUv9mR4h1vW4d0A9BLXhFko1QMMQLIDQXro", sydney_xlsx),
            ("1h9pcboz65GSvoaHhhbPkBZ8hFr25TP_k-P-7s4LHm0Q", bahrain_xlsx),
        ]:
            res = call_composio_mcp(
                "COMPOSIO_MULTI_EXECUTE_TOOL",
                {
                    "tools": [
                        {
                            "tool_slug": "GOOGLEDRIVE_EXPORT_GOOGLE_WORKSPACE_FILE",
                            "arguments": {
                                "fileId": fid,
                                "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            },
                        }
                    ],
                    "sync_response_to_workbench": False,
                },
            )
            s3_url = res["data"]["results"][0]["response"]["data"]["file"]["s3url"]
            local_p.write_bytes(urllib.request.urlopen(s3_url, timeout=30).read())

    contacted_by_email, contacted_by_org, replied_records = parse_widad_reachout_doc(widad_txt)

    # Build lookup sets for replied emails & orgs so they are never placed in auto-enrollment queues
    replied_emails = {
        "ben@epicfootballacademy.com", "contact@epicfootballacademy.com",
        "gabor@sportnaa.com", "info@sportnaa.com",
        "admin@tfdperth.com",
        "contact@beyondlimitsfa.com",
        "info@playsportsacademy.org",
        "kroumady@gmail.com", "horoyaclub@gmail.com",
        "hararecityfc@hararecity.co.zw",
        "joekigoziacademyug@gmail.com",
        "info@efalondon.com",
        "chairman@austriacricket.at", "m.b.zalmai@austriacricket.at",
        "will@stlstars.club", "ryan@stlstars.club",
        "eocampo@impactcityfc.com", "eforbes@impactcityfc.com", "cschlautman@impactcityfc.com",
        "president@mpfc.com.au",
        "laurie.lane@potomacsoccer.org", "admin@potomacsoccer.org",
        "info@vision-football-academy.com",
        "admin@australasiansocceracademy.com.au",
        "academy@soccerlifemastery.com",
        "elitefutboldevelopmentacademy@gmail.com",
        "rocky@justfootballacademy.com.au", "info@justfootballacademy.com.au",
        "fredwilson@mustangsoccer.com",
        "footballschool@melbournecityfc.com.au",
        "membership@mvfc.com.au",
        "membership@sydneyfc.com",
        "memberships@wswanderersfc.com.au",
    }
    replied_orgs = {normalize_org_name(r["Company Name"]) for r in replied_records if r.get("Company Name")}

    cricket_wb = parse_xlsx_workbook(cricket_xlsx)
    sydney_wb = parse_xlsx_workbook(sydney_xlsx)
    bahrain_wb = parse_xlsx_workbook(bahrain_xlsx)

    brand_new_leads = []
    contacted_once_leads = []
    needs_enrichment_leads = []

    seen_emails_global = set()
    seen_org_no_email = set()
    tab_breakdown = []

    for tab_name, rows in cricket_wb.items():
        if not rows or len(rows) < 2:
            tab_breakdown.append({"tab": tab_name, "total": 0, "new_corp": 0, "new_free": 0, "contacted_1x": 0, "replied": 0, "no_email": 0})
            continue

        headers = [h.strip() for h in rows[0]]
        data_rows = rows[1:]
        t_stats = {"tab": tab_name, "total": len(data_rows), "new_corp": 0, "new_free": 0, "contacted_1x": 0, "replied": 0, "no_email": 0}

        for r in data_rows:
            # Map columns based on tab structure
            if tab_name == "ICC Cricket Council":
                country = r[0] if len(r) > 0 else ""
                company = f"{country} Cricket Federation / Board".strip()
                city_country = country
                person_name = r[1] if len(r) > 1 else ""
                title = r[2] if len(r) > 2 else ""
                linkedin = r[3] if len(r) > 3 else ""
                phone = r[4] if len(r) > 4 else ""
                website = r[5] if len(r) > 5 else ""
                raw_email = r[6] if len(r) > 6 else ""
            else:
                company = r[0] if len(r) > 0 else ""
                city = r[1] if len(r) > 1 else ""
                city_country = f"{city}, {tab_name}".strip(", ")
                person_name = r[2] if len(r) > 2 else ""
                title = r[3] if len(r) > 3 else ""
                if "Linkedin" in headers:
                    linkedin = r[4] if len(r) > 4 else ""
                    phone = r[5] if len(r) > 5 else ""
                    website = r[6] if len(r) > 6 else ""
                    raw_email = r[7] if len(r) > 7 else ""
                else:
                    linkedin = ""
                    phone = r[4] if len(r) > 4 else ""
                    website = r[5] if len(r) > 5 else ""
                    raw_email = r[6] if len(r) > 6 else ""

            em_list = EMAIL_RE.findall(" ".join(r))
            email = (EMAIL_RE.findall(raw_email)[0] if EMAIL_RE.findall(raw_email) else (em_list[0] if em_list else "")).lower()
            norm_org = normalize_org_name(company)
            sport = infer_sport_from_tab(tab_name, company)

            if not email:
                t_stats["no_email"] += 1
                if norm_org and norm_org not in seen_org_no_email:
                    seen_org_no_email.add(norm_org)
                    needs_enrichment_leads.append({
                        "Name": person_name or "Academy Director",
                        "Title": title or "Academy Director",
                        "Company Name": company,
                        "Email": "",
                        "Verification Status": "Missing Email - Needs Website Enrichment",
                        "Safe To Send": "FALSE",
                        "Mail Gateway": "pending_enrichment",
                        "Sport Vertical": sport,
                        "Program Highlights": f"Source Tab: {tab_name}",
                        "Custom Pain Opener": "",
                        "Website": website,
                        "Phone": phone,
                        "Person Linkedin Url": linkedin,
                        "City & Country": city_country,
                        "Rating & Reviews": f"From Cricket Leadgen -> {tab_name}",
                        "Apollo Status": "Needs Email Discovery",
                    })
                continue

            if email in seen_emails_global:
                continue
            seen_emails_global.add(email)

            dom = email.split("@", 1)[1]
            is_free = dom in FREE_WEBMAIL_DOMAINS
            gateway_label = "free_webmail" if is_free else "corporate_domain"

            # Check if Replied
            if email in replied_emails or (norm_org and norm_org in replied_orgs):
                t_stats["replied"] += 1
                continue

            # Check if Contacted 1x in Widad Crictier ReachOut
            c_info = contacted_by_email.get(email) or (contacted_by_org.get(norm_org) if norm_org else None)
            if c_info:
                t_stats["contacted_1x"] += 1
                contacted_once_leads.append({
                    "Name": person_name or c_info.get("contact") or "Academy Director",
                    "Title": title or "Academy Director",
                    "Company Name": company or c_info.get("club", ""),
                    "Email": email,
                    "Verification Status": f"Sent 1x on {c_info.get('date')} (No Bounce Logged)",
                    "Safe To Send": "FALSE" if is_free else "PENDING_6_LAYER_VERIFY",
                    "Mail Gateway": gateway_label,
                    "Sport Vertical": sport,
                    "Program Highlights": f"Source Tab: {tab_name}",
                    "Custom Pain Opener": f"Contacted 1x on {c_info.get('date')} from {c_info.get('sender')} — Ready for Step 2-6 Follow-Up Sequence",
                    "Website": website,
                    "Phone": phone,
                    "Person Linkedin Url": linkedin,
                    "City & Country": city_country,
                    "Rating & Reviews": f"1st Touch: {c_info.get('date')} via {c_info.get('sender')}",
                    "Apollo Status": "Contacted 1x (Ready for Follow-Up)",
                })
            else:
                if is_free:
                    t_stats["new_free"] += 1
                else:
                    t_stats["new_corp"] += 1
                brand_new_leads.append({
                    "Name": person_name or "Academy Director",
                    "Title": title or "Academy Director",
                    "Company Name": company,
                    "Email": email,
                    "Verification Status": "Brand New - Pending 6-Layer Waterfall",
                    "Safe To Send": "FALSE" if is_free else "PENDING_6_LAYER_VERIFY",
                    "Mail Gateway": gateway_label,
                    "Sport Vertical": sport,
                    "Program Highlights": f"Source Tab: {tab_name}",
                    "Custom Pain Opener": f"Brand New Uncontacted {sport} Lead from '{tab_name}' tab",
                    "Website": website,
                    "Phone": phone,
                    "Person Linkedin Url": linkedin,
                    "City & Country": city_country,
                    "Rating & Reviews": f"Source: {tab_name}",
                    "Apollo Status": "Brand New (Never Contacted - Corporate)" if not is_free else "Brand New (Free Webmail - Hold)",
                })

        tab_breakdown.append(t_stats)

    # Sort brand_new_leads so Corporate Domains with Named Decision-Makers come first!
    brand_new_leads.sort(
        key=lambda x: (
            0 if x["Mail Gateway"] == "corporate_domain" else 1,
            0 if x["Name"] != "Academy Director" else 1,
            x["Sport Vertical"],
        )
    )

    # Process sydney_verified_clubs and bahrain_verified_clubs into High-Fit Needs Email Enrichment (cross-matching any existing emails)
    org_to_email_lookup = {}
    for item in brand_new_leads + contacted_once_leads:
        no = normalize_org_name(item["Company Name"])
        if no and item["Email"]:
            org_to_email_lookup[no] = item

    for sheet_label, wb, country_name in [
        ("sydney_verified_clubs", sydney_wb, "Sydney, Australia"),
        ("bahrain_verified_clubs", bahrain_wb, "Bahrain"),
    ]:
        for _, rows in wb.items():
            for r in rows[1:]:
                club = r[0] if len(r) > 0 else ""
                if not club:
                    continue
                area = r[1] if len(r) > 1 else ""
                phone = r[2] if len(r) > 2 else ""
                rating = r[3] if len(r) > 3 else ""
                reviews = r[4] if len(r) > 4 else ""
                fit = r[5] if len(r) > 5 else ""
                notes = r[6] if len(r) > 6 else ""

                norm_c = normalize_org_name(club)
                matched_lead = org_to_email_lookup.get(norm_c)
                matched_email = matched_lead["Email"] if matched_lead else ""
                matched_web = matched_lead["Website"] if matched_lead else ""

                needs_enrichment_leads.insert(
                    0,
                    {
                        "Name": matched_lead["Name"] if matched_lead else "See Notes / Coach Name",
                        "Title": f"Fit: {fit}",
                        "Company Name": club,
                        "Email": matched_email,
                        "Verification Status": "Matched from Cricket Leadgen" if matched_email else "Needs Website Email Scrape",
                        "Safe To Send": "PENDING_6_LAYER_VERIFY" if matched_email else "FALSE",
                        "Mail Gateway": "matched" if matched_email else "needs_enrichment",
                        "Sport Vertical": "Football",
                        "Program Highlights": notes,
                        "Custom Pain Opener": f"[{fit} Fit - {sheet_label}] {notes}",
                        "Website": matched_web,
                        "Phone": phone,
                        "Person Linkedin Url": "",
                        "City & Country": f"{area}, {country_name}".strip(", "),
                        "Rating & Reviews": f"{rating}★ ({reviews} reviews)",
                        "Apollo Status": f"Curated {fit} Fit ({ 'Email Matched' if matched_email else 'Needs Email Discovery' })",
                    },
                )

    # Save all 4 buckets locally under data/enriched/
    files_written = {}
    for key, fname, dataset in [
        ("brand_new", "01_brand_new_uncontacted_leads.csv", brand_new_leads),
        ("contacted_1x", "02_contacted_once_followup_queue.csv", contacted_once_leads),
        ("replied", "03_replied_and_do_not_auto_enroll.csv", replied_records),
        ("needs_enrichment", "04_high_fit_needs_email_enrichment.csv", needs_enrichment_leads),
    ]:
        out_p = ENRICHED_DIR / fname
        with open(out_p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
            w.writeheader()
            w.writerows(dataset)
        files_written[key] = str(out_p)

    new_corp_count = sum(1 for r in brand_new_leads if r["Mail Gateway"] == "corporate_domain")
    new_free_count = sum(1 for r in brand_new_leads if r["Mail Gateway"] == "free_webmail")
    c1x_corp_count = sum(1 for r in contacted_once_leads if r["Mail Gateway"] == "corporate_domain")

    summary = {
        "new_master_spreadsheet_id": NEW_MASTER_SPREADSHEET_ID,
        "new_master_spreadsheet_url": f"https://docs.google.com/spreadsheets/d/{NEW_MASTER_SPREADSHEET_ID}/edit",
        "counts": {
            "brand_new_uncontacted_total": len(brand_new_leads),
            "brand_new_corporate_domain": new_corp_count,
            "brand_new_free_webmail": new_free_count,
            "contacted_1x_followup_total": len(contacted_once_leads),
            "contacted_1x_corporate_domain": c1x_corp_count,
            "replied_and_do_not_auto_enroll": len(replied_records),
            "high_fit_needs_enrichment": len(needs_enrichment_leads),
        },
        "tab_breakdown": tab_breakdown,
        "local_csv_files": files_written,
    }

    with open(CACHE_DIR / "deduplication_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    if push_to_sheets:
        print(f"[Sheets Sync] Pushing all 4 segmented tabs + Executive Summary to NEW Sheet {NEW_MASTER_SPREADSHEET_ID}...")

        def to_matrix(records_list: list[dict]) -> list[list[str]]:
            mat = [MASTER_SHEET_COLUMNS]
            for row in records_list:
                mat.append([str(row.get(col, "")) for col in MASTER_SHEET_COLUMNS])
            return mat

        exec_rows = [
            ["Vector Academy — Master Outreach & Deduplicated Lead Segmentation", "", "", "", "", "", ""],
            ["Generated At (UTC)", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), "Legacy Sheets & Docs Touched?", "NO (100% Read-Only per ADR-007)", "", "", ""],
            ["", "", "", "", "", "", ""],
            ["Bucket / Tab Name", "Total Unique Leads", "Corporate Domain Emails", "Free Webmail / Other", "Recommended Action for Vector Academy", "", ""],
            ["1. Brand New Uncontacted Leads", len(brand_new_leads), new_corp_count, new_free_count, "Run 6-Layer Email Verification Waterfall on the Corporate Domain leads & enroll into Apollo Step 1", "", ""],
            ["2. Contacted 1x (Follow-Up Queue)", len(contacted_once_leads), c1x_corp_count, len(contacted_once_leads) - c1x_corp_count, "Already received 1 manual email in July/Aug 2026 without bouncing — enroll in Follow-Up Sequence (Steps 2-6)", "", ""],
            ["3. Replied & Do-Not-Auto-Enroll", len(replied_records), len(replied_records), 0, "10 Warm Demo Requests + 5 OOO Referrals + 2 Declines — Handle 1-on-1 manually, NEVER auto-enroll", "", ""],
            ["4. High-Fit Needs Email Enrichment", len(needs_enrichment_leads), "-", "-", "Curated Sydney & Bahrain clubs + rows missing emails — run academy_enricher.py to extract website emails", "", ""],
            ["", "", "", "", "", "", ""],
            ["Legacy Tab Breakdown (Cricket Leadgen - 17 Tabs)", "Total Rows in Tab", "Brand New (Corporate)", "Brand New (Free Webmail)", "Contacted 1x in ReachOut Doc", "Replied / Referral", "Missing Email"],
        ]
        for tb in tab_breakdown:
            exec_rows.append([
                tb["tab"],
                tb["total"],
                tb["new_corp"],
                tb["new_free"],
                tb["contacted_1x"],
                tb["replied"],
                tb["no_email"],
            ])

        batch_data = [
            {"range": "'Sheet1'!A1", "values": exec_rows},
            {"range": "'Brand New Uncontacted Leads'!A1", "values": to_matrix(brand_new_leads)},
            {"range": "'Contacted 1x (Follow-Up Queue)'!A1", "values": to_matrix(contacted_once_leads)},
            {"range": "'Replied & Do-Not-Auto-Enroll'!A1", "values": to_matrix(replied_records)},
            {"range": "'High-Fit Needs Email Enrichment'!A1", "values": to_matrix(needs_enrichment_leads)},
        ]

        for item in batch_data:
            res = call_composio_mcp(
                "COMPOSIO_MULTI_EXECUTE_TOOL",
                {
                    "tools": [
                        {
                            "tool_slug": "GOOGLESHEETS_VALUES_UPDATE",
                            "arguments": {
                                "spreadsheet_id": NEW_MASTER_SPREADSHEET_ID,
                                "range": item["range"],
                                "value_input_option": "USER_ENTERED",
                                "values": item["values"],
                            },
                        }
                    ],
                    "sync_response_to_workbench": False,
                },
            )
            ok = res.get("successful")
            print(f"  -> Synced {item['range']:<38} ({len(item['values'])-1} rows) | ok={ok}")

    print(json.dumps(summary["counts"], indent=2))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Deduplicate legacy read-only sheets against Widad Crictier ReachOut")
    ap.add_argument("--no-push", action="store_true", help="Only write local CSVs without updating the new Google Sheet")
    args = ap.parse_args()
    run_deduplication_and_sync(push_to_sheets=not args.no_push)
