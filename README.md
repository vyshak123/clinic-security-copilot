# Clinic Information System on Azure

A cloud-based appointment system for a fictional Sydney GP clinic: it prevents double bookings, records every appointment outcome, and gives the practice manager a live dashboard, all running securely and at low cost on Microsoft Azure.

> **Status:** 🚧 In progress: phases 0–2 and 4 complete (database live in Azure, Power BI dashboard built). All patient data is synthetic.

## 1. Business problem

Harbour Street Medical (fictional), a 4-doctor GP clinic, books appointments in a shared spreadsheet. The result is double bookings, no-shows nobody tracks, no view of how busy each doctor is, and patient details in a file with no access control.

This project replaces the spreadsheet with a cloud information system that:

- **Prevents double bookings**, enforced by the database itself
- **Records every outcome** (Completed, Cancelled, No-show) for reliable reporting
- **Shows the practice manager** bookings, no-show rate and busiest times in Power BI
- **Keeps patient data private and in Australia**, with no passwords in code

Full analysis: [docs/requirements.md](docs/requirements.md) (stakeholders, user stories, requirements, current vs new process).

## 2. Architecture

See [docs/architecture.md](docs/architecture.md).

## 3. Build phases

| Phase | What | Azure / tools | Status |
|---|---|---|---|
| 0 | Repo, tools, cost guardrails ($20 budget, resource group, tags) | GitHub, Azure CLI, Cost Management | ✅ Done |
| 1 | Requirements, user stories, process models, data model | Markdown, Mermaid | ✅ Done |
| 2 | Cloud database: schema, constraints, synthetic data | Azure SQL Database (free tier) | ✅ Done |
| 3 | Booking web app in a container, deployed to the cloud | Python FastAPI, Docker, Azure Container Apps | ⏳ |
| 4 | Management dashboard | Power BI | ✅ Done |
| 5 | Security: private network, no passwords | VNet, NSG, Private Endpoint, Managed Identity, RBAC | ⏳ |
| 6 | Automation: infrastructure as code + CI/CD | Terraform, GitHub Actions (OIDC, approval gate) | ⏳ |
| 7 | Operations: monitoring, alerts, cost report | Log Analytics, Azure Monitor alerts | ⏳ |

## 4. Data model

Three tables (Doctors, Patients, Appointments) and a reporting view. A **filtered unique index** stops a doctor being double-booked, while still letting cancelled slots be rebooked. Details: [docs/data-model.md](docs/data-model.md) · SQL: [database/](database/)

### Evidence: database live in Azure

Database `clinicdb` on Azure SQL (free tier, serverless, Microsoft Entra-only login), loaded with 4 doctors, 60 patients and 998 synthetic appointments.

| Status | Appointments |
|---|---|
| Completed | 505 |
| Booked | 323 |
| Cancelled | 95 |
| NoShow | 75 |

**Seed data loaded successfully in the Azure Query editor:**

![Seed data loaded: appointment counts by status](docs/screenshots/03-seed-data-loaded.jpg)

**Connected to the database with Microsoft Entra authentication:**

![Azure Query editor connected to clinicdb](docs/screenshots/01-query-editor-connected.jpg)

**Problem found and fixed:** the first seed run failed with `Incorrect syntax near 's'` because the name *Women's Health* contains an apostrophe, which ends a SQL text value early. Fixed by changing it to *Womens Health* (the SQL way is to double it: `'Women''s Health'`). See the [troubleshooting log](docs/troubleshooting.md).

![Seed error: incorrect syntax caused by an apostrophe](docs/screenshots/02-seed-error-apostrophe.jpg)

## 5. Management dashboard (Power BI)

Power BI Desktop connects to the reporting view `vw_AppointmentFacts` in Azure SQL, signing in with a **read-only** organisational account (`db_datareader`) through the database firewall. It shows total appointments, the no-show rate, appointments per day, by doctor and by hour, with a doctor filter.

![Power BI dashboard filtered to Dr Asha Rao](docs/screenshots/04-dashboard-filtered-dr-asha.jpg)

*Filtered to Dr Asha Rao: 251 appointments, 8.98% no-show rate.*

### Insights for the practice manager

| Question | Finding | Suggested action |
|---|---|---|
| What is the no-show rate? | **11.1%** of past appointments (75 of 675) | Introduce SMS reminders the day before |
| Does it differ by doctor? | **Dr Ben Carter 14.6%** and **Dr Dev Patel 14.1%**, about double **Dr Chloe Ng (6.9%)** | Target reminders and follow-up at these two doctors' patients first |
| When is the clinic busiest? | **9am–12pm**: about half of all appointments; peak at **10am** | Schedule more reception cover in the morning |
| Which day is busiest? | **Monday** (233), about 20% above other weekdays | Open extra Monday slots or add a locum |
| Who is the busiest doctor? | **Dr Dev Patel** (266 appointments) | Check workload balance across doctors |

*Insights come from the project's synthetic data, which was generated with realistic patterns (busier mornings and Mondays).*

**Measure used for the no-show rate (DAX):**

```
No-Show Rate =
DIVIDE(
    CALCULATE(COUNTROWS(vw_AppointmentFacts), vw_AppointmentFacts[Status] = "NoShow"),
    CALCULATE(COUNTROWS(vw_AppointmentFacts), vw_AppointmentFacts[Status] <> "Booked")
)
```

Future bookings are excluded because they haven't happened yet, so they can't be no-shows.

## 6. Key decisions

| Decision | Chosen | Instead of | Why |
|---|---|---|---|
| Database | Azure SQL Database (serverless, free tier) | VM running SQL Server | Fully managed, free monthly allowance, auto-pause |
| Double-booking rule | Enforced in the database (unique index) | App code only | Holds even if the app has a bug |
| App hosting | Azure Container Apps | AKS / App Service | Scales to zero, free allowance, simple |
| Database login | Microsoft Entra auth + Managed Identity | SQL username/password | No secrets to leak |
| Network | Private endpoint + NSGs | Public database endpoint | Patient data never exposed to the internet |
| Deployment | Terraform + GitHub Actions | Clicking in the portal | Repeatable, reviewed, auditable |

## 7. Cost management

- Budget alert: $20/month (50% / 80% / 100%)
- One resource group `rg-clinic-lab` in Australia East, tagged `project=clinic-lab`
- Azure SQL free tier set to **auto-pause** when the free limit is reached, so it never bills
- Paid parts (private endpoint) are created and deleted in the same session
- Final cost: _TBD_

## 8. Troubleshooting log

Real problems hit during the build and how they were fixed: [docs/troubleshooting.md](docs/troubleshooting.md)

## 9. What I would change for production

Azure Front Door with WAF, Key Vault, staff sign-in to the app with Entra ID, automated database backups policy review, multi-region failover, and a proper patient-facing booking portal.

## Repository structure

```
docs/           Requirements, data model, architecture, troubleshooting, screenshots
database/       SQL schema and synthetic seed data
app/            Booking web app (FastAPI + Docker)
dashboard/      Power BI report
infra/          Terraform
```
