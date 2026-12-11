import subprocess
result = subprocess.run(["uv", "run", "pytest"], capture_output=True, text=True)
with open("all_tests.txt", "w") as f:
    f.write(result.stdout)
    f.write(result.stderr)
print("Done")
