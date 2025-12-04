import subprocess
import os

class fs_exception:
    def __init__(self):
        self.name = "fs_exception"
        
        self.keywords = [
            "EXT4-fs error",
            "I/O error", 
            "filesystem error",
            "File system error",
            "FS corruption",
            "metadata corruption", 
            "journal abort",
            "superblock error"
        ]
        
        self.log_files = [
            "/var/log/messages",
            "/var/log/syslog",
            "/var/log/kern.log"
        ]
    
    def detect(self):
        events = []
        
        for log_file in self.log_files:
            if os.path.exists(log_file):
                events.extend(self._check_log_file(log_file))
        
        events.extend(self._check_dmesg())
        
        return events
    
    def _check_log_file(self, log_file):
        events = []
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    for keyword in self.keywords:
                        if keyword.lower() in line.lower():
                            events.append({
                                'type': self.name,
                                'message': line.strip(),
                                'source': log_file,
                                'line_number': line_num,
                                'keyword': keyword
                            })
        except Exception as e:
            print(f"Error reading {log_file}: {e}")
        
        return events
    
    def _check_dmesg(self):
        events = []
        try:
            result = subprocess.run(['dmesg'], capture_output=True, text=True)
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    for keyword in self.keywords:
                        if keyword.lower() in line.lower():
                            events.append({
                                'type': self.name,
                                'message': line.strip(),
                                'source': 'dmesg',
                                'keyword': keyword
                            })
        except Exception as e:
            print(f"Error running dmesg: {e}")
        
        return events