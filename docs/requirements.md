# Requirements — Clinic Information System

## 1. Business problem

Harbour Street Medical (fictional) is a 4-doctor GP clinic in Sydney. Reception books appointments in a shared spreadsheet. This causes:

- **Double bookings** — two patients booked into the same doctor's slot
- **Untracked no-shows** — nobody knows how many patients miss appointments or which slots are wasted
- **No management view** — the practice manager can't see how busy each doctor is or when demand peaks
- **Privacy risk** — patient details sit in a file that is copied, emailed and never access-controlled

**Goal:** replace the spreadsheet with a secure cloud information system that prevents double bookings, records every appointment outcome, and gives the practice manager a live dashboard.

All patient data in this project is synthetic.

## 2. Stakeholders

| Stakeholder | Needs from the system |
|---|---|
| Receptionist | Book, view and cancel appointments quickly without clashes |
| Doctor | See today's list of patients |
| Practice manager | Utilisation, no-show rate and busiest times to plan staffing |
| Patient | A confirmed time with the right doctor |
| Clinic owner / IT | Low cost, secure, no patient data on the public internet |

## 3. User stories

| ID | As a… | I want to… | So that… | Priority |
|---|---|---|---|---|
| US1 | Receptionist | book an appointment for a patient with a doctor at a time | the patient has a confirmed slot | Must |
| US2 | Receptionist | be stopped from booking a slot that's already taken | double bookings can't happen | Must |
| US3 | Receptionist | cancel an appointment | the slot is freed for someone else | Must |
| US4 | Receptionist | mark an appointment as completed or no-show | outcomes are recorded | Must |
| US5 | Doctor | see my appointments for today | I can prepare for each patient | Should |
| US6 | Practice manager | see bookings per day, no-show rate and busiest slots on a dashboard | I can plan staffing and reduce wasted slots | Must |

## 4. Functional requirements

| ID | Requirement | Story |
|---|---|---|
| FR1 | Store patients, doctors and appointments in a relational database | US1 |
| FR2 | Reject a booking if the doctor already has an active appointment at that start time | US2 |
| FR3 | Appointment status is one of: Booked, Completed, Cancelled, NoShow | US3, US4 |
| FR4 | List appointments filtered by doctor and date | US5 |
| FR5 | Provide a reporting view for the dashboard | US6 |

## 5. Non-functional requirements

| ID | Requirement | How it's met |
|---|---|---|
| NFR1 | Runs in Australia (data residency) | All resources in Azure Australia East |
| NFR2 | No database passwords in code | Microsoft Entra authentication, Managed Identity (phase 5) |
| NFR3 | Database not reachable from the internet | Private endpoint (phase 5) |
| NFR4 | Running cost under AUD $15/month | Azure SQL free tier, Container Apps free allowance, $20 budget alert |
| NFR5 | Repeatable deployment | Terraform + GitHub Actions (phase 6) |

## 6. Process — current vs new

**Current (spreadsheet):**

```mermaid
flowchart LR
    A[Patient calls] --> B[Receptionist opens spreadsheet]
    B --> C{Slot looks free?}
    C -->|yes| D[Type booking in row]
    C -->|no| E[Offer another time]
    D --> F[(Shared spreadsheet<br/>no clash check, no history)]
    F -.->|often| G[Double booking discovered on the day]
```

**New (information system):**

```mermaid
flowchart LR
    A[Patient calls] --> B[Receptionist uses booking app]
    B --> C{Database: slot free?}
    C -->|yes| D[Booking saved]
    C -->|no| E[App blocks it and asks for another time]
    D --> F[(Azure SQL<br/>every outcome recorded)]
    F --> G[Power BI dashboard<br/>no-shows, busiest times]
```

## 7. Success measures

- 0 double bookings, enforced by the database
- 100% of past appointments have an outcome (Completed, Cancelled or NoShow)
- Practice manager can answer "what's our no-show rate?" in under 10 seconds
