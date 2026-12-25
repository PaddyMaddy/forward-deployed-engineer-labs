# Authentication and Session Handling in Next.js: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Protect a Next.js app with sign-in, a secure session cookie, route protection and role checks, and see why every check must happen on the server.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Pages (login, dashboard, admin) and the login / logout Server Actions |
| `lib/` | Session cookie, Data Access Layer, sample users, schemas |
| `proxy.ts` | Early redirects before a page renders |
| `.env.example` | Where SESSION_SECRET goes |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Next.js Components, Routing, Forms, Tables and API Calls"
- OpenSSL or any way to make a 32-byte random secret

## Setup
1. Install Node.js LTS.
2. `npm install`
3. Copy `.env.example` to `.env.local` and set SESSION_SECRET to the output of `openssl rand -base64 32`.
4. Practice accounts (sample only): lead-engineer@example.com with password paddy-practice-2026 (admin) and engagement-lead@example.com with password maddy-practice-2026 (agent).

## Steps (same order as the video)
1. Read lib/session.ts, app/actions/auth.ts, proxy.ts and lib/dal.ts.
2. Build and start the app.
3. Open /dashboard signed out.
4. Sign in with a wrong password, then the right one.
5. Inspect the cookie in DevTools.
6. Open /admin, sign out, open /admin again.
7. Sign in as Maddy.
8. Edit the cookie and reload.

## Expected output
```
/dashboard (signed out)  -> /login?next=%2Fdashboard
wrong password           -> Invalid email or password.
Paddy                    -> /dashboard | Signed in as Paddy (admin)
cookie                   -> session, HttpOnly, Secure, SameSite=Lax, Path=/
/login (signed in)       -> /dashboard
Paddy /admin             -> Admin settings
sign out                 -> /login (cookie deleted)
Maddy (next=/admin)      -> /admin | 403: Admins only
forged role=admin cookie -> /login?next=%2Fadmin
```

## Troubleshooting
- Error: SESSION_SECRET missing or shorter than 32 characters -> Create .env.local from .env.example and restart the server
- Signed in, but every page sends you back to /login under `npm start` on plain http://<LAN IP> -> In production the cookie is Secure (HTTPS only); browsers allow it on localhost only. Use HTTPS or test with `npm run dev`
- Login loops after changing SESSION_SECRET -> Old cookies were signed with the old secret: sign in again (that is also how you log everyone out)
- middleware.ts is ignored or warns -> Next.js 16 renamed it: proxy.ts exporting `proxy` (run `npx @next/codemod@latest middleware-to-proxy .`)

## Try it yourself
- Replace lib/users.ts with Microsoft Entra ID or another OpenID Connect provider (Better Auth or your IdP's SDK).
- Add a 'last seen' sliding expiry: refresh the cookie in proxy.ts when it is older than 1 hour.
- Store sessions in a database so you can revoke one session without changing the secret.

## What this lab covers
Protect a Next.js app with sign-in, a secure session cookie, route protection and role checks, and see why every check must happen on the server.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
