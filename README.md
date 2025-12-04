# System Anomaly Detector

A Python-based system monitoring tool that detects various system anomalies including OOM (Out of Memory) events, kernel panics, deadlocks, filesystem exceptions, and unexpected reboots.

## Features

- **OOM Detection**: Detects Out of Memory events from system logs
- **Kernel Panic Detection**: Identifies kernel panic events
- **Deadlock Detection**: Monitors for system deadlocks
- **Filesystem Exception Detection**: Detects filesystem-related errors
- **Reboot Detection**: Identifies unexpected system reboots
- **OOPS Detection**: Captures kernel oops messages

## Installation

```bash
# Clone the repository
git clone https://github.com/Zhongyan-xu/system-monitor.git
cd system-monitor

# The tool uses standard Python libraries, no additional dependencies required
```

## Usage

### Run once (immediate detection)
```bash
python main.py --once
```

### Run as a daemon (continuous monitoring)
```bash
python main.py --daemon
```

### Run with custom interval (in seconds)
```bash
python main.py --interval 60
```

### Command-line options
```
-d, --daemon     Run as daemon
-i, --interval   Detection interval in seconds (default: 300)
-o, --once       Run detection once and exit
```

## Detectors

The tool includes the following detectors:

1. **oom.py** - Out of Memory events
2. **panic.py** - Kernel panic events  
3. **deadlock.py** - System deadlocks
4. **fs_exception.py** - Filesystem exceptions
5. **reboot.py** - Unexpected reboots
6. **oops.py** - Kernel oops messages

## How it works

The tool scans system log files (`/var/log/messages`, `/var/log/syslog`, `/var/log/kern.log`) and `dmesg` output for specific keywords related to system anomalies. When run as a daemon, it periodically checks for new events and reports them.

## Requirements

- Python 3.x
- Linux system (tested on systems with standard log locations)
- Appropriate permissions to read system log files

## License

MIT
