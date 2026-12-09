# SGD to INR Converter

A small Flask app that converts Singapore Dollars (SGD) to Indian Rupees (INR) using a live exchange rate. It runs in Docker and deploys to AWS EC2 with GitHub Actions.

## Project structure

```
sgd-inr-converter/
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
└── .github/workflows/deploy.yml
```

## Endpoints

| Path | Description |
|---|---|
| `/` | Web page with the converter |
| `/api/convert?amount=100` | JSON API |
| `/health` | Health check |

## Step 1: Run locally with Docker

```bash
docker compose up -d --build
```

Open http://localhost. Stop with `docker compose down`.

## Step 2: Push to GitHub

1. Create an empty repo at https://github.com/new (leave README, .gitignore and license **unticked**).
2. Run:

```bash
git init
git add .
git commit -m "SGD to INR converter"
git branch -M main
git remote add origin https://github.com/<your-username>/sgd-inr-converter.git
git push -u origin main
```

## Step 3: Set up the EC2 server (one time)

1. Launch an **Amazon Linux 2023** instance. In its security group, allow **SSH (22)** and **HTTP (80)**.
2. Connect over SSH and install Docker and Git:

```bash
sudo dnf install -y docker git
sudo systemctl enable --now docker
sudo usermod -aG docker ec2-user

sudo mkdir -p /usr/local/lib/docker/cli-plugins
sudo curl -SL https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64 \
  -o /usr/local/lib/docker/cli-plugins/docker-compose
sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
exit
```

3. Reconnect, then clone and start the app:

```bash
git clone https://github.com/<your-username>/sgd-inr-converter.git
cd sgd-inr-converter
docker compose up -d --build
```

4. Open `http://<EC2-public-IP>` in your browser.

## Step 4: Auto-deploy with GitHub Actions

1. On the EC2 instance, create a key for GitHub Actions:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/actions_key -N ""
cat ~/.ssh/actions_key.pub >> ~/.ssh/authorized_keys
cat ~/.ssh/actions_key
```

Copy the private key it prints, including the BEGIN and END lines.

2. In GitHub, go to **Settings → Secrets and variables → Actions** and add:

| Secret | Value |
|---|---|
| `EC2_HOST` | EC2 public IP |
| `EC2_USER` | `ec2-user` |
| `EC2_SSH_KEY` | The private key you copied |

3. The workflow is in `.github/workflows/deploy.yml`. Every push to `main` connects to EC2, pulls the code and rebuilds the container.

## Step 5: Verify

Open the **Actions** tab in the repo and wait for a green tick. Change some text in `app.py`, push, and refresh `http://<EC2-public-IP>` to see the update.

## Troubleshooting

| Problem | Fix |
|---|---|
| Page doesn't load | Open port 80 in the EC2 security group; run `docker ps` on the server |
| Actions SSH error | Check the three secrets and that port 22 is open |
| `docker: permission denied` | Log out and back in after `usermod -aG docker ec2-user` |
| `git push` rejected | `git pull origin main --rebase --allow-unrelated-histories`, then push |
| `Repository not found` | Create the empty repo on GitHub first and check the remote URL with `git remote -v` |
| 502 behind a load balancer | Check the target group health check path is `/health` |

## Git commands used

| Command | Purpose |
|---|---|
| `git init` | Start a repository |
| `git add .` | Stage all files |
| `git commit -m "msg"` | Save a snapshot |
| `git branch -M main` | Name the branch `main` |
| `git remote add origin <url>` | Link to the GitHub repo |
| `git push -u origin main` | Upload to GitHub |
| `git pull` | Download the latest changes |
| `git fetch` / `git reset --hard origin/main` | Match the server to GitHub (used by the deploy workflow) |
