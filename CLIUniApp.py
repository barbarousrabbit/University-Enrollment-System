#!/usr/bin/env python3
"""
CLIUniApp - Command Line Interface for University Enrollment System
Student and Admin subsystems

Usage:
    CLIUniApp                               # Interactive mode
    CLIUniApp --admin                       # Admin mode
    CLIUniApp register <name> <email> <pwd> # Register student
"""

import sys
import os
import getpass
import random
from typing import Optional, List

# Add src directory to Python path for imports
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from models import StudentDatabase, Student, Subject  # type: ignore
from validators import Validators  # type: ignore


class CLIUniApp:
    def __init__(self):
        self.db = StudentDatabase()
        self.current_student: Optional[Student] = None
        self._ensure_admin_account()

    def _ensure_admin_account(self) -> None:
        admin_email = "admin.user@university.com"
        if not self.db.get_student_by_email(admin_email):
            self.db.register_student("Administrator", admin_email, "Admin12345")

    def clear_screen(self) -> None:
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_header(self, title: str) -> None:
        print("\n" + "=" * 50)
        print(f" {title}")
        print("=" * 50)

    def print_menu(self, options: List[str]) -> None:
        print("\nChoose an option:")
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")
        print()

    def get_input(self, prompt: str) -> str:
        return input(f"{prompt}: ").strip()

    def get_password(self, prompt: str = "Password") -> str:
        return getpass.getpass(f"{prompt}: ")

    def pause(self) -> None:
        input("\nPress Enter to continue...")

    # ---------- Entry points ----------
    def register_via_command(self, name: str, email: str, password: str) -> None:
        print("Executing register command...")
        print(f"Name: {name}")
        print(f"Email: {email}")

        name_valid, name_error = Validators.validate_name(name)
        if not name_valid:
            print(f"\nError: {name_error}")
            return

        email_valid, email_error = Validators.validate_email(email)
        if not email_valid:
            print(f"\nError: {email_error}")
            return

        password_valid, password_error = Validators.validate_password(password)
        if not password_valid:
            print(f"\nError: {password_error}")
            return

        success, message, _ = self.db.register_student(name, email, password)
        if success:
            print(f"\n{message}")
        else:
            print(f"\nError: {message}")

    def run(self) -> None:
        if len(sys.argv) >= 5 and sys.argv[1] == "register":
            self.register_via_command(sys.argv[2], sys.argv[3], sys.argv[4])
            return
        elif len(sys.argv) >= 2 and sys.argv[1] == "register":
            print("Usage: CLIUniApp register <name> <email> <password>")
            return

        while True:
            self.clear_screen()
            self.print_header("University Enrollment System")

            if len(sys.argv) > 1 and sys.argv[1] == "--admin":
                self.admin_subsystem()
            else:
                self.main_menu()

    # ---------- Menus ----------
    def main_menu(self) -> None:
        while True:
            self.clear_screen()
            self.print_header("Main Menu")

            options = ["Student Login", "Student Register", "Admin Login", "Exit"]
            self.print_menu(options)

            choice = self.get_input("Enter choice (1-4)")

            if choice == "1":
                self.student_login()
            elif choice == "2":
                self.student_register()
            elif choice == "3":
                self.admin_login()
            elif choice == "4":
                print("\nThanks for using, goodbye!")
                sys.exit(0)
            else:
                print("\nInvalid choice, please try again")
                self.pause()

    # ---------- Student ----------
    def student_login(self) -> None:
        self.clear_screen()
        self.print_header("Student Login")

        email = self.get_input("Email")
        password = self.get_password("Password")

        email_valid, email_error = Validators.validate_email(email)
        if not email_valid:
            print(f"\nError: {email_error}")
            self.pause()
            return

        password_valid, password_error = Validators.validate_password(password)
        if not password_valid:
            print(f"\nError: {password_error}")
            self.pause()
            return

        student = self.db.login(email, password)
        if student:
            self.current_student = student
            print(f"\nLogin successful! Welcome {student.name}")
            self.pause()
            self.student_subsystem()
        else:
            print("\nError: Incorrect email or password")
            self.pause()

    def student_register(self) -> None:
        self.clear_screen()
        self.print_header("Student Registration")

        name = self.get_input("Name")
        if not name:
            print("\nError: Please enter name")
            self.pause()
            return

        email = self.get_input("Email")
        email_valid, email_error = Validators.validate_email(email)
        if not email_valid:
            print(f"\nError: {email_error}")
            self.pause()
            return

        password = self.get_password("Password")
        password_valid, password_error = Validators.validate_password(password)
        if not password_valid:
            print(f"\nError: {password_error}")
            self.pause()
            return

        confirm = self.get_password("Confirm password")
        if password != confirm:
            print("\nError: Passwords do not match")
            self.pause()
            return

        success, message, _ = self.db.register_student(name, email, password)
        if success:
            print(f"\n{message}")
        else:
            print(f"\nError: {message}")
        self.pause()

    def student_subsystem(self) -> None:
        if not self.current_student:
            print("\nError: No student logged in")
            self.pause()
            return
            
        while True:
            self.clear_screen()
            self.print_header(f"Student Panel - {self.current_student.name}")

            print(f"\nStudent ID: {self.current_student.id}")
            print(f"Email: {self.current_student.email}")
            print(f"Selected subjects: {len(self.current_student.subjects)}/4")

            if self.current_student.subjects:
                avg_mark = self.current_student.get_average_mark()
                highest_mark = self.current_student.get_highest_mark()
                print(f"Average: {avg_mark:.1f}")
                print(f"Highest: {highest_mark}")

            options = ["View subjects", "Enroll new subject", "Drop subject", "Change password", "Logout"]
            self.print_menu(options)

            choice = self.get_input("Enter choice (1-5)")

            if choice == "1":
                self.view_subjects()
            elif choice == "2":
                self.enroll_subject()
            elif choice == "3":
                self.drop_subject()
            elif choice == "4":
                self.change_password()
            elif choice == "5":
                self.current_student = None
                print("\nLogged out")
                self.pause()
                break
            else:
                print("\nInvalid choice, please try again")
                self.pause()

    def view_subjects(self) -> None:
        if not self.current_student:
            print("\nError: No student logged in")
            self.pause()
            return
            
        self.clear_screen()
        self.print_header("My Subjects")

        if not self.current_student.subjects:
            print("\nYou have not selected any courses")
        else:
            print("\n" + "-" * 40)
            print(f"{'SubjectID':<10} {'Mark':<10} {'Grade':<10}")
            print("-" * 40)
            for subject in self.current_student.subjects:
                print(f"{subject.id:<10} {subject.mark:<10} {subject.grade:<10}")
            print("-" * 40)
            print(f"Total: {len(self.current_student.subjects)}")
            print(f"Average: {self.current_student.get_average_mark():.1f}")

        self.pause()

    def enroll_subject(self) -> None:
        if not self.current_student:
            print("\nError: No student logged in")
            self.pause()
            return
            
        self.clear_screen()
        self.print_header("Enroll New Subject")

        if not self.current_student.can_enroll():
            print("\nYou have already enrolled in 4 subjects")
            self.pause()
            return

        subject_id = random.randint(1, 999)
        mark = random.randint(25, 100)

        try:
            subject = Subject(id=subject_id, mark=mark, grade="")
            subject.grade = subject.calculate_grade()

            if self.current_student.add_subject(subject):
                self.db.save_data()
                print("\nEnroll successful!")
                print(f"Subject ID: {subject.id}")
                print(f"Mark: {subject.mark}")
                print(f"Grade: {subject.grade}")
            else:
                print("\nEnroll failed")
        except Exception as e:
            print(f"\nError: {str(e)}")

        self.pause()

    def drop_subject(self) -> None:
        if not self.current_student:
            print("\nError: No student logged in")
            self.pause()
            return
            
        self.clear_screen()
        self.print_header("Drop Subject")

        if not self.current_student.subjects:
            print("\nYou have not selected any courses")
            self.pause()
            return

        print("\nCurrent subjects:")
        for i, subject in enumerate(self.current_student.subjects, 1):
            print(f"  {i}. Subject ID: {subject.id}, Mark: {subject.mark}, Grade: {subject.grade}")

        try:
            choice = int(self.get_input("\nEnter index to drop (0 to cancel)"))
            if choice == 0:
                return
            if 1 <= choice <= len(self.current_student.subjects):
                subject = self.current_student.subjects[choice - 1]
                confirm = self.get_input(f"Confirm drop subject {subject.id}? (y/n)")
                if confirm.lower() == 'y':
                    if self.current_student.remove_subject(subject.id):
                        self.db.save_data()
                        print("\nDrop successful")
                    else:
                        print("\nDrop failed")
            else:
                print("\nInvalid choice")
        except ValueError:
            print("\nInvalid input")

        self.pause()

    def change_password(self) -> None:
        if not self.current_student:
            print("\nError: No student logged in")
            self.pause()
            return
            
        self.clear_screen()
        self.print_header("Change Password")

        old_password = self.get_password("Current password")

        if not self.db.verify_password(old_password, self.current_student.password_hash):
            print("\nError: Current password incorrect")
            self.pause()
            return

        new_password = self.get_password("New password")
        password_valid, password_error = Validators.validate_password(new_password)
        if not password_valid:
            print(f"\nError: {password_error}")
            self.pause()
            return

        confirm = self.get_password("Confirm new password")
        if new_password != confirm:
            print("\nError: Passwords do not match")
            self.pause()
            return

        if self.db.update_password(self.current_student, new_password):
            print("\nPassword changed successfully")
        else:
            print("\nPassword change failed")

        self.pause()

    # ---------- Admin ----------
    def admin_login(self) -> None:
        self.clear_screen()
        self.print_header("Admin Login")

        email = self.get_input("Admin email")
        password = self.get_password("Password")

        if email.lower() != "admin.user@university.com":
            print("\nError: Invalid admin account")
            self.pause()
            return

        admin = self.db.login(email, password)
        if admin:
            print("\nLogin successful! Welcome admin")
            self.pause()
            self.admin_subsystem()
        else:
            print("\nError: Incorrect email or password")
            self.pause()

    def admin_subsystem(self) -> None:
        while True:
            self.clear_screen()
            self.print_header("Admin Panel")

            print(f"\nTotal students: {len(self.db.students)}")

            options = [
                "View all students",
                "Filter by grade",
                "Search student",
                "Delete student",
                "Clear all data",
                "Back"
            ]
            self.print_menu(options)

            choice = self.get_input("Enter choice (1-6)")

            if choice == "1":
                self.view_all_students()
            elif choice == "2":
                self.filter_students_by_grade()
            elif choice == "3":
                self.search_student()
            elif choice == "4":
                self.delete_student()
            elif choice == "5":
                self.clear_all_data()
            elif choice == "6":
                print("\nLeaving admin panel")
                self.pause()
                break
            else:
                print("\nInvalid choice, please try again")
                self.pause()

    def view_all_students(self) -> None:
        self.clear_screen()
        self.print_header("All Students")

        if not self.db.students:
            print("\nNo student data")
        else:
            self._display_students(self.db.students)

        self.pause()

    def filter_students_by_grade(self) -> None:
        self.clear_screen()
        self.print_header("Filter by Grade")

        print("\nFilter options:")
        print("  1. PASS (mark >= 50)")
        print("  2. FAIL (mark < 50)")
        print("  3. Back")

        choice = self.get_input("\nChoose (1-3)")

        if choice == "1":
            students = [s for s in self.db.students if any(sub.grade in ["P", "C", "D", "HD"] for sub in s.subjects)]
            print("\n=== PASS Students ===")
            self._display_students(students)
        elif choice == "2":
            students = [s for s in self.db.students if any(sub.grade == "Z" for sub in s.subjects)]
            print("\n=== FAIL Students ===")
            self._display_students(students)
        elif choice == "3":
            return
        else:
            print("\nInvalid choice")

        self.pause()

    def search_student(self) -> None:
        self.clear_screen()
        self.print_header("Search Student")

        query = self.get_input("Enter search keyword (ID/Name/Email)")
        results = self.db.search_students(query)

        if results:
            print(f"\nFound {len(results)} matches")
            self._display_students(results)
        else:
            print("\nNo matching students found")

        self.pause()

    def delete_student(self) -> None:
        self.clear_screen()
        self.print_header("Delete Student")

        student_id = self.get_input("Enter student ID to delete")
        student = self.db.get_student_by_id(student_id)
        if not student:
            print("\nError: Student not found")
            self.pause()
            return

        print("\nStudent info:")
        print(f"  ID: {student.id}")
        print(f"  Name: {student.name}")
        print(f"  Email: {student.email}")

        confirm = self.get_input("\nConfirm delete? (y/n)")
        if confirm.lower() == 'y':
            if self.db.delete_students([student_id]):
                print("\nDelete successful")
            else:
                print("\nDelete failed")
        else:
            print("\nCancelled")

        self.pause()

    def clear_all_data(self) -> None:
        self.clear_screen()
        self.print_header("Clear All Data")

        print("\nWARNING: This operation will delete ALL student data and cannot be undone!")

        confirm1 = self.get_input("\nConfirm clear all? (y/n)")
        if confirm1.lower() != 'y':
            print("\nCancelled")
            self.pause()
            return

        confirm2 = self.get_input("Type DELETE to confirm")
        if confirm2 == "DELETE":
            if self.db.clear_all_data():
                print("\nAll data cleared")
            else:
                print("\nClear failed")
        else:
            print("\nConfirmation text incorrect, cancelled")

        self.pause()

    # ---------- Helpers ----------
    def _display_students(self, students: List[Student]) -> None:
        if not students:
            print("\nNo data")
            return

        print("\n" + "-" * 80)
        print(f"{'ID':<10} {'Name':<20} {'Email':<30} {'Subjects':<10} {'Average':<10}")
        print("-" * 80)
        for student in students:
            avg = f"{student.get_average_mark():.1f}" if student.subjects else "N/A"
            print(f"{student.id:<10} {student.name:<20} {student.email:<30} {len(student.subjects):<10} {avg:<10}")
        print("-" * 80)
        print(f"Total: {len(students)} students")


if __name__ == "__main__":
    app = CLIUniApp()
    app.run()

