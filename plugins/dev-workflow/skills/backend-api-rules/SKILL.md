---
name: backend-api-rules
description: Use when adding or changing a backend API endpoint, service, model, lock or feature flag in a layered web backend (Django/DRF or similar), especially multi-tenant - keeps business rules in the service layer, requires permission and tenant-isolation tests per endpoint, a concurrency test per locking fix, regenerated OpenAPI checked in CI, a common error shape, and feature flags enforced in the API.
---

# Backend API rules

## Layers

- Business rules and transactions live only in the service layer (`services.py` and its helper modules).
  Views and serializers only validate input and call services.
- Services are stateless classes. Reads that other apps need go through `selectors.py`; writes through services.
- Apps depend in one direction. Document the allowed directions in `CLAUDE.md`; never import back.
  Other apps are used only through their `services` and `selectors`.
- Events (or messages to other apps) are published at the end of the service's transaction (on commit),
  so a rolled-back change never announces itself.
- Row locks: take them in one documented order (for example parent version row, then rows, then parent rows),
  and prefer the weakest lock that is enough (`select_for_update(no_key=True)` in PostgreSQL).

## Every new endpoint

- Lives under a versioned prefix (for example `/api/v1/`).
- Returns errors in one shape: `{"error": {"code": "...", "message": "...", "fields": {...}}}` (`fields` only for
  input errors). Not logged in: 401 `not_authenticated`. Not allowed: 403 `forbidden`.
- Declares its permission and its feature flag; the flag is enforced in the API, not only hidden in the UI
  (403 with code `feature_disabled`).
- Has tests for: allowed role, each refused role, logged out, feature flag off, and **tenant isolation**
  (tenant A cannot read or write tenant B's data). Plus normal cases, boundaries and errors.
- Is in the OpenAPI schema: annotate the view, regenerate the schema file and the frontend types, and commit them.
  CI regenerates both and fails on any diff.

## Concurrency

- When fixing a concurrency bug (lock order, duplicates, races), add a test marked `@pytest.mark.concurrency` that
  reproduces it with real threads or connections. Keep these tests out of the normal run (`-m "not concurrency"`)
  and run them as their own CI step.

## Money and time

- Every new operation that changes money also updates the accounting or sales records (usually by subscribing to
  its event). Add both in the same change.
- Times use one helper for the tenant's time zone and business day; never `datetime.now()` in business code.

## Checklist

- [ ] Logic in services, view only validates and calls.
- [ ] Permission, flag, logged-out and tenant-isolation tests.
- [ ] OpenAPI and generated types regenerated and committed.
- [ ] Concurrency test if a lock or race was involved.
