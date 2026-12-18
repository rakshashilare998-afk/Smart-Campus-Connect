import mysql.connector
import hashlib
import getpass

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Raksha@2007",
    database="smart_campus"
)

cursor = db.cursor()

print("===== SMART CAMPUS CONNECT =====")
print("STUDENT LOGIN")

email = input("Enter your email: ")
password = getpass.getpass("Enter your password: ")

password_hash = hashlib.sha256(
    password.encode()
).hexdigest()

sql = """
SELECT student_id, name
FROM students
WHERE email = %s AND password_hash = %s
"""

cursor.execute(sql, (email, password_hash))
student = cursor.fetchone()

if student:
    print("Login successful!")
    print("Welcome", student[1])
else:
    print("Invalid email or password!")

cursor.close()
db.close()