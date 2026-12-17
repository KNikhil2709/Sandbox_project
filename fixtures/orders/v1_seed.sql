-- Versioned synthetic fixture: v1 schema, fresh and older records.
-- Older records predate the `currency` column added later and rely on its default.
INSERT INTO orders (id, status, amount_cents, created_at) VALUES
  (1001, 'unpaid', 4999, now()),
  (1002, 'unpaid', 1500, now() - interval '400 days'),
  (1003, 'paid',   2500, now() - interval '30 days');
