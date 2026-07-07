# Release Checklist — JahadAra

## 1. Before merge/deploy

```bash
git fetch origin main
git status --short --branch
make verify
```

Must be clean:

```text
pip-audit
bandit
detect-secrets
ruff
Django system check
Django deploy check
migration drift check
OpenAPI schema validation
coverage threshold
full tests
```

## 2. Release notes

Each release must state:

```text
git SHA
apps affected
migrations yes/no
settings/env changes
provider changes
rollback risk
manual smoke checklist
```

## 3. Migration policy

- Prefer backward-compatible migrations.
- Avoid destructive migrations without backup.
- For high-risk migrations, run staging restore drill first.
- Run `python manage.py makemigrations --check --dry-run` before deploy.

## 4. Smoke tests by app

```text
Auth: signup/login/OTP/profile/session revoke
Audit: admin log list + forensic export command
Notifications: user notification list/preferences
Madadkar: campaign list + sandbox payment flow + receipt verify
Madadkar Admin: refunds + adjustments + reconciliation + disbursement + financial controls
Support Desk: create/submit/reply ticket + timeline
Support Admin: assignment recommendation + auto-assign + smart replies + KB publish/archive
Core: health/ready/detailed + metrics
```

## 5. Rollback checklist

```text
previous image available
database backup available
migration reversibility known
provider credentials unchanged or reversible
health endpoints green after rollback
worker/beat queues healthy after rollback
```
