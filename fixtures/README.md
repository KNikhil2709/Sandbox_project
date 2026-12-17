# Fixtures

Versioned synthetic seed data. Never put production data here.

- Name files `<area>/v<schema-version>_<purpose>.sql`.
- Include older records (missing values, legacy formats) as well as fresh ones.
- When a PR adds a migration, seed the *older* schema version and let the candidate migrate it.
