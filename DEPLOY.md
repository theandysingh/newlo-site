# Putting the Newlo site live on SiteGround

The site is built on GitHub and uploaded to SiteGround automatically on every change to `main`
(`.github/workflows/deploy.yml`). SiteGround serves the plain files; no WordPress, no plugins.

## One-off setup

### 1. Back up the current site
SiteGround Site Tools > Security > Backups > Create backup. The first deploy replaces everything in
`public_html` (except `.well-known`, `cgi-bin` and an `old-site` folder), so this backup is how you get the old WordPress site back.

### 2. Create an SSH key on SiteGround
Site Tools for newlo.com.au > Devs > SSH Keys Manager > Generate. Name it `github-actions`.
From the key's menu, note the **SSH credentials** (hostname, username, port 18765) and copy the **private key**.
If you set a password on the key, keep it for step 3.

### 3. Add the secrets to GitHub
Repo > Settings > Secrets and variables > Actions > New repository secret:

| Name | Value |
|---|---|
| `SG_HOST` | SSH hostname from step 2 |
| `SG_PORT` | `18765` |
| `SG_USER` | SSH username from step 2 |
| `SG_KEY` | the private key, whole text |
| `SG_KEY_PASS` | the key's password, if it has one |
| `SG_PATH` | `www/newlo.com.au/public_html` |

### 4. Deploy
Re-run the latest workflow from the Actions tab (or push any change). Then check:
- https://newlo.com.au loads the home page
- https://newlo.com.au/browse/ filters listings
- send a test enquiry from /contact/ and check it arrives at hello@newlo.com.au
- turn SiteGround's Dynamic Cache off (Speed > Caching), or flush it

If anything is wrong, restore the step 1 backup from Site Tools.

## Status

Secrets set and first deploy done 28 November 2026. Every push to `main` deploys to newlo.com.au. The site is still pre-launch (noindex, robots.txt blocks crawlers) until `LAUNCHED = True`.

## Day to day

Ask Claude for the change. It edits, runs `python3 src/build.py`, commits and pushes to `main`.
GitHub uploads the new build to SiteGround within a couple of minutes (watch it under the repo's Actions tab).

To undo a change: ask Claude to revert the last commit and push. The previous version goes back up.
