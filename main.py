#!/usr/bin/env python3

import argparse
import sys
from scanner import NetworkScanner
from export import ScanExporter

def main():
    parser = argparse.ArgumentParser(description='Network Scanner Tool')
    parser.add_argument('target', help='Target IP or IP range (e.g., 192.168.1.0/24)')
    parser.add_argument('-p', '--ports', default='22,23,53,80,443,993,995', 
                       help='Ports to scan (comma-separated)')
    parser.add_argument('-t', '--threads', type=int, default=50,
                       help='Number of threads to use')
    parser.add_argument('-o', '--output', choices=['json', 'csv', 'xml'],
                       help='Export results to file format')
    parser.add_argument('-f', '--filename', help='Custom output filename')
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Enable verbose output')
    
    args = parser.parse_args()
    
    scanner = NetworkScanner(args.target, args.ports, args.threads, args.verbose)
    results = scanner.scan()
    
    if args.output:
        exporter = ScanExporter(results)
        
        if args.output == 'json':
            filename = exporter.to_json(args.filename)
        elif args.output == 'csv':
            filename = exporter.to_csv(args.filename)
        elif args.output == 'xml':
            filename = exporter.to_xml(args.filename)
        
        print(f"\n[*] Results exported to: {filename}")

if __name__ == '__main__':
    main()