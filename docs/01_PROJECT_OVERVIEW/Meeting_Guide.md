# Company Meeting Preparation Guide: Pitch, Features & Questions to Ask

> **Status (11/12/2026):** Already decided — Hospital-first (Q3 partly), team of 2 devs (Q6). Still open — see "Open decisions" in [00_EXECUTIVE_SUMMARY](../00_EXECUTIVE_SUMMARY/README.md#8-open-decisions-need-company-answers).

Use this guide in your meeting with your boss / leadership / product team so you look completely prepared, explain **how Zoho handles multi-industry CRM**, prevent repeating `zappcodecrm`'s mistakes, and get clear answers before development starts.

---

## Part 1: How to Present the Vision in the Meeting (5-Minute Talking Points)

1. **Why `zappcodecrm` Got Complicated (The Core Lesson):**
   > *"In our earlier CRM (`zappcodecrm`), we named the core tenant `Hospital`, hardcoded medical choices on `User`, pushed Academy & Hospital fields into a 1,700-line `Lead` model, and duplicated `hospital/` vs `academy/` views and HTML templates. Every time we added a new industry or client twist, complexity exploded."*
2. **How Zoho Solves This (What We Should Copy):**
   > *"Zoho does NOT build separate codebases for hospitals, coaching classes, and construction companies. It runs **one generic multi-tenant core** controlled by **metadata** (Custom Modules, Custom Fields, Blueprint stage rules, Roles) and ships **1-Click Industry Vertical Packs** on top."*
3. **What We Can Build & Offer Across Platforms:**
   - **Phase 1 (Core SaaS Launch):** Schema-driven Web CRM + Full REST API + Blueprint Process Rules + Async Workflows + Email/WhatsApp Adapters + Quotes/BOQ/Installments + 4 Industry Packs (**Healthcare, Education, Construction, B2B Sales**).
   - **Phase 2 (Growth Surfaces):** Self-service **Portals** (Patients, Students/Parents, Construction Clients) + **Mobile App** (offline mode + GPS site check-in) + Live Telephony/Two-way WhatsApp.
   - **Phase 3 (Enterprise/Scale):** Visual Canvas UI builder, Marketplace plugins, Automated SaaS billing, AI Lead Scoring.

---

## Part 2: Critical Questions You MUST Ask the Company in the Meeting

### Category A: Product Strategy & Business Model
1. **"Are we building a self-serve SaaS product for the open market, or primarily for our own agency clients first?"**
   - *Why ask:* Determines how polished self-serve signup, onboarding wizards, and billing need to be in Phase 1.
   - *If SaaS-first:* Prioritize onboarding UX, plan limits, and documentation.
   - *If Agency-clients-first:* Prioritize `zappcodecrm` migration and the 3 pilot Vertical Packs, while keeping the SaaS architecture intact.
2. **"How will we price and package this (Free / Standard / Pro / Enterprise like Zoho, or per-industry pricing)?"**
   - *Why ask:* Directly decides what feature flags (`entitlements`) we build into `Organization` (e.g., Blueprint locked to Pro tier, Sensitive Encryption locked to Enterprise tier).

### Category B: Industries & Pilot Customers
3. **"Which exact 1–2 pilot clients (or internal teams) will test Phase 1 first—Hospital, Coaching Class, or Construction?"**
   - *Why ask:* We are shipping 3–4 vertical packs, but knowing who tests *live first* tells us which Vertical Pack JSON and legacy data mapper to validate deepest first.
4. **"Do we have sample real workflows/Excel sheets from a Construction client yet (like we did for Academy/Hospital)?"**
   - *Why ask:* For Academy and Hospital, we already know the real fields from `zappcodecrm`. Getting 1 real Construction BOQ/site-visit workflow ensures `construction.json` fits real users on Day 1.
5. **"Are there any strict compliance requirements for our Hospital clients (HIPAA, Indian DPDP Act, ABDM)?"**
   - *Why ask:* Determines whether encrypted sensitive fields + consent tracking + strict audit exports are mandatory on Day 1 of pilot launch.

### Category C: Tech, Team & Timeline Reality
6. **"How many developers (Backend Django, Frontend HTMX/CSS, QA, DevOps) are assigned to this project, and for how many months?"**
   - *Why ask:* Our Phase 1 roadmap assumes ~12 weeks with a focused small team (e.g., 2 Backend/Full-stack Django devs + 1 Frontend/UI + 1 QA/PM). If it's 1 developer, we must adjust milestone dates realistically!
7. **"Will the company commit to a 'No Custom Code Hacks per Client' rule?"**
   - *Why ask:* This is the #1 question to protect the codebase. Get agreement from your boss up front: *"If a client asks for a custom field, module, or stage, we configure it in Metadata/Blueprint—we never hardcode client-specific tables into core."*

### Category D: Third-Party Costs & Integrations
8. **"For WhatsApp, SMS (DLT), Email, and Cloud Telephony (Calling), will clients bring their own API keys (BYOK), or will our company buy a master account and resell credits?"**
   - *Why ask:* Massively affects architecture, billing, legal liability, and Phase 1 vs Phase 2 effort. *(Recommend BYOK in Phase 1!)*
9. **"Which payment gateway & lead ad integrations are must-haves in Phase 1 (Meta Lead Ads, Google Ads, Website forms, Razorpay/Stripe)?"**
   - *Why ask:* Meta Ads already existed in `zappcodecrm` (`meta_ads/`)—confirming whether Meta Ads + Razorpay/Payment Links are needed in Phase 1 avoids late surprises.
10. **"Who will manage hosting, PostgreSQL backups, Redis/Celery workers, and server security in production?"**
    - *Why ask:* Moving from `db.sqlite3` (`zappcodecrm` dev) to production PostgreSQL + RLS + Redis + Celery requires real DevOps setup and server budget.

---

## Part 3: Red Flags to Watch Out For (And How to Respond Politely)

| If Someone in the Meeting Says... | Why It's Dangerous | Recommended Response |
| :--- | :--- | :--- |
| *"Just take `zappcodecrm` and add Construction tables quickly."* | Repeats the exact bug that broke `zappcodecrm`; 3 industries hardcoded together will become unmaintainable. | *"Adding Construction into `zappcodecrm` will break existing Hospital/Academy screens and triple bug-fixing time. Building a clean Metadata Core takes a few weeks up front, then adding any new industry takes 1 day via JSON config."* |
| *"We want Web + Android + iOS + Patient Portal + AI + Telephony all in 1 month."* | Guaranteed failure / half-broken product (just like `zappcodecrm`'s roadmap section). | *"Let's use a 3-Phase plan: Phase 1 delivers a rock-solid Web CRM + REST API + Vertical Packs in ~12 weeks; Phase 2 plugs Mobile & Portals directly onto that API."* |
| *"Let's skip automated tests to move faster."* | In a multi-tenant SaaS, one missing filter can leak Hospital A's patient data to Hospital B. | *"We only need focused automated tests on Tenant RLS isolation, Blueprint gates, and Vertical seeders—those prevent catastrophic client bugs."* |
