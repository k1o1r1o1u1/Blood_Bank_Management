# Blood Bank Management System - Backend API

Express.js REST API server for the Blood Bank Management System with embedded, zero-configuration **SQLite** database storage and ACID transaction guarantees.

---

## 🛠 Tech Stack
- **Runtime:** Node.js (v18+)
- **Framework:** Express.js
- **Database Engine:** SQLite (via `better-sqlite3` embedded engine with WAL mode)
- **Security:** `bcryptjs` (password verification), `jsonwebtoken` (JWT multi-role auth), `cors`

---

## 🚀 Getting Started

### 1. Install Dependencies
```bash
cd backend
npm install
```

### 2. Configure Environment Variables
Environment settings are pre-configured in `.env` (no external database server needed):
```env
PORT=5000
FRONTEND_URL=http://localhost:5173
SQLITE_DB_PATH=./blood_bank.db
JWT_SECRET=blood_bank_jwt_secret_key_change_in_production
JWT_EXPIRES_IN=1d
```

### 3. Initialize / Reset Database (Optional)
The SQLite database `blood_bank.db` comes pre-seeded. To re-seed fresh demonstration data at any time:
```bash
npm run db:reset
```

### 4. Start the Server
- **Development (with hot-reload):**
  ```bash
  npm run dev
  ```
- **Production:**
  ```bash
  npm start
  ```
The API server will run at `http://localhost:5000/api`.

---

## 📦 Backups
To take a complete backup of the entire database, simply copy the single file:
```
backend/blood_bank.db
```
Zero export/import commands or database daemons required.
