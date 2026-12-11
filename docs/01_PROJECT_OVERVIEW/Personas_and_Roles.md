# Personas & Roles — Hospital-First

Roles are **data, not code**. Every role below is a row in `CustomRole` with a `capabilities` JSON and a record `scope`. The three hospital roles are *starter templates* seeded by `healthcare.json`; a Hospital Admin can rename, edit, clone or delete them. No Python or template code ever checks `role == "Doctor"`; it checks capabilities such as `opd.view_own_queue`.

---

## 1. Platform-level persona
| Persona | Who | Scope | Phase 1 screens |
| :--- | :--- | :--- | :--- |
| SaaS Super Admin | Our company operator | All organizations (bypasses RLS via a separate DB role, every action audited) | Org list, create/suspend org, assign plan & entitlements, vertical pack registry, system health |

## 2. Hospital starter roles

### HR-01 — Hospital Admin
| Item | Detail |
| :--- | :--- |
| Who | Hospital owner, administrator, IT/operations head |
| Record scope | `ALL` (all branches) |
| Landing page | Admin Control Center |
| Key capabilities | Business setup, branches, working hours, terminology mapper, module ON/OFF · role builder & permission matrix · field permissions · custom modules/fields · custom stages & Blueprint rules · imports & import history · plugin store (Meta, Google, Webform) · analytics · user logs · billing configuration |
| Daily tasks | Check lead source ROI and funnel, review user activity logs, add staff, tune stages and reminders |
| Cannot | Access other organizations' data (RLS) |

### HR-02 — Telecaller / Front-Desk
| Item | Detail |
| :--- | :--- |
| Who | Call-centre staff, receptionists handling patient inquiries |
| Record scope | `OWN` (assigned leads) — Admin may widen to `BRANCH` |
| Landing page | Lead Management Desk |
| Key capabilities | View/create/edit assigned leads & patients · log calls, notes, WhatsApp/Email templates · follow-up boards (Today / Upcoming / Overdue) · move leads across stages (subject to Blueprint) · Kanban · Book OPD appointment · profile |
| Hidden | Admin setup, plugins, user logs, billing configuration, analytics (except own KPIs), encrypted clinical fields |
| Daily tasks | Call new Meta/Google/web leads, record outcome, schedule follow-ups, book OPD slots |

### HR-03 — Doctor / Specialist
| Item | Detail |
| :--- | :--- |
| Who | Consultants and specialists with a login |
| Record scope | `OWN` (own appointments and linked patients) |
| Landing page | OPD Queue (Today) |
| Key capabilities | Own OPD queue · interactive calendar (own) · update consultation status (Checked-In, Completed, No-Show) · write encrypted clinical notes / prescriptions · view linked patient profile incl. sensitive fields (each read audited) · slot settings & leave · notifications · profile |
| Hidden | Telecaller bulk queues, other doctors' patients (unless scope widened), admin & billing setup |
| Daily tasks | See today's patients with token numbers, consult, update status and notes, block leave dates |

### Optional roles an Admin can create (examples)
| Role | Built from | Typical scope |
| :--- | :--- | :--- |
| Branch Manager | Telecaller + analytics + reassign | `BRANCH` |
| Billing Executive | Quotes, installments, payments | `BRANCH` |
| Marketing Manager | Plugins, campaign analytics (read) | `ALL`, no clinical fields |

## 3. Record scope rules
| Scope | Sees records where |
| :--- | :--- |
| `OWN` | `owner_id = me` |
| `TEAM` | owner is me or anyone below me in the `reports_to` tree |
| `BRANCH` | `branch_id` is in my assigned branches |
| `ALL` | any record in my organization |

Scope is evaluated in the **services layer** and applied identically to web views, Kanban, exports and the REST API.

## 4. Field-level access
Per role × module × field: `HIDDEN`, `READ_ONLY` or `EDIT`. Hospital defaults:

| Field group | Admin | Telecaller | Doctor |
| :--- | :--- | :--- | :--- |
| Patient identity (name, phone, UHID) | EDIT | EDIT | READ_ONLY |
| Clinical (`medical_history`, `allergies`, `clinical_notes`) — encrypted | READ_ONLY | HIDDEN | EDIT |
| Attribution (`original_source`, `utm_*`) | READ_ONLY | READ_ONLY | HIDDEN |
| Billing amounts | EDIT | READ_ONLY | HIDDEN |

## 5. Main user journeys (Hospital)
1. **Ad lead to OPD:** Meta lead arrives → auto-assigned (round-robin) to Telecaller → WhatsApp welcome sent → Telecaller calls, logs outcome → books OPD slot with Doctor → stage moves to *OPD Booked* (Blueprint requires doctor + slot) → patient and doctor get 1-hour reminder.
2. **Consultation:** Doctor opens OPD queue → marks Checked-In → writes encrypted notes → marks Completed → stage moves to *Consulted* → optional treatment estimate created.
3. **Treatment & payment:** Admin/Billing creates treatment quote → installment schedule → payment links sent → reminders before due dates → receipts as PDF.
4. **Onboarding:** Super Admin creates org → Hospital Admin runs onboarding wizard → selects Hospital pack → adds branches, doctors, telecallers → connects Meta Lead Ads → live in < 5 minutes.

## 6. Same roles in other industries (same engine)
| Hospital | Education | Construction | B2B |
| :--- | :--- | :--- | :--- |
| Hospital Admin | Institute Admin | Company Admin | Sales Admin |
| Telecaller | Admissions Counselor | Inside Sales | Sales Rep |
| Doctor | Faculty / Trainer | Site Engineer | Account Manager |
