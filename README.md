# Proxmox Cluster Auto-Deploy

Automated Proxmox VE installs using answer files and a first-boot cluster script.

## Quick Start
1) Create keys and set host IP:
   - Run: `make gen-ssh-key`
   - Create `.env` with `HOST_IP=192.168.68.74`
2) Render answer files and bootstrap script:
   - Run: `make render`
3) Build the ISO:
   - Run: `./build_iso.sh`

## Files
- `cluster.toml`: Source of truth for node config.
- `scripts/render-answers.py`: Renders answer files and `bootstrapcluster.sh`.
- `scripts/bootstrapcluster.template.sh`: Template for first-boot cluster join.
- `docker-compose.yml`: Answers + scripts servers (and devcontainer service).

## Notes
- Answer files are stored in a Docker volume (`answers-data`) so MAC filenames work on Windows hosts.
- For static IPs, use `network.source = "from-answer"` and set per-node `cidr`.
