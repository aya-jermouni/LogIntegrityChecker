# LogIntegrityChecker

A tamper-evident logging system that combines cryptographic verification and distributed ledger anchoring to detect and prove log integrity violations.

## Problem

Attackers frequently modify or delete logs to hide their activity during or after a breach.

Without integrity protection, logs cannot be trusted as forensic evidence.

## Solution

LogIntegrityChecker implements:

- log encryption
- SHA-256 integrity hashing
- digital signatures
- real-time tamper monitoring
- alert logging and notifications
- daily hash anchoring on a distributed ledger

## System Architecture

The system follows a layered security architecture to guarantee log integrity and detect tampering attempts.

Logs are first encrypted to ensure confidentiality. A SHA-256 hash is then generated and digitally signed to provide integrity and authenticity. The system continuously monitors the encrypted logs and verifies their integrity against the stored hash and signature.

Verification results are stored in an append-only history log. At the end of each monitoring cycle, a cryptographic hash of the verification history is anchored on a distributed ledger to provide an immutable proof of log integrity.

## Markdown
 Logs
 ↓
 Encryption
 ↓
 Hash + Signature
 ↓
 Integrity Monitoring
 ↓
 Verification History
 ↓
 Daily Blockchain Anchor
 
 ## Components

- **generate_hash.py**  
  Encrypts logs, generates the SHA-256 hash, and signs the hash.

- **verify.py**  
  Continuously monitors the log integrity and detects tampering.

- **anchor_to_hedera.py**  
  Anchors the daily verification history hash on the distributed ledger.

- **verification_history.log**  
  Stores an audit trail of integrity checks.

- **alerts.log**  
  Records detected tampering events.