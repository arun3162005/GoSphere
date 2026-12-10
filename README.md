# GoSphere – Intelligent Fleet Leasing & Optimization System

GoSphere is a full-stack fleet leasing application for South India, built as the BCA Semester 6 project by **Arun P Georgekutty (Roll No. 18)**. It brings customer, admin, and coach-operator workflows into one application with clear INR tariffs, date-time availability, identity checks, and documented vehicle handovers.

## What it includes

- **Fleet catalog:** 36 demo vehicles, including cars, two-wheelers, and 17–45 seat tourist coaches across Kochi, Kottayam, Trivandrum, Calicut, Thrissur, Alappuzha, Kannur, Kollam, and Coimbatore.
- **Leasing checkout:** time-window quote, live overlap check, weekly (10%) and 14-day extended (18%) tariff reductions, chauffeur/delivery fees, itemized 18% GST, and refundable deposit.
- **Concurrency-safe booking:** MySQL InnoDB transaction locks the vehicle row with `SELECT ... FOR UPDATE`, checks overlapping confirmed/active leases, and inserts the reservation atomically.
- **Customer portal:** separate Driving License and Government ID uploads, booking invoices, wishlist, and post-lease reviews.
- **Admin portal:** KYC and operator-permit review, fleet/service interval dashboard, pickup/return handover, mileage settlement, damage liability cap, insurance balance, claim fee, and deposit refund.
- **Coach operator portal:** permit-gated coach submission, 17–45 seat limits, admin approval, lease ledger, and 10% platform commission.
- **Vehicle viewing:** local vehicle SVGs, local cabin panorama demo, Pannellum v2.5.7 when its CDN is reachable, plus an exterior turntable fallback.

## Architecture

| Layer | Implementation |
|---|---|
| Frontend | HTML5, CSS3, Tailwind CDN, vanilla JavaScript; Chart.js is intentionally not required by the admin pages |
| API | Python 3.10+, FastAPI, Pydantic, Uvicorn |
| Identity | PyJWT role-based bearer tokens and bcrypt password hashes |
| Uploads | `python-multipart`, stored privately under `uploads/kyc/` and served through a role-checked API route |
| Database | MySQL 8 / XAMPP MariaDB compatible, `gosphere_db`, InnoDB |

The application has no external paid service dependencies. The Tailwind and Pannellum CDNs enhance the UI/viewer; local CSS and vehicle assets remain available if a CDN is unreachable.

## Windows setup (XAMPP)

1. Install Python 3.10+ and XAMPP with MySQL/MariaDB. Start **MySQL** from the XAMPP Control Panel.
2. Open a terminal in the repository root and create a virtual environment:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Import the schema and demo data. This script drops/recreates the GoSphere tables inside `gosphere_db`; back up any existing GoSphere data first.

   ```powershell
   cmd.exe /c "C:\xampp\mysql\bin\mysql.exe -u root < database\schema.sql"
   ```

   For a protected local MySQL account, add `-p` and set the application connection variables to match.

4. Configure the API environment if your local database credentials differ from XAMPP defaults:

   ```powershell
   $env:MYSQL_HOST = "127.0.0.1"
   $env:MYSQL_PORT = "3306"
   $env:MYSQL_USER = "root"
   $env:MYSQL_PASSWORD = ""
   $env:MYSQL_DATABASE = "gosphere_db"
   $env:JWT_SECRET = "replace-this-with-a-long-random-local-secret"
   ```

5. Start the application from the repository root:

   ```powershell
   python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   ```

6. Visit `http://127.0.0.1:8000/`. API documentation is at `http://127.0.0.1:8000/docs`.

### Demo accounts

All seeded accounts use **`Pass@123`** for the classroom demo:

| Role | Email |
|---|---|
| Admin | `admin@gosphere.in` |
| Customer | `arun@gosphere.in` |
| Customer | `priya@gosphere.in` |
| Customer (documents pending) | `rahul@gosphere.in` |
| Coach operator | `kerala.coaches@gosphere.in` |
| Coach operator | `royal.yatris@gosphere.in` |

Demo credentials and the development JWT default are for local presentation only. Replace secrets and demo passwords before any deployment with real customer records.

## Main API routes

- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/kyc`
- `GET /api/vehicles`, `GET /api/vehicles/{id}`, `GET /api/vehicles/{id}/availability`
- `POST /api/bookings/quote`, `POST /api/bookings`, `GET /api/bookings/my`
- `POST /api/wishlists/toggle`, `GET /api/wishlists/my`, `POST /api/reviews`
- `GET /api/admin/analytics`, `GET /api/admin/kyc-pending`, `PATCH /api/admin/kyc/{user_id}`
- `POST /api/admin/bookings/{id}/pickup`, `POST /api/admin/bookings/{id}/return`
- `GET /api/operator/dashboard`, `POST /api/operator/buses`
- `GET /api/buses/ranked`

## Leasing rules

- All prices, GST, commissions, deposits, and claim amounts are denominated in **₹ (INR)**.
- Tariff slab: 1–6 days daily rate; 7–13 days receive 10% off; 14+ days receive 18% off.
- GST is itemized at 18% on the taxable subtotal. Refundable security deposit is itemized separately.
- Doorstep delivery is ₹350. Chauffeur fee is per day and vehicle-specific.
- Self-drive checkout needs an approved Driving License and Government ID. Chauffeur checkout needs an approved Government ID. Tourist coaches require chauffeur mode.
- Standard damage liability cap is ₹5,000; luxury cap is ₹15,000. Chauffeur-led leases carry ₹0 lessee damage liability. Claims above the cap add a ₹1,500 processing fee. Excess distance is charged using the fleet record’s per-km rate after its daily free-km allowance.
- Coach operators must have an approved operator permit. Coach listings are held for admin approval and support 17–45 seats. Completed coach bookings accrue a 10% platform commission.

## Viva / demonstration metrics

- Seed inventory: **36 vehicles**, 6 role-based demo accounts, 8 example bookings, wishlist entries, and star reviews.
- Fleet mix: 31 cars, 2 two-wheelers, and 3 tourist coaches; 3 seeded coaches have demo 360° media.
- Pricing examples: 10% saving at 7 days, 18% saving at 14 days, plus a transparent 18% GST line.
- Demonstrate overlap protection by submitting two concurrent requests for one vehicle/time window; the first confirms and the second receives HTTP 409.
- Demonstrate handover by marking an active lease pickup and entering return odometer/damage. The response itemizes excess distance, capped liability, claim fee, insurance-covered amount, and deposit refund.

## Project structure

```text
GoSphere/
├── backend/                 # FastAPI routes, auth, database, validation
├── database/schema.sql      # MySQL schema and demo seed
├── frontend/                # Customer, admin, operator pages and assets
├── uploads/kyc/             # Local KYC document storage
├── README.md
├── HANDOVER.md
└── requirements.txt
```

