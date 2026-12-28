#!/usr/bin/env bash
# One-time setup of a fresh Ubuntu 22.04/24.04 VM (Oracle Cloud Ampere A1 or any other).
# Run as the default user (ubuntu) with sudo rights:   bash deploy/setup-server.sh
set -euo pipefail

echo "==> Installing Docker Engine + Compose plugin"
if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sudo sh
fi
sudo usermod -aG docker "$USER"

echo "==> Opening ports 80 and 443 in the host firewall"
# Oracle's Ubuntu images ship iptables rules that reject everything except SSH. The VCN
# security list must ALSO allow 80/443 (see DEPLOYMENT.md); both are needed.
first_reject=$(sudo iptables -L INPUT -n --line-numbers | awk '$2 == "REJECT" {print $1; exit}')
if [[ -n "$first_reject" ]]; then
  for rule in "-p tcp --dport 80" "-p tcp --dport 443" "-p udp --dport 443"; do
    # shellcheck disable=SC2086
    if ! sudo iptables -C INPUT $rule -m state --state NEW -j ACCEPT 2>/dev/null; then
      sudo iptables -I INPUT "$first_reject" $rule -m state --state NEW -j ACCEPT
    fi
  done
  if command -v netfilter-persistent >/dev/null 2>&1; then
    sudo netfilter-persistent save
  fi
fi

echo "==> Judge workspace directory (must exist at the same path on host and in the judge)"
sudo mkdir -p /var/lib/divzero-workspaces

echo "==> 2 GB swap file (absorbs Maven build spikes on small VMs)"
if ! swapon --show | grep -q /swapfile; then
  sudo fallocate -l 2G /swapfile
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile
  sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

echo "==> Pre-pulling the judge images (C++, Java, Python)"
for image in frolvlad/alpine-gxx eclipse-temurin:21-jdk-alpine python:3.13-alpine; do
  sudo docker pull "$image"
done

echo
echo "Done. Log out and back in (so the docker group applies), then:"
echo "  cp .env.production.example .env.production   # and fill it in"
echo "  bash deploy/deploy.sh"
