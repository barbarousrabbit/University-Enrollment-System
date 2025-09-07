#!/usr/bin/env python3
"""
GUIUniApp - GUI Application for University Enrollment System
For registered students only

Usage:
    GUIUniApp    # Launch GUI for registered students

Note: Registration and admin functions are available in CLIUniApp
"""

import sys
import os
import tkinter as tk
import tkinter.messagebox as messagebox

# Add src directory to Python path for imports
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

try:
    from models import StudentDatabase  # type: ignore
    from login_window import LoginWindow  # type: ignore
    from student_panel import StudentPanel  # type: ignore
except ImportError as e:
    print(f"Import error: {e}")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Script directory: {os.path.dirname(os.path.abspath(__file__))}")
    print(f"Source path: {src_path}")
    sys.exit(1)


class GUIUniApp:
    def __init__(self):
        try:
            self.db = StudentDatabase()
            self.current_window = None
        except Exception as e:
            self._show_critical_error("Initialization failed", f"Cannot start application:\n{str(e)}")
            sys.exit(1)

    def start(self):
        try:
            self.show_login()
        except Exception as e:
            self._show_critical_error("Startup failed", f"Error during startup:\n{str(e)}")

    def show_login(self):
        try:
            if self.current_window:
                try:
                    self.current_window.root.destroy()
                    pass
                except Exception as e:
                    pass

            self.current_window = LoginWindow(self.db, self.on_login_success)
            self.current_window.run()

        except Exception as e:
            self._show_error_and_exit("Login window creation failed", f"Unable to create login window:\n{str(e)}")

    def on_login_success(self, student):
        try:
            if student.email.lower() == "admin.user@university.com":
                messagebox.showinfo("Info", "Admin please use CLIUniApp")
                return

            self.show_student_panel(student)

        except Exception as e:
            messagebox.showerror("Error", f"Error after login success:\n{str(e)}")

    def show_student_panel(self, student):
        try:
            if self.current_window:
                try:
                    self.current_window.root.destroy()
                    pass
                except Exception as e:
                    pass

            self.current_window = StudentPanel(self.db, student, self._handle_student_panel_logout)
            self.current_window.run()

        except Exception as e:
            messagebox.showerror("Error", f"Unable to create student panel:\n{str(e)}")
            # Fallback to login on error
            try:
                self.show_login()
            except Exception as fallback_error:
                self._show_critical_error("Critical error", "Cannot recover to login. The application will exit.")
                sys.exit(1)

    def _handle_student_panel_logout(self):
        """Handle logout from student panel with error recovery"""
        try:
            self.show_login()
        except Exception as e:
            self._show_error_and_exit("Logout error", f"Error during logout:\n{str(e)}")

    def _show_critical_error(self, title: str, message: str):
        """Show critical error dialog without dependencies"""
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(title, message)
            root.destroy()
        except:
            print(f"CRITICAL ERROR: {title} - {message}")

    def _show_error_and_exit(self, title: str, message: str):
        """Show error and exit application"""
        self._show_critical_error(title, message)
        sys.exit(1)


if __name__ == "__main__":
    try:
        app = GUIUniApp()
        app.start()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Unhandled error", f"An unhandled error occurred:\n{str(e)}")
            root.destroy()
        except:
            print(f"CRITICAL: Unhandled exception - {str(e)}")
        sys.exit(1)

