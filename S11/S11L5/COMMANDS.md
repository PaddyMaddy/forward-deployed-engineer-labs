# Authentication and Session Handling in Next.js: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
npm install
cp .env.example .env.local
$s = openssl rand -base64 32; (Get-Content .env.example) -replace '^SESSION_SECRET=.*', "SESSION_SECRET=$s" | Set-Content .env.local
```

## 2. Run

```bash
npm run dev
npm run build && npm start
```
