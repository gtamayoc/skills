import { createServer } from "node:http";
import { pool } from "./db.js";

createServer(async (req, res) => {
  await pool.query("INSERT INTO render_jobs (order_id) VALUES ($1)", [req.url.slice(1)]);
  res.writeHead(202).end();
}).listen(3000);
