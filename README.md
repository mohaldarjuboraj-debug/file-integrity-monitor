# File Integrity Monitor

A Python tool that records SHA-256 hashes of files and reports files that are added, changed or deleted.

## Usage
```bash
python3 monitor.py init <folder>    # save a baseline
python3 monitor.py check <folder>   # compare against the baseline
```

## Limitations
- The baseline is stored unprotected, so an attacker who can edit it could hide changes.
- One baseline at a time, saved in the folder you run the command from.
- Checks only when run; it does not monitor in real time.
