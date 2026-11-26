const Database = require('better-sqlite3');
const path = require('path');
const fs = require('fs');

const dbPath = path.resolve(__dirname, '..', '..', 'blood_bank.db');
const db = new Database(dbPath);

// Enable WAL mode and foreign keys for high performance and integrity
db.pragma('journal_mode = WAL');
db.pragma('foreign_keys = ON');

// Register custom SQL functions to maintain 100% MySQL syntax compatibility
db.function('CURDATE', () => {
  const d = new Date();
  return d.toISOString().slice(0, 10);
});

db.function('NOW', () => {
  const d = new Date();
  return d.toISOString().slice(0, 19).replace('T', ' ');
});

db.function('DATEDIFF', (dateStr1, dateStr2) => {
  if (!dateStr1 || !dateStr2) return null;
  const d1 = new Date(dateStr1);
  const d2 = new Date(dateStr2);
  const diffTime = d1.getTime() - d2.getTime();
  return Math.round(diffTime / (1000 * 60 * 60 * 24));
});

db.function('DATE_ADD_DAYS', (dateStr, days) => {
  if (!dateStr) return null;
  const d = new Date(dateStr);
  d.setDate(d.getDate() + Number(days));
  return d.toISOString().slice(0, 10);
});

db.function('FIELD', { varargs: true }, (val, ...options) => {
  const index = options.indexOf(val);
  return index === -1 ? options.length + 1 : index + 1;
});

/**
 * Normalizes MySQL queries to SQLite compatible syntax
 */
function normalizeQuery(sql) {
  let cleaned = sql
    // Remove MySQL table locking clause
    .replace(/\s+FOR\s+UPDATE\b/gi, '')
    // Transform DATE_ADD(CURDATE(), INTERVAL 7 DAY) -> DATE_ADD_DAYS(CURDATE(), 7)
    .replace(/DATE_ADD\s*\(\s*CURDATE\s*\(\s*\)\s*,\s*INTERVAL\s+(\d+)\s+DAY\s*\)/gi, 'DATE_ADD_DAYS(CURDATE(), $1)')
    .trim();

  return cleaned;
}

/**
 * Universal query runner matching the [rows, fields] return signature of mysql2/promise
 */
function runQuery(sql, params = []) {
  const normalized = normalizeQuery(sql);
  const isSelect = /^\s*(SELECT|PRAGMA)\b/i.test(normalized);

  const stmt = db.prepare(normalized);

  // Flatten nested params if passed as array of arrays (e.g. bulk inserts or mysql2 compatibility)
  const flatParams = Array.isArray(params) ? params.flat() : [];

  if (isSelect) {
    const rows = stmt.all(...flatParams);
    return [rows, []];
  } else {
    const info = stmt.run(...flatParams);
    const result = {
      insertId: Number(info.lastInsertRowid),
      affectedRows: info.changes,
      changedRows: info.changes
    };
    return [result, []];
  }
}

// Emulate mysql2 pool interface
const pool = {
  async query(sql, params = []) {
    return runQuery(sql, params);
  },

  async execute(sql, params = []) {
    return runQuery(sql, params);
  },

  async getConnection() {
    // Return connection wrapper with transaction support
    return {
      async query(sql, params = []) {
        return runQuery(sql, params);
      },
      async execute(sql, params = []) {
        return runQuery(sql, params);
      },
      async beginTransaction() {
        db.exec('BEGIN TRANSACTION');
      },
      async commit() {
        db.exec('COMMIT');
      },
      async rollback() {
        try {
          db.exec('ROLLBACK');
        } catch (e) {
          // ignore if no transaction active
        }
      },
      release() {
        // no-op for embedded sqlite
      }
    };
  }
};

async function testConnection() {
  try {
    const [[result]] = await pool.query('SELECT 1 AS connected');
    console.log(`[Database] SQLite connected successfully at: ${dbPath}`);
    return true;
  } catch (err) {
    console.error(`[Database Error] SQLite connection failed:`, err.message);
    return false;
  }
}

module.exports = {
  pool,
  testConnection,
  rawDb: db
};
