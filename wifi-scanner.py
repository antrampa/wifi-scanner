import subprocess
import platform
import socket
import re


def get_local_device():
    hostname = socket.gethostname()
    ip = socket.gethostbyname(hostname)
    return {
        "ip": ip,
        "mac": "LOCAL",
        "hostname": hostname,
        "local": True
    }


def resolve_hostname(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except:
        return "Unknown"


def get_arp_table():
    system = platform.system().lower()

    if system == "windows":
        output = subprocess.check_output(
            "arp -a",
            shell=True
        ).decode(errors="ignore")
    else:
        output = subprocess.check_output(
            ["arp", "-a"]
        ).decode(errors="ignore")

    devices = []

    for line in output.splitlines():
        match = re.search(
            r"(\d+\.\d+\.\d+\.\d+).*?([0-9a-fA-F:]{17})",
            line
        )
        if match:
            ip, mac = match.groups()
            devices.append({
                "ip": ip,
                "mac": mac,
                "hostname": resolve_hostname(ip),
                "local": False
            })

    return devices


if __name__ == "__main__":
    devices = get_arp_table()

    # Ensure local machine is included
    local = get_local_device()
    if not any(d["ip"] == local["ip"] for d in devices):
        devices.append(local)

    print("\nConnected / Known Wi-Fi Devices")
    print("=" * 60)
    for d in devices:
        flag = " (THIS DEVICE)" if d["local"] else ""
        print(f"IP: {d['ip']:<15} MAC: {d['mac']:<18} HOSTNAME: {d['hostname']}{flag}")
