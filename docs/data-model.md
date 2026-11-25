# Data model

```mermaid
erDiagram
    DOCTORS ||--o{ APPOINTMENTS : "sees"
    PATIENTS ||--o{ APPOINTMENTS : "books"

    DOCTORS {
        int DoctorId PK
        nvarchar FullName
        nvarchar Specialty
        bit IsActive
    }
    PATIENTS {
        int PatientId PK
        nvarchar FirstName
        nvarchar LastName
        date DateOfBirth
        nvarchar Phone
        nvarchar Email
        datetime2 CreatedAt
    }
    APPOINTMENTS {
        int AppointmentId PK
        int PatientId FK
        int DoctorId FK
        datetime2 StartTime
        int DurationMinutes
        nvarchar Reason
        nvarchar Status
        datetime2 CreatedAt
    }
```

## Tables

| Table | Holds | Key rules |
|---|---|---|
| `Doctors` | The clinic's 4 doctors | `IsActive` lets a doctor leave without deleting history |
| `Patients` | Synthetic patient records | Email is unique |
| `Appointments` | Every booking and its outcome | `Status` must be Booked, Completed, Cancelled or NoShow |

## Design decisions

| Decision | Why |
|---|---|
| **Filtered unique index** on `(DoctorId, StartTime)` where `Status <> 'Cancelled'` | Enforces FR2 in the database itself: a doctor can't have two active bookings at the same time, but a cancelled slot can be rebooked. The rule holds even if the app has a bug |
| `CHECK` constraint on `Status` | Only valid outcomes can be stored, so reports are reliable |
| Status values instead of deleting cancelled rows | Keeps history for no-show and cancellation analysis |
| Reporting view `vw_AppointmentFacts` | Power BI reads one clean view instead of joining tables itself |
| `datetime2` in clinic local time (Sydney) | Simple for a single-site clinic; noted as a limitation for multi-site |
