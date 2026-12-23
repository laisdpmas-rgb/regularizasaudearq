import { getDatabase } from '@netlify/database';
import { getUser, verifyRequestOrigin } from '@netlify/identity';
import { atender } from '../lib/propostas.mjs';

let db;
export default (req) => atender(req, { getUser, verificarOrigem: verifyRequestOrigin, getPool: () => (db ??= getDatabase()).pool });

export const config = { path: '/api/painel/*' };
