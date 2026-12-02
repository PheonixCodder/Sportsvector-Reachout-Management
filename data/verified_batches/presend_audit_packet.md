# Pre-Send Audit Packet (`EMB §0 / §4` & `SPEC-06`)

- **Exclusive Sender Mailbox:** `sales@sportsvector.co` (`6b0175ccab5430002047ffec`, Sign-off: `Sales Vector Team`)
- **Mailbox Pacing (`ADR-009`):** `90 / day` (`12 / hour`, `300s` spacing; `55/day` per sequence, `45/day` per step)
- **Compliance Footer:** `QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.`
- **Sequence Structure (`ADR-010`):** `6 Steps` (`3 Threads x 2 Touches`: Steps 1, 3, 5 = `new_thread`; Steps 2, 4, 6 = `reply_to_thread`)
- **Total Verified Corporate Audience:** `1322` (`582` Seq 1 + `740` Seq 2)
- **Sport Breakdown:** `{"Football": {"total": 1141, "seq1_brand_new": 464, "seq2_followup": 677}, "Padel": {"total": 117, "seq1_brand_new": 58, "seq2_followup": 59}, "Cricket": {"total": 64, "seq1_brand_new": 60, "seq2_followup": 4}}`
- **Deterministic `humanizer` + `EMB` Lint Result:** `7932 / 7932` steps passed (`0` violations)
- **Word Count Range (Excl. Footer):** `new_thread` = `73–112` words | `reply_to_thread` = `51–95` words

---

## Sample 1 — Seq 1 Football (Villarreal / Named Director)
- **Contact:** `Monash Villarreal FC Team ` (`admin@monashvillarrealfc.com`) | **Company:** `Monash Villarreal FC` | **Sport:** `Football`

### Step 1 (`new_thread` · `102` body words)
**Subject:** `Monash Villarreal FC / parent RSVPs and fee tracking`
```text
Hi Monash Villarreal FC team,

How are your coaches at Monash Villarreal FC in Melbourne handling session attendance and monthly fee collection across youth development squads and high-performance coaching right now?

Most football academies we speak with end up juggling a dozen parent WhatsApp groups and a fee spreadsheet someone updates on Sundays. That eats up evenings fast. We built Vector Academy (https://academy.sportsvector.co/) at QSTP in Doha so parents confirm attendance in one tap, coaches check players in pitch-side, and overdue tuition shows up right on the roster.

Worth sending a 2-minute walkthrough video? Reply "yes" and I'll share the link.

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 2 (`reply_to_thread` · `74` body words)
**Subject:** `Monash Villarreal FC / parent RSVPs and fee tracking`
```text
Hi Monash Villarreal FC team,

Quick note on how training days run for coaches using Vector Academy at an operation like Monash Villarreal FC.

Before a session starts, coaches already see exact headcounts on their phones from 1-tap parent RSVPs. Parents get an automatic check-in alert when their player arrives, and any overdue monthly balance sits right next to the player's name.

Reply "yes" if you'd like me to send the 2-minute video link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 3 (`new_thread` · `87` body words)
**Subject:** `Vector Academy pricing and subsidy for Monash Villarreal FC`
```text
Hi Monash Villarreal FC team,

Full access to Vector Academy (https://academy.sportsvector.co/) is $300/month, or $2,000/year if billed annually (saving $1,600 a year).

That covers parent and player messaging, automated attendance check-ins, and monthly fee tracking across all squads at Monash Villarreal FC, with no per-coach charges. Qualifying football academies can also apply through our Vector Academy Subsidy Program (https://academy.sportsvector.co/subsidy-program), which includes a free tailored demo and full setup.

Want me to send over the 2-minute walkthrough video first? Just reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 4 (`reply_to_thread` · `83` body words)
**Subject:** `Vector Academy pricing and subsidy for Monash Villarreal FC`
```text
Hi Monash Villarreal FC team,

A common worry for academy directors is whether switching software mid-season will slow their coaches down.

Our team imports Monash Villarreal FC's existing spreadsheets, squad lists, and fee schedules in under 24 hours. Backed by QSTP and the QRDI Council in Doha, where our sports tech supports Aspire Zone, ProSports, and Texas A&M at Qatar, we built the mobile app so coaches need zero training on day one.

Reply "yes" if you want the 2-minute walkthrough link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 5 (`new_thread` · `82` body words)
**Subject:** `Monash Villarreal FC / player progress cards and retention`
```text
Hi Monash Villarreal FC team,

Beyond cutting WhatsApp and fee-chasing admin, the main reason parents re-enroll each term is seeing clear progress.

Vector Academy (https://academy.sportsvector.co/) gives every player at Monash Villarreal FC a digital progress card tracking attendance streaks and sprint times, passing accuracy, and coach feedback after each training block. Parents see real development on their phones instead of guessing how training is going.

Happy to send the 2-minute walkthrough video if you'd like a look. Just reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 6 (`reply_to_thread` · `61` body words)
**Subject:** `Monash Villarreal FC / player progress cards and retention`
```text
Hi Monash Villarreal FC team,

I know running Monash Villarreal FC keeps your week full, so I will stop following up here.

If simplifying parent communication, attendance, and fee collection comes up later this season, reply "yes" anytime and I'll send the video link. Or if someone else at Monash Villarreal FC oversees operations, who would be best to speak with?

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

## Sample 2 — Seq 1 Padel (Dubai / GCC Arabic P.S. + Sanitized City Name)
- **Contact:** `Othman Bouayad Co` (`info@centralpadel.ae`) | **Company:** `CENTRAL PADEL DUBAI` | **Sport:** `Padel`

### Step 1 (`new_thread` · `95` body words)
**Subject:** `CENTRAL PADEL DUBAI / clinic RSVPs and player billing`
```text
Hi Othman,

How is your team at CENTRAL PADEL DUBAI handling clinic RSVPs, court schedules, and package payments across youth development squads and high-performance coaching right now?

Most padel clubs we speak with end up stuck between WhatsApp chats and separate booking sheets. That gets messy fast. We built Vector Academy (https://academy.sportsvector.co/) at QSTP in Doha, alongside Padel Connect, so players confirm sessions in one tap, coaches check groups in court-side, and overdue balances show up right on the roster.

Worth sending over a 2-minute walkthrough video? Reply "yes" and I'll share the link.

P.S. Vector Academy works in both English and Arabic (العربية) with local GCC currency invoicing.

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 2 (`reply_to_thread` · `71` body words)
**Subject:** `CENTRAL PADEL DUBAI / clinic RSVPs and player billing`
```text
Hi Othman,

Quick note on how training days run for coaches using Vector Academy at an operation like CENTRAL PADEL DUBAI.

Before a session starts, coaches already see exact headcounts on their phones from 1-tap parent RSVPs. Parents get an automatic check-in alert when their player arrives, and any overdue monthly balance sits right next to the player's name.

Reply "yes" if you'd like me to send the 2-minute video link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 3 (`new_thread` · `84` body words)
**Subject:** `Vector Academy pricing and subsidy for CENTRAL PADEL DUBAI`
```text
Hi Othman,

Full access to Vector Academy (https://academy.sportsvector.co/) is $300/month, or $2,000/year if billed annually (saving $1,600 a year).

That covers parent and player messaging, automated attendance check-ins, and monthly fee tracking across all squads at CENTRAL PADEL DUBAI, with no per-coach charges. Qualifying padel academies can also apply through our Vector Academy Subsidy Program (https://academy.sportsvector.co/subsidy-program), which includes a free tailored demo and full setup.

Want me to send over the 2-minute walkthrough video first? Just reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 4 (`reply_to_thread` · `79` body words)
**Subject:** `Vector Academy pricing and subsidy for CENTRAL PADEL DUBAI`
```text
Hi Othman,

A common worry for academy directors is whether switching software mid-season will slow their coaches down.

Our team imports CENTRAL PADEL DUBAI's existing spreadsheets, squad lists, and fee schedules in under 24 hours. Backed by QSTP and the QRDI Council in Doha, where our sports tech supports Aspire Zone, ProSports, and Padel Connect partner clubs, we built the mobile app so coaches need zero training on day one.

Reply "yes" if you want the 2-minute walkthrough link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 5 (`new_thread` · `78` body words)
**Subject:** `CENTRAL PADEL DUBAI / player progress cards and retention`
```text
Hi Othman,

Beyond cutting WhatsApp and fee-chasing admin, the main reason parents re-enroll each term is seeing clear progress.

Vector Academy (https://academy.sportsvector.co/) gives every player at CENTRAL PADEL DUBAI a digital progress card tracking attendance streaks and player level progression, clinic attendance streaks, and match readiness notes. Parents see real development on their phones instead of guessing how training is going.

Happy to send the 2-minute walkthrough video if you'd like a look. Just reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 6 (`reply_to_thread` · `58` body words)
**Subject:** `CENTRAL PADEL DUBAI / player progress cards and retention`
```text
Hi Othman,

I know running CENTRAL PADEL DUBAI keeps your week full, so I will stop following up here.

If simplifying parent communication, attendance, and fee collection comes up later this season, reply "yes" anytime and I'll send the video link. Or if someone else at CENTRAL PADEL DUBAI oversees operations, who would be best to speak with?

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

## Sample 3 — Seq 1 Cricket (Board / Academy + QCA/PSL Proof)
- **Contact:** `Ash Squire` (`ash@360cricketacademy.com`) | **Company:** `360 Cricket Academy` | **Sport:** `Cricket`

### Step 1 (`new_thread` · `98` body words)
**Subject:** `360 Cricket Academy / squad attendance and fee tracking`
```text
Hi Ash,

How are your coaches at 360 Cricket Academy in Sydney tracking session attendance and monthly fees across youth development squads and seasonal training camps right now?

At Sports Vector, our Crictier and Vector Vision tools already support teams across the Qatar Cricket Association, PSL franchises, PCB, and Cricket South Africa. We built Vector Academy (https://academy.sportsvector.co/) for the daily academy side. Parents confirm attendance in one tap, coaches check squads in from their phones, and unpaid fees show up right on the roster.

Worth sending a 2-minute walkthrough video? Reply "yes" and I'll share the link.

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 2 (`reply_to_thread` · `71` body words)
**Subject:** `360 Cricket Academy / squad attendance and fee tracking`
```text
Hi Ash,

Quick note on how training days run for coaches using Vector Academy at an operation like 360 Cricket Academy.

Before a session starts, coaches already see exact headcounts on their phones from 1-tap parent RSVPs. Parents get an automatic check-in alert when their player arrives, and any overdue monthly balance sits right next to the player's name.

Reply "yes" if you'd like me to send the 2-minute video link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 3 (`new_thread` · `84` body words)
**Subject:** `Vector Academy pricing and subsidy for 360 Cricket Academy`
```text
Hi Ash,

Full access to Vector Academy (https://academy.sportsvector.co/) is $300/month, or $2,000/year if billed annually (saving $1,600 a year).

That covers parent and player messaging, automated attendance check-ins, and monthly fee tracking across all squads at 360 Cricket Academy, with no per-coach charges. Qualifying cricket academies can also apply through our Vector Academy Subsidy Program (https://academy.sportsvector.co/subsidy-program), which includes a free tailored demo and full setup.

Want me to send over the 2-minute walkthrough video first? Just reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 4 (`reply_to_thread` · `82` body words)
**Subject:** `Vector Academy pricing and subsidy for 360 Cricket Academy`
```text
Hi Ash,

A common worry for academy directors is whether switching software mid-season will slow their coaches down.

Our team imports 360 Cricket Academy's existing spreadsheets, squad lists, and fee schedules in under 24 hours. Backed by QSTP and the QRDI Council in Doha, where our cricket tools support the Qatar Cricket Association, Stallions Cricket Academy, PSL franchises, and PCB, we built the mobile app so coaches need zero training on day one.

Reply "yes" if you want the 2-minute walkthrough link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 5 (`new_thread` · `80` body words)
**Subject:** `360 Cricket Academy / player progress cards and retention`
```text
Hi Ash,

Beyond cutting WhatsApp and fee-chasing admin, the main reason parents re-enroll each term is seeing clear progress.

Vector Academy (https://academy.sportsvector.co/) gives every player at 360 Cricket Academy a digital progress card tracking attendance streaks and batting, bowling, and fielding milestones alongside our Crictier and Vector Vision tools. Parents see real development on their phones instead of guessing how training is going.

Happy to send the 2-minute walkthrough video if you'd like a look. Just reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 6 (`reply_to_thread` · `58` body words)
**Subject:** `360 Cricket Academy / player progress cards and retention`
```text
Hi Ash,

I know running 360 Cricket Academy keeps your week full, so I will stop following up here.

If simplifying parent communication, attendance, and fee collection comes up later this season, reply "yes" anytime and I'll send the video link. Or if someone else at 360 Cricket Academy oversees operations, who would be best to speak with?

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

## Sample 4 — Seq 2 Follow-Up Football (Zero Fake 'Re:' + Clean Month Anchor)
- **Contact:** `Elliott Woodall` (`info@afcgc.co.uk`) | **Company:** `AFC Green Court` | **Sport:** `Football`

### Step 1 (`new_thread` · `84` body words)
**Subject:** `Following up on AFC Green Court / academy operations`
```text
Hi Elliott,

Our team sent a quick note earlier this year about AFC Green Court, so I wanted to share what is new at Vector Academy (https://academy.sportsvector.co/) for youth development squads.

Most football academies we talk to still juggle parent WhatsApp groups alongside separate fee spreadsheets. Our latest release puts 1-tap parent RSVPs, pitch-side mobile check-ins, and Paid, Due, or Overdue tuition tracking into one app. Setup takes one day.

Worth sending a 2-minute walkthrough video? Reply "yes" and I'll share the link.

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 2 (`reply_to_thread` · `61` body words)
**Subject:** `Following up on AFC Green Court / academy operations`
```text
Hi Elliott,

Wanted to share what changes on training day when coaches at AFC Green Court use Vector Academy.

Parents confirm attendance in one tap before practice, coaches check squads in on their phones in seconds, and any unpaid monthly fee is visible right on the roster without chasing bank screenshots.

Reply "yes" if you'd like the 2-minute walkthrough video link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 3 (`new_thread` · `86` body words)
**Subject:** `Vector Academy pricing and subsidy for AFC Green Court`
```text
Hi Elliott,

In case pricing or setup was on your mind for AFC Green Court, full access to Vector Academy (https://academy.sportsvector.co/) is $300/month, or $2,000/year billed annually (saving $1,600 a year).

Every squad, coach, and parent workflow is included. Qualifying football academies can also apply for our Vector Academy Subsidy Program (https://academy.sportsvector.co/subsidy-program), which includes a free tailored demo and full roster setup.

Want me to send over the 2-minute video link so you can take a quick look? Reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 4 (`reply_to_thread` · `75` body words)
**Subject:** `Vector Academy pricing and subsidy for AFC Green Court`
```text
Hi Elliott,

If switching systems mid-season sounds painful, we handle that heavy lifting for AFC Green Court.

Our onboarding team imports your current player spreadsheets, squad groups, and fee schedules in under 24 hours. Backed by QSTP and the QRDI Council in Doha, where our sports tech supports Aspire Zone, ProSports, and Texas A&M at Qatar, coaches run everything from their phones on day one.

Reply "yes" and I'll send the 2-minute walkthrough video.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 5 (`new_thread` · `76` body words)
**Subject:** `AFC Green Court / player progress cards and retention`
```text
Hi Elliott,

One detail academy owners love in Vector Academy (https://academy.sportsvector.co/) is how much easier term renewals get when parents can see progress.

Each player at AFC Green Court gets a clean digital report card combining attendance streaks with sprint times, passing accuracy, and coach feedback after each training block. Parents stay engaged all season instead of only hearing from the club when fees are due.

Reply "yes" if you'd like the 2-minute video link.

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 6 (`reply_to_thread` · `55` body words)
**Subject:** `AFC Green Court / player progress cards and retention`
```text
Hi Elliott,

I know running AFC Green Court keeps your schedule packed, so this will be my last note.

If upgrading parent communication, attendance, and fee tracking becomes a priority this season, reply "yes" anytime for the walkthrough video. Or if another director at AFC Green Court handles operations, who should I reach out to?

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

## Sample 5 — Seq 2 Follow-Up Padel
- **Contact:** `Houman Ashrafzadeh Bio` (`cardiff@padium.com`) | **Company:** `Padium` | **Sport:** `Padel`

### Step 1 (`new_thread` · `81` body words)
**Subject:** `Following up on Padium / academy operations`
```text
Hi Houman,

Our team sent a quick note in August about Padium, so I wanted to share what is new at Vector Academy (https://academy.sportsvector.co/) for high-performance coaching.

Most padel clubs we talk to still juggle WhatsApp threads alongside separate court and package sheets. Our latest release puts 1-tap player RSVPs, court-side coach check-ins, and Paid, Due, or Overdue balance tracking into one app. Setup takes one day.

Worth sending a 2-minute walkthrough video? Reply "yes" and I'll share the link.

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 2 (`reply_to_thread` · `59` body words)
**Subject:** `Following up on Padium / academy operations`
```text
Hi Houman,

Wanted to share what changes on training day when coaches at Padium use Vector Academy.

Parents confirm attendance in one tap before practice, coaches check squads in on their phones in seconds, and any unpaid monthly fee is visible right on the roster without chasing bank screenshots.

Reply "yes" if you'd like the 2-minute walkthrough video link.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 3 (`new_thread` · `84` body words)
**Subject:** `Vector Academy pricing and subsidy for Padium`
```text
Hi Houman,

In case pricing or setup was on your mind for Padium, full access to Vector Academy (https://academy.sportsvector.co/) is $300/month, or $2,000/year billed annually (saving $1,600 a year).

Every squad, coach, and parent workflow is included. Qualifying padel academies can also apply for our Vector Academy Subsidy Program (https://academy.sportsvector.co/subsidy-program), which includes a free tailored demo and full roster setup.

Want me to send over the 2-minute video link so you can take a quick look? Reply "yes".

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 4 (`reply_to_thread` · `72` body words)
**Subject:** `Vector Academy pricing and subsidy for Padium`
```text
Hi Houman,

If switching systems mid-season sounds painful, we handle that heavy lifting for Padium.

Our onboarding team imports your current player spreadsheets, squad groups, and fee schedules in under 24 hours. Backed by QSTP and the QRDI Council in Doha, where our sports tech supports Aspire Zone, ProSports, and Padel Connect partner clubs, coaches run everything from their phones on day one.

Reply "yes" and I'll send the 2-minute walkthrough video.

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```

### Step 5 (`new_thread` · `73` body words)
**Subject:** `Padium / player progress cards and retention`
```text
Hi Houman,

One detail academy owners love in Vector Academy (https://academy.sportsvector.co/) is how much easier term renewals get when parents can see progress.

Each player at Padium gets a clean digital report card combining attendance streaks with player level progression, clinic attendance streaks, and match readiness notes. Parents stay engaged all season instead of only hearing from the club when fees are due.

Reply "yes" if you'd like the 2-minute video link.

Best,
Sales Vector Team
Vector Academy by Sports Vector (https://academy.sportsvector.co/)
QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.
```

### Step 6 (`reply_to_thread` · `51` body words)
**Subject:** `Padium / player progress cards and retention`
```text
Hi Houman,

I know running Padium keeps your schedule packed, so this will be my last note.

If upgrading parent communication, attendance, and fee tracking becomes a priority this season, reply "yes" anytime for the walkthrough video. Or if another director at Padium handles operations, who should I reach out to?

Best,
Sales Vector Team
Vector Academy (https://academy.sportsvector.co/)
```
