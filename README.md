# Expense Tracker

Python (Flask) + JavaScript + SQLite, packaged with Docker and published to Docker Hub by GitHub Actions.

**Features:** add, list and delete expenses, total, category summary, monthly summary and month filter.

**How updates reach your computer**

    edit code -> git push -> GitHub Actions tests and builds -> Docker Hub -> update.ps1 -> http://localhost:5000

Commands are for the VS Code terminal (PowerShell) on Windows. Replace `YOUR-USERNAME` (GitHub)
and `YOUR-DOCKERHUB-USERNAME`.

## 1. Check the tools

    python --version
    git --version
    docker --version
    docker info

If `docker info` fails, start Docker Desktop and wait for the engine.

## 2. Run without Docker

Unzip, then open the `expense-tracker` folder in VS Code.

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python -m unittest -v
    python app.py

Open http://localhost:5000, add a few expenses, then stop with Ctrl + C.
If `activate` is blocked, run `Set-ExecutionPolicy -Scope Process Bypass` first.

## 3. Build and run the first Docker image

    docker build -t expense-tracker:v1 .
    docker run -d --name expense-tracker -p 5000:5000 -v expense-data:/app/data expense-tracker:v1
    docker ps
    docker logs expense-tracker

Open http://localhost:5000.

## 4. Docker Hub: repository and token

1. Sign in at https://hub.docker.com and create a repository named `expense-tracker` (public is simplest).
2. Account settings -> Personal access tokens -> Generate new token, with **Read & Write** access.
3. Copy the token now. It is shown only once. Never put it in a file in this project.

## 5. GitHub: repository and secrets

1. Create an **empty** GitHub repository named `expense-tracker` (no README).
2. In it: Settings -> Secrets and variables -> Actions -> New repository secret. Add both:

| Name | Value |
|---|---|
| `DOCKERHUB_USERNAME` | your Docker Hub username (lowercase, not your email) |
| `DOCKERHUB_TOKEN` | the token from step 4 |

3. Push the project:

        git init
        git add .
        git commit -m "Initial expense tracker"
        git branch -M main
        git remote add origin https://github.com/YOUR-USERNAME/expense-tracker.git
        git push -u origin main

4. Open the **Actions** tab and wait for both jobs (`test`, `publish`) to turn green.
   Docker Hub should now show the tag `latest`.

## 6. Run from Docker Hub with automatic updates

Stop the container from step 3:

    docker stop expense-tracker
    docker rm expense-tracker

Copy `.env.example` to a new file called `.env` and put your Docker Hub username in it. Then run:

    powershell -ExecutionPolicy Bypass -File .\update.ps1

Leave this terminal open. Open http://localhost:5000. If your Docker Hub repository is private, run
`docker login` first.

## 7. Make two changes (for submission)

Use a second terminal for Git.

**Change 1:** in `templates/index.html`, change `<h1>Expense Tracker</h1>` to
`<h1>Expense Tracker - Version 2</h1>`.

    git status
    git diff
    git add templates/index.html
    git commit -m "Update application heading"
    git push

**Change 2:** in `static/style.css`, change the `h1` colour `#12664f` to `#1d4ed8`.

    git status
    git diff
    git add static/style.css
    git commit -m "Change heading colour"
    git push

After each push, wait for Actions to turn green, then up to about a minute more, and refresh the browser.
The footer shows the commit ID, which matches the latest commit on GitHub (`git log --oneline -1`).

Only **pushed** commits update Docker. Saving a file or committing locally does not.
Automatic updates need your computer on, Docker Desktop running and `update.ps1` running.

The project guide also asks you to show a manual rebuild:

    docker compose down
    docker build -t expense-tracker:v2 .
    docker run -d --name expense-tracker -p 5000:5000 -v expense-data:/app/data expense-tracker:v2

Stop `update.ps1` first. Afterwards run `docker rm -f expense-tracker` before starting it again.

## 8. Submit

- GitHub: `https://github.com/YOUR-USERNAME/expense-tracker`
- Docker Hub: `https://hub.docker.com/r/YOUR-DOCKERHUB-USERNAME/expense-tracker`

## Common problems

| Problem | Fix |
|---|---|
| `publish` fails at login | Check both secret names and that the token has Read & Write access |
| `container name is already in use` | `docker rm -f expense-tracker` |
| `port is already allocated` | Stop `python app.py` or the old container, or change `5000:5000` to `5001:5000` |
| Page did not change | Check Actions is green and `update.ps1` is running, then refresh with Ctrl + F5 |
| Container keeps restarting | `docker logs expense-tracker` |

## Viva answers

- **Source code, image, container:** the code you write; a packaged, read-only build of it; a running instance of that image.
- **git add / commit / push:** stage changes; save them in local history; upload that history to GitHub.
- **git diff:** the exact lines changed that are not yet staged.
- **Why rebuild:** an image is a snapshot, so later code changes are not in it.
- **-p 5000:5000:** host port 5000 forwards to container port 5000.
- **Check a container is running:** `docker ps`.
- **Dockerfile / .dockerignore:** the build instructions; files left out of the build.
- **GitHub secrets:** encrypted values the workflow can use without storing them in the code.
- **Why the volume:** data inside a container is lost when it is replaced; a volume keeps it.
