import subprocess
import time

print("Starting Log Integrity Monitoring System...")

#  Generate encrypted log and hash
print("Generating hash and signature...")
subprocess.run(["python", "generate_hash.py"])

# Start monitoring
print("Starting real-time verification...")
verify_process = subprocess.Popen(["python", "verify.py"])

#  Run daily blockchain anchoring loop
while True:
    print("Waiting 24 hours before anchoring to Hedera...")
    time.sleep(86400)  # 24 hours

    print("Anchoring verification history to Hedera...")
    subprocess.run(["python", "anchor_to_hedera.py"])