# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

PlanPie is a shared-calendar app: Django REST backend (`backend/`), React web client (`web/`, Create React App + TypeScript), and a React Native client (`mobile/`) that is still the template screen plus an unused API client. Comments, docs, UI strings and API error messages are written in Korean.

## Commands

### Run everything locally (macOS/Linux; needs local PostgreSQL with database `plan_pie_db`, user/password `postgres`/`postgres`)

```bash
./run_local.sh   # config.settings_local; foreground, localhost only
./run_dev.sh     # config.settings; binds 0.0.0.0 for phone testing, logs to logs/*.log, kills whatever is on ports 8000/3000
./stop_dev.sh    # stops run_dev.sh servers
```

`README.md` has the Windows steps.

### Backend (from `backend/`)

```bash
source venv/bin/activate
export DJANGO_SETTINGS_MODULE=config.settings_local   # manage.py defaults to config.settings
python manage.py runserver
python manage.py makemigrations && python manage.py migrate
python manage.py test                                  # all tests
python manage.py test accounts.tests.SignupEmailCodeTests.test_signup_creates_verified_logged_in_user   # single test
python manage.py sync_holidays --year 2026             # needs DATA_GO_KR_API_KEY; see HOLIDAY_API_SETUP.md
```

Only `accounts` has tests; the `calendars` and `api` test files are empty stubs.

### Web (from `web/`)

```bash
npm start
npm run build               # also runs type checking and ESLint (react-app config)
npx tsc --noEmit            # type check only
CI=true npm test            # all tests, no watch mode
CI=true npm test -- src/App.test.tsx -t "name"   # single test
```

The only web test, `App.test.tsx`, fails: Jest can't parse axios's ESM build, and the test itself is the leftover CRA "learn react" check. New tests that import `services/api` need `--transformIgnorePatterns 'node_modules/(?!axios)/'` (or the equivalent `jest` config in `package.json`).

### Mobile (from `mobile/`)

`npm start`, `npm run ios`, `npm run android`, `npm run lint`, `npm test`

## Backend architecture

**Settings.** `config/settings.py` is the env-driven base and is what the EC2 deployment uses. `settings_local.py` and `settings_docker.py` import it and hard-code overrides; local uses an in-memory cache instead of Redis. In the base file, values read with `config()` (decouple) come from `backend/.env` or the environment, but values read with `os.getenv()` (email, `FRONTEND_URL`, Google/Kakao IDs) come only from real environment variables, so putting them in `backend/.env` has no effect unless something exports it.

**Apps.** `accounts` handles users and auth, `calendars` holds the whole domain, and `api` is an empty placeholder.

**Auth.** `accounts.User` is a custom model with a UUID primary key and email as `USERNAME_FIELD`; `EmailBackend` accepts email or username. APIs use SimpleJWT and default to `IsAuthenticated`, so public endpoints must opt out with `AllowAny`. Social login (Google/Kakao) exchanges a provider token (a Google ID token or a Kakao access token, both sent as `access_token`) at `/api/accounts/social-login/` for PlanPie JWTs and links to an existing user with the same email. Tokens are only issued or refreshed for users with `is_verified` (`accounts/authentication.py`); unverified logins get a 403 with `code: email_not_verified`. Signup verifies the email first (`accounts/signup.py`): `register/send-code/` mails a 6-digit code, `register/verify-code/` returns a signed `verification_token`, and `register/` requires it. The older emailed-link flow (`verify-email/`, `resend-verification/`) remains for accounts created before this. Without `EMAIL_HOST_USER`, mails are printed to the backend log.

**Calendar domain** (`calendars/models.py`). A `Calendar` has an `owner` plus `CalendarMember` rows (`admin` or `member`). The owner is not automatically a member row, so access queries must check both `owner=user` and `members__user=user`, as the viewsets' `get_queryset` methods do. Permission rules live on the models: `is_admin`, `can_edit_event` (any member), `Event.can_delete` (creator or calendar admin). Serializers expose them as `can_edit`/`can_delete` flags for the UI.

- Events have no color of their own: `Event.color` is a property derived from the `CalendarTag`. Clients write `tag_id` and read nested `tag`.
- `signals.py` creates 10 default tags in `transaction.on_commit` after a calendar is created.
- There is at most one `Checklist` per calendar per date. `by_date` returns a placeholder with `id: null` when none exists.
- Joining works through `Calendar.share_token` links (`/calendar/join/:token` in the web app).

**URLs.** `calendars/urls.py` lists explicit paths (already prefixed with `api/`) before the DRF router. Several of them point to `CalendarViewSet` actions that don't exist yet and fail when requested: `stats`, `leave`, `reset_tags`, `remove_member`, `change_role`, `invite`, `invitations`, `cancel_invitation`. The matching functions in `web/src/services/calendarApi.ts` therefore don't work, nor do the received/accept/decline invitation calls, whose routes are commented out.

## Web architecture

- **API layer:** all calls go through `services/api.ts` (axios instance, `authAPI`) and `services/calendarApi.ts` (`calendarAPI`). Tokens are in `localStorage` (`access_token`, `refresh_token`); an interceptor attaches them and, on a 401, refreshes once and retries, then redirects to `/login`.
- **API base URL:** in development the request interceptor derives it from `window.location.hostname` (port 8000) so phones on the LAN work, and ignores `REACT_APP_API_URL`. Production builds use `REACT_APP_API_URL`.
- **Two auth sources:** `contexts/AuthContext.tsx` wraps the app, but `hooks/useAuth.ts` does not read it. Each `useAuth()` call keeps its own state and fetches the user itself. Routes and most components use the hook.
- **Routing:** `PrivateRoute` with `requireCalendar` shows the calendar creation page in place when the user has no calendars.
- **Main screen:** `pages/Calendar/CalendarView.tsx` (routes `/` and `/calendars`) provides `CalendarContext` and composes the header, left sidebar, month/week/day grids (`CalendarGrid`, `CalendarGridW`, `CalendarGridD`) and `CalendarRightSide` (event editor).
- **`CalendarContext`** loads calendars and events, but its `add*`/`update*`/`delete*` functions change local state only. Callers must make the `calendarAPI` request themselves. `tempEvent` is the unsaved event being created or edited, shared by the grids and the right sidebar.
- Compare calendar dates in the local time zone with date-fns `format(date, 'yyyy-MM-dd')`; `toISOString()` can shift the day.

## Deployment

`Jenkinsfile` builds and starts `deploy/docker-compose.yml` on a single EC2 host (nginx, gunicorn, PostgreSQL, Redis), using a Jenkins secret file as `deploy/.env` (template: `deploy/.env.example`). The backend entrypoint runs migrations and `collectstatic` on start. nginx serves the React build and proxies `/api/` and `/admin/`; Django's static files are at `/django-static/` because React's build owns `/static/`. Details are in `deploy/README.md`.

`docker-compose.dev.yml` and `docker-compose.prod.yml` at the root are gitignored local files, so `./run_docker.sh` only works on machines that have them.

Social login setup is documented in `GOOGLE_LOGIN_SETUP.md`, `GOOGLE_LOGIN_TROUBLESHOOTING.md` and `KAKAO_LOGIN_SETUP.md`.


# Project Development Rules

## 1. Role & Stack
Act as a senior full-stack developer.

- Backend: Django REST Framework
- Frontend: React + TypeScript (Create React App)
- Mobile: React Native
- Database: PostgreSQL
- Deployment: Docker, Jenkins, AWS EC2

Follow the existing project architecture.

## 2. Token Efficiency
- Inspect only relevant files.
- Avoid unnecessary repository scans.
- Do not reread unchanged files.
- Keep responses and code output concise.
- Avoid unrelated refactoring.

## 3. Development
- Implement only requested features.
- Reuse existing components and utilities.
- Preserve existing APIs and behavior.
- Follow existing naming and coding conventions.
- Do not add dependencies without approval.
- Keep frontend and backend responsibilities separate.

## 4. Backend & Database
- Follow existing Django and DRF patterns.
- Preserve authentication and permission rules.
- Use existing serializers and ORM patterns.
- Prevent N+1 queries.
- Use transactions when necessary.
- Review migrations before applying them.
- Never modify production data without approval.

## 5. Frontend
- Follow existing React and TypeScript patterns.
- Reuse existing components and API services.
- Maintain API compatibility.
- Handle loading, errors and empty states.
- Use date-fns for calendar date comparisons.
- Avoid unnecessary state and re-renders.

## 6. Security & Deployment
- Never expose secrets or .env contents.
- Preserve authentication and authorization.
- Do not execute destructive DB or AWS operations without approval.
- Do not deploy or modify production resources without approval.

## 7. Testing
- Run tests related to changed code.
- Run build and type checks when relevant.
- Report actual test results.
- Do not claim unexecuted tests passed.

## 8. Git
- Preserve existing user changes.
- Do not reset, commit or push without approval.
- Review git diff before finishing.

## 9. Workflow
- Simple tasks: implement directly.
- Complex tasks: inspect and plan first.
- Modify only necessary files.
- Ask questions only when essential.

## 10. Response
Report concisely:
1. Changes
2. Modified files
3. Test results
4. Remaining issues