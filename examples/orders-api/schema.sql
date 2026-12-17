CREATE TABLE IF NOT EXISTS orders (
  id           integer PRIMARY KEY,
  status       text NOT NULL,
  amount_cents integer NOT NULL,
  created_at   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS invoices (
  id          serial PRIMARY KEY,
  order_id    integer NOT NULL REFERENCES orders(id),
  payment_id  text NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);
