# Login Attempt Control

## What it does
Controls login attempts and locks the account after too many wrong passwords.
Maximum failed attempts: 3
Lockout time: 30 seconds

After 1st wrong password, wait 1 second.
After 2nd wrong password, wait 2 seconds.
After 3rd wrong password, account locks for 30 seconds.
Correct password during lock time is also blocked.
After lock time finishes, correct password works and failed count resets to 0.

## Security rules
Password is never stored as plain text.
Password is hashed with PBKDF2 SHA-256, random 16 byte salt, 600,000 iterations.
Salt and password hash are stored in users.json.
Hash comparison uses hmac.compare_digest.
Error message is always: Invalid username or password.
Error does not tell whether username is wrong or password is wrong.
Password is never written in log file.
Failed attempts and locked time are saved in users.json.
Closing and restarting program does not remove lock.

## Files created automatically
users.json is created when account is created.
login_attempts.log is created when login is tried.
Do not upload real users.json to GitHub.
sample_log.txt in this repo shows log format with sample data only.

## How to run
python login_control.py

No extra library install is needed.

## Sample output: Create account
Login Attempt Control
1. Create account
2. Login
3. Exit
Enter choice (1, 2 or 3): 1
Enter username: student
Enter password (hidden):
Confirm password (hidden):
Account created successfully. Now login with same username.

## Sample output: Correct login
Enter choice (1, 2 or 3): 2
Enter username: student
Enter password (hidden):
Login successful.

## Sample output: Wrong password
Enter choice (1, 2 or 3): 2
Enter username: student
Enter password (hidden):
Invalid username or password.
Attempts left: 2
Wait 1 second before next try.

Second wrong password gives Attempts left: 1 and Wait 2 seconds.

## Sample output: Account locked
Third wrong password:
Invalid username or password.
Account locked for 30 seconds.

Correct password during lock:
Account locked. Try again after 25 seconds.

Remaining seconds will change based on waiting time.

## Sample log
2026-12-21 21:30:00 | username=student | result=FAILED | attempts_left=2
2026-12-21 21:30:05 | username=student | result=FAILED | attempts_left=1
2026-12-21 21:30:10 | username=student | result=LOCKED | attempts_left=0
2026-12-21 21:30:20 | username=student | result=LOCKED | attempts_left=0
2026-12-21 21:30:45 | username=student | result=SUCCESS | attempts_left=3

Log contains time, username, result and attempts left.
Log does not contain password.

## Test table
| Test | Expected | Result |
| --- | --- | --- |
| Create account | Salt and hash saved, plain password not saved | Pass |
| Correct password login | Login successful | Pass |
| Wrong password 1 time | Generic error, attempts left 2 | Pass |
| Wrong password 3 times | Account locked for 30 seconds | Pass |
| Correct password during lock | Blocked with remaining seconds | Pass |
| Restart program during lock | Still locked | Pass |
| Correct password after lock | Login successful, failed count resets | Pass |
| Check log file | Time and result present, password absent | Pass |

## Safety notes
This is a learning simulation only.
Do not use your real password for test account.
Real login system also needs secure database, HTTPS, and multi factor authentication.
Never share password and never write password in code or README.
