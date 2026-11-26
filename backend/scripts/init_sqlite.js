const Database = require('better-sqlite3');
const path = require('path');
const fs = require('fs');

const dbPath = path.resolve(__dirname, '..', 'blood_bank.db');

// Delete existing SQLite database file if present to seed cleanly
if (fs.existsSync(dbPath)) {
  fs.unlinkSync(dbPath);
}

const db = new Database(dbPath);
db.pragma('foreign_keys = ON');

console.log('Initializing SQLite database schema...');

// Create Tables
db.exec(`
  CREATE TABLE blood_groups (
    blood_group_id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_name TEXT NOT NULL UNIQUE
  );

  CREATE TABLE staff (
    staff_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'Staff',
    phone TEXT NOT NULL UNIQUE,
    email TEXT UNIQUE,
    password TEXT NOT NULL
  );

  CREATE TABLE hospitals (
    hospital_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT,
    contact TEXT NOT NULL,
    email TEXT UNIQUE,
    password TEXT NOT NULL DEFAULT 'hospital123',
    role TEXT NOT NULL DEFAULT 'Hospital'
  );

  CREATE TABLE donors (
    donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    password TEXT NOT NULL DEFAULT 'donor123',
    role TEXT NOT NULL DEFAULT 'Donor',
    age INTEGER NOT NULL,
    gender TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    address TEXT,
    blood_group_id INTEGER NOT NULL,
    last_donation_date TEXT,
    FOREIGN KEY (blood_group_id) REFERENCES blood_groups(blood_group_id)
  );

  CREATE TABLE donations (
    donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL,
    blood_group_id INTEGER NOT NULL,
    donation_date TEXT NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    screening_status TEXT NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (donor_id) REFERENCES donors(donor_id) ON DELETE CASCADE,
    FOREIGN KEY (blood_group_id) REFERENCES blood_groups(blood_group_id)
  );

  CREATE TABLE blood_units (
    unit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    donation_id INTEGER,
    blood_group_id INTEGER NOT NULL,
    collection_date TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Available',
    FOREIGN KEY (donation_id) REFERENCES donations(donation_id) ON DELETE SET NULL,
    FOREIGN KEY (blood_group_id) REFERENCES blood_groups(blood_group_id)
  );

  CREATE TABLE blood_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hospital_id INTEGER NOT NULL,
    blood_group_id INTEGER NOT NULL,
    quantity_required INTEGER NOT NULL,
    request_date TEXT NOT NULL,
    urgency TEXT NOT NULL DEFAULT 'Normal',
    status TEXT NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id) ON DELETE CASCADE,
    FOREIGN KEY (blood_group_id) REFERENCES blood_groups(blood_group_id)
  );

  CREATE TABLE issues (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL,
    unit_id INTEGER NOT NULL UNIQUE,
    issue_date TEXT NOT NULL,
    issued_by INTEGER NOT NULL,
    FOREIGN KEY (request_id) REFERENCES blood_requests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (unit_id) REFERENCES blood_units(unit_id) ON DELETE RESTRICT,
    FOREIGN KEY (issued_by) REFERENCES staff(staff_id)
  );
`);

console.log('Inserting seed demonstration records...');

const insertSeed = db.transaction(() => {
  // 1. Blood Groups
  const insertBg = db.prepare('INSERT INTO blood_groups (blood_group_id, group_name) VALUES (?, ?)');
  const bloodGroups = [
    [1, 'A+'], [2, 'A-'], [3, 'B+'], [4, 'B-'],
    [5, 'AB+'], [6, 'AB-'], [7, 'O+'], [8, 'O-']
  ];
  for (const bg of bloodGroups) insertBg.run(...bg);

  // 2. Staff
  const insertStaff = db.prepare('INSERT INTO staff (staff_id, name, role, phone, email, password) VALUES (?, ?, ?, ?, ?, ?)');
  const staff = [
    [1, 'Dr. Sarah Jenkins', 'Admin', '9876500001', 'admin@bloodbank.org', 'adminpassword'],
    [2, 'Rajesh Verma', 'Staff', '9876500002', 'staff@bloodbank.org', 'staffpassword'],
    [3, 'Priya Sharma', 'Staff', '9876500003', 'priya.s@bloodbank.org', 'staffpassword'],
    [4, 'Dr. Amit Patel', 'Admin', '9876500004', 'amit.patel@bloodbank.org', 'adminpassword'],
    [5, 'Sunita Rao', 'Staff', '9876500005', 'sunita.rao@bloodbank.org', 'staffpassword']
  ];
  for (const s of staff) insertStaff.run(...s);

  // 3. Hospitals
  const insertHosp = db.prepare('INSERT INTO hospitals (hospital_id, name, address, contact, email, password, role) VALUES (?, ?, ?, ?, ?, ?, ?)');
  const hospitals = [
    [1, 'Apollo Hospital', 'Bannerghatta Road, Bengaluru, Karnataka', '080-26304050', 'emergency@apollohospitals.com', 'hospital123', 'Hospital'],
    [2, 'Fortis Healthcare', 'Cunningham Road, Bengaluru, Karnataka', '080-66214444', 'bloodbank@fortishealthcare.com', 'hospital123', 'Hospital'],
    [3, 'Manipal Hospital', 'HAL Airport Road, Bengaluru, Karnataka', '080-25024444', 'desk@manipalhospitals.com', 'hospital123', 'Hospital'],
    [4, 'Columbia Asia Hospital', 'Whitefield, Bengaluru, Karnataka', '080-61656265', 'whitefield@columbiaasia.com', 'hospital123', 'Hospital'],
    [5, 'Narayana Health City', 'Bommasandra Industrial Area, Bengaluru, Karnataka', '080-71222222', 'info@narayanahealth.org', 'hospital123', 'Hospital'],
    [6, 'Aster CMI Hospital', 'Bellary Road, Hebbal, Bengaluru, Karnataka', '080-43444444', 'contact@astercmi.com', 'hospital123', 'Hospital']
  ];
  for (const h of hospitals) insertHosp.run(...h);

  // 4. Donors
  const insertDonor = db.prepare('INSERT INTO donors (donor_id, name, email, password, role, age, gender, phone, address, blood_group_id, last_donation_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
  const donors = [
    [1, 'Rahul Sharma', 'rahul.sharma@gmail.com', 'donor123', 'Donor', 24, 'Male', '9876543210', '120 Indiranagar, Bengaluru', 7, '2026-11-20'],
    [2, 'Priya Nair', 'priya.nair@gmail.com', 'donor123', 'Donor', 28, 'Female', '9876543211', '45 Koramangala 4th Block, Bengaluru', 1, '2026-11-22'],
    [3, 'Vikram Mehta', 'vikram.mehta@gmail.com', 'donor123', 'Donor', 35, 'Male', '9876543212', '78 Jayanagar 9th Block, Bengaluru', 3, '2026-11-21'],
    [4, 'Ananya Sen', 'ananya.sen@gmail.com', 'donor123', 'Donor', 22, 'Female', '9876543213', '89 Malleshwaram, Bengaluru', 6, '2026-11-24'],
    [5, 'Rohan Verma', 'rohan.verma@gmail.com', 'donor123', 'Donor', 31, 'Male', '9876543214', '14 HSR Layout Sector 2, Bengaluru', 7, '2026-11-25'],
    [6, 'Sneha Patel', 'sneha.patel@gmail.com', 'donor123', 'Donor', 26, 'Female', '9876543215', '302 Whitefield Main Rd, Bengaluru', 5, '2026-11-23'],
    [7, 'Karthik Iyer', 'karthik.iyer@gmail.com', 'donor123', 'Donor', 42, 'Male', '9876543216', '19 JP Nagar 3rd Phase, Bengaluru', 8, '2026-11-26'],
    [8, 'Neha Gupta', 'neha.gupta@gmail.com', 'donor123', 'Donor', 29, 'Female', '9876543217', '56 BTM Layout 2nd Stage, Bengaluru', 2, '2026-11-24'],
    [9, 'Rajesh Kulkarni', 'rajesh.k@gmail.com', 'donor123', 'Donor', 48, 'Male', '9876543218', '77 Basavanagudi, Bengaluru', 3, '2026-11-27'],
    [10, 'Divya Reddy', 'divya.reddy@gmail.com', 'donor123', 'Donor', 25, 'Female', '9876543219', '21 Electronic City Phase 1, Bengaluru', 4, '2026-11-26'],
    [11, 'Arjun Das', 'arjun.das@gmail.com', 'donor123', 'Donor', 30, 'Male', '9876543220', '65 Richmond Town, Bengaluru', 7, '2026-11-28'],
    [12, 'Meera Krishnan', 'meera.k@gmail.com', 'donor123', 'Donor', 27, 'Female', '9876543221', '104 Sadashivanagar, Bengaluru', 1, '2026-11-28']
  ];
  for (const d of donors) insertDonor.run(...d);

  // 5. Donations
  const insertDonation = db.prepare('INSERT INTO donations (donation_id, donor_id, blood_group_id, donation_date, quantity, screening_status) VALUES (?, ?, ?, ?, ?, ?)');
  const donations = [
    [1, 1, 7, '2026-11-20', 1, 'Approved'],
    [2, 2, 1, '2026-11-22', 1, 'Approved'],
    [3, 3, 3, '2026-11-21', 1, 'Approved'],
    [4, 4, 6, '2026-11-24', 1, 'Approved'],
    [5, 5, 7, '2026-11-25', 1, 'Approved'],
    [6, 6, 5, '2026-11-23', 1, 'Approved'],
    [7, 7, 8, '2026-11-26', 1, 'Approved'],
    [8, 8, 2, '2026-11-24', 1, 'Approved'],
    [9, 9, 3, '2026-11-27', 1, 'Approved'],
    [10, 10, 4, '2026-11-26', 1, 'Approved'],
    [11, 11, 7, '2026-11-28', 1, 'Pending'],
    [12, 12, 1, '2026-11-28', 1, 'Pending'],
    [13, 3, 3, '2026-10-10', 1, 'Approved'],
    [14, 5, 7, '2026-10-10', 1, 'Approved']
  ];
  for (const don of donations) insertDonation.run(...don);

  // 6. Blood Units
  const insertUnit = db.prepare('INSERT INTO blood_units (unit_id, donation_id, blood_group_id, collection_date, expiry_date, status) VALUES (?, ?, ?, ?, ?, ?)');
  const bloodUnits = [
    // O+ (8 Available)
    [1, 1, 7, '2026-11-20', '2027-01-01', 'Available'],
    [2, 5, 7, '2026-11-25', '2027-01-06', 'Available'],
    [3, 1, 7, '2026-11-18', '2026-12-30', 'Available'],
    [4, 5, 7, '2026-11-22', '2027-01-03', 'Available'],
    [5, 1, 7, '2026-11-24', '2027-01-05', 'Available'],
    [6, 5, 7, '2026-11-26', '2027-01-07', 'Available'],
    [7, 1, 7, '2026-11-27', '2027-01-08', 'Available'],
    [8, 5, 7, '2026-11-28', '2027-01-09', 'Available'],

    // A+ (6 Available)
    [9, 2, 1, '2026-11-22', '2027-01-03', 'Available'],
    [10, 2, 1, '2026-11-19', '2026-12-31', 'Available'],
    [11, 2, 1, '2026-11-21', '2027-01-02', 'Available'],
    [12, 2, 1, '2026-11-25', '2027-01-06', 'Available'],
    [13, 2, 1, '2026-11-26', '2027-01-07', 'Available'],
    [14, 2, 1, '2026-11-27', '2027-01-08', 'Available'],

    // B+ (6 Available)
    [15, 3, 3, '2026-11-21', '2027-01-02', 'Available'],
    [16, 9, 3, '2026-11-27', '2027-01-08', 'Available'],
    [17, 3, 3, '2026-11-23', '2027-01-04', 'Available'],
    [18, 9, 3, '2026-11-24', '2027-01-05', 'Available'],
    [19, 3, 3, '2026-11-25', '2027-01-06', 'Available'],
    [20, 9, 3, '2026-11-26', '2027-01-07', 'Available'],

    // AB+ (3 Available)
    [21, 6, 5, '2026-11-23', '2027-01-04', 'Available'],
    [22, 6, 5, '2026-11-25', '2027-01-06', 'Available'],
    [23, 6, 5, '2026-11-27', '2027-01-08', 'Available'],

    // O- (3 Available)
    [24, 7, 8, '2026-11-26', '2027-01-07', 'Available'],
    [25, 7, 8, '2026-11-22', '2027-01-03', 'Available'],
    [26, 7, 8, '2026-11-25', '2027-01-06', 'Available'],

    // A- (2 Available)
    [27, 8, 2, '2026-11-24', '2027-01-05', 'Available'],
    [28, 8, 2, '2026-11-26', '2027-01-07', 'Available'],

    // B- (2 Available)
    [29, 10, 4, '2026-11-26', '2027-01-07', 'Available'],
    [30, 10, 4, '2026-11-27', '2027-01-08', 'Available'],

    // AB- (2 Available)
    [31, 4, 6, '2026-11-24', '2027-01-05', 'Available'],
    [32, 4, 6, '2026-11-26', '2027-01-07', 'Available'],

    // Reserved (2 Units)
    [33, 1, 7, '2026-11-23', '2027-01-04', 'Reserved'],
    [34, 2, 1, '2026-11-24', '2027-01-05', 'Reserved'],

    // Expired (EXACTLY 2 units: 1 B+ and 1 O+ collected 45 days ago)
    [35, 13, 3, '2026-10-10', '2026-11-21', 'Expired'],
    [36, 14, 7, '2026-10-10', '2026-11-21', 'Expired'],

    // Issued (6 Units)
    [37, 1, 7, '2026-11-12', '2026-12-24', 'Issued'],
    [38, 1, 7, '2026-11-12', '2026-12-24', 'Issued'],
    [39, 2, 1, '2026-11-14', '2026-12-26', 'Issued'],
    [40, 3, 3, '2026-11-15', '2026-12-27', 'Issued'],
    [41, 6, 5, '2026-11-16', '2026-12-28', 'Issued'],
    [42, 7, 8, '2026-11-17', '2026-12-29', 'Issued']
  ];
  for (const u of bloodUnits) insertUnit.run(...u);

  // 7. Blood Requests
  const insertReq = db.prepare('INSERT INTO blood_requests (request_id, hospital_id, blood_group_id, quantity_required, request_date, urgency, status) VALUES (?, ?, ?, ?, ?, ?, ?)');
  const requests = [
    [1, 1, 7, 2, '2026-11-28', 'Critical', 'Pending'],
    [2, 2, 3, 1, '2026-11-28', 'Urgent', 'Pending'],
    [3, 3, 1, 2, '2026-11-27', 'Critical', 'Approved'],
    [4, 5, 8, 1, '2026-11-27', 'Urgent', 'Approved'],
    [5, 4, 7, 2, '2026-11-25', 'Critical', 'Completed'],
    [6, 6, 1, 1, '2026-11-24', 'Normal', 'Completed'],
    [7, 2, 5, 1, '2026-11-23', 'Urgent', 'Completed'],
    [8, 1, 3, 1, '2026-11-22', 'Normal', 'Completed'],
    [9, 3, 6, 2, '2026-11-20', 'Normal', 'Rejected']
  ];
  for (const r of requests) insertReq.run(...r);

  // 8. Issues
  const insertIssue = db.prepare('INSERT INTO issues (issue_id, request_id, unit_id, issue_date, issued_by) VALUES (?, ?, ?, ?, ?)');
  const issues = [
    [1, 5, 37, '2026-11-25', 2],
    [2, 5, 38, '2026-11-25', 2],
    [3, 6, 39, '2026-11-24', 3],
    [4, 7, 41, '2026-11-23', 2],
    [5, 8, 40, '2026-11-22', 1]
  ];
  for (const iss of issues) insertIssue.run(...iss);
});

insertSeed();
console.log(`SQLite database successfully initialized and seeded at: ${dbPath}`);
process.exit(0);
