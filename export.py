import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime

class ScanExporter:
    def __init__(self, results):
        self.results = results
        self.timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    
    def to_json(self, filename=None):
        if not filename:
            filename = f"scan_results_{self.timestamp}.json"
        
        data = {
            "scan_time": self.timestamp,
            "results": self.results
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        return filename
    
    def to_csv(self, filename=None):
        if not filename:
            filename = f"scan_results_{self.timestamp}.csv"
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Timestamp', 'Result'])
            
            for result in self.results:
                clean_result = result.replace('\x1b[32m', '').replace('\x1b[33m', '').replace('\x1b[0m', '')
                writer.writerow([self.timestamp, clean_result])
        
        return filename
    
    def to_xml(self, filename=None):
        if not filename:
            filename = f"scan_results_{self.timestamp}.xml"
        
        root = ET.Element("scan_results")
        root.set("timestamp", self.timestamp)
        
        for i, result in enumerate(self.results):
            result_elem = ET.SubElement(root, "result")
            result_elem.set("id", str(i))
            clean_result = result.replace('\x1b[32m', '').replace('\x1b[33m', '').replace('\x1b[0m', '')
            result_elem.text = clean_result
        
        tree = ET.ElementTree(root)
        tree.write(filename, encoding='utf-8', xml_declaration=True)
        
        return filename