import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Raksha@2007",
    database="smart_campus"
)

cursor = db.cursor()

print("\n===== SMART CAMPUS CONNECT =====")
print("===== ADMIN DASHBOARD =====")

print("\n1. Add Notice")
print("2. Add Event")
print("3. Add Study Notes")
print("4. View Students")
print("5. Exit")
print("6. View Event Registrations")
print("7. Mark student Attendance")
print("8. Delete a Notice")
print("9. View Attendance Records")
choice = input("\nEnter your choice: ")

if choice == "1":
    title = input("Enter notice title: ")
    description = input("Enter description: ")
    date = input("Enter date (YYYY-MM-DD): ")

    cursor.execute(
        "INSERT INTO notices (title, description, notice_date) VALUES (%s, %s, %s)",
        (title, description, date)
    )
    db.commit()
    print("Notice added successfully!")

elif choice == "2":
    name = input("Enter event name: ")
    description = input("Enter description: ")
    date = input("Enter date (YYYY-MM-DD): ")
    venue = input("Enter venue: ")

    cursor.execute(
        "INSERT INTO events (event_name, description, event_date, venue) VALUES (%s, %s, %s, %s)",
        (name, description, date, venue)
    )
    db.commit()
    print("Event added successfully!")

elif choice == "3":
    subject = input("Enter subject: ")
    topic = input("Enter topic: ")
    description = input("Enter description: ")

    cursor.execute(
        "INSERT INTO notes (subject, topic, description, uploaded_by) VALUES (%s, %s, %s, %s)",
        (subject, topic, description, "Admin")
    )
    db.commit()
    print("Study notes added successfully!")

elif choice == "4":
    cursor.execute("SELECT student_id, name, email, course, semester FROM students")
    students = cursor.fetchall()

    print("\n===== REGISTERED STUDENTS =====")

    for student in students:
        print(student)

elif choice == "5":
    print("Thank you!")
elif choice == "6":
    cursor.execute("SELECT * FROM event_registrations")
    registrations = cursor.fetchall()

    print("\n===== EVENT REGISTRATIONS =====")

    for r in registrations:
        print("\nRegistration ID:", r[0])
        print("Student Name:", r[1])
        print("Event Name:", r[2])
        print("Email:", r[3])
        print("Registration Date:", r[4])
elif choice == "7":
    student_name = input("Enter student name: ")
    subject = input("Enter subject: ")
    date = input("Enter date (YYYY-MM-DD): ")
    status = input("Enter status (Present/Absent): ")

    cursor.execute(
        "INSERT INTO attendance (student_name, subject, attendance_date, status) VALUES (%s, %s, %s, %s)",
        (student_name, subject, date, status)
    )

    db.commit()
    print("Attendance marked successfully!")
elif choice == "8":
    cursor.execute("SELECT notice_id, title FROM notices")
    notices = cursor.fetchall()

    print("\n===== COLLEGE NOTICES =====")

    for n in notices:
        print("ID:", n[0], "| Title:", n[1])

    notice_id = input("\nEnter notice ID to delete: ")

    cursor.execute(
        "DELETE FROM notices WHERE notice_id = %s",
        (notice_id,)
    )

    db.commit()

    if cursor.rowcount > 0:
        print("Notice deleted successfully!")
    else:
        print("Notice ID not found!")
elif choice == "9":
    cursor.execute("SELECT * FROM attendance")
    records = cursor.fetchall()

    print("\n===== ATTENDANCE RECORDS =====")

    if records:
        for r in records:
            print("\nStudent:", r[1])
            print("Subject:", r[2])
            print("Date:", r[3])
            print("Status:", r[4])
    else:
        print("No attendance records found!")
else:
    print("Invalid choice!")

cursor.close()
db.close()