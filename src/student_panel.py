import tkinter as tk
from tkinter import ttk, messagebox
import random
from datetime import datetime
from models import Subject
from styles import Colors, Fonts, WindowSizes, get_button_style, get_input_style, get_label_style, Dimensions
from resources import Messages
from toast_manager import get_toast_manager


class StudentPanel:
    def __init__(self, db, student, on_logout):
        self.db = db
        self.student = student
        self.on_logout = on_logout
        self.root = tk.Tk()
        self.root.title(f"{Messages.STUDENT_PANEL_TITLE} - {student.name}")
        self.root.configure(bg=Colors.BACKGROUND)
        
        self.toast_manager = None
        
        self._setup_window()
        self._create_widgets()
        self.refresh_data()
        
        pass
    
    def _setup_window(self):
        self.root.geometry(f"{WindowSizes.STUDENT_PANEL_WIDTH}x{WindowSizes.STUDENT_PANEL_HEIGHT}")
        self.root.minsize(WindowSizes.STUDENT_PANEL_MIN_WIDTH, WindowSizes.STUDENT_PANEL_MIN_HEIGHT)
        
        try:
            self.root.iconbitmap("assets/University Enrollment.ico")
        except:
            pass
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - WindowSizes.STUDENT_PANEL_WIDTH) // 2
        y = (screen_height - WindowSizes.STUDENT_PANEL_HEIGHT) // 2
        self.root.geometry(f"{WindowSizes.STUDENT_PANEL_WIDTH}x{WindowSizes.STUDENT_PANEL_HEIGHT}+{x}+{y}")
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_logout)
    
    def _create_widgets(self):
        header_frame = tk.Frame(self.root, bg=Colors.BACKGROUND, height=80)
        header_frame.pack(fill="x", padx=20, pady=(20, 0))
        header_frame.pack_propagate(False)
        
        info_frame = tk.Frame(header_frame, bg=Colors.BACKGROUND)
        info_frame.pack(side="left", fill="y")
        
        name_label = tk.Label(info_frame, text=f"{Messages.STUDENT_INFO_STUDENT}: {self.student.name}", **get_label_style("subtitle"))
        name_label.pack(anchor="w")
        
        id_label = tk.Label(info_frame, text=f"{Messages.STUDENT_INFO_ID}: {self.student.id}", **get_label_style())
        id_label.pack(anchor="w", pady=(5, 0))
        
        logout_button = tk.Button(header_frame, text=Messages.LOGOUT, command=self._on_logout, **get_button_style("secondary"))
        logout_button.pack(side="right", padx=(10, 0))
        
        stats_frame = tk.Frame(self.root, bg=Colors.CARD_BACKGROUND, relief="solid", bd=1)
        stats_frame.pack(fill="x", padx=20, pady=(20, 0))
        
        stats_inner = tk.Frame(stats_frame, bg=Colors.CARD_BACKGROUND)
        stats_inner.pack(padx=20, pady=15)
        
        # Create label styles with card background
        subtitle_style = get_label_style("subtitle")
        subtitle_style["bg"] = Colors.CARD_BACKGROUND
        self.enrollment_label = tk.Label(stats_inner, **subtitle_style)
        self.enrollment_label.pack(side="left", padx=(0, 40))
        
        normal_style = get_label_style()
        normal_style["bg"] = Colors.CARD_BACKGROUND
        self.avg_label = tk.Label(stats_inner, **normal_style)
        self.avg_label.pack(side="left", padx=(0, 20))
        
        normal_style2 = get_label_style()
        normal_style2["bg"] = Colors.CARD_BACKGROUND
        self.highest_label = tk.Label(stats_inner, **normal_style2)
        self.highest_label.pack(side="left")
        
        button_frame = tk.Frame(self.root, bg=Colors.BACKGROUND)
        button_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        self.enroll_button = tk.Button(button_frame, text=Messages.STUDENT_ENROLL_NEW, command=self._enroll_course, **get_button_style("primary"))
        self.enroll_button.pack(side="left", padx=(0, 10))
        
        change_pwd_button = tk.Button(button_frame, text=Messages.STUDENT_CHANGE_PASSWORD, command=self._change_password, **get_button_style("secondary"))
        change_pwd_button.pack(side="left", padx=(0, 10))
        
        # Pack the delete button to the right edge of the window
        delete_scores_button = tk.Button(button_frame, text="Delete All Scores", command=self._delete_all_scores, **get_button_style("secondary"))
        delete_scores_button.pack(side="right")
        
        # Add hint label for right-click functionality
        hint_frame = tk.Frame(self.root, bg=Colors.BACKGROUND)
        hint_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        hint_label = tk.Label(hint_frame, text="Hint: Right-click on any subject to delete individual courses", **get_label_style())
        hint_label.pack(anchor="w")
        
        table_frame = tk.Frame(self.root, bg=Colors.BACKGROUND)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        columns = (Messages.STUDENT_COURSE_ID, Messages.STUDENT_SCORE, Messages.STUDENT_GRADE)
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading(Messages.STUDENT_COURSE_ID, text=Messages.STUDENT_COURSE_ID)
        self.tree.heading(Messages.STUDENT_SCORE, text=Messages.STUDENT_SCORE)
        self.tree.heading(Messages.STUDENT_GRADE, text=Messages.STUDENT_GRADE)
        
        self.tree.column(Messages.STUDENT_COURSE_ID, width=200)
        self.tree.column(Messages.STUDENT_SCORE, width=200)
        self.tree.column(Messages.STUDENT_GRADE, width=200)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=Colors.BACKGROUND, foreground=Colors.TEXT_PRIMARY,
                       fieldbackground=Colors.BACKGROUND, borderwidth=0, font=(Fonts.FAMILY, Fonts.BODY_SIZE))
        style.configure("Treeview.Heading", background=Colors.TABLE_HEADER_BG, foreground=Colors.TEXT_PRIMARY,
                       font=(Fonts.FAMILY, Fonts.BODY_SIZE, "bold"))
        style.map("Treeview", background=[("selected", Colors.TABLE_ROW_SELECTED)])
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<Button-3>", self._show_context_menu)
        
        # Initialize toast manager after widgets are created
        self.toast_manager = get_toast_manager(self.root)
        
        pass
    
    def refresh_data(self):
        pass
        
        self.student = self.db.get_student_by_id(self.student.id)
        
        enrollment_count = len(self.student.subjects)
        self.enrollment_label.configure(text=f"{Messages.STUDENT_MY_COURSES} ({enrollment_count}/4)")
        
        avg_mark = self.student.get_average_mark()
        self.avg_label.configure(text=f"{Messages.STUDENT_AVERAGE_SCORE}: {avg_mark:.1f}")
        
        highest_mark = self.student.get_highest_mark()
        self.highest_label.configure(text=f"{Messages.STUDENT_HIGHEST_SCORE}: {highest_mark}")
        
        self.enroll_button.configure(state="normal" if self.student.can_enroll() else "disabled")
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for subject in self.student.subjects:
            self.tree.insert("", "end", values=(subject.id, subject.mark, subject.grade))
        
        if not self.student.subjects:
            self.tree.insert("", "end", values=(Messages.STUDENT_NO_COURSES, "", ""))
        
        pass
    
    def _show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item and self.student.subjects:
            self.tree.selection_set(item)
            
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label=Messages.STUDENT_DROP_COURSE, command=lambda: self._drop_course(item))
            menu.post(event.x_root, event.y_root)
    
    def _drop_course(self, item):
        values = self.tree.item(item)["values"]
        if not values or values[0] == Messages.STUDENT_NO_COURSES:
            return
        
        subject_id = values[0]
        pass
        
        result = messagebox.askyesno(Messages.STUDENT_DROP_COURSE, Messages.COURSE_DROP_CONFIRM.format(subject_id),
                                     icon="warning")
        
        if result:
            if self.student.remove_subject(subject_id):
                self.db.save_data()
                self.refresh_data()
                self.toast_manager.show_success(Messages.COURSE_DROP_SUCCESS)
                pass
            else:
                self.toast_manager.show_error(Messages.COURSE_DROP_FAILED)
                pass
        else:
            pass
    
    def _enroll_course(self):
        pass
        
        if not self.student.can_enroll():
            self.toast_manager.show_warning(Messages.COURSE_LIMIT_REACHED)
            pass
            return
        
        existing_ids = [s.id for s in self.student.subjects]
        
        attempts = 0
        while attempts < 100:
            subject_id = random.randint(1, 999)
            if subject_id not in existing_ids:
                break
            attempts += 1
        else:
            self.toast_manager.show_error(Messages.ERROR_ID_GENERATION)
            pass
            return
        
        mark = random.randint(25, 100)
        
        try:
            subject = Subject(id=subject_id, mark=mark, grade="")
            subject.grade = subject.calculate_grade()
            
            if self.student.add_subject(subject):
                self.db.save_data()
                self.refresh_data()
                self.toast_manager.show_success(Messages.COURSE_ENROLL_INFO.format(subject_id, mark, subject.grade))
                pass
            else:
                self.toast_manager.show_error(Messages.COURSE_ENROLL_FAILED)
                pass
        except Exception as e:
            self.toast_manager.show_error(Messages.ERROR_COURSE_ENROLL.format(str(e)))
            pass
    
    def _change_password(self):
        pass
        
        dialog = tk.Toplevel(self.root)
        dialog.title(Messages.CHANGE_PASSWORD_TITLE)
        dialog.geometry("400x350")
        dialog.configure(bg=Colors.BACKGROUND)
        dialog.resizable(False, False)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        x = self.root.winfo_x() + (self.root.winfo_width() - 400) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 350) // 2
        dialog.geometry(f"400x350+{x}+{y}")
        
        frame = tk.Frame(dialog, bg=Colors.BACKGROUND)
        frame.pack(padx=30, pady=30, fill="both", expand=True)
        
        tk.Label(frame, text=Messages.CHANGE_PASSWORD_TITLE, **get_label_style("subtitle")).pack(pady=(0, 20))
        
        tk.Label(frame, text=Messages.CHANGE_PASSWORD_CURRENT, **get_label_style()).pack(anchor="w", pady=(0, 5))
        old_pwd_entry = tk.Entry(frame, show="*", **get_input_style())
        old_pwd_entry.pack(fill="x", pady=(0, 15), ipady=8)
        
        tk.Label(frame, text="New password", **get_label_style()).pack(anchor="w", pady=(0, 5))
        new_pwd_entry = tk.Entry(frame, show="*", **get_input_style())
        new_pwd_entry.pack(fill="x", pady=(0, 15), ipady=8)
        
        tk.Label(frame, text="Confirm new password", **get_label_style()).pack(anchor="w", pady=(0, 5))
        confirm_pwd_entry = tk.Entry(frame, show="*", **get_input_style())
        confirm_pwd_entry.pack(fill="x", pady=(0, 20), ipady=8)
        
        button_frame = tk.Frame(frame, bg=Colors.BACKGROUND)
        button_frame.pack(fill="x")
        
        def save_password():
            old_pwd = old_pwd_entry.get()
            new_pwd = new_pwd_entry.get()
            confirm_pwd = confirm_pwd_entry.get()
            
            pass
            
            if not self.db.verify_password(old_pwd, self.student.password_hash):
                self.toast_manager.show_error("Current password incorrect")
                pass
                return
            
            from validators import Validators
            valid, error = Validators.validate_password(new_pwd)
            if not valid:
                self.toast_manager.show_error(error)
                pass
                return
            
            if new_pwd != confirm_pwd:
                self.toast_manager.show_error("Passwords do not match")
                pass
                return
            
            if self.db.update_password(self.student, new_pwd):
                self.toast_manager.show_success("Password changed successfully")
                pass
                dialog.destroy()
            else:
                self.toast_manager.show_error("Password change failed")
                pass
        
        tk.Button(button_frame, text="Save", command=save_password, **get_button_style("primary")).pack(side="left", padx=(0, 10))
        tk.Button(button_frame, text="Cancel", command=dialog.destroy, **get_button_style("secondary")).pack(side="left")
        
        dialog.bind("<Return>", lambda e: save_password())
    
    def _delete_all_scores(self):
        """Delete all subjects/scores for the current student"""
        if not self.student.subjects:
            self.toast_manager.show_info("No scores to delete")
            return
        
        pass
        
        # Show confirmation dialog
        result = messagebox.askyesno(
            "Delete All Scores", 
            f"Are you sure you want to delete ALL {len(self.student.subjects)} subjects and scores?\n\nThis action cannot be undone.",
            icon="warning"
        )
        
        if result:
            try:
                # Remove all subjects
                subjects_count = len(self.student.subjects)
                self.student.subjects.clear()
                
                # Save data
                self.db.save_data()
                
                # Refresh the display
                self.refresh_data()
                
                # Show success message
                self.toast_manager.show_success(f"Successfully deleted {subjects_count} subjects")
                pass
                
            except Exception as e:
                self.toast_manager.show_error(f"Failed to delete scores: {str(e)}")
                pass
        else:
            pass
    
    def _on_logout(self):
        pass
        result = messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?")
        if result:
            pass
            self.root.destroy()
            if self.on_logout:
                self.on_logout()
        else:
            pass
    
    def run(self):
        self.root.mainloop()
