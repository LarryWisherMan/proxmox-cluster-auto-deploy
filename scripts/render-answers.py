#!/usr/bin/env python3
from __future__ import annotations

import re
from pathlib import Path
import os

try:
    import tomllib  # py3.11+
except ModuleNotFoundError:  # pragma: no cover - fallback for older Python
    import tomli as tomllib


ROOT = Path(__file__).resolve().parents[1]
CLUSTER_TOML = Path(os.environ.get("CLUSTER_TOML", ROOT / "cluster.toml"))
ANSWERS_DIR = Path(os.environ.get("ANSWERS_DIR", ROOT / "answers"))
ENV_FILE = Path(os.environ.get("ENV_FILE", ROOT / ".env"))
BOOTSTRAP_TEMPLATE = ROOT / "scripts" / "bootstrapcluster.template.sh"
BOOTSTRAP_OUT = ROOT / "scripts" / "bootstrapcluster.sh"


def mac_to_filename(mac: str) -> str:
    # Windows-safe filename; replace separators with dashes.
    return re.sub(r"[^0-9a-fA-F]", "-", mac).lower()


def format_toml_list(values: list[str]) -> str:
    # Minimal TOML string list formatter.
    escaped = [v.replace("\\", "\\\\").replace('"', '\\"') for v in values]
    return "[" + ", ".join(f'"{v}"' for v in escaped) + "]"


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def main() -> None:
    load_env_file(ENV_FILE)
    data = tomllib.loads(CLUSTER_TOML.read_text(encoding="utf-8"))

    cluster = data["cluster"]
    network = data["network"]
    disk_defaults = data["disk_defaults"]
    nodes = data["nodes"]
    answers_cfg = data.get("answers", {})
    filename_mode = answers_cfg.get("filename_mode", "dashed")
    emit_rules = bool(answers_cfg.get("emit_rules", True))

    ANSWERS_DIR.mkdir(parents=True, exist_ok=True)

    rules_lines: list[str] = []

    first_boot_url = cluster["first_boot_url"]
    if "{HOST_IP}" in first_boot_url:
        host_ip = os.environ.get("HOST_IP", "").strip()
        if host_ip:
            host_ip = host_ip.split()[0]
        if not host_ip:
            host_ip = input("HOST_IP not set. Enter host IP: ").strip()
        if not host_ip:
            raise SystemExit(
                "HOST_IP is required when first_boot_url contains {HOST_IP}."
            )
        first_boot_url = first_boot_url.replace("{HOST_IP}", host_ip)

    for node in nodes:
        mac = node["mac"]
        if filename_mode == "mac":
            if os.name == "nt" and ":" in mac:
                raise SystemExit(
                    "filename_mode=mac is not supported on Windows filesystems; "
                    "use filename_mode=dashed or move the repo to a Linux filesystem."
                )
            filename = mac
        else:
            filename = mac_to_filename(mac)

        if emit_rules:
            rules_lines.extend(
                [
                    "[[match]]",
                    f'mac = "{mac}"',
                    f'answer = "{filename}"',
                    "",
                ]
            )

        node_disk_list = node.get("disk_list", disk_defaults["disk_list"])
        node_filesystem = node.get("filesystem", disk_defaults["filesystem"])
        node_zfs_raid = node.get("zfs_raid", disk_defaults.get("zfs_raid"))

        root_ssh_keys = cluster.get("root_ssh_keys", [])

        answer_lines = [
            "[global]",
            f'fqdn = "{node["fqdn"]}"',
            f'root-password = "{cluster["root_password"]}"',
            f'timezone = "{cluster["timezone"]}"',
            f'country = "{cluster["country"]}"',
            f'keyboard = "{cluster["keyboard"]}"',
            f'mailto = "{cluster["mailto"]}"',
        ]

        if root_ssh_keys:
            answer_lines.append(f"root-ssh-keys = {format_toml_list(root_ssh_keys)}")

        answer_lines.extend(
            [
                "",
                "[network]",
                f'source = "{network["source"]}"',
            ]
        )
        if network["source"] == "from-answer":
            node_cidr = node.get("cidr", network.get("cidr", ""))
            if not node_cidr:
                raise SystemExit(
                    f'Node {node["name"]} requires network.cidr for from-answer.'
                )
            answer_lines.append(f'cidr = "{node_cidr}"')
            if network.get("gateway"):
                answer_lines.append(f'gateway = "{network["gateway"]}"')
            if network.get("dns"):
                answer_lines.append(f'dns = "{network["dns"]}"')

        answer_lines.extend(
            [
                "",
                "[disk-setup]",
                f'filesystem = "{node_filesystem}"',
            ]
        )

        if node_filesystem == "zfs":
            if not node_zfs_raid:
                raise SystemExit(
                    f"zfs_raid is required for node {node['name']} when filesystem=zfs."
                )
            answer_lines.append(f'zfs.raid = "{node_zfs_raid}"')

        disk_list_value = format_toml_list(node_disk_list)
        answer_lines.extend(
            [
                f"disk-list = {disk_list_value}",
                "",
                "[first-boot]",
                'source = "from-url"',
                f'url = "{first_boot_url}"',
                'ordering = "fully-up"',
                "",
            ]
        )

        (ANSWERS_DIR / f"{filename}.toml").write_text(
            "\n".join(answer_lines), encoding="utf-8"
        )

    if emit_rules:
        (ANSWERS_DIR / "rules.toml").write_text("\n".join(rules_lines), encoding="utf-8")

    if BOOTSTRAP_TEMPLATE.exists():
        leader_fqdn = cluster["leader_fqdn"]
        leader_hostname = cluster.get("leader_hostname", leader_fqdn.split(".")[0])
        private_key_path = cluster.get("cluster_private_key_path", "")
        if not private_key_path:
            raise SystemExit("cluster_private_key_path is required for bootstrap render.")
        private_key_file = (ROOT / private_key_path).resolve()
        if not private_key_file.exists():
            raise SystemExit(f"Missing private key file: {private_key_file}")
        private_key = private_key_file.read_text(encoding="utf-8").strip()

        leader_ip = ""
        for node in nodes:
            if node.get("fqdn") == leader_fqdn or node.get("name") == leader_hostname:
                leader_cidr = node.get("cidr", "")
                if leader_cidr:
                    leader_ip = leader_cidr.split("/", 1)[0]
                break
        if not leader_ip:
            raise SystemExit(
                f"Could not determine leader IP from nodes for {leader_fqdn}."
            )

        template = BOOTSTRAP_TEMPLATE.read_text(encoding="utf-8")
        rendered = (
            template.replace("{{LEADER_HOSTNAME}}", leader_hostname)
            .replace("{{LEADER_FQDN}}", leader_fqdn)
            .replace("{{CLUSTER_NAME}}", cluster["name"])
            .replace("{{LEADER_IP}}", leader_ip)
            .replace("{{CLUSTER_PRIVATE_KEY}}", private_key)
        )
        BOOTSTRAP_OUT.write_text(rendered + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
