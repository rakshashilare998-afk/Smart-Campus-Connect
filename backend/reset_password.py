import mysql.connector
from werkzeug.security import generate_password_hash

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Raksha@2007",
    database="smart_campus"
)

cursor = db.cursor()

new_password = input("Enter Rahul's new password: ")

password_hash = generate_password_hash(new_password)

cursor.execute(
    "UPDATE students SET password_hash = %s WHERE student_id = %s",
    (password_hash, 1)
)

db.commit()

print("Rahul's password reset successfully!")

cursor.close()
db.close()