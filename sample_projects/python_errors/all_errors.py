import os
import sqlite3

# 1. Division by Zero
def divide_by_zero():
    return 10 / 0

# 2. Mutable Default
def mutable_default(x=[]):
    x.append(1)
    return x

# 3. Bare Except
def bare_except():
    try:
        raise ValueError("Oops")
    except:
        pass

# 4. SQL Injection
def sql_injection(user_id):
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    # Vulnerable to SQL injection
    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
    return cursor.fetchone()

# 5. Path Traversal
def path_traversal(filename):
    with open(os.path.join("/tmp/safe", filename), "r") as f:
        return f.read()

# 6. Command Injection
import subprocess
def command_injection(cmd):
    # Vulnerable to command injection
    subprocess.run(f"echo {cmd}", shell=True)

# 7. Undefined Variable
def undefined_var():
    return unknown_variable

# 8. Unused Import
import math

# 9. Dict Key Access
def dict_access(d):
    return d["missing_key"]

# 10. List Index Access
def list_access(l):
    return l[100]

# 11. Type Error (for test-driven repair)
def add_strings_and_ints(a, b):
    return a + b
