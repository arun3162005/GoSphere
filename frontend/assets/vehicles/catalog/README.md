# Vehicle catalog photos

Use one optimized WebP image per seeded vehicle. Name each file
`vehicle-<three-digit-vehicle-id>.webp` and place it in this folder.
For example, vehicle ID 1 uses `vehicle-001.webp`.

The database image path is `/assets/vehicles/catalog/<filename>`. The seed
script sets this path from `vehicle_id`, so do not derive filenames from a
vehicle's brand or model. IDs are the stable link between the database row and
its photo.

| Vehicle ID | Vehicle | Filename |
|---:|---|---|
| 1 | Maruti Suzuki Swift | `vehicle-001.webp` |
| 2 | Maruti Suzuki Baleno | `vehicle-002.webp` |
| 3 | Maruti Suzuki Baleno | `vehicle-003.webp` |
| 4 | Maruti Suzuki Fronx | `vehicle-004.webp` |
| 5 | Maruti Suzuki Dzire | `vehicle-005.webp` |
| 6 | Honda City | `vehicle-006.webp` |
| 7 | Honda City | `vehicle-007.webp` |
| 8 | Maruti Suzuki Brezza | `vehicle-008.webp` |
| 9 | Maruti Suzuki Brezza | `vehicle-009.webp` |
| 10 | Tata Nexon EV | `vehicle-010.webp` |
| 11 | Hyundai Creta | `vehicle-011.webp` |
| 12 | Hyundai Creta | `vehicle-012.webp` |
| 13 | Hyundai Creta | `vehicle-013.webp` |
| 14 | Honda Elevate | `vehicle-014.webp` |
| 15 | Honda Elevate | `vehicle-015.webp` |
| 16 | Maruti Suzuki e Vitara | `vehicle-016.webp` |
| 17 | Tata Sierra EV | `vehicle-017.webp` |
| 18 | Tata Harrier | `vehicle-018.webp` |
| 19 | Tata Harrier | `vehicle-019.webp` |
| 20 | Maruti Suzuki Ertiga | `vehicle-020.webp` |
| 21 | Toyota Innova 2.5 | `vehicle-021.webp` |
| 22 | Toyota Innova Crysta | `vehicle-022.webp` |
| 23 | Toyota Innova Hycross | `vehicle-023.webp` |
| 24 | Kia Carens | `vehicle-024.webp` |
| 25 | Kia Clavis EV | `vehicle-025.webp` |
| 26 | Kia Clavis | `vehicle-026.webp` |
| 27 | Kia Clavis | `vehicle-027.webp` |
| 28 | Ather 450X | `vehicle-028.webp` |
| 29 | Royal Enfield Classic 350 | `vehicle-029.webp` |
| 30 | BharatBenz 35-Seater Coach | `vehicle-030.webp` |
| 31 | Volvo 45-Seater Multi-Axle | `vehicle-031.webp` |
| 32 | Force Urbania 17-Seater | `vehicle-032.webp` |
| 33 | BMW 530d M Sport | `vehicle-033.webp` |
| 34 | Mercedes-Benz E-Class E 220d | `vehicle-034.webp` |
| 35 | BMW X5 xDrive40i | `vehicle-035.webp` |
| 36 | Toyota Fortuner Legender | `vehicle-036.webp` |

Use images around 1200 px wide and keep file sizes modest. The existing
frontend falls back to its bundled SVG if a catalog photo is not present.

## Hosting

Photos committed in this folder are included with the frontend deployment and
work locally, on Render, or on Vercel, provided this assets folder is included
in the deployed frontend. For the seeded database, `database/schema.sql` sets
the image paths automatically. To apply the same mapping to an already
initialized database, run:

```sql
UPDATE vehicles
SET image_url = CONCAT(
    '/assets/vehicles/catalog/vehicle-',
    LPAD(vehicle_id, 3, '0'),
    '.webp'
);
```

These are bundled assets, not a persistent upload destination. Files uploaded
at runtime to a Render instance can be lost when it restarts or redeploys, and
Vercel functions do not provide persistent local file storage. For photos
uploaded through the live app, store them in durable object storage (such as
Cloudinary, Supabase Storage, or S3-compatible storage) and save the returned
HTTPS image URL in `vehicles.image_url`. The existing image field can display
either these URLs or the local `/assets/...` paths.
