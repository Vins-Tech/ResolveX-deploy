-- Users table
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    member_since TEXT,
    total_rides INTEGER DEFAULT 0
);

-- Drivers table
CREATE TABLE IF NOT EXISTS drivers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    rating REAL DEFAULT 5.0,
    status TEXT DEFAULT 'active',
    warnings INTEGER DEFAULT 0,
    total_rides INTEGER DEFAULT 0
);

-- Rides table
CREATE TABLE IF NOT EXISTS rides (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    driver_id TEXT NOT NULL,
    amount REAL NOT NULL,
    estimated_amount REAL,
    date TEXT NOT NULL,
    booked_time TEXT,
    driver_accepted_time TEXT,
    journey_start_time TEXT,
    journey_end_time TEXT,
    pickup_location TEXT,
    drop_location TEXT,
    route TEXT,
    estimated_distance REAL,
    actual_distance REAL,
    estimated_duration INTEGER,
    actual_duration INTEGER,
    status TEXT DEFAULT 'completed',
    cancellation_reason TEXT,
    cancelled_by TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (driver_id) REFERENCES drivers(id)
);

-- Support officers table
CREATE TABLE IF NOT EXISTS support_officers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    last_call_time TEXT DEFAULT NULL
);

-- Scheduled calls table
CREATE TABLE IF NOT EXISTS scheduled_calls (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    officer_id TEXT NOT NULL,
    scheduled_at TEXT NOT NULL,
    call_type TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (officer_id) REFERENCES support_officers(id)
);