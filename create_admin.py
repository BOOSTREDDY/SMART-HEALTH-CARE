"""Run once:  python create_admin.py   -> creates the admin login."""
from werkzeug.security import generate_password_hash
from db import query

EMAIL = "admin@smarthealth.com"
PASSWORD = "admin123"     # change this after first login!

if query("SELECT id FROM users WHERE email=%s", (EMAIL,), one=True):
    print("Admin already exists.")
else:
    query("INSERT INTO users (name,email,password,role) VALUES (%s,%s,%s,'admin')",
          ("Admin", EMAIL, generate_password_hash(PASSWORD)), commit=True)
    print("Admin created ->", EMAIL, "/", PASSWORD)
