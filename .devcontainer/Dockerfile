FROM debian:12

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
  curl \
  wget \
  ca-certificates \
  gnupg \
  xorriso \
  git \
  sudo \
  python3 \
  make \
  && rm -rf /var/lib/apt/lists/*

# Docker CLI + compose plugin
RUN install -m 0755 -d /etc/apt/keyrings \
  && curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc \
  && chmod a+r /etc/apt/keyrings/docker.asc \
  && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian \
  $(. /etc/os-release && echo \"$VERSION_CODENAME\") stable" \
  > /etc/apt/sources.list.d/docker.list \
  && apt-get update \
  && apt-get install -y docker-ce-cli docker-compose-plugin \
  && rm -rf /var/lib/apt/lists/*

# Proxmox auto-install assistant
RUN echo "deb http://download.proxmox.com/debian/pve bookworm pve-no-subscription" \
  > /etc/apt/sources.list.d/pve-install-repo.list \
  && wget -qO /etc/apt/trusted.gpg.d/proxmox-release.gpg \
  https://enterprise.proxmox.com/debian/proxmox-release-bookworm.gpg \
  && apt-get update \
  && apt-get install -y proxmox-auto-install-assistant
