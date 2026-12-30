# File Hash Monitor

**Warning:** Scanning or attacking systems you do not own or have written
permission to test is illegal. This tool only monitors your own `test_folder`.

It prints the SHA-256 hash of every file in `test_folder`.

## Run

    python3 hash_monitor.py

## Week 2: baseline and check

    python3 hash_monitor.py baseline   # save the trusted state
    python3 hash_monitor.py check      # report ADDED, MODIFIED, DELETED

Run `baseline` only when you trust the files, because it overwrites the old one.
Subfolders are included. Links to folders are not followed.
Exit codes: 0 = no changes, 1 = changes found, 2 = error or incomplete check.

## Detect a change

    python3 hash_monitor.py > before.txt
    sed -i 's/1000/9000/' test_folder/payment.txt
    python3 hash_monitor.py > after.txt
    diff before.txt after.txt

## Test error handling

Missing file (a link that points to nothing):

    ln -s nothing.txt test_folder/missing.txt
    python3 hash_monitor.py
    rm test_folder/missing.txt

Unreadable file (run as a normal user, because root can read everything):

    chmod 000 test_folder/notes.txt
    python3 hash_monitor.py
    chmod 644 test_folder/notes.txt

## Tests

    sudo apt install python3-pytest
    python3 -m pytest
