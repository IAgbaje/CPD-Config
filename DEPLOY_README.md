# Zedvance Clause Editor — Serving & Deployment

> **SECURITY — READ FIRST**
>
> `index.html` contains **verbatim production legal contract clauses** (CBN waiver, GSI mandate,
> Right of Set-Off, etc.). **Never expose a Vercel deployment publicly.** Enable Deployment
> Protection (password or Vercel Authentication) in Vercel project settings **before** sharing
> any URL. An unprotected deployment is a compliance risk.

---

## Local view (in-session preview)

```bash
python3 -m http.server 8000
```

Then open: **http://localhost:8000/**

The tool loads immediately — no build step, no npm install, no environment variables required.
It is a single self-contained static file.

---

## Deploy to Vercel (recommended: dashboard)

1. Go to [vercel.com](https://vercel.com) → **Add New Project** → import this Git repository.
2. Framework Preset: **Other**
3. Build Command: *(leave blank)*
4. Output Directory: *(leave blank / repo root)*
5. Click **Deploy**.
6. Once deployed, go to **Project Settings → Deployment Protection** and enable either:
   - **Password Protection** (simplest — share the password privately), or
   - **Vercel Authentication** (team members must be signed in to Vercel).
7. Only share the URL **after** protection is active.

---

## Deploy to Vercel (alternative: CLI)

```bash
npm i -g vercel
vercel            # follow prompts; accept static defaults
vercel --prod     # promote to production URL
```

After deploying, enable Deployment Protection in project settings before sharing the URL.

---

## Notes

- The tool is a **single static file** (`index.html`). No environment variables, no build
  pipeline, no server-side code, no npm dependencies.
- `vercel.json` is pre-configured: no build command, no framework preset, root served as-is.
- Do not modify `index.html`, `clause_repository.json`, or `manifest.json` — they contain
  verified production legal language wired to the live backend.
