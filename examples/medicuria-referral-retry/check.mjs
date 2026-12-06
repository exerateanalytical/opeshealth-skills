// Run with Node 24 from any directory. The transport is replaced entirely in memory.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

if (!process.argv[2]) throw new Error("Usage: node check.mjs <MEDICURIA checkout>");
const client = resolve(process.argv[2], "apps/web/lib/referrals/client.ts");
const { api } = await import(pathToFileURL(client).href);
Object.defineProperty(globalThis, "navigator", { value: { onLine: true }, configurable: true });
const attempts = [];
const responses = new Map();
globalThis.fetch = async (_url, request) => {
  const key = request.headers["Idempotency-Key"];
  assert.ok(key, "Expected an idempotency key on each submission");
  attempts.push({ key, body: request.body });
  if (!responses.has(key)) responses.set(key, { id: "synthetic-" + responses.size });
  if (attempts.length === 1) throw new Error("Simulated loss of the reply after acceptance");
  return Response.json(responses.get(key), { status: 201 });
};

const intent = { body: { patientRef: "synthetic-patient", reasonCode: "REVIEW" } };
const first = await api("POST", "create", intent);
assert.equal(first.ok, false, "The first reply was lost");
const retry = await api("POST", "create", intent);
assert.equal(retry.ok, true);
assert.equal(attempts.length, 2);
assert.equal(attempts[0].body, attempts[1].body);
console.log(JSON.stringify({
  submissions: attempts.length, distinctCommandKeys: responses.size,
  transport: "in-memory", database: "none"
}));
assert.ok(attempts[0].key === attempts[1].key,
  "Retrying the same submission after a lost reply must preserve the original command key");
