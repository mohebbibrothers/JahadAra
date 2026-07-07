# Deployment Runbook — JahadAra

## 1. Pre-deployment gate

Every deployment must pass locally or in CI:

```bash
git status --short --branch
make verify
```

This includes dependency checks, security scans, lint, Django checks, migration drift detection, OpenAPI validation and the pytest coverage gate.

## 2. Build image

```bash
docker-compose build web worker beat
```

The production image uses a multi-stage Dockerfile, wheel build stage, `tini`, `gosu` privilege drop, readiness healthcheck and non-root runtime after entrypoint bootstrap.

## 3. Deploy order

1. Provision/verify PostgreSQL.
2. Provision/verify Redis.
3. Configure `.env` from `ENVIRONMENT_MATRIX.md`.
4. Build and publish the image.
5. Run web with `RUN_MIGRATIONS=1` exactly once per release.
6. Run collectstatic if static assets changed.
7. Start worker with queues `default,madadkar,support`.
8. Start beat.
9. Verify health endpoints.
10. Verify metrics endpoint.
11. Run app smoke tests.

## 4. Docker compose local production-like

```bash
cp .env.example .env
# edit .env and set POSTGRES_PASSWORD / SECRET_KEY
POSTGRES_PASSWORD=<strong-password> docker-compose up --build -d
```

## 5. Smoke checklist

```bash
curl -fsS http://127.0.0.1:8000/api/v1/health/
curl -fsS http://127.0.0.1:8000/api/v1/health/ready/
curl -fsS http://127.0.0.1:8000/api/v1/health/detailed/
curl -fsS http://127.0.0.1:8000/api/v1/metrics/
```

Manual app smoke:

```text
Auth signup/login/OTP/profile
Madadkar public campaign list/detail
Madadkar sandbox participate/payment verify flow
Madadkar admin refund/adjustment/reconciliation visibility
Support Desk authenticated ticket create/submit/reply flow
Support admin assignment/SLA/smart replies/knowledge base visibility
Audit log admin list/export
Notification list/preferences
```

## 6. Rollback

1. Keep previous image tag.
2. Check whether migrations are backward-compatible.
3. If migration is not reversible, restore database backup.
4. Redeploy previous image.
5. Verify health and smoke checks.

## 7. Post-deployment monitoring

Watch:

```text
HTTP 5xx rate
request latency
Celery task failures
DB latency
Redis latency
SLA breach spike
payment failures
OTP delivery failures
audit chain errors
```

Use:

```text
/api/v1/metrics/
/api/v1/health/detailed/
Flower
Sentry
structured JSON logs
```
