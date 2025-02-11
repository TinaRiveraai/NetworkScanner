#!/usr/bin/env python3

import argparse
import sys
from scanner import NetworkScanner

def main():
    parser = argparse.ArgumentParser(description='Network Scanner Tool')
    parser.add_argument('target', help='Target IP or IP range (e.g., 192.168.1.0/24)')
    parser.add_argument('-p', '--ports', default='22,23,53,80,443,993,995', 
                       help='Ports to scan (comma-separated)')
    parser.add_argument('-t', '--threads', type=int, default=50,
                       help='Number of threads to use')
    
    args = parser.parse_args()
    
    scanner = NetworkScanner(args.target, args.ports, args.threads)
    results = scanner.scan()
    
    for result in results:
        print(result)

if __name__ == '__main__':
    main()