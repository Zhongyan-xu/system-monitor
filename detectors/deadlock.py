import os
import subprocess

class deadlock:
    def __init__(self):
        self.name = "deadlock"
        
        self.keywords = [
            "possible deadlock",
            "deadlock detected", 
            "blocked for more than",
            "INFO: task.*blocked",
            "blocked on",
            "TASK BLOCKED"
        ]
        
        self.log_files = [
            "/var/log/messages",
            "/var/log/syslog"
        ]
    
    def detect(self):
        events = []
        
        for log_file in self.log_files:
            if os.path.exists(log_file):
                events.extend(self._check_log_file(log_file))
        
        events.extend(self._check_d_state_processes())
        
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
    
    def _check_d_state_processes(self):
        """检查D状态进程（不可中断睡眠）"""
        events = []
        try:
            result = subprocess.run(
                ['ps', 'aux'], 
                capture_output=True, 
                text=True
            )
            
            if result.returncode == 0:
                d_state_count = 0
                for line in result.stdout.split('\n'):
                    if ' D ' in line or ' D+ ' in line:
                        d_state_count += 1
                
                if d_state_count > 3:
                    events.append({
                        'type': self.name,
                        'message': f'Found {d_state_count} processes in D state (uninterruptible sleep)',
                        'source': 'process_status',
                        'keyword': 'D state processes'
                    })
                        
        except Exception as e:
            print(f"Error checking process states: {e}")
        
        return events