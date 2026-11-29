import { PrismaClient } from '@prisma/client';
import path from 'path';
import fs from 'fs';

let dbPath = '';
const pathsToTry = [
  path.resolve(process.cwd(), 'prisma', 'dev.db'),
  path.join(__dirname, '..', 'prisma', 'dev.db'),
  path.join(__dirname, '..', '..', 'prisma', 'dev.db'),
  path.join('/var/task', 'prisma', 'dev.db'),
  path.join('/var/task', 'apps', 'backend', 'prisma', 'dev.db')
];

for (const p of pathsToTry) {
  if (fs.existsSync(p)) {
    dbPath = p;
    break;
  }
}

if (!dbPath) {
  dbPath = path.resolve(process.cwd(), 'prisma', 'dev.db');
}

// Vercel serverless functions mount /var/task as read-only; copy SQLite DB to /tmp so writes (e.g. login audit logs) succeed
if (process.env.VERCEL || dbPath.startsWith('/var/task')) {
  const tmpDbPath = '/tmp/dev.db';
  try {
    if (!fs.existsSync(tmpDbPath) && fs.existsSync(dbPath)) {
      fs.copyFileSync(dbPath, tmpDbPath);
    }
    if (fs.existsSync(tmpDbPath)) {
      dbPath = tmpDbPath;
    }
  } catch (err) {
    console.error('[DB] Failed to copy SQLite database to /tmp:', err);
  }
}

const prisma = new PrismaClient({
  datasources: {
    db: {
      url: `file:${dbPath}`
    }
  }
});

export default prisma;
