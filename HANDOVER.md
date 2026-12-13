# GoSphere Technical Handover

## Product scope

GoSphere is an Indian fleet leasing and fleet optimization application for classroom demonstration. It contains customer, admin, and coach-operator portals. The project is associated with **Arun P Georgekutty, BCA Semester 6, Roll No. 18**. Use GoSphere naming and INR currency in all user-facing materials.

## Runtime and configuration

- Python 3.10+
- FastAPI + Uvicorn; Pydantic request validation
- MySQL 8 (`gosphere_db`) with InnoDB; local XAMPP MariaDB is compatible
- `mysql-connector-python` connection pool
- PyJWT HS256 access token; bcrypt password hashing
- `python-multipart` for identity document uploads
- Frontend is served at `/` by FastAPI static files; identity documents are served through an owner/admin-authorized route
- Environment: `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`, `JWT_SECRET`

Default local connection is `localhost:3306`, user `root`, blank password, database `gosphere_db`. Set a strong random `JWT_SECRET` outside classroom demos.

## Database schema

`database/schema.sql` creates `gosphere_db`, drops/recreates the five GoSphere tables, then inserts demo data. **Importing it is destructive to existing GoSphere tables.** Export a database backup before a re-import when preserving records.

| Table | Purpose and key constraints |
|---|---|
| `users` | Unique email, role, bcrypt hash, separate Driving License, government ID and operator permit statuses and upload URLs |
| `vehicles` | Owner, category/tier, seats, tariff, city, deposit, damage threshold, mileage/service interval, optional panorama/turntable, active/approval state |
| `bookings` | User/vehicle, date-time interval, tariff slab, itemized subtotal/GST/fees/deposit, handover odometer, settlement, commission and lifecycle status |
| `wishlists` | User-to-vehicle unique pair |
| `reviews` | One post-lease star/comment record linked to booking, user and vehicle |

Foreign keys use InnoDB. `idx_booking_vehicle_window` supports checking a vehicleâ€™s reserved window. Seed has 36 vehicles, 6 users, 8 bookings, five wishlists, and eight booking-matched reviews. Local vehicle art and a cabin panorama are stored in `frontend/assets/`.

## Business rules

1. Daily slab is used for 1â€“6 billed days. Seven to thirteen days receive 10% off; 14 or more days receive 18% off. Billed days use the ceiling of elapsed pickup-to-return duration with a minimum of one.
2. Chauffeur cost is a per-day amount configured per vehicle; delivery is â‚¹350 when selected. GST is 18% on the post-discount taxable subtotal plus applicable fees. Security deposit is not included in invoice total.
3. Two-wheelers are self-drive only. Tourist buses are chauffeur-only and accept 17â€“45 seats.
4. Self-drive users need verified Driving License and Government ID. Chauffeur customers need verified Government ID. Operators need a verified operator permit to submit a coach; submitted coaches remain inactive until admin approval.
5. Booking transaction locks the selected vehicle row (`SELECT ... FOR UPDATE`), checks interval overlap for confirmed/active leases, then inserts the booking in the same transaction. This serializes competing booking requests for that vehicle.
6. Standard and luxury damage caps are â‚¹5,000 and â‚¹15,000. Chauffeur-led leases have â‚¹0 customer damage liability. A self-drive damage claim above the vehicle cap is capped at that liability amount and incurs a â‚¹1,500 claim processing fee; the excess is represented as insurance covered. Security-deposit refund deducts excess-km charges, lessee damage liability, and claim fee, bounded below by zero.
7. Coach booking platform commission is 10% of total booking amount. Operator portal reports gross, commission, and net payout.
8. Maintenance indicators are based on current odometer versus next service odometer; admin can record a service reset through `/api/admin/vehicles/{id}/service-reset`.

## API map

- `backend/routers/auth_router.py`: register/login/me and KYC upload
- `backend/routers/vehicles_router.py`: filters/details/availability, ranked coaches, wishlist
- `backend/routers/bookings_router.py`: quote, atomic lease creation, customer leases, reviews
- `backend/routers/admin_router.py`: operations KPIs, document decisions, fleet approval, pickup/return settlement, service interval reset
- `backend/routers/operator_router.py`: coach submission and operator ledger

FastAPI interactive docs: `/docs`.

## Local setup & deployment checklist

1. Install dependencies with `python -m pip install -r requirements.txt`.
2. Start XAMPP MySQL or MySQL 8 and confirm the configured host/port/account.
3. Import `database/schema.sql` with `cmd.exe /c "C:\xampp\mysql\bin\mysql.exe -u root < database\schema.sql"`; note it drops/recreates the GoSphere tables.
4. Set database environment variables and a non-default JWT secret.
5. Create `uploads/kyc` with write permission for the API process.
6. Run `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`.
7. Check `/docs`, `/api/vehicles`, role-based logins, static frontend, upload limits, and overlap handling.
8. For deployment: use TLS and a reverse proxy, rotate seeded passwords, remove demo identities, set secret-managed credentials, restrict upload access, configure backups and retention, and serve the app from a production ASGI process manager.
9. The Tailwind and Pannellum CDN references require network access for those enhancements. Local styles and images are provided; confirm CDN policy and browser CSP before deployment.

## Vehicle images and homepage carousel

- Keep the stable ID-to-file mapping: vehicle ID `N` uses `frontend/assets/vehicles/catalog/vehicle-NNN.webp`, zero-padded to three digits (`001`–`036`). The catalog folder's README is the model/name mapping guide.
- The database `vehicles.image_url` path must match `/assets/vehicles/catalog/vehicle-NNN.webp`. Seed SQL sets it automatically; for an already-initialized database, use the `UPDATE vehicles ...` statement in `frontend/assets/vehicles/catalog/README.md`. Do not re-import `database/schema.sql` just to change paths; it drops and recreates the GoSphere tables.
- Fleet cards and detail pages each display the URL provided by their vehicle API record. The homepage hero separately autoplays through all 36 catalog files in ID order every 3.5 seconds, loops continuously, and has only previous/next arrow controls. Do not add a visible order counter or play/pause control unless explicitly requested.
- `vehicle-009.webp` is currently a copy of `vehicle-008.webp` because both IDs are Maruti Suzuki Brezza records. Keep the correct filename; replace its image contents only if a distinct photo is supplied.
- Latest local verification: database has 36 rows with 36 matching image paths; API image URLs return HTTP 200; all 36 catalog cards and vehicle 9 detail image load; browser checks confirmed autoplay, arrow navigation, and wraparound across all 36 photos. The final UI leaves autoplay on with no counter or play/pause control. JavaScript syntax and `git diff --check` pass.

## Demo walkthrough

- Customer: `arun@gosphere.in` / `Pass@123`
- Admin: `admin@gosphere.in` / `Pass@123`
- Operator: `kerala.coaches@gosphere.in` / `Pass@123`

Show a date/time quote and its slab/GST/deposit, submit a reservation, open the customer invoice and wishlist, review a pending document as admin, process pickup/return, and show the operator commission. Run the two same-interval booking calls close together to demonstrate an HTTP 409 conflict for the losing request.


