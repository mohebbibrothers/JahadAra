# جهادآرا — JahadAra Enterprise Backend

<p align="center">
  <strong>Backend متمرکز، production-minded و high-level برای مددکار و تیکتینگ/پشتیبانی</strong><br />
  Django 6 · DRF · PostgreSQL · Redis · Celery · OpenAPI · JWT · Audit Trail · Madadkar · Support Desk
</p>

---

## فهرست سریع

- [1. هدف پروژه](#1-هدف-پروژه)
- [2. دامنه‌های فعال](#2-دامنههای-فعال)
- [3. معماری و استاندارد مهندسی](#3-معماری-و-استاندارد-مهندسی)
- [4. نصب و اجرای Local](#4-نصب-و-اجرای-local)
- [5. Docker و Runtime](#5-docker-و-runtime)
- [6. Quality Gate و CI](#6-quality-gate-و-ci)
- [7. Environment و Providerها](#7-environment-و-providerها)
- [8. Core، Auth، Audit و Notifications](#8-core-auth-audit-و-notifications)
- [9. Madadkar — مددکار مالی/خیریه](#9-madadkar--مددکار-مالیخیریه)
- [10. Support Desk — تیکت و پشتیبانی](#10-support-desk--تیکت-و-پشتیبانی)
- [11. سناریوهای end-to-end](#11-سناریوهای-end-to-end)
- [12. Production Runbooks](#12-production-runbooks)

---

## 1. هدف پروژه

**JahadAra** یک backend حرفه‌ای و production-grade است که با الگوی enterprise داخلی و تمرکز روی دو دامنه ضروری این محصول ساخته شده است:

```text
Madadkar      → مدیریت کمک، کمپین، پرداخت، رسید، تطبیق مالی، ریسک و شفافیت
Support Desk  → تیکتینگ، SLA، تقویم کاری، تخصیص هوشمند، دانشنامه و پاسخ هوشمند
```

هدف این پروژه این نیست که فقط دو app ساده داشته باشد؛ هدف این است که همین دو app با تمام وابستگی‌های واقعی و استانداردهای enterprise اجرا شوند:

```text
Service-layer mutations
Selector-layer reads
Audit logging for sensitive actions
JWT authentication
OpenAPI clean contract
Celery/Redis background operations
PostgreSQL production readiness
Security gates
Performance/health observability
```

---

## 2. دامنه‌های فعال

این پروژه عمداً فقط appهای لازم را دارد:

```text
apps/core            → زیرساخت مشترک، health، metrics، response envelope، storage، performance
apps/authentication  → کاربر، JWT، OTP، session، risk signals
apps/audit_logs      → audit trail و forensic hash chain
apps/notifications   → notification engine مورد نیاز workflowها
apps/madadkar        → دامنه مددکار با تمام جزئیات مالی
apps/support_desk    → دامنه تیکت/پشتیبانی با SLA و KB و smart replies
```

اپ‌های غیرضروری مثل R4J، LMS، Tabyin، Kindness Wall، Public Reports، Activity و Command Center عمداً در این پروژه اضافه نشده‌اند.

---

## 3. معماری و استاندارد مهندسی

جریان استاندارد request:

```text
Client → DRF View → Serializer → Service/Selector → Model/DB/Cache/Celery/Audit → Response Envelope
```

قواعد غیرقابل مذاکره:

```text
View فقط orchestration است.
Mutation فقط در service layer انجام می‌شود.
Readهای مهم از selector layer می‌آیند.
عملیات حساس audit می‌شود.
OpenAPI بدون warning باید validate شود.
Migration drift ممنوع است.
Production code نباید TODO/pass/placeholder داشته باشد.
```

---

## 4. نصب و اجرای Local

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
make install
python manage.py migrate
python manage.py runserver
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
make install
python manage.py migrate
python manage.py runserver
```

ساخت superuser:

```bash
python manage.py createsuperuser
```

---

## 5. Docker و Runtime

سرویس‌های `docker-compose.yml`:

```text
web       → Django/Gunicorn
postgres  → PostgreSQL 17
redis     → Redis cache/broker/result backend
worker    → Celery worker روی queueهای default,madadkar,support
beat      → Celery beat برای jobهای دوره‌ای
flower    → monitoring ساده Celery
```

اجرا:

```bash
cp .env.example .env
# SECRET_KEY و POSTGRES_PASSWORD را تنظیم کن
docker-compose up --build -d
```

Health readiness:

```text
GET /api/v1/health/ready/
```

---

## 6. Quality Gate و CI

دستور اصلی:

```bash
make verify
```

شامل:

```text
pip check
pip-audit
bandit
detect-secrets
ruff
Django check
Django deploy check
makemigrations --check
OpenAPI validate
pytest + coverage >= 82%
```

آخرین وضعیت verified در این scaffold:

```text
685 passed
coverage >= 82%
OpenAPI warnings: 0
```

---

## 7. Environment و Providerها

فایل مرجع:

```text
.env.example
```

### Email

برای development backend خوانای console فعال است. برای SMTP واقعی:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp-relay.brevo.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=...
EMAIL_HOST_PASSWORD=...
DEFAULT_FROM_EMAIL=no-reply@example.com
```

### SMS

تا قبل از مجوز SMS، provider می‌تواند console/dev باشد. بعداً با env فعال می‌شود:

```env
OTP_PROVIDER=sms
OTP_SMS_PROVIDER=http
SMS_API_URL=https://provider.example/send
SMS_API_KEY=...
```

### Payment / Zarinpal readiness

Madadkar workflowها provider-ready هستند. تا قبل از مجوز:

```env
MADADKAR_PAYMENT_PROVIDER=sandbox
```

بعد از مجوز:

```env
MADADKAR_PAYMENT_PROVIDER=zarinpal
MADADKAR_ZARINPAL_MERCHANT_ID=...
```

---

## 8. Core، Auth، Audit و Notifications

### Core

```text
Response Envelope
StandardPagination
Health checks
Prometheus metrics
Performance contracts
DB query telemetry
File security scanner
Provider readiness diagnostics
Storage abstraction
```

Endpointها:

```text
GET /api/v1/health/
GET /api/v1/health/ready/
GET /api/v1/health/detailed/
GET /api/v1/metrics/
```

### Authentication

```text
JWT login/refresh/logout
OTP signup/login
profile/me
identifier management
AuthSession management
AuthRiskSignal review
admin user management
```

نمونه endpointها:

```text
POST /api/v1/auth/signup/request/
POST /api/v1/auth/signup/verify/
POST /api/v1/auth/login/password/
POST /api/v1/auth/token/refresh/
GET  /api/v1/auth/sessions/
POST /api/v1/auth/sessions/{session_id}/revoke/
GET  /api/v1/auth/admin/risk-signals/
POST /api/v1/auth/admin/risk-signals/{signal_id}/review/
```

### Audit Logs

Audit برای عملیات حساس فعال است و hash chain forensic دارد.

```bash
python manage.py verify_audit_chain
python manage.py export_audit_package --output ./audit_exports
python manage.py audit_retention_report
```

APIها:

```text
GET /api/v1/audit-logs/admin/logs/
GET /api/v1/audit-logs/admin/logs/{audit_log_id}/
GET /api/v1/audit-logs/admin/logs/export/
```

### Notifications

Notification engine برای eventهای داخلی مددکار/پشتیبانی آماده است:

```text
NotificationTemplate
NotificationEvent
NotificationDelivery
NotificationPreference
```

APIها:

```text
GET /api/v1/notifications/me/
POST /api/v1/notifications/me/{delivery_id}/read/
POST /api/v1/notifications/me/read-all/
GET,POST /api/v1/notifications/me/preferences/
GET /api/v1/notifications/admin/events/
GET /api/v1/notifications/admin/deliveries/
GET /api/v1/notifications/admin/templates/
```

---

## 9. Madadkar — مددکار مالی/خیریه

Madadkar در JahadAra با سطح enterprise کامل پیاده‌سازی شده است.

### قابلیت‌ها

```text
Sponsor management
Campaign lifecycle
Campaign gallery
Participation/payment
Sandbox/Zarinpal provider contract
Payment verification
Refund workflow
Financial adjustment workflow
Risk signals
Campaign intelligence
Donation receipts
Receipt verification
Settlement reconciliation
Disbursement ledger
Public transparency
Financial control snapshots
Scheduled Celery controls
```

### سناریوی مالی کامل

```text
1. ادمین sponsor و campaign می‌سازد.
2. campaign منتشر می‌شود.
3. کاربر participate می‌کند.
4. payment provider verify انجام می‌دهد.
5. payment موفق ledger و counters را update می‌کند.
6. receipt صادر می‌شود.
7. reconciliation batch با گزارش provider تطبیق می‌شود.
8. refund/adjustment/disbursement فقط از workflow audit‌شده انجام می‌شود.
9. transparency public-safe نمایش داده می‌شود.
10. financial control snapshot سلامت مالی را پایش می‌کند.
```

### APIهای مهم

```text
GET,POST /api/v1/madadkar/admin/sponsors/
GET,POST /api/v1/madadkar/admin/campaigns/
POST /api/v1/madadkar/admin/campaigns/{campaign_id}/publish/
GET /api/v1/madadkar/campaigns/
GET /api/v1/madadkar/campaigns/{slug}/
POST /api/v1/madadkar/campaigns/{slug}/participate/
GET,POST /api/v1/madadkar/payment/verify/
GET,POST /api/v1/madadkar/admin/refunds/
POST /api/v1/madadkar/admin/refunds/{refund_id}/{action}/
GET,POST /api/v1/madadkar/admin/adjustments/
POST /api/v1/madadkar/admin/adjustments/{adjustment_id}/{action}/
GET /api/v1/madadkar/admin/risk-signals/
POST /api/v1/madadkar/admin/risk-signals/{signal_id}/review/
POST /api/v1/madadkar/admin/reconciliation/import/
GET /api/v1/madadkar/admin/reconciliation/batches/
GET,POST /api/v1/madadkar/admin/disbursements/
POST /api/v1/madadkar/admin/disbursements/{disbursement_id}/{action}/
GET /api/v1/madadkar/campaigns/{slug}/transparency/
GET /api/v1/madadkar/admin/financial-controls/latest/
POST /api/v1/madadkar/admin/financial-controls/generate/
```

Management command:

```bash
python manage.py generate_madadkar_financial_control
```

---

## 10. Support Desk — تیکت و پشتیبانی

Support Desk با سطح enterprise کامل پیاده‌سازی شده است.

### قابلیت‌ها

```text
Department/category/ticket type setup
Ticket draft/submit/reply/reopen/close
Admin assignment/status/internal-note/escalation
SLA policies
Business calendars and holidays
SLA breach detection
Canned responses
Duplicate detection/review
Knowledge base
Smart replies
Assignment load balancing
CSAT
Exports and analytics
```

### سناریوی تیکت کامل

```text
1. کاربر ticket draft می‌سازد.
2. ticket submit می‌شود و SLA due محاسبه می‌شود.
3. assignment recommendation ساخته می‌شود.
4. ادمین auto-assign می‌کند.
5. agent از knowledge base و smart replies کمک می‌گیرد.
6. reply/internal-note/status-change audit/timeline می‌شود.
7. کاربر satisfaction ثبت می‌کند.
8. مدیر exportهای SLA/CSAT/messages/tickets را می‌گیرد.
```

### APIهای مهم

```text
GET,POST /api/v1/support/me/tickets/
GET,PATCH /api/v1/support/me/tickets/{ticket_number}/
POST /api/v1/support/me/tickets/{ticket_number}/submit/
POST /api/v1/support/me/tickets/{ticket_number}/reply/
POST /api/v1/support/me/tickets/{ticket_number}/attachments/
POST /api/v1/support/me/tickets/{ticket_number}/reopen/
POST /api/v1/support/me/tickets/{ticket_number}/satisfaction/
GET /api/v1/support/me/tickets/{ticket_number}/timeline/
GET /api/v1/support/admin/tickets/
GET /api/v1/support/admin/tickets/{ticket_number}/
POST /api/v1/support/admin/tickets/{ticket_number}/assign/
GET /api/v1/support/admin/tickets/{ticket_number}/assignment-recommendation/
POST /api/v1/support/admin/tickets/{ticket_number}/auto-assign/
GET /api/v1/support/admin/tickets/{ticket_number}/smart-replies/
POST /api/v1/support/admin/tickets/{ticket_number}/smart-replies/use/
GET,POST /api/v1/support/admin/knowledge/articles/
POST /api/v1/support/admin/knowledge/articles/{article_id}/publish/
POST /api/v1/support/admin/knowledge/articles/{article_id}/archive/
GET /api/v1/support/admin/export/tickets/
GET /api/v1/support/admin/export/messages/
GET /api/v1/support/admin/export/sla/
GET /api/v1/support/admin/export/csat/
```

Celery tasks:

```text
apps.support_desk.tasks.mark_support_sla_breaches_task
apps.support_desk.tasks.cleanup_stale_support_drafts_task
apps.support_desk.tasks.daily_support_digest_task
```

---

## 11. سناریوهای end-to-end

### Madadkar

```text
Admin creates campaign → user participates → payment verified → receipt issued → reconciliation imported → disbursement approved → transparency exposed
```

### Support

```text
User submits ticket → SLA calculated → recommendation generated → auto-assign → smart reply used → ticket resolved → CSAT/export available
```

### Security/Audit

```text
Sensitive admin mutation → service transaction → audit log → hash chain → exportable forensic package
```

---

## 12. Production Runbooks

Runbookهای production در مسیر زیر هستند:

```text
docs/production/ENVIRONMENT_MATRIX.md
docs/production/DEPLOYMENT_RUNBOOK.md
docs/production/BACKUP_RESTORE_RUNBOOK.md
docs/production/INCIDENT_RESPONSE_RUNBOOK.md
docs/production/SECRET_ROTATION_RUNBOOK.md
docs/production/RELEASE_CHECKLIST.md
docs/production/PRODUCTION_10_10_STATUS.md
```

قبل از هر release:

```bash
make verify
python manage.py spectacular --file schema.yaml --validate
python manage.py verify_audit_chain
```

---

## اصل نهایی

JahadAra فقط دو دامنه اصلی دارد، اما همان دو دامنه با استاندارد کامل enterprise نگه‌داری می‌شوند:

```text
کمتر، اما عمیق‌تر؛ بدون اپ اضافه، بدون shortcut، با audit، تست، schema و runtime production-ready.
```

---

## 13. Production Deployment Playbook کامل

برای دیپلوی نهایی روی سرور، ترتیب پیشنهادی این است:

```text
1. provision کردن PostgreSQL production
2. provision کردن Redis production
3. ساخت bucket/object storage یا تصمیم آگاهانه برای local media
4. تنظیم DNS و reverse proxy/TLS
5. تنظیم env از روی .env.example و docs/production/ENVIRONMENT_MATRIX.md
6. اجرای make verify روی همان commit
7. build image
8. اجرای migration فقط یک‌بار در release
9. اجرای collectstatic
10. بالا آوردن web/worker/beat
11. تست health/ready/detailed/metrics
12. تست smoke مددکار و پشتیبانی
13. فعال‌سازی monitoring/logging/backup
```

### حداقل envهای production

```env
DJANGO_SETTINGS_MODULE=config.settings.production
DEBUG=False
SECRET_KEY=<strong-secret>
JWT_SIGNING_KEY=<separate-strong-secret>
ALLOWED_HOSTS=jahadara.example.com
CORS_ALLOWED_ORIGINS=https://jahadara.example.com
DATABASE_ENGINE=postgres
POSTGRES_DB=jahadara
POSTGRES_USER=jahadara
POSTGRES_PASSWORD=<strong-password>
POSTGRES_HOST=<postgres-host>
CACHE_BACKEND=redis
REDIS_URL=redis://<redis-host>:6379/1
CELERY_BROKER_URL=redis://<redis-host>:6379/2
CELERY_RESULT_BACKEND=redis://<redis-host>:6379/2
LOG_FORMAT=json
```

### Smoke test نهایی مددکار

```text
1. login یا signup test user
2. مشاهده لیست campaignهای public
3. ایجاد campaign توسط admin در staging
4. publish campaign
5. participate با sandbox provider
6. verify payment
7. مشاهده receipt
8. verify receipt public endpoint
9. تست refund request/admin action
10. تست reconciliation import
11. تست disbursement flow
12. تست transparency endpoint
13. تولید financial control snapshot
```

### Smoke test نهایی پشتیبانی

```text
1. ساخت department/category/type توسط admin
2. ساخت ticket draft توسط user
3. submit ticket
4. محاسبه SLA
5. admin assignment recommendation
6. auto-assign
7. admin reply
8. user reply
9. smart replies generation/use
10. knowledge article publish/use
11. close/resolution flow
12. satisfaction submit
13. export tickets/messages/SLA/CSAT
```

### Production monitoring checklist

```text
/api/v1/health/ready/ باید ok باشد
/api/v1/health/detailed/ نباید error داشته باشد
/api/v1/metrics/ باید scrape شود
Celery worker باید queueهای default,madadkar,support را consume کند
Celery beat باید scheduled jobs را dispatch کند
Sentry/structured logs باید request_id داشته باشند
backup database/media باید تست restore داشته باشد
```

---

## 14. GitHub Actions / CI

CI در مسیر زیر تعریف شده است:

```text
.github/workflows/ci.yml
```

روی push و pull request به `main` اجرا می‌شود و همان quality gate لوکال را enforce می‌کند:

```bash
make verify
```

هیچ releaseای نباید بدون green بودن CI deploy شود.

---

## 15. مرز دامنه‌ها و دلیل نبودن اپ‌های اضافه

JahadAra عمداً platform کوچک‌تر اما عمیق‌تر است. هر کدی که مستقیماً برای مددکار، پشتیبانی یا زیرساخت لازم این دو نباشد، وارد پروژه نشده است. بنابراین دامنه‌های فعال فقط این‌ها هستند:

```text
core
authentication
audit_logs
notifications
madadkar
support_desk
```

این تصمیم باعث می‌شود:

```text
سطح حمله کمتر شود
schema خلوت‌تر بماند
migrationها قابل فهم‌تر باشند
CI سریع‌تر باشد
نگه‌داری production ساده‌تر باشد
تمرکز محصول روی مالی/پشتیبانی حفظ شود
```
