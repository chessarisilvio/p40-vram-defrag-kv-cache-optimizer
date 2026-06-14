#!/usr/bin/env python3
"""
monitor_vram.py
Monitor VRAM usage of Tesla P40 GPU using pynvml and log to CSV at configurable intervals.
"""

import time
import csv
import os
import signal
import sys
from datetime import datetime

try:
    import pynvml
except ImportError:
    print("Error: pynvml not installed. Install with: pip install pynvml")
    sys.exit(1)

try:
    import yaml
except ImportError:
    print("Error: PyYAML not installed. Install with: pip install pyyaml")
    sys.exit(1)


def load_config(config_path="config.yaml"):
    """Load configuration from YAML file."""
    if not os.path.exists(config_path):
        print(f"Warning: Config file {config_path} not found, using defaults.")
        return {}
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_p40_handle():
    """Initialize NVML and return handle for Tesla P40 GPU."""
    pynvml.nvmlInit()
    device_count = pynvml.nvmlDeviceGetCount()
    for i in range(device_count):
        handle = pynvml.nvmlDeviceGetHandleByIndex(i)
        name = pynvml.nvmlDeviceGetName(handle)
        # pynvml returns bytes in some versions, decode if needed
        if isinstance(name, bytes):
            name = name.decode('utf-8')
        if "Tesla P40" in name:
            return handle
    # If not found, fallback to first GPU
    print("Warning: Tesla P40 not found, using GPU 0")
    return pynvml.nvmlDeviceGetHandleByIndex(0)


def monitor_vram(handle, interval, csv_path):
    """Monitor VRAM usage and append to CSV."""
    file_exists = os.path.isfile(csv_path)
    with open(csv_path, 'a', newline='') as csvfile:
        fieldnames = ['timestamp', 'used_mb', 'total_mb', 'usage_percent']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()

        try:
            while True:
                mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                used_mb = mem_info.used / 1024 / 1024
                total_mb = mem_info.total / 1024 / 1024
                usage_percent = (used_mb / total_mb) * 100 if total_mb > 0 else 0
                timestamp = datetime.now().isoformat()

                writer.writerow({
                    'timestamp': timestamp,
                    'used_mb': round(used_mb, 2),
                    'total_mb': round(total_mb, 2),
                    'usage_percent': round(usage_percent, 2)
                })
                csvfile.flush()  # ensure data is written

                time.sleep(interval)
        except KeyboardInterrupt:
            print("\nMonitoring stopped by user.")
        finally:
            pynvml.nvmlShutdown()


def main():
    config = load_config()
    interval = config.get('monitor_interval', 10)  # seconds
    csv_path = config.get('vram_log_path', './vram_log.csv')

    print(f"Starting VRAM monitoring (interval={interval}s)")
    print(f"Logging to: {os.path.abspath(csv_path)}")
    print("Press Ctrl+C to stop...")

    handle = get_p40_handle()
    monitor_vram(handle, interval, csv_path)


if __name__ == "__main__":
    main()