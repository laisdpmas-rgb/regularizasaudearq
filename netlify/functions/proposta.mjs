import { getDatabase } from '@netlify/database';
import { getUser, verifyRequestOrigin } from '@netlify/identity';
import { atenderProposta } from '../lib/aceite.mjs';
import { enviarEmail } from '../lib/email.mjs';

let db;
export default (req, context) => atenderProposta(req, { getUser, verificarOrigem: verifyRequestOrigin, getPool: () => (db ??= getDatabase()).pool, enviarEmail, ip: context.ip ?? '' });

export const config = { path: '/propostas/:slug', rateLimit: { windowSize: 60, windowLimit: 60, aggregateBy: ['ip', 'domain'] } };
