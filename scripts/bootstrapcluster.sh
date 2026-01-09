#!/bin/bash
set -euo pipefail

# --- CONFIGURATION (rendered from cluster.toml) ---
LEADER_HOSTNAME="pve01"
LEADER_FQDN="pve01.home.lab"
CLUSTER_NAME="proxmox-cluster"
LEADER_IP="192.168.68.50"

CLUSTER_PRIVATE_KEY="-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAAAMwAAAAtzc2gtZW
QyNTUxOQAAACCzcydLRzx2wW/I3V7ffzpDBbaOVt58zjtrI9a9V5QMtQAAAJD/mgpM/5oK
TAAAAAtzc2gtZWQyNTUxOQAAACCzcydLRzx2wW/I3V7ffzpDBbaOVt58zjtrI9a9V5QMtQ
AAAEBUzqico49d0jmzJGWL8cURyCqnssCCTiNHocXCrhuuZLNzJ0tHPHbBb8jdXt9/OkMF
to5W3nzOO2sj1r1XlAy1AAAADHByb3htb3gtcm9vdAE=
-----END OPENSSH PRIVATE KEY-----"

MY_HOSTNAME=$(hostname -s)
echo "I am: $MY_HOSTNAME"

if [[ "$MY_HOSTNAME" == "$LEADER_HOSTNAME" ]]; then
    echo ">>> I am the LEADER. Creating cluster..."
    if ! pvecm status | grep -q "Cluster Name"; then
        pvecm create "$CLUSTER_NAME"
        echo ">>> Cluster created."
    fi
    exit 0
fi

echo ">>> I am a FOLLOWER. Using leader IP: $LEADER_IP"
sleep "${FOLLOWER_JOIN_DELAY:-20}"

sed -i "/$LEADER_FQDN/d" /etc/hosts
sed -i "/$LEADER_HOSTNAME/d" /etc/hosts
echo "$LEADER_IP $LEADER_FQDN $LEADER_HOSTNAME" >> /etc/hosts

mkdir -p /root/.ssh
chmod 700 /root/.ssh

if [[ -z "$CLUSTER_PRIVATE_KEY" ]]; then
    echo "ERROR: CLUSTER_PRIVATE_KEY is required for key-based join."
    exit 1
fi

printf "%s\n" "$CLUSTER_PRIVATE_KEY" > /root/.ssh/id_ed25519
chmod 600 /root/.ssh/id_ed25519

ssh-keyscan -H "$LEADER_IP" >> /root/.ssh/known_hosts 2>/dev/null
ssh-keyscan -H "$LEADER_FQDN" >> /root/.ssh/known_hosts 2>/dev/null

pvecm add "$LEADER_FQDN" --use_ssh 1

