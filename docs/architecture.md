# Architecture

Reception uses a web app in Azure; the app reads and writes a private Azure SQL database; the practice manager reads the same data in Power BI.

```mermaid
flowchart LR
    rec["Receptionist / doctor<br/>web browser"]
    mgr["Practice manager<br/>Power BI"]

    subgraph azure["Azure · Australia East · rg-clinic-lab"]
        subgraph vnet["VNet: vnet-clinic"]
            subgraph snetapp["snet-app"]
                app["Container App<br/>booking app (FastAPI)<br/>Managed Identity"]
            end
            subgraph snetdata["snet-data"]
                pe["Private Endpoint"]
            end
        end
        sql[("Azure SQL Database<br/>clinicdb (free tier)<br/>public access OFF")]
        law["Log Analytics<br/>alerts"]
    end

    gha["GitHub Actions + Terraform<br/>OIDC · manual approval"]

    rec -->|HTTPS| app
    app -->|Entra auth, no password| pe --> sql
    mgr -->|reporting view| sql
    app -->|logs| law
    sql -->|metrics| law
    gha -->|deploys| azure
```

## Components

| Component | Purpose |
|---|---|
| Container App | The booking web app; scales to zero when idle |
| Azure SQL Database | Patients, doctors, appointments; enforces the no-double-booking rule |
| Managed Identity | Lets the app log in to the database with no stored password |
| Private Endpoint + VNet + NSGs | Database reachable only from inside the clinic's network |
| Power BI | Dashboard: bookings per day, no-show rate, busiest doctor and time |
| Log Analytics | App and database monitoring, alerts if the app goes down |
| Terraform + GitHub Actions | Builds and deploys everything from code, with an approval step |

_Phases 2–4 first run with the database's firewall allowing only my IP; the private network is added in phase 5._
