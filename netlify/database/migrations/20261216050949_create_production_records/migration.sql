CREATE TABLE "production_records" (
	"id" serial PRIMARY KEY,
	"production_date" date NOT NULL,
	"product_name" text NOT NULL,
	"total" integer NOT NULL,
	"defective" integer NOT NULL,
	"good" integer NOT NULL,
	"achievement" double precision NOT NULL,
	"remarks" text NOT NULL
);
