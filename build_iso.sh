#!/usr/bin/env bash
set -euo pipefail

# Ensure you have the ISO in a local folder named 'proxmox'
ISO_IN="iso/proxmox-ve_9.1-1.iso"
ISO_OUT="iso-output/proxmox-auto-cluster.iso"

# Point to your Docker container
if [[ -f ".env" ]]; then
  set -a
  # shellcheck source=/dev/null
  . ./.env
  set +a
fi

if [[ -z "${ANSWER_URL:-}" ]]; then
  if [[ -z "${HOST_IP:-}" ]]; then
    read -r -p "HOST_IP not set. Enter host IP: " HOST_IP
    if [[ -z "${HOST_IP}" ]]; then
      echo "ERROR: HOST_IP is required (or set ANSWER_URL)."
      exit 1
    fi
  fi
  ANSWER_URL="http://${HOST_IP}:8000/answer"
fi

mkdir -p iso-output

python3 scripts/render-answers.py

proxmox-auto-install-assistant prepare-iso \
  --fetch-from http \
  --url "$ANSWER_URL" \
  --output "$ISO_OUT" \
  "$ISO_IN"

echo "ISO Created: $ISO_OUT"
