# Hospital Pack Schema (`healthcare.json`)

The Hospital pack is **data**, installed by `VerticalSeederService` into the generic tables. Nothing here is a Django model. Source: `SubModels_Schema` sheet (HM-01..HM-09, HR-01..HR-03).

Legend — **Req** = required · **Enc** = `is_sensitive_encrypted` · **List** = shown as list column.

## 1. Modules overview
| ID | module_key | Label | Storage | Default ON | Can switch OFF | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HM-01 | `contact` (extension) | Patient | CORE: Contact | Yes | No | Critical |
| HM-02 | `healthcare_departments` | Department | DYNAMIC | Yes | Yes | High |
| HM-03 | `healthcare_doctors` | Doctor | DYNAMIC | Yes | No | Critical |
| HM-04 | `healthcare_appointments` | OPD Appointment | DYNAMIC + CalendarSchedule | Yes | No | Critical |
| HM-05 | `pipeline_item` (extension) | Patient Inquiry / Treatment Case | CORE: PipelineItem | Yes | No | Critical |
| HM-06 | `healthcare_rx_labs` | Prescription & Lab Report | DYNAMIC | Yes | Yes | High |
| HM-07 | `healthcare_beds` | Bed / Ward Allocation | DYNAMIC | **No** (IPD only) | Yes | Medium |
| HM-08 | `healthcare_tpa` | Insurance / TPA Claim | DYNAMIC | **No** | Yes | Medium |
| HM-09 | billing (shared) | Treatment Estimate & Invoice | `apps/billing` | Yes | No | High |

Switching a module OFF hides menus, forms, related-list tabs and workflow actions for it. Data is kept. Other modules keep working because links are `RecordRelation` rows, not foreign keys.

Terminology map seeded: Contact → **Patient**, Account → **Clinic / TPA / Corporate**, PipelineItem → **Patient Inquiry**, Owner → **Telecaller**.

## 2. Fields per module

### HM-01 Patient (Contact `custom_data` / `encrypted_data`)
| field_key | Label | Type | Req | Enc | List | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| full_name *(core)* | Patient Name | TEXT | ✔ | | ✔ | |
| phone *(core)* | Mobile | PHONE | ✔ | | ✔ | dedup key |
| email *(core)* | Email | EMAIL | | | | |
| uhid | UHID | TEXT | | | ✔ | unique per org; auto `UHID-000001` if empty |
| dob | Date of Birth | DATE | | | | DD/MM/YYYY |
| gender | Gender | SELECT | | | ✔ | Male, Female, Other |
| blood_group | Blood Group | SELECT | | | | A+, A-, B+, B-, AB+, AB-, O+, O- |
| city | City | TEXT | | | ✔ | |
| allergies | Allergies | TEXTAREA | | ✔ | | ePHI |
| medical_history | Medical History | TEXTAREA | | ✔ | | ePHI |
| emergency_contact | Emergency Contact | PHONE | | | | |

### HM-02 Department
| field_key | Label | Type | Req | Notes |
| :--- | :--- | :--- | :--- | :--- |
| dept_name | Department | TEXT | ✔ | e.g. Orthopaedics, Cardiology |
| code | Code | TEXT | | |
| branch | Branch | LOOKUP → branch | | |
| head_doctor | Head Doctor | LOOKUP → healthcare_doctors | | |
| is_active | Active | BOOLEAN | | default true |

### HM-03 Doctor
| field_key | Label | Type | Req | Notes |
| :--- | :--- | :--- | :--- | :--- |
| doctor_name | Doctor Name | TEXT | ✔ | |
| registration_no | Medical Reg. No. | TEXT | ✔ | |
| department | Department | LOOKUP → healthcare_departments | | optional if departments OFF |
| specialty | Specialty | TEXT | | |
| qualification | Qualification | TEXT | | |
| consultation_fee | Consultation Fee (₹) | DECIMAL | | |
| slot_duration_mins | Slot Duration | SELECT | ✔ | 10, 15, 30 |
| linked_user | Login User | LOOKUP → user | | links to `CalendarSchedule.owner_user_id` & availability rules |
| bio | Bio | TEXTAREA | | |

### HM-04 OPD Appointment
| field_key | Label | Type | Req | Notes |
| :--- | :--- | :--- | :--- | :--- |
| patient | Patient | LOOKUP → contact | ✔ | |
| doctor | Doctor | LOOKUP → healthcare_doctors | ✔ | |
| inquiry | Inquiry | LOOKUP → pipeline_item | | set when booked from lead |
| branch | Branch | LOOKUP → branch | ✔ | |
| slot_datetime | Slot | DATETIME | ✔ | mirrored in `CalendarSchedule.start_at` |
| token_no | Token No. | NUMBER | | auto per doctor/day |
| visit_type | Visit Type | SELECT | ✔ | OPD, Tele-consult, Follow-up |
| status | Status | SELECT | ✔ | Booked, Checked-In, Completed, No-Show, Cancelled (mirrors calendar status) |
| triage_notes | Triage Notes | TEXTAREA | | |
| consultation_notes | Consultation Notes | TEXTAREA | | **Enc**, Doctor EDIT only |

### HM-05 Patient Inquiry / Treatment Case (PipelineItem `custom_data`)
| field_key | Label | Type | Req | Notes |
| :--- | :--- | :--- | :--- | :--- |
| title, contact, stage, owner, branch, source, campaign *(core)* | | | ✔ | |
| treatment_type | Treatment / Concern | SELECT | | editable options (Knee pain, Cardiac check-up, IVF, …) |
| preferred_doctor | Preferred Doctor | LOOKUP → healthcare_doctors | | |
| preferred_date | Preferred Date | DATE | | |
| estimated_amount *(core `amount`)* | Estimated Amount (₹) | DECIMAL | | |
| lost_reason | Lost Reason | SELECT | | Price, Distance, Chose other hospital, Not reachable, Not interested |
| original_source / utm_* *(core `original_attribution`)* | | frozen | | read-only everywhere |

### HM-06 Prescription & Lab Report
| field_key | Label | Type | Req | Notes |
| :--- | :--- | :--- | :--- | :--- |
| patient | Patient | LOOKUP → contact | ✔ | |
| appointment | Appointment | LOOKUP → healthcare_appointments | | |
| doctor | Doctor | LOOKUP → healthcare_doctors | ✔ | |
| report_type | Type | SELECT | ✔ | Prescription, Lab Report, Imaging |
| clinical_notes | Clinical Notes | TEXTAREA | | **Enc** |
| lab_files | Files | FILE | | attachment category `lab_report` |
| report_date | Report Date | DATE | ✔ | |

### HM-07 Bed / Ward Allocation (OFF by default)
| field_key | Label | Type | Req | Notes |
| :--- | :--- | :--- | :--- | :--- |
| ward_name | Ward | TEXT | ✔ | |
| bed_no | Bed No. | TEXT | ✔ | |
| bed_type | Bed Type | SELECT | ✔ | General, Semi-Private, Private, ICU |
| status | Status | SELECT | ✔ | Available, Occupied, Cleaning, Blocked |
| patient | Patient | LOOKUP → contact | | |
| admit_date / discharge_date | Admit / Discharge | DATETIME | | |

### HM-08 Insurance / TPA Claim (OFF by default)
| field_key | Label | Type | Req | Notes |
| :--- | :--- | :--- | :--- | :--- |
| patient | Patient | LOOKUP → contact | ✔ | |
| tpa_account | TPA / Insurer | LOOKUP → account | ✔ | |
| treatment_case | Treatment Case | LOOKUP → pipeline_item | | |
| policy_no | Policy No. | TEXT | ✔ | **Enc** |
| preauth_amount / approved_amount | Pre-auth / Approved (₹) | DECIMAL | | |
| claim_status | Claim Status | SELECT | ✔ | Submitted, Query, Approved, Rejected, Settled |

### HM-09 Treatment Estimate & Invoice
Uses `billing_quoteestimate` with `target_module = "pipeline_item"`. Line items, installments and payments follow the generic billing tables (see Data Dictionary §8). Default numbering `EST/{YYYY}/{seq}`, receipts `RCPT/{YYYY}/{seq}`.

## 3. Relations seeded
| relation_key | Source → Target | Type | Related-list tab on source |
| :--- | :--- | :--- | :--- |
| patient_inquiries | contact → pipeline_item | 1:N | Inquiries |
| patient_appointments | contact → healthcare_appointments | 1:N | Appointments |
| patient_reports | contact → healthcare_rx_labs | 1:N | Reports |
| doctor_appointments | healthcare_doctors → healthcare_appointments | 1:N | Appointments |
| department_doctors | healthcare_departments → healthcare_doctors | 1:N | Doctors |
| inquiry_appointments | pipeline_item → healthcare_appointments | 1:N | Appointments |
| patient_beds | contact → healthcare_beds | 1:N | Bed History |
| patient_claims | contact → healthcare_tpa | 1:N | Insurance Claims |

## 4. Stages & Blueprint (module `pipeline_item`)
| # | Stage | Category | Color |
| :--- | :--- | :--- | :--- |
| 1 | New Inquiry *(default)* | OPEN | #0d6efd |
| 2 | Contacted | IN_PROGRESS | #6f42c1 |
| 3 | OPD Booked | IN_PROGRESS | #fd7e14 |
| 4 | No-Show | IN_PROGRESS | #6c757d |
| 5 | Consulted | IN_PROGRESS | #20c997 |
| 6 | Treatment Advised | IN_PROGRESS | #0dcaf0 |
| 7 | Estimate Shared | IN_PROGRESS | #ffc107 |
| 8 | Treatment Confirmed | WON | #198754 |
| 9 | Lost | LOST | #dc3545 |

| Transition | From → To | Allowed roles | Required fields | Required files |
| :--- | :--- | :--- | :--- | :--- |
| Mark Contacted | New Inquiry → Contacted | Telecaller, Admin | (a CALL activity logged) | — |
| Book OPD | Contacted / No-Show → OPD Booked | Telecaller, Admin | preferred_doctor, preferred_date (creates appointment) | — |
| Mark No-Show | OPD Booked → No-Show | Telecaller, Doctor, Admin | — | — |
| Consultation Done | OPD Booked → Consulted | Doctor, Admin | (appointment status = Completed) | — |
| Advise Treatment | Consulted → Treatment Advised | Doctor, Admin | treatment_type | — |
| Share Estimate | Treatment Advised → Estimate Shared | Admin, Billing | amount (estimate exists) | — |
| Confirm Treatment | Estimate Shared → Treatment Confirmed | Admin, Billing | (≥ 1 payment recorded) | — |
| Mark Lost | any OPEN/IN_PROGRESS → Lost | Telecaller, Admin | lost_reason | — |

Rules in parentheses are **condition checks** run by the `TransitionExecutor` (pack defines them as named validators: `has_activity:CALL`, `appointment_status:Completed`, `has_quote`, `has_payment`).

## 5. Roles seeded
| Role | scope | default_workspace | Capabilities (summary) |
| :--- | :--- | :--- | :--- |
| Hospital Admin (HR-01) | ALL | `admin_center` | all `*.manage`, `analytics.view`, `audit.view`, `plugins.manage`, `imports.manage`, `billing.manage` |
| Telecaller (HR-02) | OWN | `lead_desk` | `leads.view/create/edit`, `patients.view/create/edit`, `activities.*`, `followups.*`, `appointments.book`, `kanban.view`, `stages.move` |
| Doctor (HR-03) | OWN | `opd_queue` | `opd.view_own_queue`, `appointments.update_status`, `calendar.view_own`, `clinical_notes.edit`, `patients.view`, `availability.manage_own` |

Field permissions seeded as in [Personas_and_Roles.md §4](../01_PROJECT_OVERVIEW/Personas_and_Roles.md#4-field-level-access).

## 6. Workflows & notifications seeded
| Key | Trigger | Action | Default |
| :--- | :--- | :--- | :--- |
| `assign_new_lead` | record.created (pipeline_item) | Round-robin assign among Telecallers of the branch | ON |
| `welcome_whatsapp` | record.created, source in (Meta, Google, Website) | Send WhatsApp template `patient_welcome` | OFF until WhatsApp connected |
| `first_call_followup` | record.created | Create FOLLOWUP due in 15 min for owner | ON |
| `opd_reminder_patient_1h` | 60 min before appointment | WhatsApp to patient | OFF until connected |
| `opd_reminder_doctor_1h` | 60 min before appointment | In-app to doctor | ON |
| `followup_overdue` | follow-up overdue 30 min | In-app to telecaller (+ manager) | ON |
| `installment_due_3d` | 3 days before installment due | WhatsApp/Email + payment link | OFF until connected |

## 7. Dashboard widgets seeded
Leads today / this week by source · Funnel by stage category · Meta/Google CPL · OPD appointments today per doctor · No-show rate · Telecaller calls & conversions · Revenue collected vs pending.

## 8. Pack JSON structure (excerpt)
```json
{
  "key": "healthcare",
  "version": "1.0.0",
  "terminology": {"contact": {"singular": "Patient", "plural": "Patients"},
                  "pipeline_item": {"singular": "Patient Inquiry", "plural": "Patient Inquiries"}},
  "modules": [
    {"module_key": "healthcare_doctors", "label_singular": "Doctor", "label_plural": "Doctors",
     "storage": "DYNAMIC", "icon": "person-badge", "default_active": true, "can_disable": false,
     "fields": [
       {"field_key": "doctor_name", "label": "Doctor Name", "field_type": "TEXT", "is_required": true, "is_list_column": true},
       {"field_key": "slot_duration_mins", "label": "Slot Duration", "field_type": "SELECT",
        "options": {"choices": ["10", "15", "30"]}, "is_required": true}
     ]}
  ],
  "relations": [{"relation_key": "doctor_appointments", "source_module": "healthcare_doctors",
                 "target_module": "healthcare_appointments", "relation_type": "1:N"}],
  "pipelines": [{"module_key": "pipeline_item",
                 "stages": [{"name": "New Inquiry", "category": "OPEN", "color": "#0d6efd", "is_default": true}],
                 "transitions": [{"label": "Mark Lost", "from": "*", "to": "Lost",
                                  "allowed_roles": ["Telecaller", "Hospital Admin"], "required_fields": ["lost_reason"]}]}],
  "roles": [{"name": "Doctor", "scope": "OWN", "default_workspace": "opd_queue", "capabilities": ["opd.view_own_queue"]}],
  "field_permissions": [{"role": "Telecaller", "module_key": "contact", "field_key": "medical_history", "access": "HIDDEN"}],
  "workflows": [], "notification_rules": [], "dashboard_widgets": []
}
```
The pack file is validated against a JSON Schema (`packs/pack.schema.json`) in CI. Installing twice is a no-op (idempotent by keys).

## 9. Other packs (same structure)
| Pack | Main modules | Example stages |
| :--- | :--- | :--- |
| `education.json` | Courses, Batches, Demo Classes, Faculty, Fee plan | New Inquiry → Counselor Call → Demo Booked → Demo Attended → Fee Quoted → Enrolled / Lost |
| `construction.json` | Sites, Site Visits, BOQ, Milestones | Inquiry → Site Survey → Survey Uploaded (file required) → BOQ Sent → Negotiation → Contract Signed / Lost |
| `b2b_sales.json` | Products, Proposals | Lead → Qualified → Proposal → Negotiation → Won / Lost |
