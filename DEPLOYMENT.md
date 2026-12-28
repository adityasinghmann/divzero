# Deploying DIV/ZERO for free

Target: the whole stack on **one Oracle Cloud "Always Free" Arm VM**, behind Caddy with automatic
HTTPS, on a free DuckDNS hostname. Running cost: **₹0 / $0**. Oracle asks for a card at sign-up
for identity verification only.

```text
                 Internet (443/80)
                        │
                ┌───────▼────────┐  automatic Let's Encrypt
                │     caddy      │  one origin: https://<you>.duckdns.org
                └──┬──────────┬──┘
        /api/*     │          │   everything else
          ┌────────▼───┐  ┌───▼──────────┐
          │    api     │  │ client (nginx)│
          └─┬────┬───┬─┘  └──────────────┘
            │    │   │  (internal compose network only)
     postgres  redis  kafka ◄──── judge ──► /var/run/docker.sock ──► g++ sandbox containers
```

## Why this host

The judge starts a sibling Docker container for every compile and test run, so it needs a real
Docker daemon. Render, Railway, Fly, Koyeb, Vercel and similar free tiers do not give you one, and
they would also mean four separate free services (Postgres, Redis, Kafka, compute) with sleep
timers and expiring trials. A single VM avoids all of that.

Oracle's Always Free tier currently gives **2 Arm OCPUs and 12 GB RAM** in total for Ampere A1
(it was halved from 4 / 24 GB in June 2026), 200 GB of block storage and 10 TB/month egress.
Every image this project uses is published for arm64, including the judge's
`frolvlad/alpine-gxx`, Temurin, Python, Kafka, Postgres, Redis, Caddy and Node.

### Memory budget (measured settings from `benchmarks/`)

| Service | Budget |
| --- | --- |
| Kafka (heap 256–512 MB) | ~700 MB |
| api (heap 256–384 MB) | ~550 MB |
| judge (same image) | ~550 MB |
| PostgreSQL | ~150 MB |
| Redis (`maxmemory 128mb`) | ≤ 150 MB |
| Caddy + nginx | ~50 MB |
| Each running submission | ≤ 256 MB (one at a time) |
| **Baseline** | **~2.1 GB** |

Recommended VM: **2 OCPU / 6 GB**. See "Idle reclamation" below for why not the full 12 GB.

---

## 0. Push the code (from your laptop)

Everything you benchmarked on 19 Oct (outbox, SSE, V6/V7 migrations, 146 passing API tests, the
benchmark suite) is still uncommitted; GitHub `main` and `new_features` are both at `03cf110`.

```powershell
cd D:\divzero-main
git add -A
git status            # check: no .env, no hs_err_*.log, no *-events.jsonl
git commit -m "Transactional outbox, SSE live verdicts, benchmarks, production deployment"
git push origin new_features
```

Then open a pull request `new_features → main` on GitHub and merge it (the CI workflow added in
`.github/workflows/ci.yml` runs on it). The server deploys from `main`.

## 1. Create the Oracle Cloud VM

1. Sign up at <https://www.oracle.com/cloud/free/>. Pick a **home region** close to your users
   (e.g. Mumbai or Hyderabad); it cannot be changed later. If A1 capacity there is exhausted, you
   will see "Out of host capacity" in step 3 — retry later or try another availability domain.
2. *Compute → Instances → Create instance*
   - Image: **Canonical Ubuntu 24.04** (the aarch64 build is picked automatically for A1)
   - Shape: **Ampere → VM.Standard.A1.Flex**, **2 OCPUs, 6 GB memory**
   - Networking: create a new VCN with a public subnet, **assign a public IPv4 address**
   - SSH keys: upload your public key (or download the generated private key)
   - Boot volume: default (~47 GB) is enough
3. Note the instance's **public IP**.
4. Open the web ports: *Networking → Virtual cloud networks → your VCN → Security → Default
   security list → Add ingress rules*, source `0.0.0.0/0`:
   - TCP, destination port `80`
   - TCP, destination port `443`
   - UDP, destination port `443` (HTTP/3, optional)

## 2. Get a free hostname

1. Sign in at <https://www.duckdns.org> (GitHub login works).
2. Create a subdomain, e.g. `divzero` → `divzero.duckdns.org`, and set its IP to the VM's
   public IP. (Already own a domain? Point an `A` record at the IP instead.)

Wait until `nslookup divzero.duckdns.org` returns the VM's IP; Caddy needs that to obtain the
HTTPS certificate.

## 3. Prepare the server

```bash
ssh ubuntu@<public-ip>
git clone https://github.com/adityasinghmann/divzero.git
cd divzero
bash deploy/setup-server.sh      # Docker, firewall 80/443, workspace dir, 2 GB swap, judge image
exit                             # log out and back in so the docker group applies
```

## 4. Configure and launch

```bash
ssh ubuntu@<public-ip>
cd divzero
cp .env.production.example .env.production
for v in POSTGRES_PASSWORD REDIS_PASSWORD JWT_SECRET; do
  echo "$v=$(openssl rand -base64 48 | tr -d '/+=' | cut -c1-48)"; done
nano .env.production             # paste the three values, set DOMAIN=divzero.duckdns.org
bash deploy/deploy.sh --no-pull
```

The first build compiles the Spring Boot jar and the React bundle on the VM (roughly 5–10 minutes
on 2 Arm cores). The script finishes when `https://<DOMAIN>/api/health` answers.

## 5. First-time setup in the app

1. Open `https://<DOMAIN>`, sign up with your own account.
2. Promote it: `bash deploy/make-admin.sh <your-username>`, then sign out and in again.
3. The built-in problems are already there. Use `/admin` to add your own problems and test cases
   (mark at least one test as a sample).
4. Submit a solution and watch it go `QUEUED → RUNNING → Accepted` live.

## 6. Backups

```bash
mkdir -p ~/divzero-backups
crontab -e
# add:
15 3 * * * /home/ubuntu/divzero/deploy/backup.sh >> /home/ubuntu/divzero-backups/backup.log 2>&1
```

Keeps 14 days of gzipped `pg_dump`s on the VM. For off-machine copies, periodically
`scp ubuntu@<ip>:divzero-backups/*.sql.gz .` (or push them to Oracle Object Storage, 10 GB free).

Restore, on this server or on a new one after step 4:

```bash
bash deploy/restore.sh ~/divzero-backups/divzero-<date>.sql.gz
```

It replaces everything in the database, asks first, saves the current data before touching it, and
changes nothing if the backup is damaged. Sessions keep working if `JWT_SECRET` is the same one;
on a new server with a new secret, people sign in again.

## 7. Updating

Merge to `main` on GitHub, then on the server:

```bash
cd ~/divzero && bash deploy/deploy.sh
```

Flyway applies new migrations on startup. Expect ~30 s of downtime while the containers restart.

---

## Idle reclamation (read this)

Oracle may reclaim an Always Free instance it considers idle: over 7 days, 95th-percentile CPU
below 20 %, network below 20 % **and** (on A1) memory below 20 %. A hobby judge will usually be
under the CPU and network thresholds, so memory is what keeps it alive. With ~2.1 GB in use, a
**6 GB** VM sits around 35 % memory; a 12 GB VM would hover near 18 % and be at risk. Check
*Instance → Metrics* after the first week.

The robust fix is to **upgrade the account to Pay As You Go**: idle reclamation applies only to
Always Free accounts, and Always Free resources stay free on PAYG. The trade-off is that anything
you create beyond the free limits is billed, so set a budget alert (*Billing → Budgets*, e.g. ₹1)
if you upgrade.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Browser can't connect at all | VCN security list (step 1.4) **and** `sudo iptables -L INPUT -n` show 80/443 accepted |
| Certificate error / Caddy logs `challenge failed` | DNS must already resolve to the VM; port 80 must be open; `docker compose -f docker-compose.prod.yml --env-file .env.production logs caddy` |
| Every submission ends in Internal Error | `... logs judge`; `ls -ld /var/lib/divzero-workspaces`; `docker pull frolvlad/alpine-gxx` |
| Verdict appears only after ~15 s | The SSE stream is being buffered; the shipped Caddyfile disables that (`flush_interval -1`) — keep it if you change proxies |
| CORS errors | `DOMAIN` in `.env.production` must exactly match the hostname in the browser |
| API keeps restarting | `... logs api` — usually a missing/short `JWT_SECRET` or Postgres still starting |

## Security notes

- Only Caddy is reachable from the internet; Postgres, Redis, Kafka, the API and the judge listen
  on the internal Docker network only. Redis is password-protected anyway.
- The judge has the Docker socket, which is effectively root on this VM (see "Known Limitations"
  in README.md). Because the VM runs nothing else, an escape costs you this VM, not your laptop —
  but don't put other secrets on it.
- `.env.production` holds every secret and is git-ignored. Rotating `JWT_SECRET` logs everyone out.

## Alternatives considered

| Option | Why not (for now) |
| --- | --- |
| Render / Railway / Fly / Koyeb free tiers | No Docker daemon for the judge; free web services sleep or have usage caps |
| Google Cloud e2-micro (always free) | 1 GB RAM: not enough for Kafka + two JVMs |
| Split: Vercel/Cloudflare Pages (client) + Neon (Postgres) + Upstash (Redis) + VM (judge) | Works, but more accounts, cross-origin CORS, and Kafka still needs a host; the single VM is simpler |
| AWS / Azure free tier | 12-month trials, 1 GB instances |
