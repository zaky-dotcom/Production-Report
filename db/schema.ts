import { date, doublePrecision, integer, pgTable, serial, text } from "drizzle-orm/pg-core";

export const productionRecords = pgTable("production_records", {
  id: serial().primaryKey(),
  productionDate: date("production_date").notNull(),
  productName: text("product_name").notNull(),
  total: integer().notNull(),
  defective: integer().notNull(),
  good: integer().notNull(),
  achievement: doublePrecision().notNull(),
  remarks: text().notNull(),
});
