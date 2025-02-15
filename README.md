# NetworkScanner

A simple network scanning tool to discover live hosts and open ports on your local network.

## Features

- Host discovery on IP ranges or individual IPs
- Port scanning with service identification
- Multi-threaded scanning for performance
- Colorized output
- Common service detection (SSH, HTTP, HTTPS, etc.)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic host scan
```bash
python main.py 192.168.1.0/24
```

### Scan specific ports
```bash
python main.py 192.168.1.100 -p 22,80,443,8080
```

### Custom thread count
```bash
python main.py 192.168.1.0/24 -t 100
```

## Options

- `target`: IP address or CIDR range to scan
- `-p, --ports`: Comma-separated list of ports (default: 22,23,53,80,443,993,995)
- `-t, --threads`: Number of threads to use (default: 50)

## Example Output

```
[*] Scanning 254 hosts...
[+] Host 192.168.1.1 is UP
[+] Host 192.168.1.100 is UP
[*] Scanning ports on 2 live hosts...
[+] 192.168.1.1:22 (SSH) - OPEN
[+] 192.168.1.1:80 (HTTP) - OPEN
[+] 192.168.1.100:443 (HTTPS) - OPEN
```