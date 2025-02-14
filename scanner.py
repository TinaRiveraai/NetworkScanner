import socket
import threading
import ipaddress
from concurrent.futures import ThreadPoolExecutor
from colorama import init, Fore, Style

init(autoreset=True)

class NetworkScanner:
    def __init__(self, target, ports, max_threads=50):
        self.target = target
        self.ports = [int(p.strip()) for p in ports.split(',')]
        self.max_threads = max_threads
        self.lock = threading.Lock()
        self.results = []
    
    def parse_target(self):
        try:
            network = ipaddress.ip_network(self.target, strict=False)
            return [str(ip) for ip in network.hosts()]
        except ValueError:
            return [self.target]
    
    def scan_host(self, host):
        try:
            socket.inet_aton(host)
            response = socket.gethostbyaddr(host)
            return host, True
        except:
            return host, False
    
    def scan_port(self, host, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            sock.close()
            return host, port, result == 0
        except:
            return host, port, False
    
    def get_service_name(self, port):
        services = {
            22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS',
            80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS',
            993: 'IMAPS', 995: 'POP3S', 3389: 'RDP', 5432: 'PostgreSQL',
            3306: 'MySQL', 21: 'FTP', 135: 'RPC', 139: 'NetBIOS',
            445: 'SMB', 1433: 'MSSQL', 5900: 'VNC'
        }
        return services.get(port, 'Unknown')
    
    def scan(self):
        hosts = self.parse_target()
        live_hosts = []
        
        print(f"{Fore.CYAN}[*] Scanning {len(hosts)} hosts...{Style.RESET_ALL}")
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = [executor.submit(self.scan_host, host) for host in hosts]
            
            for future in futures:
                host, is_up = future.result()
                if is_up:
                    live_hosts.append(host)
                    result = f"{Fore.GREEN}[+] Host {host} is UP{Style.RESET_ALL}"
                    with self.lock:
                        self.results.append(result)
                    print(result)
        
        if not live_hosts:
            print(f"{Fore.RED}[-] No live hosts found{Style.RESET_ALL}")
            return self.results
        
        print(f"{Fore.CYAN}[*] Scanning ports on {len(live_hosts)} live hosts...{Style.RESET_ALL}")
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = []
            for host in live_hosts:
                for port in self.ports:
                    futures.append(executor.submit(self.scan_port, host, port))
            
            for future in futures:
                host, port, is_open = future.result()
                if is_open:
                    service = self.get_service_name(port)
                    result = f"{Fore.YELLOW}[+] {host}:{port} ({service}) - OPEN{Style.RESET_ALL}"
                    with self.lock:
                        self.results.append(result)
                    print(result)
        
        return self.results