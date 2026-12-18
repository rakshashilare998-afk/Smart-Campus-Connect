import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Raksha@2007",
    database="smart_campus"
)

if db.is_connected():
    print("Database connected successfully!")

db.close()