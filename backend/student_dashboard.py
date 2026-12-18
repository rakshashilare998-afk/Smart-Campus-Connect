
import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Raksha@2007",
    database="smart_campus"
)

cursor = db.cursor()

while True:
    print("\n===== SMART CAMPUS CONNECT =====")
    print("===== STUDENT DASHBOARD =====")

    print("\n1. College Notices")
    print("2. Events")
    print("3. Study Notes")
    print("4. Lost and Found")
    print("5. Exit")
    print("6. Report a lost item")
    print("7. Register for an event")
    print("8. View my Attendance")
    print("9. View my Profile")

    choice = input("\nEnter your choice: ")

    if choice == "1":
        cursor.execute("SELECT * FROM notices")
        for n in cursor.fetchall():
            print("\nTitle:", n[1])
            print("Description:", n[2])
            print("Date:", n[3])

    elif choice == "2":
        cursor.execute("SELECT * FROM events")
        for e in cursor.fetchall():
            print("\nEvent:", e[1])
            print("Description:", e[2])
            print("Date:", e[3])
            print("Venue:", e[4])

    elif choice == "3":
        cursor.execute("SELECT * FROM notes")
        for n in cursor.fetchall():
            print("\nSubject:", n[1])
            print("Topic:", n[2])
            print("Description:", n[3])
            print("Uploaded by:", n[4])

    elif choice == "4":
        cursor.execute("SELECT * FROM lost_found")
        for item in cursor.fetchall():
            print("\nItem:", item[1])
            print("Description:", item[2])
            print("Status:", item[3])
            print("Contact:", item[4])

    elif choice == "5":
        print("Thank you for visiting!")
        break
    elif choice == "6":
        item_name = input("Enter item name: ")
        description = input("Enter description: ")
        contact = input("Enter your email: ")

        cursor.execute(
            "INSERT INTO lost_found (item_name, description, status, contact_email) VALUES (%s, %s, %s, %s)",
            (item_name, description, "Lost", contact)
        )

        db.commit()
        print("Lost item reported successfully!")

    elif choice == "7":
        student_name = input("Enter your name: ")
        event_name = input("Enter event name: ")
        email = input("Enter your email: ")

        cursor.execute(
            "INSERT INTO event_registrations (student_name, event_name, email) VALUES (%s, %s, %s)",
            (student_name, event_name, email)
        )

        db.commit()
        print("Event registration successful!")
    elif choice == "8":
        student_name = input("Enter your name: ")

        cursor.execute(
            "SELECT subject, attendance_date, status FROM attendance WHERE student_name = %s",
            (student_name,)
        )

        records = cursor.fetchall()

        print("\n===== MY ATTENDANCE =====")

        if records:
            for r in records:
                print("Subject:", r[0])
                print("Date:", r[1])
                print("Status:", r[2])
        else:
            print("No attendance records found.")
    elif choice == "9":
        email = input("Enter your registered email: ")

        cursor.execute(
            "SELECT name, email, course, semester FROM students WHERE email = %s",
            (email,)
        )

        student = cursor.fetchone()

        if student:
            print("\n===== MY PROFILE =====")
            print("Name:", student[0])
            print("Email:", student[1])
            print("Course:", student[2])
            print("Semester:", student[3])
        else:
            print("Student profile not found!")
    else:
        print("Invalid choice!")

cursor.close()
db.close()
