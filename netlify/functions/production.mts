import type { Config } from "@netlify/functions";
import { desc } from "drizzle-orm";
import { db } from "../../db/index.js";
import { productionRecords } from "../../db/schema.js";

function json(body: unknown, status = 200) {
  return Response.json(body, { status, headers: { "Cache-Control": "no-store" } });
}

function isCount(value: unknown): value is number {
  return typeof value === "number" && Number.isInteger(value) && value >= 0 && value <= 2_147_483_647;
}

function isProductionDate(value: unknown): value is string {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value) || value.startsWith("0000")) {
    return false;
  }

  const date = new Date(`${value}T00:00:00Z`);
  return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === value;
}

function achievementPercent(good: number, total: number) {
  if (total === 0) return 0;

  const scaled = good * 10_000;
  const cents = Math.floor(scaled / total);
  const remainder = scaled % total;
  const roundUp = remainder * 2 > total || (remainder * 2 === total && cents % 2 !== 0);
  return (cents + Number(roundUp)) / 100;
}

export default async function handler(request: Request) {
  if (request.method === "GET") {
    try {
      return json(await db.select().from(productionRecords).orderBy(desc(productionRecords.id)));
    } catch {
      return json({ error: "Could not load production history." }, 500);
    }
  }

  if (request.method !== "POST") {
    return new Response(null, { status: 405, headers: { Allow: "GET, POST" } });
  }

  if (request.headers.get("content-type")?.split(";")[0].trim().toLowerCase() !== "application/json") {
    return json({ error: "Send production details as JSON." }, 415);
  }

  const body: unknown = await request.json().catch(() => null);
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return json({ error: "Please enter valid production information." }, 400);
  }

  const { productionDate, total, defective, productName: name, remarks: note = "" } = body as Record<string, unknown>;
  const productName = typeof name === "string" ? name.trim() : "";
  if (!productName || productName.length > 200 || typeof note !== "string" || note.length > 2000 ||
      !isProductionDate(productionDate) || !isCount(total) || !isCount(defective)) {
    return json({ error: "Enter a valid date, product name, and nonnegative whole-number counts." }, 400);
  }

  if (defective > total) {
    return json({ error: "Defective products cannot exceed total units produced." }, 400);
  }

  const good = total - defective;
  const achievement = achievementPercent(good, total);

  try {
    const [record] = await db.insert(productionRecords).values({
      productionDate, productName, total, defective, good, achievement, remarks: note.trim(),
    }).returning();
    return json(record, 201);
  } catch {
    return json({ error: "Could not save the production record." }, 500);
  }
}

export const config: Config = { path: "/api/production" };
