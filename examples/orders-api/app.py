"""Tiny orders API used to demo the sandbox.

Set BUG_DUPLICATE_INVOICE=1 to simulate a merge candidate that is no longer idempotent.
"""

import os

import psycopg
from fastapi import FastAPI
from pydantic import BaseModel

DB = os.environ["DATABASE_URL"]
BUGGY = os.environ.get("BUG_DUPLICATE_INVOICE") == "1"
app = FastAPI()


class Callback(BaseModel):
    order_id: int
    payment_id: str
    status: str


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/payments/callback")
def payment_callback(cb: Callback):
    with psycopg.connect(DB) as conn, conn.cursor() as cur:
        if cb.status != "succeeded":
            return {"ok": True}
        if not BUGGY:
            cur.execute("SELECT 1 FROM invoices WHERE payment_id = %s", (cb.payment_id,))
            if cur.fetchone():
                return {"ok": True, "duplicate": True}
        cur.execute(
            "INSERT INTO invoices (order_id, payment_id) VALUES (%s, %s)",
            (cb.order_id, cb.payment_id),
        )
        cur.execute("UPDATE orders SET status = 'paid' WHERE id = %s", (cb.order_id,))
    return {"ok": True}
