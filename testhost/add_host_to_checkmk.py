#!/usr/bin/env python3

import shutil
import socket
import requests
import subprocess

checkmk_server = "checkmk"
site = "cmk"
port = 5000
proto = "http"  # [http|https]
api_url = f"{proto}://{checkmk_server}:{port}/{site}/check_mk/api/1.0"

hostname = socket.gethostname()

user = "cmkadmin"
password = "cmkadmin"

session = requests.Session()
session.auth = (user, password)

session.headers["Authorization"] = f"Bearer {user} {password}"
session.headers["Accept"] = "application/json"
session.max_redirects = 100

# Check if host already exists
host = session.get(
    f"{api_url}/objects/host_config/{hostname}", params={"effective_attributes": False}
)
if host.status_code == 404:
    # Create host
    create_host = session.post(
        f"{api_url}/domain-types/host_config/collections/all",
        params={"bake_agent": True},
        headers={"Content-Type": "application/json"},
        json={"host_name": hostname, "folder": "/"},
    )
    print(f"Host {hostname} created with {create_host.status_code=}")

    activate_changes = session.post(
        f"{api_url}/domain-types/activation_run/actions/activate-changes/invoke",
        headers={
            "If-Match": "*",
            "Content-Type": "application/json",
        },
        json={"redirect": False, "force_foreign_changes": False},
        allow_redirects=True,
    )
    print(f"Changes activated with {activate_changes.status_code=}")

else:
    print(f"Host {hostname} already exists, {host.status_code=}")

# Download agent
session.headers["Accept"] = "application/octet-stream"
resp = session.get(
    f"{api_url}/domain-types/agent/actions/download_by_host/invoke",
    params={"agent_type": "host_name", "host_name": hostname, "os_type": "linux_deb"},
    stream=True,
)
if resp.status_code == 200:
    file_name = "/tmp/" + resp.headers["content-disposition"].split("filename=")[
        1
    ].strip('"')
    with open(file_name, "wb") as out_file:
        resp.raw.decode_content = True
        shutil.copyfileobj(resp.raw, out_file)

# Install agent
install_cmd = f"dpkg -i {file_name}"
print(f"Installing agent with: {install_cmd}")
install_status = shutil.which("dpkg")
if install_status:
    subprocess.run(install_cmd.split(), check=True)
    print("Agent installed successfully.")
else:
    print("dpkg command not found. Please install the agent manually.")

# Restart xinetd
subprocess.run(["/etc/init.d/xinetd", "restart"], check=True)


# Service Discovery
session.headers["Accept"] = "application/json"
service_discovery = session.post(
    f"{api_url}/domain-types/service_discovery_run/actions/start/invoke",
    headers={"Content-Type": "application/json"},
    json={"host_name": hostname, "mode": "tabula_rasa"},
    allow_redirects=True,
)
print(f"Service discovery completed with {service_discovery.status_code=}")

activate_changes = session.post(
    f"{api_url}/domain-types/activation_run/actions/activate-changes/invoke",
    headers={
        "If-Match": "*",
        "Content-Type": "application/json",
    },
    json={"redirect": False, "force_foreign_changes": False},
    allow_redirects=True,
)
print(f"Changes activated with {activate_changes.status_code=}")

print("Host addition and agent installation completed.")
