# PulseChain: HIV/ARV Shipment Delay and Stock-out Early-Warning System

Capstone project by **Ineza Bella Melissa**, BSc Software Engineering, African Leadership University.
Supervisor: **Elvira Immaculate Khwatenge**.

PulseChain predicts how likely an HIV/ARV shipment is to arrive late, forecasts **when a facility will run out of stock** if its next delivery is late, and shows the result on a live dashboard with an interactive map. Health workers can report shortages and stock levels; each user sees only the data for their own country or district.

This README is written so that a moderator can install and run the whole project from a fresh computer. If you only want to see it working, open the **live app** at https://pulsechain-x3es.onrender.com and sign in with an account from [section 6](#6-signing-in-and-a-5-minute-tour). To run it on your own computer, follow **Quick start** (about 10 minutes).

---

## Contents

1. [Links](#1-links)
2. [What the system does](#2-what-the-system-does)
3. [Requirements](#3-requirements)
4. [Quick start (Windows)](#4-quick-start-windows)
5. [Quick start (macOS and Linux)](#5-quick-start-macos-and-linux)
6. [Signing in and a 5-minute tour](#6-signing-in-and-a-5-minute-tour)
7. [Running with Docker](#7-running-with-docker)
8. [Deploying online (Render)](#8-deploying-online-render)
9. [Running the tests](#9-running-the-tests)
10. [Retraining the model (optional)](#10-retraining-the-model-optional)
11. [Configuration (environment variables)](#11-configuration-environment-variables)
12. [Troubleshooting](#12-troubleshooting)
13. [How it works](#13-how-it-works)
14. [Project structure](#14-project-structure)
15. [API reference](#15-api-reference)
16. [Database schema](#16-database-schema)
17. [Results and limitations](#17-results-and-limitations)
18. [Ethics and data](#18-ethics-and-data)

---

## 1. Links

| Item | Link |
|---|---|
| **Live app** | **https://pulsechain-x3es.onrender.com** (free plan: the first visit after a quiet period can take about a minute to wake up) |
| Source code | https://github.com/belladev250/pulsechain-arv-delay-prediction |
| Video demo | https://youtu.be/dSEp1qXfAhk |
| Technical report (PDF) | https://drive.google.com/file/d/17PQSpHnCUyUBLQaYxgWR-y9QbzcDY1tB/view?usp=sharing |
| Test plan and results | [`TEST_PLAN.md`](TEST_PLAN.md) |

## 2. What the system does

| Screen | What it does |
|---|---|
| **Dashboard** | Live summary: shortages, predicted delay risk, forecast stock-outs, an **interactive map** of East Africa (countries shaded by predicted delay risk, one marker per facility coloured by its worst status), districts that need attention, delay causes and a model check. |
| **Stock forecast** | A facility enters stock on hand, average monthly use, the next delivery date and the supplier. PulseChain works out how many days the stock will last, when the delivery is likely to arrive given the supplier's predicted delay risk, and whether the facility will **run out before the delivery arrives**. |
| **Predict risk** | One shipment: risk band (High, Medium, Low), calibrated probability of a late delivery, and plain-language reasons (SHAP). |
| **Shipments** | Held-out historical shipments ranked by risk, with the real outcome, a "Why?" explanation and delay-cause logging. |
| **Batch** | Upload a CSV, score every row, download the results. |
| **Report shortage** | Log a shortage, mark it restocked, search, filter and delete. |
| **Model** | Test-set metrics compared with the simple vendor rule, and how to read them. |
| **Feedback** | System Usability Scale (SUS) questionnaire with a live average. |
| **Users** | Managers approve, deactivate and change roles of accounts in their scope. |
| **Privacy** | Privacy notice and deletion of your own account. |

## 3. Requirements

| Software | Version | Check with | Download |
|---|---|---|---|
| Python | **3.10, 3.11, 3.12 or 3.13** (tested on 3.12 on Windows and 3.13 on Linux). Python 3.14 is **not** supported, because the saved model needs scikit-learn 1.6.1 | `python --version` | https://www.python.org/downloads/ (on Windows tick **"Add python.exe to PATH"**) |
| Node.js | 18 or newer (LTS 20 or 22 recommended), includes npm | `node --version` | https://nodejs.org |
| Git | any recent version | `git --version` | https://git-scm.com/downloads |
| Browser | current Chrome, Edge, Firefox or Safari | | |
| Docker (optional) | 24 or newer | `docker --version` | https://www.docker.com/products/docker-desktop |

Hardware: any laptop, CPU only, about 1 GB of free disk space for the packages. An internet connection is needed for installing packages and for the map background tiles (the country borders work offline).

Python packages (installed in step 3 below, from `app/requirements.txt`): FastAPI, uvicorn, pydantic, pandas, numpy, scikit-learn 1.6.1, LightGBM, SHAP, joblib.
JavaScript packages (installed by `npm install`, from `frontend/package.json`): React 18, Vite 5, Tailwind CSS 3, Recharts 2, Leaflet 1.9.

## 4. Quick start (Windows)

Use **PowerShell** (Start menu, type "PowerShell"). Every command below is typed in PowerShell.

**Step 1. Get the code**
```powershell
cd $HOME\Documents
git clone https://github.com/belladev250/pulsechain-arv-delay-prediction.git
cd pulsechain-arv-delay-prediction
```
(Or download the ZIP from GitHub with **Code > Download ZIP**, extract it, and `cd` into the extracted folder.)

**Step 2. Create and activate a virtual environment**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
Your prompt now starts with `(venv)`. If PowerShell says *"running scripts is disabled on this system"*, run this once and then activate again:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
(If you use the old Command Prompt `cmd` instead, activate with `venv\Scripts\activate.bat`.)

**Step 3. Install the Python packages** (2 to 5 minutes)
```powershell
python -m pip install --upgrade pip
pip install -r app\requirements.txt
```

**Step 4. Build the web interface** (1 to 2 minutes)
```powershell
cd frontend
npm install
npm run build
cd ..
```

**Step 5. Start the server**
```powershell
cd app
uvicorn main:app --port 8000
```
Wait for `Uvicorn running on http://127.0.0.1:8000`. The first start also prints `First start: created administrator admin@pulsechain.local`.

**Step 6. Open the app** at **http://127.0.0.1:8000** and sign in (see [section 6](#6-signing-in-and-a-5-minute-tour)).

To stop the server press `Ctrl + C`. To start it again later:
```powershell
cd $HOME\Documents\pulsechain-arv-delay-prediction
.\venv\Scripts\Activate.ps1
cd app
uvicorn main:app --port 8000
```

## 5. Quick start (macOS and Linux)

```bash
git clone https://github.com/belladev250/pulsechain-arv-delay-prediction.git
cd pulsechain-arv-delay-prediction

python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r app/requirements.txt

cd frontend && npm install && npm run build && cd ..

cd app
uvicorn main:app --port 8000
```
Open **http://127.0.0.1:8000**.
On macOS, LightGBM needs the OpenMP library. If importing it fails with `libomp.dylib` not found, run `brew install libomp`.

### Development mode (optional, for editing the code)
Run the backend and the frontend separately so that changes reload automatically. Terminal 1:
```bash
cd app
uvicorn main:app --reload --port 8000
```
Terminal 2:
```bash
cd frontend
npm run dev
```
Open **http://localhost:5173**. Vite forwards `/api` requests to port 8000.

The interactive API documentation (Swagger UI) is at **http://127.0.0.1:8000/docs** in both modes.

## 6. Signing in and a 5-minute tour

The first start creates these accounts:

| Account | Email | Password | Sees |
|---|---|---|---|
| Administrator | `admin@pulsechain.local` | `Admin#2026` | All 7 countries |
| Country manager | `rwanda.manager@pulsechain.local` | `Demo#2026` | Rwanda, all districts |
| District officer | `gasabo@pulsechain.local` | `Demo#2026` | Gasabo district, Rwanda |
| District officer | `kampala@pulsechain.local` | `Demo#2026` | Kampala district, Uganda |

**Suggested tour for moderators**

1. Sign in as the **administrator**. Open **Dashboard** and click **Load demo data**. Shortage reports, delay causes and stock records appear, labelled as demo data.
2. On the Dashboard, look at the **map**: countries are shaded by predicted delay risk; click a facility marker to see its stock forecast and open shortages. Further down, **District bottlenecks** lists districts with forecast stock-outs first.
3. Open **Stock forecast**. Enter for example: facility *Kacyiru Health Centre*, district *Gasabo*, country *Rwanda*, product *ARV*, stock on hand *300*, average monthly use *600*, next delivery *in 20 days*, supplier any. The forecast card shows the stock lasting about 15 days, the expected arrival after the supplier's typical delay, and the status **Stock-out expected**. Change the stock to 2000 and save again: the status changes to **OK**.
4. Open **Predict risk**, choose a vendor and a country, and press **Predict**. Read the risk band, probability and reasons.
5. Turn on **Simulate live reports** on the Dashboard and watch the numbers update every few seconds.
6. Sign out and sign in as **gasabo@pulsechain.local**. Only Gasabo and Rwanda data is visible; the map shows only Rwanda; the Users tab and demo tools are hidden. Predicting for Uganda is refused by the server (HTTP 403).

To start again from an empty database, stop the server and delete `app/pulsechain.db` (and `app/.secret`), then start the server again.

## 7. Running with Docker

The `Dockerfile` builds the React interface and the Python backend into one image.
```bash
docker build -t pulsechain .
docker run -p 8000:8000 pulsechain
```
Open http://127.0.0.1:8000. To keep the database when the container is removed, mount a volume and point the app at it:
```bash
docker run -p 8000:8000 -v pulsechain-data:/data -e PULSECHAIN_DB=/data/pulsechain.db pulsechain
```

## 8. Deploying online (Render)

The app is deployed at **https://pulsechain-x3es.onrender.com** using the Render Blueprint in this repository, `render.yaml`, which deploys the Docker image as a web service. To deploy your own copy:

1. Create a free account at https://render.com and connect your GitHub account.
2. Choose **New > Blueprint**, select this repository and press **Apply**.
3. When asked, enter a value for `PULSECHAIN_ADMIN_PASSWORD` (the administrator password). `PULSECHAIN_SECRET` is generated automatically.
4. Wait for the build (about 5 to 8 minutes). Render shows the public address, for example `https://pulsechain.onrender.com`. Render checks `/api/health` to confirm the service is up.

Notes on the free plan: the service sleeps after 15 minutes without traffic, so the first request can take about a minute; and the disk is temporary, so the SQLite database is reset when the service restarts (the accounts are re-created automatically; press **Load demo data** again). For real use, add a persistent disk and set `PULSECHAIN_DB` to a path on it, or move to managed PostgreSQL.

## 9. Running the tests

Run from the project root with the virtual environment active.

| Test | Command | Needs the server running? | Last result |
|---|---|---|---|
| Unit tests | `python -m unittest discover -s tests -v` | No | 38 of 38 pass |
| Integration (API) tests | `python scripts/smoke_test.py` | Yes, on port 8000 | 49 of 49 pass |
| Performance and stress | `python scripts/perf_test.py` | Yes, on port 8000 | single prediction with explanation about 7 ms on average; 20 parallel users, no errors |

The unit tests cover password hashing, tokens, role scope, calibration, risk bands, explanations and the stock-depletion forecast. The integration tests sign in as each role and check that every endpoint returns the right data and refuses what it should (wrong role, wrong country, invalid input). To run the integration tests against another address: `python scripts/smoke_test.py http://127.0.0.1:8001`. `pytest` also works: `pip install pytest` then `pytest tests`.

Run the integration tests on a fresh database (delete `app/pulsechain.db` first), because they use the default demo passwords. Details of every test case are in [`TEST_PLAN.md`](TEST_PLAN.md).

## 10. Retraining the model (optional)

The trained model is already included in `app/models/`, so this is not needed to run the app.

1. Open `notebooks/PulseChain_Model_Improved.ipynb` in Google Colab (or locally after `pip install -r requirements-dev.txt`).
2. Upload `data/SCMS_Delivery_History_Dataset_20150929.csv` when asked, then **Runtime > Run all**.
3. Download the export zip at the end and copy its files into `app/models/` and `app/data/`.
4. Rebuild the delay statistics used by the stock forecast: `python scripts/make_delay_stats.py`.
5. Restart the server.

## 11. Configuration (environment variables)

All are optional for a local run.

| Variable | Default | Purpose |
|---|---|---|
| `PULSECHAIN_SECRET` | random value saved in `app/.secret` | Key used to sign sign-in tokens. **Set it in production.** |
| `PULSECHAIN_ADMIN_EMAIL` | `admin@pulsechain.local` | Administrator created on first start |
| `PULSECHAIN_ADMIN_PASSWORD` | `Admin#2026` | Administrator password. **Change it in production.** |
| `PULSECHAIN_DEMO_USERS` | `1` | Set to `0` to skip creating the three demo accounts |
| `PULSECHAIN_DB` | `app/pulsechain.db` | Path of the SQLite database file |
| `PORT` | `8000` | Port used by the Docker image (set automatically by Render) |

Set a variable in PowerShell with `$env:PULSECHAIN_DEMO_USERS="0"`, or in bash with `export PULSECHAIN_DEMO_USERS=0`, before starting `uvicorn`.

## 12. Troubleshooting

| Problem | Cause and fix |
|---|---|
| `pip install` fails building scikit-learn, or the Model page says the model could not be loaded | Python version too new. Install Python 3.12, delete the `venv` folder and repeat steps 2 and 3. |
| PowerShell: *running scripts is disabled on this system* | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again. |
| `'uvicorn' is not recognized` / `command not found` | The virtual environment is not active. Activate it (step 2), or run `python -m uvicorn main:app --port 8000`. |
| The page says *"web interface has not been built yet"* | Run `npm install` and `npm run build` inside `frontend`, then refresh. |
| `[Errno 10048]` or *address already in use* | Port 8000 is taken. Use another port: `uvicorn main:app --port 8001`, then open http://127.0.0.1:8001. |
| Sign-in fails for a demo account | The database was created earlier with different passwords. Stop the server, delete `app/pulsechain.db`, start again. |
| *Too many attempts* on sign-in | Five failed sign-ins lock an email for one minute. Wait a minute. |
| The map shows country shapes but a grey background | The map background tiles come from OpenStreetMap and need internet access. The data on the map still works. |
| `curl` examples fail in PowerShell | In PowerShell `curl` is an alias. Use `curl.exe`, or use the Swagger page at http://127.0.0.1:8000/docs instead. |
| macOS: `libomp.dylib` not found | `brew install libomp` |
| `npm` is not recognized | Install Node.js from https://nodejs.org and open a new terminal. |

## 13. How it works

### Architecture
```
Browser (React + Leaflet)
     |  HTTPS / JSON over REST, Bearer token in the Authorization header
     v
FastAPI (uvicorn, ASGI)
  routers/        HTTP endpoints only
  dependencies    sign-in check and role check on every request
  services/       risk_model (LightGBM + calibration + SHAP), stock forecast,
                  analytics (dashboard and map), users, reports, demo data
     |  SQL (sqlite3, parameterised queries)
     v
SQLite database (users, reports, stock_levels, delay_reasons, feedback)
Model files (app/models/*.joblib, *.json) loaded once at start-up
```
The same server delivers the built React files and the API, so only one process is needed.

### Delay-risk model
- Data: PEPFAR/USAID SCMS Delivery History, 2,317 ARV shipments to 7 East African countries (2006 to 2015). A shipment is late when the delivered date is after the scheduled date (about 12% overall).
- Chronological split: oldest 80% for development, newest 20% (464 shipments, 82 late) for the final test.
- Four leakage-safe features, using only shipments delivered at least 60 days before the scheduled date: vendor recent late rate, vendor past late rate, country recent late rate, global recent late rate.
- Model: LightGBM tuned with 5-fold time-series cross-validation, probabilities calibrated with isotonic regression (shown between 2% and 50%), explained with SHAP.
- Risk bands by percentile of the score: High is the top 15%, Medium the next 25%, Low the rest.

### Stock-depletion forecast
For each facility and product:

```
daily use          = monthly use / 30.4
days of stock      = stock on hand / daily use
stock-out date     = today + days of stock
expected arrival   = scheduled delivery + P(late) x average delay of late shipments
late-case arrival  = scheduled delivery + 75th percentile delay of late shipments
```
`P(late)` comes from the model for the chosen supplier and country (or the country's recent late rate when the supplier is not known). The delay figures come from the historical late shipments for that country (`app/data/delay_stats.json`; 286 late shipments, average delay 14.5 days, 75th percentile 19 days overall).

| Status | Rule |
|---|---|
| **Stock-out expected** | stock runs out before the expected arrival, or no delivery is scheduled and stock lasts under 30 days |
| **At risk** | stock runs out before the late-case arrival, or no delivery is scheduled and stock lasts under 60 days |
| **OK** | otherwise |

### District attention on the dashboard
- **High:** any facility in the district has a forecast stock-out, or 2 or more open shortages and the country's predicted risk is at least 1.15 times the average.
- **Medium:** any open shortage, or any facility at risk.
- **OK:** otherwise.

### Security
Passwords are stored as salted PBKDF2-SHA256 hashes. Sign-in tokens are HMAC-signed and expire after 12 hours. Five failed sign-ins lock an email for a minute. Every endpoint checks the user's role and scope on the server (country managers see their country, district officers their district); hiding buttons in the interface is not relied on. New accounts must be approved by a manager.

## 14. Project structure
```
app/
  main.py                FastAPI app, mounts routers, serves the built frontend
  config.py              paths, reference data, district coordinates, constants
  database.py            SQLite connection and schema
  schemas.py             request bodies (pydantic validation)
  auth.py                password hashing, tokens, role scope, login rate limiter
  dependencies.py        sign-in and role checks shared by all routes
  routers/               auth_routes, predictions, shipments, reports, stock,
                         dashboard (dashboard, analytics, map), feedback, admin
  services/              risk_model, explanations, stock, analytics, users,
                         reports, demo_data
  models/                trained pipeline, calibration, thresholds, feature config
  data/                  dropdown options, history stats, delay stats, held-out shipments
  requirements.txt       Python packages
frontend/
  src/App.jsx            tabs and sign-in
  src/pages/             one file per screen (DashboardPage, StockPage, PredictPage, ...)
  src/components/        MapView (Leaflet map) and shared components
  src/data/              East Africa country borders (Natural Earth, public domain)
tests/                   unit tests
scripts/                 smoke_test.py, perf_test.py, make_delay_stats.py, make_shap_figure.py
notebooks/               data analysis and model training
data/                    SCMS dataset
figures/                 charts from the notebook
designs/                 screenshots
docs/                    technical report
Dockerfile, render.yaml  container build and Render deployment
TEST_PLAN.md             test strategy, cases and results
```

## 15. API reference
All endpoints except register, login and health need the header `Authorization: Bearer <token>`. Full interactive documentation: `/docs`.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | create an account (pending approval); sign in and receive a token |
| GET, DELETE | `/api/auth/me` | the signed-in user; delete own account |
| GET, PATCH | `/api/users`, `/api/users/{id}` | list, approve, deactivate, change roles (managers) |
| GET | `/api/health` | status and whether the model is loaded |
| GET | `/api/options` | dropdown values |
| POST | `/api/predict`, `/api/predict/batch` | score one shipment or many |
| GET | `/api/shipments` | held-out shipments ranked by risk |
| GET, POST | `/api/shipments/{id}/delay-reasons` | read or log the cause of a delay |
| GET, POST | `/api/reports` | list or submit shortage reports |
| PATCH, DELETE | `/api/reports/{id}/restock`, `/api/reports/{id}` | mark restocked; delete |
| GET, POST | `/api/stock` | stock forecasts in scope (most urgent first); save a facility's stock level |
| DELETE | `/api/stock/{id}` | delete a stock record |
| GET | `/api/dashboard`, `/api/analytics` | dashboard summaries and chart data |
| GET | `/api/map` | country risk and facility markers for the map |
| POST | `/api/seed`, `/api/simulate/tick` | demo data and live simulation (administrator) |
| GET | `/api/model-info` | metrics, thresholds, final model |
| POST, GET | `/api/feedback`, `/api/feedback/summary` | usability survey |

Example (PowerShell):
```powershell
$r = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/auth/login -ContentType "application/json" -Body '{"email":"admin@pulsechain.local","password":"Admin#2026"}'
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/stock -Headers @{Authorization="Bearer $($r.token)"}
```

## 16. Database schema
SQLite, created automatically on first start.
- `users(id, name, email, password_hash, salt, role, country, district, approved, is_demo, created_at)`
- `reports(id, facility, district, country, product_group, note, status, reported_at, restocked_at, restock_days)`
- `stock_levels(id, facility, district, country, product_group, stock_on_hand, monthly_consumption, next_delivery, vendor, updated_at, is_demo)`
- `delay_reasons(id, shipment_id, reason, note, logged_at, is_demo)`
- `feedback(id, answers, sus_score, comment, created_at)`

## 17. Results and limitations

Held-out test set (newest 20%, 464 shipments, 82 late):

| Model | ROC-AUC | PR-AUC | Late shipments caught in the top 20% |
|---|---|---|---|
| Rule: vendor recent late rate (baseline) | 0.731 | 0.356 | 40% |
| Logistic Regression | 0.734 | 0.402 | 46% |
| LightGBM (default) | 0.781 | 0.416 | 46% |
| **LightGBM (tuned), used in the app** | 0.768 | 0.344 | 39% |

The final model was chosen by cross-validation on the development data only, not on the test set. Its ROC-AUC 95% interval is about 0.72 to 0.81, which overlaps the baseline: the model does **not** clearly beat the simple vendor rule. Its value is in calibrated probabilities that feed the stock forecast, per-shipment explanations, and a pipeline ready to retrain on newer data.

Limitations:
- The shipment data covers 2006 to 2015 and records the destination country only, so delay risk is estimated per country and supplier; districts are separated by their own stock levels and shortage reports, not by delay risk.
- Shortage reports, stock levels and delay causes in the demo are simulated and labelled as demo data.
- The free Render plan does not keep the database between restarts.
- No password reset, email verification or two-factor sign-in yet.

## 18. Ethics and data
No patient data is used. The shipment data is public historical supply-chain data released by USAID. Demo shortage and stock records are simulated. Users accept a privacy notice when registering and can delete their own account. Map borders: Natural Earth (public domain). Map tiles: © OpenStreetMap contributors.

## License
See [`LICENSE`](LICENSE).
