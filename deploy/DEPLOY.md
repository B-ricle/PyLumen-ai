# Deploying PyLumen on AWS Lightsail

About 30 to 45 minutes the first time. Do it after everything works locally.

## Before you start

- A **personal** AWS account (not a work account) with MFA on the root user and a budget alert.
- Your `.env` file with `ANTHROPIC_API_KEY`.
- A password for the app. Add it to your `.env`:
  ```
  APP_PASSWORD=choose-a-long-password
  ```
  The server refuses to start without it, so strangers can't spend your API credit.

## 1. Create the server

1. In the AWS console, open **Lightsail**, then **Create instance**.
2. Platform: **Linux/Unix**. Blueprint: **OS Only**, then **Ubuntu 24.04 LTS**.
3. Plan: one with **2 GB of memory**. Smaller plans struggle to run Streamlit and Docker together. Check the monthly price against your credit.
4. Give it a name (for example `pylumen`) and click **Create instance**.

## 2. Open the app's port, only to you

1. Open the instance, then the **Networking** tab.
2. Under **IPv4 Firewall**, click **Add rule**: Application **Custom**, Protocol **TCP**, Port **8501**.
3. Tick **Restrict to IP address** and use your own IP address (the console can fill it in). Add your grader's IP address too if they need access.

The app uses plain HTTP, not HTTPS, so the password is not encrypted in transit. Restricting the port to known IP addresses is what keeps that acceptable for a class project.

## 3. Copy the project and your `.env`

Click **Connect using SSH** in the Lightsail console. A terminal opens in your browser.

If your GitHub repository is **public**:
```bash
git clone https://github.com/B-ricle/PyLumen-ai.git
```

If it is **private**, the easiest way is to upload it from your computer. Download the SSH key from **Account, SSH keys** in Lightsail, then run this on your own computer, from the folder that contains PyLumen-ai:
```bash
scp -i LightsailDefaultKey.pem -r PyLumen-ai ubuntu@YOUR_SERVER_IP:~/
```

Either way, copy `.env` separately, because it is never in git:
```bash
scp -i LightsailDefaultKey.pem PyLumen-ai/.env ubuntu@YOUR_SERVER_IP:~/PyLumen-ai/.env
```

## 4. Run the setup script (on the server)

```bash
cd ~/PyLumen-ai
bash deploy/setup.sh
```

It installs Docker and Python packages, downloads the sandbox image, and starts PyLumen as a service that restarts on its own.

## 5. Open it

Go to `http://YOUR_SERVER_IP:8501` and enter your app password.

## Useful commands (on the server)

| What | Command |
|---|---|
| See if it is running | `sudo systemctl status pylumen` |
| Watch its output | `journalctl -u pylumen -f` |
| Restart after changes | `sudo systemctl restart pylumen` |
| Update from GitHub | `git pull && sudo systemctl restart pylumen` |

## When you are finished: delete it

Lightsail charges for an instance for as long as it exists, **even when it is stopped**. When grading is over, open the instance and choose **Delete**. If you attached a static IP, release it too. Then check **Billing, Credits** to confirm nothing else is using credit.

## Security notes for the write-up

- Student code runs only in the Docker sandbox: no network, no API key, read-only filesystem, non-root user, and limits on time, memory, processes and output.
- The app's user is in the `docker` group, which gives it control over Docker on that server. That is acceptable on a single-purpose server, and is listed as a limitation.
- The API key lives only in `.env` on the server, with permissions set so only its owner can read it.
