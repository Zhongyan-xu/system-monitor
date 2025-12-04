import os
import subprocess

class reboot:
    def __init__(self):
        self.name = "reboot"
        
        self.keywords = [
            "unexpected reboot",
            "system rebooted", 
            "crash reboot",
            "kernel crash",
            "watchdog reboot",
            "automatic reboot"
        ]
        
        self.log_files = [
            "/var/log/messages",
            "/var/log/syslog",
            "/var/log/boot.log"
        ]
    
    def detect(self):
        events = []
        
        for log_file in self.log_files:
            if os.path.exists(log_file):
                events.extend(self._check_log_file(log_file))
        
        events.extend(self._check_uptime())
        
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
    
    def _check_uptime(self):
        """检查系统运行时间"""
        events = []
        try:
            with open('/proc/uptime', 'r') as f:
                uptime_seconds = float(f.read().split()[0])
            
            if uptime_seconds < 600:
                events.append({
                    'type': self.name,
                    'message': f'System recently rebooted, uptime: {uptime_seconds:.0f} seconds',
                    'source': 'uptime',
                    'keyword': 'short uptime'
                })
                
        except Exception as e:
            print(f"Error checking uptime: {e}")
        
        return events