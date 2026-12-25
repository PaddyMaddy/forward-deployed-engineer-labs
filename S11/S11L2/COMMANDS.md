# TypeScript Essentials and a Responsive Page: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Install and build

```bash
npm install
npx tsc
npx tsc --noEmit
```

## 2. Test

```bash
node --test src/tickets.test.ts
python -m pytest -q test_page.py
```

## 3. Serve

```bash
python -m http.server 8080 --directory public
```
