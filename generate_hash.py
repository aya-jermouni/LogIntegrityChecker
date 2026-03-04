import hashlib
import json
from datetime import datetime
import os
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from cryptography.fernet import Fernet



#  Hash Function

def hash_file(filename):
    with open(filename, "rb") as f:
        file_content = f.read()
        return hashlib.sha256(file_content).hexdigest()



#  Encryption Function

def encrypt_log(input_path, output_path, key):
    fernet = Fernet(key)

    with open(input_path, "rb") as file:
        original_data = file.read()

    encrypted_data = fernet.encrypt(original_data)

    with open(output_path, "wb") as encrypted_file:
        encrypted_file.write(encrypted_data)



#  Configuration

log_file = "system.log"
encrypted_log_file = "system_encrypted.log"

# Load encryption key
encryption_key = os.getenv("LOG_ENCRYPTION_KEY")
if not encryption_key:
    raise Exception("Environment variable LOG_ENCRYPTION_KEY not set.")

encryption_key = encryption_key.encode()

# Load private key path
key_path = os.getenv("LOG_PRIVATE_KEY_PATH")
if not key_path:
    raise Exception("Environment variable LOG_PRIVATE_KEY_PATH not set.")

if not os.path.exists(key_path):
    raise Exception(f"Private key file not found at: {key_path}")



#  Encrypt Log (Confidentiality)

encrypt_log(log_file, encrypted_log_file, encryption_key)



# Hash Encrypted Log (Integrity)

log_hash = hash_file(encrypted_log_file)



#  Load Private Key

with open(key_path, "rb") as key_file:
    private_key = serialization.load_pem_private_key(
        key_file.read(),
        password=None
    )



#  Sign the Hash (Authenticity)

signature = private_key.sign(
    log_hash.encode(),
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

signature_b64 = base64.b64encode(signature).decode()


#  Create Ledger Record

record = {
    "timestamp": str(datetime.now()),
    "original_file": log_file,
    "encrypted_file": encrypted_log_file,
    "hash": log_hash,
    "signature": signature_b64
}



#  Store Ledger

with open("ledger.json", "w") as ledger:
    json.dump(record, ledger, indent=4)


print("Log encrypted, hashed, and digitally signed successfully.")