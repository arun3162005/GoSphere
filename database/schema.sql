CREATE DATABASE IF NOT EXISTS gosphere_db;
USE gosphere_db;

-- Drop tables in reverse dependency order for clean re-import
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS wishlists;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS users;

-- 1. Users Table
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('customer', 'admin', 'operator') NOT NULL DEFAULT 'customer',
    phone VARCHAR(20) NULL,
    kyc_doc_type VARCHAR(50) NULL,
    kyc_doc_url TEXT NULL,
    kyc_status ENUM('unsubmitted', 'pending', 'verified', 'rejected') NOT NULL DEFAULT 'unsubmitted',
    driving_license_url TEXT NULL,
    driving_license_status ENUM('unsubmitted','pending','verified','rejected') NOT NULL DEFAULT 'unsubmitted',
    govt_id_doc_type VARCHAR(30) NULL,
    govt_id_url TEXT NULL,
    govt_id_status ENUM('unsubmitted','pending','verified','rejected') NOT NULL DEFAULT 'unsubmitted',
    operator_permit_url TEXT NULL,
    permit_status ENUM('unsubmitted','pending','verified','rejected') NOT NULL DEFAULT 'unsubmitted',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Vehicles Table
CREATE TABLE vehicles (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    owner_id INT NOT NULL,
    brand VARCHAR(80) NOT NULL,
    model_name VARCHAR(120) NOT NULL,
    registration_no VARCHAR(30) NOT NULL UNIQUE,
    tier ENUM('standard', 'luxury') NOT NULL DEFAULT 'standard',
    category ENUM('hatchback', 'sedan', 'suv', 'two_wheeler', 'tourist_bus') NOT NULL,
    body_style VARCHAR(40) NULL,
    vehicle_class VARCHAR(20) NULL,
    fuel_type VARCHAR(40) NOT NULL,
    transmission VARCHAR(40) NOT NULL,
    seats INT NOT NULL,
    daily_rate DECIMAL(10,2) NOT NULL,
    chauffeur_daily_fee DECIMAL(10,2) NOT NULL DEFAULT 800.00,
    free_km_per_day INT NOT NULL DEFAULT 250,
    extra_km_rate DECIMAL(10,2) NOT NULL DEFAULT 12.00,
    home_city VARCHAR(60) NOT NULL DEFAULT 'Kochi',
    security_deposit DECIMAL(10,2) NOT NULL,
    damage_threshold DECIMAL(10,2) NOT NULL,
    current_odometer INT NOT NULL DEFAULT 0,
    next_service_odometer INT NOT NULL DEFAULT 10000,
    supports_360 BOOLEAN NOT NULL DEFAULT FALSE,
    panorama_url TEXT NULL,
    turntable_frames JSON NULL,
    image_url TEXT NOT NULL,
    approval_status ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'approved',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_vehicles_owner FOREIGN KEY (owner_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Bookings Table
CREATE TABLE bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_code VARCHAR(32) NOT NULL UNIQUE,
    user_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    pickup_at DATETIME NULL,
    dropoff_at DATETIME NULL,
    pickup_time TIME NOT NULL DEFAULT '10:00:00',
    dropoff_time TIME NOT NULL DEFAULT '10:00:00',
    pickup_city VARCHAR(60) NOT NULL DEFAULT 'Kochi',
    dropoff_city VARCHAR(60) NOT NULL DEFAULT 'Kochi',
    total_days INT NOT NULL,
    lease_slab ENUM('daily', 'weekly', 'holiday') NOT NULL DEFAULT 'daily',
    drive_mode ENUM('self_drive', 'chauffeur') NOT NULL DEFAULT 'self_drive',
    pickup_mode ENUM('hub_pickup', 'doorstep_delivery') NOT NULL DEFAULT 'hub_pickup',
    delivery_address TEXT NULL,
    terms_accepted_at DATETIME NOT NULL,
    base_amount DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    chauffeur_fee DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    delivery_fee DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    extra_charges DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    subtotal DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    gst_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    gst_rate DECIMAL(4,2) NOT NULL DEFAULT 18.00,
    total_amount DECIMAL(10,2) NOT NULL,
    security_deposit DECIMAL(10,2) NOT NULL,
    pickup_odometer INT NULL,
    return_odometer INT NULL,
    extra_km_charge DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    damage_estimate DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    lessee_liability DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    claim_processing_fee DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    deposit_refund DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    insurance_covered DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    platform_commission DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    status ENUM('confirmed', 'active', 'completed', 'cancelled') NOT NULL DEFAULT 'confirmed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bookings_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_bookings_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Wishlists Table
CREATE INDEX idx_booking_vehicle_window ON bookings(vehicle_id,pickup_at,dropoff_at,status);

CREATE TABLE wishlists (
    wishlist_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_wishlist_user_vehicle (user_id, vehicle_id),
    CONSTRAINT fk_wishlists_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_wishlists_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Reviews Table
CREATE TABLE reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    user_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    rating TINYINT NOT NULL,
    comment_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reviews_booking FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    CONSTRAINT fk_reviews_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_reviews_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =====================================================================
-- SEED DATA (Indian Fleet, INR Pricing, Valid Bcrypt Hash for Pass@123)
-- =====================================================================

INSERT INTO users (user_id, full_name, email, password_hash, role, phone, kyc_doc_type, kyc_doc_url, kyc_status) VALUES
(1, 'Vikramaditya Nair', 'admin@gosphere.in', '$2b$12$gcBF8ymVmHNXUWcE0Cifre5yyivNGjGpPYeKSUWN0gwYNCSgl/y82', 'admin', '+91-9845011223', 'Aadhaar', 'https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800', 'verified'),
(2, 'Kerala Coaches Pvt Ltd', 'kerala.coaches@gosphere.in', '$2b$12$gcBF8ymVmHNXUWcE0Cifre5yyivNGjGpPYeKSUWN0gwYNCSgl/y82', 'operator', '+91-9895022334', 'GST_Certificate', 'https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800', 'verified'),
(3, 'Royal Yatris Tours', 'royal.yatris@gosphere.in', '$2b$12$gcBF8ymVmHNXUWcE0Cifre5yyivNGjGpPYeKSUWN0gwYNCSgl/y82', 'operator', '+91-9820033445', 'GST_Certificate', 'https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800', 'verified'),
(4, 'Arun Menon', 'arun@gosphere.in', '$2b$12$gcBF8ymVmHNXUWcE0Cifre5yyivNGjGpPYeKSUWN0gwYNCSgl/y82', 'customer', '+91-9880144556', 'Driving_License', 'https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800', 'verified'),
(5, 'Priya Sharma', 'priya@gosphere.in', '$2b$12$gcBF8ymVmHNXUWcE0Cifre5yyivNGjGpPYeKSUWN0gwYNCSgl/y82', 'customer', '+91-9811255667', 'Driving_License', 'https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=800', 'verified'),
(6, 'Rahul Deshmukh', 'rahul@gosphere.in', '$2b$12$gcBF8ymVmHNXUWcE0Cifre5yyivNGjGpPYeKSUWN0gwYNCSgl/y82', 'customer', '+91-9822366778', 'Driving_License', NULL, 'pending');

INSERT INTO vehicles (
    vehicle_id, owner_id, brand, model_name, registration_no, tier, category, body_style, vehicle_class,
    fuel_type, transmission, seats, daily_rate, security_deposit, damage_threshold,
    current_odometer, next_service_odometer, supports_360, panorama_url, turntable_frames,
    image_url, approval_status, is_active
) VALUES
-- 27 Standard Fleet Cars (Normal Leasing)
(1, 1, 'Maruti Suzuki', 'Swift', 'KA-01-ST-1001', 'standard', 'hatchback', 'Hatchback', 'Class B', 'Petrol', 'Manual', 5, 1400.00, 5000.00, 5000.00, 14200, 20000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=1200', 'approved', TRUE),
(2, 1, 'Maruti Suzuki', 'Baleno', 'KA-01-ST-1002', 'standard', 'hatchback', 'Hatchback', 'Class B', 'Petrol', 'Manual', 5, 1600.00, 5000.00, 5000.00, 18400, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=1200', 'approved', TRUE),
(3, 1, 'Maruti Suzuki', 'Baleno', 'KA-01-ST-1003', 'standard', 'hatchback', 'Hatchback', 'Class B', 'Petrol', 'Automatic', 5, 1800.00, 5000.00, 5000.00, 12100, 20000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=1200', 'approved', TRUE),
(4, 1, 'Maruti Suzuki', 'Fronx', 'KA-01-ST-1004', 'standard', 'hatchback', 'Hatchback', 'Class B', 'Petrol', 'Manual', 5, 1900.00, 5000.00, 5000.00, 9800, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=1200', 'approved', TRUE),
(5, 1, 'Maruti Suzuki', 'Dzire', 'KA-01-ST-1005', 'standard', 'sedan', 'Sedan', 'Class B', 'Petrol', 'Manual', 5, 1750.00, 5000.00, 5000.00, 16500, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1552519507-da3b142c6e3d?w=1200', 'approved', TRUE),
(6, 1, 'Honda', 'City', 'KA-01-ST-1006', 'standard', 'sedan', 'Sedan', 'Class C', 'Petrol', 'Manual', 5, 2200.00, 6000.00, 5000.00, 15800, 20000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1552519507-da3b142c6e3d?w=1200', 'approved', TRUE),
(7, 1, 'Honda', 'City', 'KA-01-ST-1007', 'standard', 'sedan', 'Sedan', 'Class C', 'Petrol', 'Automatic', 5, 2400.00, 6000.00, 5000.00, 11400, 20000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1552519507-da3b142c6e3d?w=1200', 'approved', TRUE),
(8, 1, 'Maruti Suzuki', 'Brezza', 'KA-01-ST-1008', 'standard', 'suv', 'SUV', 'Class B', 'Petrol', 'Manual', 5, 2100.00, 6000.00, 5000.00, 19200, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(9, 1, 'Maruti Suzuki', 'Brezza', 'KA-01-ST-1009', 'standard', 'suv', 'SUV', 'Class B', 'Petrol', 'Automatic', 5, 2350.00, 6000.00, 5000.00, 13400, 20000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(10, 1, 'Tata', 'Nexon EV', 'KA-01-ST-1010', 'standard', 'suv', 'SUV', 'Class B', 'Electric', 'Automatic', 5, 2500.00, 7500.00, 5000.00, 7600, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(11, 1, 'Hyundai', 'Creta', 'KA-01-ST-1011', 'standard', 'suv', 'SUV', 'Class C', 'Petrol', 'Manual', 5, 2600.00, 7500.00, 5000.00, 22100, 30000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(12, 1, 'Hyundai', 'Creta', 'KA-01-ST-1012', 'standard', 'suv', 'SUV', 'Class C', 'Diesel', 'Manual', 5, 2750.00, 7500.00, 5000.00, 24800, 30000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(13, 1, 'Hyundai', 'Creta', 'KA-01-ST-1013', 'standard', 'suv', 'SUV', 'Class C', 'Petrol', 'Automatic', 5, 2900.00, 7500.00, 5000.00, 15200, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(14, 1, 'Honda', 'Elevate', 'KA-01-ST-1014', 'standard', 'suv', 'SUV', 'Class C', 'Petrol', 'Manual', 5, 2550.00, 7500.00, 5000.00, 8900, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(15, 1, 'Honda', 'Elevate', 'KA-01-ST-1015', 'standard', 'suv', 'SUV', 'Class C', 'Petrol', 'Automatic', 5, 2800.00, 7500.00, 5000.00, 6400, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(16, 1, 'Maruti Suzuki', 'e Vitara', 'KA-01-ST-1016', 'standard', 'suv', 'SUV', 'Class C', 'Electric', 'Automatic', 5, 3100.00, 8000.00, 5000.00, 3200, 10000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(17, 1, 'Tata', 'Sierra EV', 'KA-01-ST-1017', 'standard', 'suv', 'SUV', 'Class C', 'Electric', 'Automatic', 5, 3200.00, 8000.00, 5000.00, 2900, 10000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200', 'approved', TRUE),
(18, 1, 'Tata', 'Harrier', 'KA-01-ST-1018', 'standard', 'suv', 'SUV', 'Class D', 'Diesel', 'Manual', 5, 3300.00, 9000.00, 5000.00, 17800, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(19, 1, 'Tata', 'Harrier', 'KA-01-ST-1019', 'standard', 'suv', 'SUV', 'Class D', 'Diesel', 'Automatic', 5, 3600.00, 9000.00, 5000.00, 14100, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(20, 1, 'Maruti Suzuki', 'Ertiga', 'KA-01-ST-1020', 'standard', 'suv', 'MPV', 'Class D', 'Petrol', 'Manual', 7, 2900.00, 8000.00, 5000.00, 26500, 35000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(21, 1, 'Toyota', 'Innova 2.5', 'KA-01-ST-1021', 'standard', 'suv', 'MPV', 'Class D', 'Diesel', 'Manual', 7, 3200.00, 10000.00, 5000.00, 48000, 55000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(22, 1, 'Toyota', 'Innova Crysta', 'KA-01-ST-1022', 'standard', 'suv', 'MPV', 'Class D', 'Diesel', 'Manual', 7, 3600.00, 10000.00, 5000.00, 41200, 50000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(23, 1, 'Toyota', 'Innova Hycross', 'KA-01-ST-1023', 'standard', 'suv', 'MPV', 'Class D', 'Petrol', 'Automatic', 7, 4100.00, 10000.00, 5000.00, 11200, 20000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(24, 1, 'Kia', 'Carens', 'KA-01-ST-1024', 'standard', 'suv', 'MPV', 'Class D', 'Petrol', 'Manual', 7, 3100.00, 8500.00, 5000.00, 19400, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(25, 1, 'Kia', 'Clavis EV', 'KA-01-ST-1025', 'standard', 'suv', 'MPV', 'Class D', 'Electric', 'Automatic', 7, 3800.00, 10000.00, 5000.00, 4100, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(26, 1, 'Kia', 'Clavis', 'KA-01-ST-1026', 'standard', 'suv', 'MPV', 'Class D', 'Diesel', 'Manual', 7, 3400.00, 9000.00, 5000.00, 8200, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
(27, 1, 'Kia', 'Clavis', 'KA-01-ST-1027', 'standard', 'suv', 'MPV', 'Class D', 'Petrol', 'Automatic', 7, 3600.00, 9000.00, 5000.00, 6900, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=1200', 'approved', TRUE),
-- Two-Wheelers & Tourist Buses
(28, 1, 'Ather', '450X', 'KA-01-EV-3001', 'standard', 'two_wheeler', 'Two-Wheeler', 'Class B', 'Electric', 'Automatic', 2, 750.00, 2500.00, 5000.00, 4200, 10000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1558981403-c5f9899a28bc?w=1200', 'approved', TRUE),
(29, 1, 'Royal Enfield', 'Classic 350', 'KA-01-TW-3002', 'standard', 'two_wheeler', 'Two-Wheeler', 'Class B', 'Petrol', 'Manual', 2, 1100.00, 3500.00, 5000.00, 11500, 15000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1558981806-ec527fa84c39?w=1200', 'approved', TRUE),
(30, 2, 'BharatBenz', '35-Seater Coach', 'KL-07-TB-4001', 'standard', 'tourist_bus', 'Tourist Bus', 'Class D', 'Diesel', 'Manual', 35, 14500.00, 20000.00, 5000.00, 56000, 65000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?w=1200', 'approved', TRUE),
(31, 2, 'Volvo', '45-Seater Multi-Axle', 'KL-07-TB-4002', 'luxury', 'tourist_bus', 'Tourist Bus', 'Class D', 'Diesel', 'Automatic', 45, 19000.00, 30000.00, 15000.00, 42800, 50000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1570125909232-eb263c188f7e?w=1200', 'approved', TRUE),
(32, 3, 'Force', 'Urbania 17-Seater', 'MH-01-TB-5001', 'luxury', 'tourist_bus', 'Tourist Bus', 'Class D', 'Diesel', 'Manual', 17, 8500.00, 15000.00, 15000.00, 19200, 25000, FALSE, NULL, NULL, 'https://images.unsplash.com/photo-1464219789935-c2d9d9aba644?w=1200', 'approved', TRUE);

INSERT INTO vehicles (
    vehicle_id, owner_id, brand, model_name, registration_no, tier, category, body_style, vehicle_class,
    fuel_type, transmission, seats, daily_rate, security_deposit, damage_threshold,
    current_odometer, next_service_odometer, supports_360, panorama_url, turntable_frames,
    image_url, approval_status, is_active
) VALUES
(33, 1, 'BMW', '530d M Sport', 'KL-07-LX-6033', 'luxury', 'sedan', 'Sedan', 'Class E', 'Diesel', 'Automatic', 5, 12500.00, 25000.00, 15000.00, 18400, 25000, FALSE, NULL, NULL, '/assets/vehicles/4.svg', 'approved', TRUE),
(34, 1, 'Mercedes-Benz', 'E-Class E 220d', 'KL-07-LX-6034', 'luxury', 'sedan', 'Sedan', 'Class E', 'Diesel', 'Automatic', 5, 14500.00, 30000.00, 15000.00, 12600, 20000, FALSE, NULL, NULL, '/assets/vehicles/5.svg', 'approved', TRUE),
(35, 1, 'BMW', 'X5 xDrive40i', 'KL-07-LX-6035', 'luxury', 'suv', 'SUV', 'Class E', 'Petrol', 'Automatic', 5, 18000.00, 40000.00, 15000.00, 9200, 15000, FALSE, NULL, NULL, '/assets/vehicles/6.svg', 'approved', TRUE),
(36, 1, 'Toyota', 'Fortuner Legender', 'KL-07-LX-6036', 'luxury', 'suv', 'SUV', 'Class E', 'Diesel', 'Automatic', 7, 15000.00, 35000.00, 15000.00, 14700, 20000, FALSE, NULL, NULL, '/assets/vehicles/3.svg', 'approved', TRUE);

UPDATE users SET driving_license_url=kyc_doc_url, driving_license_status='verified', govt_id_doc_type='Aadhaar', govt_id_url=kyc_doc_url, govt_id_status='verified' WHERE role='customer' AND kyc_status='verified';
UPDATE users SET govt_id_doc_type='Aadhaar',govt_id_url='/uploads/kyc/demo-admin-government-id.pdf',kyc_doc_url='/uploads/kyc/demo-admin-government-id.pdf' WHERE user_id=1;
UPDATE users SET driving_license_url='/uploads/kyc/demo-arun-driving-license.pdf',govt_id_doc_type='Aadhaar',govt_id_url='/uploads/kyc/demo-arun-government-id.pdf',kyc_doc_type='Driving_License',kyc_doc_url='/uploads/kyc/demo-arun-driving-license.pdf' WHERE user_id=4;
UPDATE users SET driving_license_url='/uploads/kyc/demo-priya-driving-license.pdf',govt_id_doc_type='Passport',govt_id_url='/uploads/kyc/demo-priya-government-id.pdf',kyc_doc_type='Driving_License',kyc_doc_url='/uploads/kyc/demo-priya-driving-license.pdf' WHERE user_id=5;
UPDATE users SET permit_status='verified', operator_permit_url=kyc_doc_url WHERE role='operator' AND kyc_status='verified';
UPDATE users SET operator_permit_url='/uploads/kyc/demo-kerala-operator-permit.pdf',kyc_doc_url='/uploads/kyc/demo-kerala-operator-permit.pdf' WHERE user_id=2;
UPDATE users SET operator_permit_url='/uploads/kyc/demo-royal-operator-permit.pdf',kyc_doc_url='/uploads/kyc/demo-royal-operator-permit.pdf' WHERE user_id=3;
UPDATE users SET driving_license_url='/uploads/kyc/demo-driving-license.pdf', driving_license_status='pending', govt_id_doc_type='Aadhaar', govt_id_url='/uploads/kyc/demo-government-id.pdf', govt_id_status='pending' WHERE user_id=6;
UPDATE vehicles SET image_url=CONCAT('/assets/vehicles/catalog/vehicle-',LPAD(vehicle_id,3,'0'),'.webp');
UPDATE vehicles SET supports_360=TRUE,panorama_url='/assets/panoramas/urbania-cabin.svg',turntable_frames=JSON_ARRAY('/assets/vehicles/5.svg','/assets/vehicles/6.svg','/assets/vehicles/4.svg') WHERE vehicle_id IN (30,31,32);
UPDATE vehicles SET home_city=CASE MOD(vehicle_id,9) WHEN 0 THEN 'Kochi' WHEN 1 THEN 'Kottayam' WHEN 2 THEN 'Trivandrum' WHEN 3 THEN 'Calicut' WHEN 4 THEN 'Thrissur' WHEN 5 THEN 'Alappuzha' WHEN 6 THEN 'Kannur' WHEN 7 THEN 'Kollam' WHEN 8 THEN 'Coimbatore' END, chauffeur_daily_fee=CASE WHEN tier='luxury' OR category='tourist_bus' THEN 1500.00 ELSE 800.00 END;

INSERT INTO bookings (
    booking_id, booking_code, user_id, vehicle_id, start_date, end_date, total_days,
    lease_slab, drive_mode, pickup_mode, delivery_address, terms_accepted_at,
    base_amount, discount_amount, extra_charges, total_amount, security_deposit,
    pickup_odometer, return_odometer, extra_km_charge, damage_estimate,
    lessee_liability, insurance_covered, platform_commission, status
) VALUES
(1, 'GS-2026-1001', 4, 1, '2026-11-02', '2026-11-04', 2, 'daily', 'self_drive', 'hub_pickup', NULL, '2026-11-01 18:10:00', 3200.00, 0.00, 0.00, 3200.00, 5000.00, 18000, 18400, 0.00, 0.00, 0.00, 0.00, 480.00, 'completed'),
(2, 'GS-2026-1002', 5, 5, '2026-11-06', '2026-11-13', 7, 'weekly', 'self_drive', 'doorstep_delivery', 'Indiranagar 100ft Rd, Bengaluru', '2026-11-05 14:20:00', 31500.00, 3150.00, 500.00, 28850.00, 15000.00, 8800, 9500, 0.00, 0.00, 0.00, 0.00, 4327.50, 'completed'),
(3, 'GS-2026-1003', 4, 10, '2026-11-15', '2026-11-17', 2, 'daily', 'chauffeur', 'hub_pickup', NULL, '2026-11-14 09:00:00', 29000.00, 0.00, 2000.00, 31000.00, 20000.00, 55400, 56000, 0.00, 0.00, 0.00, 0.00, 4650.00, 'completed'),
(4, 'GS-2026-1004', 5, 6, '2026-11-20', '2026-11-22', 2, 'daily', 'chauffeur', 'doorstep_delivery', 'Bandra West, Mumbai', '2026-11-19 16:45:00', 19000.00, 0.00, 2500.00, 21500.00, 25000.00, 12000, 12300, 0.00, 0.00, 0.00, 0.00, 3225.00, 'completed'),
(5, 'GS-2026-1005', 4, 8, '2026-11-25', '2026-11-26', 1, 'daily', 'self_drive', 'hub_pickup', NULL, '2026-11-24 20:00:00', 750.00, 0.00, 0.00, 750.00, 2500.00, 4120, 4200, 0.00, 0.00, 0.00, 0.00, 112.50, 'completed'),
(6, 'GS-2026-1006', 5, 31, '2026-12-01', '2026-12-04', 3, 'daily', 'chauffeur', 'hub_pickup', NULL, '2026-11-30 11:30:00', 57000.00, 0.00, 4500.00, 72570.00, 30000.00, 42000, 42800, 0.00, 0.00, 0.00, 0.00, 7257.00, 'completed'),
(7, 'GS-2026-1007', 4, 2, '2026-12-09', '2026-12-12', 3, 'daily', 'self_drive', 'hub_pickup', NULL, '2026-12-08 15:00:00', 8400.00, 0.00, 0.00, 8400.00, 7500.00, 22100, NULL, 0.00, 0.00, 0.00, 0.00, 1260.00, 'active'),
(8, 'GS-2026-1008', 5, 12, '2026-12-10', '2026-12-14', 4, 'holiday', 'chauffeur', 'doorstep_delivery', 'Koregaon Park, Pune', '2026-12-09 10:15:00', 34000.00, 3400.00, 1500.00, 32100.00, 15000.00, 19200, NULL, 0.00, 0.00, 0.00, 0.00, 4815.00, 'active');

UPDATE bookings b JOIN vehicles v ON v.vehicle_id=b.vehicle_id
SET b.pickup_at=TIMESTAMP(b.start_date,b.pickup_time),b.dropoff_at=TIMESTAMP(b.end_date,b.dropoff_time),
    b.pickup_city=v.home_city,b.dropoff_city=v.home_city,
    b.delivery_address=IF(b.pickup_mode='doorstep_delivery',CONCAT('GoSphere demo doorstep, ',v.home_city),NULL),
    b.base_amount=ROUND(v.daily_rate*b.total_days,2),
    b.lease_slab=CASE WHEN b.total_days>=14 THEN 'holiday' WHEN b.total_days>=7 THEN 'weekly' ELSE 'daily' END,
    b.discount_amount=ROUND(v.daily_rate*b.total_days*CASE WHEN b.total_days>=14 THEN 0.18 WHEN b.total_days>=7 THEN 0.10 ELSE 0 END,2),
    b.chauffeur_fee=IF(b.drive_mode='chauffeur',v.chauffeur_daily_fee*b.total_days,0.00),
    b.delivery_fee=IF(b.pickup_mode='doorstep_delivery',350.00,0.00),
    b.extra_charges=IF(b.drive_mode='chauffeur',v.chauffeur_daily_fee*b.total_days,0.00)+IF(b.pickup_mode='doorstep_delivery',350.00,0.00),
    b.subtotal=ROUND(v.daily_rate*b.total_days*(1-CASE WHEN b.total_days>=14 THEN 0.18 WHEN b.total_days>=7 THEN 0.10 ELSE 0 END)+IF(b.drive_mode='chauffeur',v.chauffeur_daily_fee*b.total_days,0.00)+IF(b.pickup_mode='doorstep_delivery',350.00,0.00),2),
    b.gst_rate=18.00,
    b.gst_amount=ROUND((v.daily_rate*b.total_days*(1-CASE WHEN b.total_days>=14 THEN 0.18 WHEN b.total_days>=7 THEN 0.10 ELSE 0 END)+IF(b.drive_mode='chauffeur',v.chauffeur_daily_fee*b.total_days,0.00)+IF(b.pickup_mode='doorstep_delivery',350.00,0.00))*0.18,2),
    b.total_amount=ROUND((v.daily_rate*b.total_days*(1-CASE WHEN b.total_days>=14 THEN 0.18 WHEN b.total_days>=7 THEN 0.10 ELSE 0 END)+IF(b.drive_mode='chauffeur',v.chauffeur_daily_fee*b.total_days,0.00)+IF(b.pickup_mode='doorstep_delivery',350.00,0.00))*1.18,2),
    b.security_deposit=v.security_deposit,
    b.platform_commission=IF(v.category='tourist_bus',ROUND((v.daily_rate*b.total_days*(1-CASE WHEN b.total_days>=14 THEN 0.18 WHEN b.total_days>=7 THEN 0.10 ELSE 0 END)+IF(b.drive_mode='chauffeur',v.chauffeur_daily_fee*b.total_days,0.00)+IF(b.pickup_mode='doorstep_delivery',350.00,0.00))*1.18*0.10,2),0.00);

INSERT INTO wishlists (user_id, vehicle_id) VALUES
(4, 5),
(4, 6),
(5, 7),
(5, 11),
(6, 9);

INSERT INTO reviews (booking_id, user_id, vehicle_id, rating, comment_text) VALUES
(1, 4, 1, 5, 'Swift was clean, easy to drive, and convenient for city errands.'),
(2, 5, 5, 5, 'Dzire returned excellent mileage and a comfortable city ride.'),
(3, 4, 10, 4, 'Nexon EV was quiet and smooth around town.'),
(4, 5, 6, 5, 'Honda City arrived spotless with a courteous chauffeur.'),
(5, 4, 8, 5, 'Brezza was easy to park and comfortable for local travel.'),
(6, 5, 31, 5, 'Volvo 45-seater coach felt composed on the overnight highway.'),
(7, 4, 2, 4, 'Baleno automatic was comfortable and fuel efficient.'),
(8, 5, 12, 5, 'Creta diesel handled the family journey with ease.');
