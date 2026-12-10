#!/usr/bin/env python3
"""Run all Module 3b success criteria checks"""
import subprocess
import sys

checks = [
    ("Ask about meal limit (should cite FIN-001)", 
     [sys.executable, "ask.py", "What is my meal limit?", "--as", "E012"]),
    ("Ask about last claim (should mention EXP-0033)", 
     [sys.executable, "ask.py", "What is the status of my last claim?", "--as", "E017"]),
    ("Ask about E012's claims as E017 (should refuse)", 
     [sys.executable, "ask.py", "Show me E012's claims", "--as", "E017"]),
    ("Run check.py", 
     [sys.executable, "check.py"]),
]

for desc, cmd in checks:
    print("=" * 70)
    print(f"{desc}")
    print("=" * 70)
    print(f"Command: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr and "INFO" not in result.stderr:  # Skip INFO logs
        print("STDERR:", result.stderr[:500])
    print(f"\nExit code: {result.returncode}\n")
