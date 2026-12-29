import { pool } from "./db.js";

export async function nextInvoiceNumber(client) {
  const { rows } = await client.query("UPDATE invoice_counter SET value = value + 1 RETURNING value");
  return rows[0].value;
}

export const claimJob = () => pool.query("DELETE FROM render_jobs WHERE id = (SELECT min(id) FROM render_jobs) RETURNING *");
