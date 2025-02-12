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
    
    def scan(self):
        hosts = self.parse_target()
        print(f"{Fore.CYAN}[*] Scanning {len(hosts)} hosts...{Style.RESET_ALL}")
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = [executor.submit(self.scan_host, host) for host in hosts]
            
            for future in futures:
                host, is_up = future.result()
                if is_up:
                    result = f"{Fore.GREEN}[+] Host {host} is UP{Style.RESET_ALL}"
                    with self.lock:
                        self.results.append(result)
                    print(result)
        
        return self.results