import socket
import platform
import subprocess
from colorama import Fore, Style

def validate_ip(ip_str):
    try:
        socket.inet_aton(ip_str)
        return True
    except socket.error:
        return False

def get_hostname(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except:
        return "Unknown"

def ping_host(host):
    param = "-n" if platform.system().lower() == "windows" else "-c"
    command = ["ping", param, "1", host]
    
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=5)
        return result.returncode == 0
    except:
        return False

def format_scan_summary(total_hosts, live_hosts, open_ports, scan_time):
    summary = f"\n{Fore.CYAN}{'='*50}"
    summary += f"\n{Fore.CYAN}SCAN SUMMARY{Style.RESET_ALL}"
    summary += f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}"
    summary += f"\nTotal hosts scanned: {total_hosts}"
    summary += f"\nLive hosts found: {live_hosts}"
    summary += f"\nOpen ports found: {open_ports}"
    summary += f"\nTotal scan time: {scan_time:.2f} seconds"
    summary += f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}"
    return summary

def get_common_ports():
    return {
        'web': [80, 443, 8080, 8443, 3000, 5000],
        'ssh': [22],
        'ftp': [21, 990],
        'mail': [25, 110, 143, 465, 587, 993, 995],
        'database': [1433, 3306, 5432, 6379, 27017],
        'remote': [3389, 5900],
        'dns': [53],
        'smb': [139, 445]
    }

def expand_port_range(port_range):
    if '-' not in port_range:
        return [int(port_range)]
    
    start, end = port_range.split('-', 1)
    return list(range(int(start), int(end) + 1))

def parse_port_input(port_input):
    ports = []
    for part in port_input.split(','):
        part = part.strip()
        if '-' in part:
            ports.extend(expand_port_range(part))
        else:
            ports.append(int(part))
    return sorted(list(set(ports)))