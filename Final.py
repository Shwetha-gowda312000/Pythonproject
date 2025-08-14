from pydantic import BaseSettings, BaseModel, EmailStr, ValidationError
from datetime import datetime
import mysql.connector
import getpass

class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    class Config:
        env_file = "DB.env"

settings = Settings()

def get_db_connection():
    return mysql.connector.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        database=settings.DB_NAME
    )

# === Models ===
class InstituteRegistration(BaseModel):
    institute_name: str
    password: str
    affiliation_date: datetime
    address: str
    number_of_seats: int
    number_of_courses: int

class StudentRegistration(BaseModel):
    user_id: str
    name: str
    qualification: str | None = None
    password: str
    contact_number: str | None = None
    address: str | None = None
    email: EmailStr | None = None

# === LOGIN FUNCTIONS ===
def admin_login(user_id: str, password: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM Admins WHERE user_id=%s", (user_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result and result[0] == password

def institute_login(institute_name: str, password: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM Institutes WHERE institute_name=%s AND approved=TRUE", (institute_name,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result and result[0] == password

def student_login(user_id: str, password: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM Students WHERE user_id=%s", (user_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result and result[0] == password

# === REGISTRATION FUNCTIONS ===
def institute_registration():
    print("\n=== Institute Registration ===")
    try:
        institute_name = input("Institute Name: ").strip()
        password = getpass.getpass("Password: ").strip()
        affiliation_date_str = input("Affiliation Date (YYYY-MM-DD): ").strip()
        affiliation_date = datetime.strptime(affiliation_date_str, "%Y-%m-%d")
        address = input("Address: ").strip()
        number_of_seats = int(input("Number of seats: ").strip())
        number_of_courses = int(input("Number of courses: ").strip())

        institute = InstituteRegistration(
            institute_name=institute_name,
            password=password,
            affiliation_date=affiliation_date,
            address=address,
            number_of_seats=number_of_seats,
            number_of_courses=number_of_courses
        )
    except ValueError:
        print("Invalid date or number input. Please try again.")
        return
    except ValidationError as ve:
        print(f"Validation error: {ve}")
        return
    except Exception as e:
        print(f"Invalid input: {e}")
        return

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO Institutes (institute_name, password, affiliation_date, address, number_of_seats, number_of_courses, approved) "
            "VALUES (%s, %s, %s, %s, %s, %s, FALSE)",
            (institute.institute_name, institute.password, institute.affiliation_date.strftime('%Y-%m-%d'), institute.address, institute.number_of_seats, institute.number_of_courses)
        )
        conn.commit()
        print("Institute registration successful. Await admin approval.")
    except mysql.connector.Error as err:
        print(f"Error during registration: {err}")
    finally:
        cursor.close()
        conn.close()

def student_registration():
    print("\n=== Student Registration ===")
    try:
        user_id = input("User ID: ").strip()
        name = input("Name: ").strip()
        qualification = input("Qualification (optional): ").strip() or None
        password = getpass.getpass("Password: ").strip()
        contact_number = input("Contact Number (optional): ").strip() or None
        address = input("Address (optional): ").strip() or None
        email_input = input("Email (optional): ").strip()
        email = email_input if email_input else None

        student = StudentRegistration(
            user_id=user_id,
            name=name,
            qualification=qualification,
            password=password,
            contact_number=contact_number,
            address=address,
            email=email
        )
    except ValidationError as ve:
        print(f"Validation error: {ve}")
        return
    except Exception as e:
        print(f"Invalid input: {e}")
        return

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO Students (user_id, name, qualification, password, contact_number, address, email) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (student.user_id, student.name, student.qualification, student.password, student.contact_number, student.address, student.email)
        )
        conn.commit()
        print("Student registration successful.")
    except mysql.connector.Error as err:
        print(f"Error during registration: {err}")
    finally:
        cursor.close()
        conn.close()

# === ADMIN OPERATIONS ===
def admin_menu():
    while True:
        print("\nAdmin Operations:")
        print("1. ✅ Approve Institute")
        print("2. ❌ Delete Institute")
        print("3. 🔎 View Students")
        print("4. 📜 View Complaints")
        print("5.⬅️ Logout")
        choice = input("Select option: ")

        if choice == "1":
            approve_institute()
        elif choice == "2":
            delete_institute()
        elif choice == "3":
            view_students()
        elif choice == "4":
            view_complaints()
        elif choice == "5":
            print("Logging out...")
            break
        else:
            print("Invalid choice!")

def approve_institute():
    institute_name = input("Enter institute name to approve: ").strip()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT approved FROM Institutes WHERE institute_name=%s", (institute_name,))
    row = cursor.fetchone()
    if not row:
        print("Institute not found.")
    elif row[0]:
        print("Institute is already approved.")
    else:
        cursor.execute("UPDATE Institutes SET approved=TRUE WHERE institute_name=%s", (institute_name,))
        conn.commit()
        print(f"Institute '{institute_name}' approved.")
    cursor.close()
    conn.close()

def delete_institute():
    institute_name = input("Enter institute name to delete: ").strip()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Institutes WHERE institute_name=%s", (institute_name,))
    if cursor.fetchone():
        cursor.execute("DELETE FROM Institutes WHERE institute_name=%s", (institute_name,))
        conn.commit()
        print(f"Institute '{institute_name}' deleted.")
    else:
        print("Institute not found.")
    cursor.close()
    conn.close()

def view_students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, name, qualification, email FROM Students")
    rows = cursor.fetchall()
    if rows:
        print("Students:")
        for row in rows:
            print(f"UserID: {row[0]}, Name: {row[1]}, Qualification: {row[2]}, Email: {row[3]}")
    else:
        print("No students found.")
    cursor.close()
    conn.close()

def view_complaints():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT complaint_id, student_id, complaint_text, status FROM Complaints")
    rows = cursor.fetchall()
    if rows:
        print("Complaints:")
        for c_id, student_id, text, status in rows:
            print(f"ID: {c_id}, Student ID: {student_id}, Status: {status}\nComplaint: {text}\n---")
    else:
        print("No complaints found.")
    cursor.close()
    conn.close()

# === INSTITUTE OPERATIONS ===
def institute_menu(institute_name):
    while True:
        print(f"\nInstitute Operations ({institute_name}):")
        print("1.👩‍🎓 Handle/View Student Details")
        print("2.✍️ Upload Article")
        print("3.👩‍🏫 Faculty Data")
        print("4.🆕 Update Institute Profile")
        print("5.🗃 Send Response to Student Request")
        print("6.📝 View Requests")
        print("7.📩 View Feedback")
        print("8.↩ Logout")
        choice = input("Select option: ")

        if choice == "1":
            handle_view_students(institute_name)
        elif choice == "2":
            upload_article(institute_name)
        elif choice == "3":
            faculty_data(institute_name)
        elif choice == "4":
            update_institute_profile(institute_name)
        elif choice == "5":
            send_response_to_request(institute_name)
        elif choice == "6":
            view_requests(institute_name)
        elif choice == "7":
            view_feedback(institute_name)
        elif choice == "8":
            print("Logging out...")
            break
        else:
            print("Invalid choice!")

def handle_view_students(institute_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Assuming Students table has a foreign key institute_name or requests assigned to institutes
    cursor.execute("""
        SELECT s.user_id, s.name, s.qualification, s.email 
        FROM Students s
        JOIN Requests r ON s.user_id = r.student_id
        WHERE r.institute_name = %s
    """, (institute_name,))
    students = cursor.fetchall()
    if students:
        print(f"Students related to {institute_name}:")
        for user_id, name, qual, email in students:
            print(f"UserID: {user_id}, Name: {name}, Qualification: {qual}, Email: {email}")
    else:
        print("No students found for this institute.")
    cursor.close()
    conn.close()

def upload_article(institute_name):
    title = input("Article Title: ").strip()
    content = input("Article Content: ").strip()
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO Articles (institute_name, title, content, upload_date) VALUES (%s, %s, %s, NOW())",
            (institute_name, title, content)
        )
        conn.commit()
        print(" ✅️Article uploaded successfully.")
    except mysql.connector.Error as e:
        print(f"Error uploading article: {e}")
    finally:
        cursor.close()
        conn.close()

def faculty_data(institute_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT faculty_id, name, designation FROM Faculties WHERE institute_name=%s", (institute_name,))
    faculties = cursor.fetchall()
    if faculties:
        print(f"Faculty data for {institute_name}:")
        for fid, name, desig in faculties:
            print(f"ID: {fid}, Name: {name}, Designation: {desig}")
    else:
        print("No faculty data found.")
    cursor.close()
    conn.close()

def update_institute_profile(institute_name):
    print("Enter new details (leave blank to keep current):")
    new_address = input("New Address: ").strip()
    new_seats = input("New Number of seats: ").strip()
    new_courses = input("New Number of courses: ").strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    updates = []
    params = []

    if new_address:
        updates.append("address=%s")
        params.append(new_address)
    if new_seats.isdigit():
        updates.append("number_of_seats=%s")
        params.append(int(new_seats))
    if new_courses.isdigit():
        updates.append("number_of_courses=%s")
        params.append(int(new_courses))

    if not updates:
        print("No valid updates provided.")
        cursor.close()
        conn.close()
        return

    params.append(institute_name)
    query = f"UPDATE Institutes SET {', '.join(updates)} WHERE institute_name=%s"

    try:
        cursor.execute(query, tuple(params))
        conn.commit()
        print("Institute profile updated.")
    except mysql.connector.Error as e:
        print(f"Error updating profile: {e}")
    finally:
        cursor.close()
        conn.close()



def send_response_to_request(institute_name):
    request_id = input("Enter request ID to respond: ").strip()
    response = input("Enter your response: ").strip()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Requests WHERE request_id=%s AND institute_name=%s", (request_id, institute_name))
    if cursor.fetchone():
        cursor.execute("UPDATE Requests SET response=%s, status='Responded' WHERE request_id=%s", (response, request_id))
        conn.commit()
        print(" ✅️ Response sent successfully.")
    else:
        print("Request not found.")
    cursor.close()
    conn.close()



def view_requests(institute_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT request_id, student_id, request_text, status FROM Requests WHERE institute_name=%s", (institute_name,))
    requests = cursor.fetchall()
    if requests:
        print(f"Requests for {institute_name}:")
        for rid, sid, text, status in requests:
            print(f"ID: {rid}, Student ID: {sid}, Status: {status}\nRequest: {text}\n---")
    else:
        print("No requests found.")
    cursor.close()
    conn.close()

def view_feedback(institute_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT feedback_id, student_id, feedback_text FROM Feedback WHERE institute_name=%s", (institute_name,))
    feedbacks = cursor.fetchall()
    if feedbacks:
        print(f"Feedback for {institute_name}:")
        for fid, sid, text in feedbacks:
            print(f"Feedback ID: {fid}, Student ID: {sid}\nFeedback: {text}\n---")
    else:
        print("No feedback found.")
    cursor.close()
    conn.close()

# === STUDENT OPERATIONS ===
def student_menu(user_id):
    while True:
        print(f"\nStudent Operations ({user_id}):")
        print("1.🪪 Update Profile")
        print("2. 📩 Send Request to College")
        print("3. View Response")
        print("4. 📝 Send Feedback")
        print("5. 📜 Send Complaint") 
        print("6. ↩ Logout")
        choice = input("Select option: ")

        if choice == "1":
            update_student_profile(user_id)
        elif choice == "2":
            send_request_to_college(user_id)
        elif choice == "3":
            view_response(user_id)
        elif choice == "4":
            send_feedback(user_id)
        elif choice == "5":
            send_complaint(user_id)
        elif choice =="6":
            print("Logging out...")
            break
        else:
            print("Invalid choice!")

def update_student_profile(user_id):
    print("Enter new details (leave blank to keep current):")
    new_name = input("New Name: ").strip()
    new_qualification = input("New Qualification: ").strip()
    new_contact = input("New Contact Number: ").strip()
    new_address = input("New Address: ").strip()
    new_email = input("New Email: ").strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    updates = []
    params = []

    if new_name:
        updates.append("name=%s")
        params.append(new_name)
    if new_qualification:
        updates.append("qualification=%s")
        params.append(new_qualification)
    if new_contact:
        updates.append("contact_number=%s")
        params.append(new_contact)
    if new_address:
        updates.append("address=%s")
        params.append(new_address)
    if new_email:
        updates.append("email=%s")
        params.append(new_email)

    if not updates:
        print("No valid updates provided.")
        cursor.close()
        conn.close()
        return

    params.append(user_id)
    query = f"UPDATE Students SET {', '.join(updates)} WHERE user_id=%s"

    try:
        cursor.execute(query, tuple(params))
        conn.commit()
        print(" ✅ Profile updated.")
    except mysql.connector.Error as e:
        print(f"Error updating profile: {e}")
    finally:
        cursor.close()
        conn.close()

def send_request_to_college(user_id):
    institute_name = input("Enter Institute Name to send request to: ").strip()
    request_text = input("Enter your request: ").strip()
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if institute exists and approved
    cursor.execute("SELECT approved FROM Institutes WHERE institute_name=%s", (institute_name,))
    row = cursor.fetchone()
    if not row:
        print("Institute not found.")
        cursor.close()
        conn.close()
        return
    if not row[0]:
        print("Institute is not approved yet.")
        cursor.close()
        conn.close()
        return

    try:
        cursor.execute(
            "INSERT INTO Requests (student_id, institute_name, request_text, status) VALUES (%s, %s, %s, 'Pending')",
            (user_id, institute_name, request_text)
        )
        conn.commit()
        print("Request sent successfully.")
    except mysql.connector.Error as e:
        print(f"Error sending request: {e}")
    finally:
        cursor.close()
        conn.close()

def view_response(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT r.request_id, r.institute_name, r.request_text, r.response, r.status "
        "FROM Requests r WHERE r.student_id=%s",
        (user_id,)
    )
    rows = cursor.fetchall()
    if rows:
        print("Your Requests and Responses:")
        for rid, inst_name, req_text, resp, status in rows:
            print(f"Request ID: {rid}, Institute: {inst_name}, Status: {status}")
            print(f"Request: {req_text}")
            print(f"Response: {resp if resp else 'No response yet.'}\n---")
    else:
        print("No requests found.")
    cursor.close()
    conn.close()


def send_feedback(user_id):
    institute_name = input("Enter Institute Name to send feedback to: ").strip()
    feedback_text = input("Enter your feedback: ").strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO Feedback (student_id, institute_name, feedback_text) VALUES (%s, %s, %s)",
            (user_id, institute_name, feedback_text)
        )
        conn.commit()
        print("Feedback sent successfully.")
    except mysql.connector.Error as e:
        print(f"Error sending feedback: {e}")
    finally:
        cursor.close()
        conn.close()
        
def send_complaint(user_id):
    complaint_text = input("Enter your complaint: ").strip()
    if not complaint_text:
        print("Complaint cannot be empty.")
        return

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO Complaints (student_id, complaint_text, status) VALUES (%s, %s, %s)",
            (user_id, complaint_text, 'Open')
        )
        conn.commit()
        print("Complaint submitted successfully.")
    except Exception as e:
        print(f"Error submitting complaint: {e}")
    finally:
        cursor.close()
        conn.close()




# === MAIN PROGRAM ===
def main():
    while True:
        print("\n=== Training Institute System ===")
        print("1. 💻 Admin Login")
        print("2. 🏛 Institute Login")
        print("3. 🧑‍🎓 Student Login")
        print("4. 🔐Institute Registration")
        print("5. 👨🏻‍💻Student Registration")
        print("6. ↩️ Exit")
        choice = input("Select option: ")

        if choice == "1":
            user_id = input("Admin User ID: ")
            password = getpass.getpass("Admin Password: ")
            if admin_login(user_id, password):
                print(" ✅ Admin login successful.")
                admin_menu()
            else:
                print(" ❌ Invalid admin credentials.")

        elif choice == "2":
            institute_name = input("Institute Name: ")
            password = getpass.getpass("Institute Password: ")
            if institute_login(institute_name, password):
                print(f"Institute '{institute_name}' login successful.")
                institute_menu(institute_name)
            else:
                print("❌Invalid institute credentials.")

        elif choice == "3":
            user_id = input("Student User ID: ")
            password = getpass.getpass("Student Password: ")
            if student_login(user_id, password):
                print(f"Student '{user_id}' login successful.")
                student_menu(user_id)
            else:
                print("❌Invalid student credentials.")

        elif choice == "4":
            institute_registration()

        elif choice == "5":
            student_registration()

        elif choice == "6":
            print("Exiting system.")
            break

        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
