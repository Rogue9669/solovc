# Deploying SoloVC as a Live Multi-Device Web App (Phone + Desktop Sync)

SoloVC runs as a single FastAPI + SQLite container (`uvicorn --workers 1`) with an automatic seed database bootstrap: when you attach a persistent disk at `/var/data`, SoloVC automatically copies all 106 vetted opportunities (17 active + 89 archived) and 220+ live signals into `/var/data/solovc.db` on first boot, then syncs every Shortlist, Archive, Note, Checklist tick, Deep-Dive Queue item, and Live Scout run across every device.

---

## Option A (Fastest — 3 Minutes): Deploy on Render via `render.yaml`
1. Go to **https://dashboard.render.com** → **New +** → **Blueprint**.
2. Connect your GitHub repo **`Rogue9669/solovc`**. Render reads `render.yaml` automatically (mounts a 1 GB persistent disk at `/var/data` and auto-generates a strong `SOLOVC_ACCESS_TOKEN`).
3. Optional: paste your `GEMINI_API_KEY` (from Google AI Studio) so **+ Vet Idea**, **↻ Re-Vet**, and **Run AI Deep-Dive Now** use live Gemini models.
4. Click **Apply**. Copy the generated `SOLOVC_ACCESS_TOKEN` from Render's **Environment** tab.
5. Open your Render HTTPS URL (`https://solovc-webapp.onrender.com`), enter your passcode once (stays signed in for 30 days via `HttpOnly` cookie), and tap **Share → Add to Home Screen** on your phone to install SoloVC as a PWA app!

## Option B (Lowest Latency in Australia): Fly.io Sydney (`syd`)
```bash
fly launch --copy-config --no-deploy
fly volumes create solovc_data --region syd --size 1
fly secrets set SOLOVC_ACCESS_TOKEN="your-strong-passcode" GEMINI_API_KEY="your-key"
fly deploy
```

## Option C (Cheapest Long-Term): Docker + Caddy on Any VPS
```bash
git clone https://github.com/Rogue9669/solovc.git && cd solovc
cp .env.example .env   # set SOLOVC_ACCESS_TOKEN & GEMINI_API_KEY
docker compose up -d --build
```
Put Caddy in front with automatic HTTPS:
```caddyfile
solovc.yourdomain.com {
    reverse_proxy 127.0.0.1:8000
}
```
