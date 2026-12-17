# Approved business rules (orders demo)

- **one-invoice-per-payment**: a payment produces at most one invoice, however many callbacks arrive.
- **callbacks-acknowledged**: every well-formed payment callback returns HTTP 200.
