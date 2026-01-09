#!/usr/bin/env bash
set -euo pipefail

KEY_DIR="keys"
KEY_PATH="${KEY_DIR}/root_id_ed25519"

mkdir -p "$KEY_DIR"

if [[ -f "${KEY_PATH}" || -f "${KEY_PATH}.pub" ]]; then
  echo "Key already exists at ${KEY_PATH}."
  exit 0
fi

ssh-keygen -t ed25519 -N "" -C "proxmox-root" -f "$KEY_PATH"
echo "Public key:"
cat "${KEY_PATH}.pub"
