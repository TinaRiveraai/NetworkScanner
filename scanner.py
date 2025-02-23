import socket
import threading
import ipaddress
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from colorama import init, Fore, Style

init(autoreset=True)

class NetworkScanner:
    def __init__(self, target, ports, max_threads=50, verbose=False):
        self.target = target
        self.verbose = verbose
        try:
            self.ports = [int(p.strip()) for p in ports.split(',') if p.strip()]
            if not self.ports:
                raise ValueError("No valid ports provided")
            
            for port in self.ports:
                if not (1 <= port <= 65535):
                    raise ValueError(f"Port {port} is out of valid range (1-65535)")
        except ValueError as e:
            print(f"{Fore.RED}[!] Invalid port specification: {ports}")
            print(f"[!] Error: {str(e)}{Style.RESET_ALL}")
            sys.exit(1)
        
        if max_threads <= 0 or max_threads > 1000:
            print(f"{Fore.RED}[!] Thread count must be between 1 and 1000{Style.RESET_ALL}")
            sys.exit(1)
        
        self.max_threads = max_threads
        self.lock = threading.Lock()
        self.results = []
    
    def parse_target(self):
        try:
            if '/' in self.target:
                network = ipaddress.ip_network(self.target, strict=False)
                hosts = [str(ip) for ip in network.hosts()]
                if len(hosts) == 0:
                    hosts = [str(network.network_address)]
                return hosts
            else:
                ipaddress.ip_address(self.target)
                return [self.target]
        except ValueError as e:
            print(f"{Fore.RED}[!] Invalid target format: {self.target}")
            print(f"[!] Error: {str(e)}{Style.RESET_ALL}")
            sys.exit(1)
    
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
        start_time = time.time()
        hosts = self.parse_target()
        live_hosts = []
        
        if self.verbose:
            print(f"{Fore.BLUE}[DEBUG] Target: {self.target}")
            print(f"[DEBUG] Ports: {', '.join(map(str, self.ports))}")
            print(f"[DEBUG] Threads: {self.max_threads}{Style.RESET_ALL}")
        
        print(f"{Fore.CYAN}[*] Scanning {len(hosts)} hosts...{Style.RESET_ALL}")
        host_start = time.time()
        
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
                elif self.verbose:
                    print(f"{Fore.RED}[-] Host {host} is DOWN{Style.RESET_ALL}")
        
        host_end = time.time()
        host_scan_time = host_end - host_start
        
        if self.verbose:
            print(f"{Fore.BLUE}[DEBUG] Host discovery took {host_scan_time:.2f} seconds{Style.RESET_ALL}")
        
        if not live_hosts:
            print(f"{Fore.RED}[-] No live hosts found{Style.RESET_ALL}")
            total_time = time.time() - start_time
            if self.verbose:
                print(f"{Fore.BLUE}[DEBUG] Total scan time: {total_time:.2f} seconds{Style.RESET_ALL}")
            return self.results
        
        print(f"{Fore.CYAN}[*] Scanning ports on {len(live_hosts)} live hosts...{Style.RESET_ALL}")
        port_start = time.time()
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = []
            for host in live_hosts:
                for port in self.ports:
                    futures.append(executor.submit(self.scan_port, host, port))
            
            completed = 0
            for future in futures:
                host, port, is_open = future.result()
                completed += 1
                
                if is_open:
                    service = self.get_service_name(port)
                    result = f"{Fore.YELLOW}[+] {host}:{port} ({service}) - OPEN{Style.RESET_ALL}"
                    with self.lock:
                        self.results.append(result)
                    print(result)
                elif self.verbose:
                    print(f"{Fore.RED}[-] {host}:{port} - CLOSED{Style.RESET_ALL}")
                
                if self.verbose and completed % 100 == 0:
                    progress = (completed / len(futures)) * 100
                    print(f"{Fore.BLUE}[DEBUG] Progress: {progress:.1f}% ({completed}/{len(futures)}){Style.RESET_ALL}")
        
        port_end = time.time()
        port_scan_time = port_end - port_start
        total_time = time.time() - start_time
        
        print(f"\n{Fore.CYAN}[*] Scan completed!")
        print(f"[*] Host discovery: {host_scan_time:.2f}s")
        print(f"[*] Port scanning: {port_scan_time:.2f}s") 
        print(f"[*] Total time: {total_time:.2f}s{Style.RESET_ALL}")
        
        return self.results