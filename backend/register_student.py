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

print("===== STUDENT REGISTRATION =====")

name = input("Enter name: ")
email = input("Enter email: ")
course = input("Enter course: ")
semester = int(input("Enter semester: "))

password = getpass.getpass("Create password: ")
password_hash = hashlib.sha256(password.encode()).hexdigest()

sql = """
INSERT INTO students
(name, email, course, semester, password_hash)
VALUES (%s, %s, %s, %s, %s)
"""

values = (name, email, course, semester, password_hash)

cursor.execute(sql, values)
db.commit()

print("Registration successful!")

cursor.close()
db.close()