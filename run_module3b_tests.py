#!/usr/bin/env python3
"""Run Module 3b tests and save results to file"""
import subprocess
import sys

output_file = "test_results_output.txt"

with open(output_file, "w", encoding="utf-8") as f:
    f.write("=" * 60 + "\n")
    f.write("Running Module 3b Tests\n")
    f.write("=" * 60 + "\n\n")
    
    # Run pytest
    f.write("1. Running pytest tests/test_module3b.py -v\n\n")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_module3b.py", "-v", "--tb=short"],
        capture_output=True,
        text=True
    )
    f.write(result.stdout)
    if result.stderr:
        f.write("\nSTDERR:\n")
        f.write(result.stderr)
    f.write(f"\n\nExit code: {result.returncode}\n\n")
    
    f.write("=" * 60 + "\n")
    f.write("Tests completed\n")
    f.write("=" * 60 + "\n")

print(f"Results saved to {output_file}")
print("Reading results...")
with open(output_file, "r", encoding="utf-8") as f:
    print(f.read())
