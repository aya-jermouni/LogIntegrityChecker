import hashlib
import json
import os
import time
import base64
from datetime import datetime
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
import smtplib
from email.mime.text import MIMEText


# Email credentials from environment variables
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")



# HASH FUNCTION

def hash_file(filename):
    with open(filename, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()



# ALERT LOGGING

def log_alert(message):
    with open("alerts.log", "a") as file:
        file.write(f"{datetime.now()} - {message}\n")


# VERIFICATION HISTORY

def log_verification(message):
    with open("verification_history.log", "a") as file:
        file.write(f"{datetime.now()} - {message}\n")


# SIGNATURE VERIFICATION

def verify_signature(public_key_path, log_hash, signature_b64):

    with open(public_key_path, "rb") as key_file:
        public_key = serialization.load_pem_public_key(key_file.read())

    signature = base64.b64decode(signature_b64)

    try:
        public_key.verify(
            signature,
            log_hash.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True

    except Exception:
        return False



# EMAIL ALERT

def send_email_alert(message):

    if not EMAIL_USER or not EMAIL_PASS:
        print("Email credentials not set in environment variables.")
        return

    sender = EMAIL_USER
    receiver = EMAIL_USER

    msg = MIMEText(message)
    msg["Subject"] = "Log Integrity Alert"
    msg["From"] = sender
    msg["To"] = receiver

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, EMAIL_PASS)
            server.sendmail(sender, receiver, msg.as_string())

        print("Email alert sent!")

    except Exception as e:
        print("Failed to send email:", e)


# MONITORING LOOP

def monitor():

    encrypted_log_file = "system_encrypted.log"
    ledger_file = "ledger.json"
    public_key_path = "public_key.pem"

    while True:

        print("Checking log integrity...")

        # Check if encrypted log file exists
        if not os.path.exists(encrypted_log_file):

            message = "CRITICAL: encrypted log file deleted"

            print(message)
            log_alert(message)
            log_verification("FILE DELETED")
            send_email_alert(message)

            time.sleep(30)
            continue


        # Check if ledger exists
        if not os.path.exists(ledger_file):

            message = "CRITICAL: ledger file deleted"

            print(message)
            log_alert(message)
            log_verification("LEDGER DELETED")
            send_email_alert(message)

            time.sleep(30)
            continue


        # Load ledger
        with open(ledger_file, "r") as ledger:
            record = json.load(ledger)

        stored_hash = record["hash"]
        stored_signature = record["signature"]

        # Recalculate hash
        current_hash = hash_file(encrypted_log_file)


        # Integrity verification
        if current_hash != stored_hash:

            message = "ALERT: log file modified"

            print(message)

            log_alert(message)
            log_verification("INTEGRITY FAILED")
            send_email_alert(message)

        else:

            print("Integrity OK")
            log_verification("INTEGRITY OK")


            # Signature verification
            if verify_signature(public_key_path, stored_hash, stored_signature):

                print("Signature OK")
                log_verification("SIGNATURE OK")

            else:

                message = "ALERT: signature verification failed"

                print(message)

                log_alert(message)
                log_verification("SIGNATURE FAILED")
                send_email_alert(message)


        print("--------------------------------")

        time.sleep(30)


# START MONITOR

if __name__ == "__main__":
    monitor()