#!/usr/bin/env python3

import os
import sys
import time
import signal
from detectors.oom import oom
from detectors.oops import oops
from detectors.panic import panic
from detectors.deadlock import deadlock
from detectors.reboot import reboot
from detectors.fs_exception import fs_exception

def daemonize():
    """将进程转换为守护进程"""
    try:
        # 1. 第一次 fork
        pid = os.fork()
        if pid > 0:
            sys.exit(0)  # 退出父进程
    except OSError as e:
        sys.stderr.write(f"Fork #1 failed: {e}\n")
        sys.exit(1)
    
    # 2. 脱离终端
    os.chdir("/")
    os.setsid()
    os.umask(0)
    
    try:
        # 3. 第二次 fork
        pid = os.fork()
        if pid > 0:
            sys.exit(0)  # 退出父进程
    except OSError as e:
        sys.stderr.write(f"Fork #2 failed: {e}\n")
        sys.exit(1)
    
    # 4. 重定向标准文件描述符
    sys.stdout.flush()
    sys.stderr.flush()
    
    # 重定向到 /dev/null 或日志文件
    with open('/dev/null', 'r') as f:
        os.dup2(f.fileno(), sys.stdin.fileno())
    # 如果需要日志，可以重定向到文件
    # with open('/var/log/anomaly_detector.log', 'a+') as f:
    #     os.dup2(f.fileno(), sys.stdout.fileno())
    #     os.dup2(f.fileno(), sys.stderr.fileno())

class AnomalyDetectorDaemon:
    def __init__(self):
        self.detectors = [
            oom(),
            oops(),
            panic(),
            deadlock(), 
            reboot(),
            fs_exception()
        ]
        self.running = True
        self.initial_scan_done = False
        
        # 设置信号处理
        signal.signal(signal.SIGTERM, self.signal_handler)
        signal.signal(signal.SIGINT, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """处理退出信号"""
        print(f"Received signal {signum}, shutting down...")
        self.running = False
    
    def run_detection(self):
        """执行一次完整的检测"""
        if not self.initial_scan_done:
            print("=== Initial System Anomaly Detection ===\n")
            self.initial_scan_done = True
        else:
            print("=== Periodic System Anomaly Detection ===\n")
        
        total_events = 0
        all_events = []
        
        # 运行所有检测器
        for detector in self.detectors:
            print(f"Running {detector.name} detector...")
            events = detector.detect()
            
            if events:
                print(f"  Found {len(events)} events:")
                for event in events:
                    print(f"    - {event['message'][:80]}...")
                    print(f"      Source: {event['source']}")
                    all_events.append(event)
            else:
                print("  No events found")
            
            total_events += len(events)
            print()
        
        # 输出总结
        print("=== Detection Summary ===")
        print(f"Total events detected: {total_events}")
        
        if total_events > 0:
            print("\nDetailed events:")
            print("-" * 80)
            for event in all_events:
                print(f"[{event['type'].upper()}]")
                print(f"Message: {event['message']}")
                print(f"Source: {event['source']}")
                if 'line_number' in event:
                    print(f"Line: {event['line_number']}")
                print(f"Keyword: {event['keyword']}")
                print("-" * 80)
        
        return total_events
    
    def run(self, interval=30):  # 默认5分钟检测一次
        """主运行循环"""
        print("Starting System Anomaly Detector Daemon...")
        
        # 初始检测（只执行一次的部分）
        initial_events = self.run_detection()
        
        # 如果是守护进程模式且没有初始事件，可以等待更长时间
        if initial_events == 0:
            print("No initial anomalies found. Starting periodic monitoring...\n")
        
        # 周期性检测
        while self.running:
            time.sleep(interval)
            if self.running:  # 再次检查，避免在sleep时收到信号
                self.run_detection()

def main():
    """主函数，支持命令行参数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='System Anomaly Detector')
    parser.add_argument('-d', '--daemon', action='store_true', 
                       help='Run as daemon')
    parser.add_argument('-i', '--interval', type=int, default=30,
                       help='Detection interval in seconds (default: 300)')
    parser.add_argument('-o', '--once', action='store_true',
                       help='Run detection once and exit')
    
    args = parser.parse_args()
    
    # 如果指定为守护进程模式
    if args.daemon:
        daemonize()
    
    # 创建检测器实例
    detector = AnomalyDetectorDaemon()
    
    # 运行模式选择
    if args.once:
        # 只执行一次检测
        detector.run_detection()
    else:
        # 持续运行
        try:
            detector.run(args.interval)
        except KeyboardInterrupt:
            print("\nShutting down...")

if __name__ == '__main__':
    main()