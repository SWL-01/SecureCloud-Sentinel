import os
import time

def main():
    print("[System] Secure AI Agent Container Started.")
    print(f"[Security] Current User ID: {os.getuid()}")
    
    # Check if running as root (UID 0) - security violation
    if os.getuid() == 0:
        print("[WARNING] ALERT: Agent is running as ROOT! This is a severe security risk.")
    else:
        print("[SUCCESS] Agent is running safely as a Non-Root user. Principle of Least Privilege applied.")

    print("[System] Listening for tasks (Simulating OpenClaw AI)...")
    
    # Keep container alive (simulating AI agent listen loop)
    while True:
        time.sleep(10)

if __name__ == "__main__":
    main()