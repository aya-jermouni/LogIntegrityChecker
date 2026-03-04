@echo off
cd C:\Users\HP\Desktop\LogIntegrityChecker
call venv\Scripts\activate
python generate_hash.py
start python verify.py