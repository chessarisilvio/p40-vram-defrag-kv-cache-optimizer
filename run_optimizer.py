#!/usr/bin/env python3
"""
run_optimizer.py
Main script to start VRAM monitor, read KV cache log, invoke compaction, and log actions.
"""

import os
import sys
import csv
import argparse
import logging
from datetime import datetime

# Local imports (relative)
from monitor_vram import load_config, get_p40_handle, monitor_vram
from kv_compact import kv_compact

def setup_logging(log_path: str) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler(sys.stdout)
        ]
    )

def read_kv_log(csv_path: str):
    if not os.path.isfile(csv_path):
        logging.warning(f"KV log file {csv_path} not found, starting with empty cache.")
        return []
    with open(csv_path, newline='') as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]

def write_kv_log(csv_path: str, blocks):
    fieldnames = ['offset', 'size', 'free', 'key']
    with open(csv_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for b in blocks:
            writer.writerow({
                'offset': b.get('offset'),
                'size': b.get('size'),
                'free': b.get('free'),
                'key': b.get('key')
            })

def main():
    parser = argparse.ArgumentParser(description="P40 VRAM Defrag & KV-Cache Optimizer")
    parser.add_argument("--interval", type=int, help="Monitoring interval in seconds")
    parser.add_argument("--log", type=str, default="optimizer.log", help="Path to optimizer log file")
    args = parser.parse_args()

    # Load configuration (config.yaml) – may override CLI args
    config = load_config()
    interval = args.interval if args.interval else config.get('monitor_interval', 10)
    log_path = args.log
    kv_log_path = config.get('kv_log_path', './kv_cache_log.csv')

    setup_logging(log_path)
    logging.info("Optimizer started")
    logging.info(f"Monitoring interval: {interval}s")
    logging.info(f"KV cache log: {os.path.abspath(kv_log_path)}")

    # Start VRAM monitor in a separate process/thread (simple subprocess call)
    # For simplicity we run it in the same process; it will block, so we run it in a daemon thread.
    import threading
    handle = get_p40_handle()
    monitor_thread = threading.Thread(target=monitor_vram, args=(handle, interval, "vram_log.csv"), daemon=True)
    monitor_thread.start()
    logging.info("VRAM monitor thread started")

    # Main loop – read KV cache, compact, write back, log actions
    try:
        while True:
            blocks = read_kv_log(kv_log_path)
            if blocks:
                # Convert string values to proper types
                for b in blocks:
                    b['offset'] = int(b['offset'])
                    b['size'] = int(b['size'])
                    b['free'] = b['free'].lower() in ('true', '1', 'yes')
                compacted = kv_compact(blocks)
                write_kv_log(kv_log_path, compacted)
                logging.info(f"Compacted KV cache, {len(blocks)} -> {len(compacted)} blocks")
            else:
                logging.info("No KV cache entries to compact")
            # Sleep before next check (use same interval)
            import time
            time.sleep(interval)
    except KeyboardInterrupt:
        logging.info("Optimizer stopped by user")
    finally:
        # Ensure monitor thread shuts down (NVML shutdown handled in monitor_vram)
        pass

if __name__ == "__main__":
    main()
