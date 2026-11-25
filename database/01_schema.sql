-- Clinic Information System - database schema (Azure SQL Database)
-- Run this first. Safe to re-run: drops and recreates everything.

DROP VIEW IF EXISTS dbo.vw_AppointmentFacts;
DROP TABLE IF EXISTS dbo.Appointments;
DROP TABLE IF EXISTS dbo.Patients;
DROP TABLE IF EXISTS dbo.Doctors;
GO

CREATE TABLE dbo.Doctors (
    DoctorId   INT IDENTITY(1,1) PRIMARY KEY,
    FullName   NVARCHAR(100) NOT NULL,
    Specialty  NVARCHAR(100) NOT NULL,
    IsActive   BIT NOT NULL DEFAULT 1
);

CREATE TABLE dbo.Patients (
    PatientId   INT IDENTITY(1,1) PRIMARY KEY,
    FirstName   NVARCHAR(50)  NOT NULL,
    LastName    NVARCHAR(50)  NOT NULL,
    DateOfBirth DATE          NOT NULL,
    Phone       NVARCHAR(20)  NULL,
    Email       NVARCHAR(100) NULL,
    CreatedAt   DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT UQ_Patients_Email UNIQUE (Email)
);

CREATE TABLE dbo.Appointments (
    AppointmentId   INT IDENTITY(1,1) PRIMARY KEY,
    PatientId       INT           NOT NULL REFERENCES dbo.Patients(PatientId),
    DoctorId        INT           NOT NULL REFERENCES dbo.Doctors(DoctorId),
    StartTime       DATETIME2(0)  NOT NULL,
    DurationMinutes INT           NOT NULL DEFAULT 15,
    Reason          NVARCHAR(200) NULL,
    Status          NVARCHAR(20)  NOT NULL DEFAULT 'Booked',
    CreatedAt       DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT CK_Appointments_Status
        CHECK (Status IN ('Booked', 'Completed', 'Cancelled', 'NoShow'))
);
GO

-- FR2: a doctor can't have two active bookings at the same start time.
-- Cancelled appointments are excluded, so a cancelled slot can be rebooked.
CREATE UNIQUE INDEX UX_Appointments_NoDoubleBooking
    ON dbo.Appointments (DoctorId, StartTime)
    WHERE Status <> 'Cancelled';
GO

-- FR5: one clean view for Power BI.
CREATE VIEW dbo.vw_AppointmentFacts AS
SELECT
    a.AppointmentId,
    a.StartTime,
    CAST(a.StartTime AS DATE)        AS AppointmentDate,
    DATENAME(WEEKDAY, a.StartTime)   AS DayOfWeek,
    DATEPART(HOUR, a.StartTime)      AS HourOfDay,
    a.Status,
    CASE WHEN a.Status = 'NoShow' THEN 1 ELSE 0 END AS IsNoShow,
    a.Reason,
    d.DoctorId,
    d.FullName                       AS Doctor,
    d.Specialty,
    p.PatientId,
    DATEDIFF(YEAR, p.DateOfBirth, a.StartTime) AS PatientAge
FROM dbo.Appointments a
JOIN dbo.Doctors  d ON d.DoctorId  = a.DoctorId
JOIN dbo.Patients p ON p.PatientId = a.PatientId;
GO
