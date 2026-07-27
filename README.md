# DevOps AI Coach

DevOps AI Coach is a Python-based monitoring and insights project that combines a FastAPI backend, a Streamlit dashboard, and a set of agents and utilities to help observe system metrics, manage alerts, and experiment with AI-assisted DevOps workflows.

This repository is a **work-in-progress** learning and showcase project. It contains code, scripts, and backups used during development on macOS; some directories (like `dashboard/pages_backup` and local venvs) are intentionally left out via `.gitignore` or kept only for local use.

## Tech stack

- Python (3.9+)
- FastAPI (backend API)
- Streamlit (web dashboard)
- PostgreSQL (metrics and alerts storage)
- Docker / Docker Compose (optional deployment)
- Groq LLM (AI insights, via `GROQ_API_KEY` env var)

## What’s in this repo

- **Agent code (`agent/`)**  
  Monitoring, metrics collection, anomaly detection, alerts, cost analysis, and Groq client integration.

- **API backend (`api/`, `auth/`, `config/`, `utils/`)**  
  - FastAPI app with routes for metrics, devices, alerts, and users.  
  - Basic authentication and RBAC helpers.  
  - Configuration modules and PostgreSQL/DB helpers.  
  - Groq analyzer utilities that expect a `GROQ_API_KEY` from environment variables (not committed).

- **Dashboard (`dashboard/`)**  
  Streamlit app with multiple pages:
  - Login, registration, setup.  
  - Overview, devices, anomalies, alerts, cost analysis.  
  - Notifications and AI insights pages.  
  - An “Ask AI” page wired to the Groq analyzer.

- **Central server (`central-server/`)**  
  Additional server-side components, models, and example dashboards for a central monitoring view.

- **Scripts (`scripts/`, top-level `.sh` files)**  
  - SQL files to create schemas and alert rules.  
  - Python helpers for admin user creation and password reset.  
  - Shell scripts for running the dashboard, API, and checking/importing improvements.

- **Infrastructure & config**  
  - `docker-compose.yml` for running services together.  
  - `requirements.txt` and `requirements_phase1.txt` for Python dependencies.  
  - `.gitignore` tuned to ignore local DBs, logs, backups, venvs, and secrets.

## Files and directories deliberately not tracked

The repo is set up so certain local-only artifacts are **not** committed:

- Local databases (e.g., `backup/monitoring.db`, other DB files).  
- Backup dashboard pages (`dashboard/pages_backup/`).  
- Logs, reports, and other runtime output.  
- Personal environment files like `.env` (even if they exist locally, they are ignored).

If you see extra files on your machine that are **not** in GitHub (like `dashboard/pages_backup`), they are intentionally local-only and used during development and experimentation.

## Running the project (local dev)

This is a development snapshot, not a polished one-command install. A typical local workflow on macOS could look like:

```bash
git clone https://github.com/sarthakshivaay/devops-ai-coach.git
cd devops-ai-coach

python -m venv venv
source venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
```

Then, depending on which part you want to experiment with:

- Run the dashboard:

  ```bash
  ./run_dashboard.sh
  ```

- Run the API and other checks:

  ```bash
  ./run_all.sh
  ```

Some scripts assume you have PostgreSQL running and environment variables (like `GROQ_API_KEY`) set in your shell or an untracked `.env` file.

## Environment variables and secrets

- No real secrets are committed to this repo.  
- The code expects configuration such as `GROQ_API_KEY`, database credentials, and other settings to come from environment variables or local `.env` files that are **not** part of version control.  
- Example placeholders appear in `.env.example` and in comments inside the code, but actual keys must be supplied locally.

## Project goal

This project is mainly intended to:

- Explore how DevOps monitoring (metrics, alerts, anomalies) can be combined with AI (Groq) for insights.  
- Serve as a portfolio piece showing work with FastAPI, Streamlit, PostgreSQL, Docker, and Python agents.  
- Act as a base that can be cleaned up and hardened later (CI/CD, proper migrations, production-ready configs).
  
