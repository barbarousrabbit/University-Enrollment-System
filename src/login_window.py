import tkinter as tk
from tkinter import ttk, messagebox
import threading
from validators import Validators
from styles import Colors, Fonts, WindowSizes, get_button_style, get_input_style, get_label_style, Dimensions
from resources import Messages
from toast_manager import get_toast_manager


class LoginWindow:
    def __init__(self, db, on_login_success):
        self.db = db
        self.on_login_success = on_login_success
        self.root = tk.Tk()
        self.root.title(Messages.LOGIN_TITLE)
        self.root.configure(bg=Colors.BACKGROUND)
        
        self._setup_window()
        self._create_widgets()
        self._bind_events()
        
        self.email_error_label = None
        self.password_error_label = None
        self.toast_manager = get_toast_manager(self.root)
        
        pass
    
    def _setup_window(self):
        self.root.geometry(f"{WindowSizes.LOGIN_WIDTH}x{WindowSizes.LOGIN_HEIGHT}")
        self.root.minsize(WindowSizes.LOGIN_MIN_WIDTH, WindowSizes.LOGIN_MIN_HEIGHT)
        
        try:
            self.root.iconbitmap("assets/University Enrollment.ico")
        except:
            pass
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - WindowSizes.LOGIN_WIDTH) // 2
        y = (screen_height - WindowSizes.LOGIN_HEIGHT) // 2
        self.root.geometry(f"{WindowSizes.LOGIN_WIDTH}x{WindowSizes.LOGIN_HEIGHT}+{x}+{y}")
        
        self.root.resizable(True, True)
    
    def _create_widgets(self):
        main_frame = tk.Frame(self.root, bg=Colors.BACKGROUND)
        main_frame.pack(expand=True, fill="both", padx=50, pady=50)
        
        title_label = tk.Label(main_frame, text=Messages.LOGIN_WELCOME, **get_label_style("title"))
        title_label.pack(pady=(0, 30))
        
        subtitle_label = tk.Label(main_frame, text=Messages.LOGIN_SUBTITLE, **get_label_style("subtitle"))
        subtitle_label.pack(pady=(0, 40))
        
        email_label = tk.Label(main_frame, text=Messages.LOGIN_EMAIL_LABEL, **get_label_style())
        email_label.pack(anchor="w", pady=(0, 5))
        
        self.email_entry = tk.Entry(main_frame, **get_input_style())
        self.email_entry.pack(fill="x", pady=(0, 5), ipady=8)
        
        self.email_error_frame = tk.Frame(main_frame, bg=Colors.BACKGROUND, height=20)
        self.email_error_frame.pack(fill="x", pady=(0, 10))
        
        password_label = tk.Label(main_frame, text=Messages.LOGIN_PASSWORD_LABEL, **get_label_style())
        password_label.pack(anchor="w", pady=(0, 5))
        
        self.password_entry = tk.Entry(main_frame, show="*", **get_input_style())
        self.password_entry.pack(fill="x", pady=(0, 5), ipady=8)
        
        self.password_error_frame = tk.Frame(main_frame, bg=Colors.BACKGROUND, height=20)
        self.password_error_frame.pack(fill="x", pady=(0, 20))
        
        self.login_button = tk.Button(main_frame, text=Messages.LOGIN_BUTTON, command=self._on_login, **get_button_style("primary"))
        self.login_button.pack(fill="x", pady=(10, 15))
        
        help_label = tk.Label(main_frame, text=Messages.GUI_NO_REGISTER, **get_label_style())
        help_label.pack(pady=(20, 0))
        
        # Add example account note
        note_frame = tk.Frame(main_frame, bg=Colors.CARD_BACKGROUND, relief="solid", bd=1)
        note_frame.pack(fill="x", pady=(20, 0))
        
        note_inner = tk.Frame(note_frame, bg=Colors.CARD_BACKGROUND)
        note_inner.pack(padx=15, pady=10)
        
        note_title_style = get_label_style("subtitle")
        note_title_style["bg"] = Colors.CARD_BACKGROUND
        note_content_style = get_label_style()
        note_content_style["bg"] = Colors.CARD_BACKGROUND
        
        account_label = tk.Label(note_inner, text="Account: example@university.com", **note_content_style)
        account_label.pack(anchor="w")
        
        password_label = tk.Label(note_inner, text="Password: Example12345", **note_content_style)
        password_label.pack(anchor="w", pady=(5, 0))
    
    def _bind_events(self):
        self.email_entry.bind("<FocusOut>", lambda e: self._validate_email())
        self.password_entry.bind("<FocusOut>", lambda e: self._validate_password())
        self.email_entry.bind("<KeyRelease>", lambda e: self._clear_email_error())
        self.password_entry.bind("<KeyRelease>", lambda e: self._clear_password_error())
        self.root.bind("<Return>", lambda e: self._on_login())
    
    def _validate_email(self):
        email = self.email_entry.get()
        valid, error = Validators.validate_email(email)
        
        if not valid and email:
            self._show_email_error(error)
        else:
            self._clear_email_error()
        
        return valid
    
    def _validate_password(self):
        password = self.password_entry.get()
        valid, error = Validators.validate_password(password)
        
        if not valid and password:
            self._show_password_error(error)
        else:
            self._clear_password_error()
        
        return valid
    
    def _show_email_error(self, error):
        self._clear_email_error()
        self.email_error_label = tk.Label(self.email_error_frame, text=error, **get_label_style("error"))
        self.email_error_label.pack(anchor="w")
        self.email_entry.configure(highlightbackground=Colors.BORDER_ERROR, highlightcolor=Colors.BORDER_ERROR)
    
    def _clear_email_error(self):
        if self.email_error_label:
            self.email_error_label.destroy()
            self.email_error_label = None
        self.email_entry.configure(highlightbackground=Colors.BORDER_DEFAULT, highlightcolor=Colors.BORDER_FOCUS)
    
    def _show_password_error(self, error):
        self._clear_password_error()
        self.password_error_label = tk.Label(self.password_error_frame, text=error, **get_label_style("error"))
        self.password_error_label.pack(anchor="w")
        self.password_entry.configure(highlightbackground=Colors.BORDER_ERROR, highlightcolor=Colors.BORDER_ERROR)
    
    def _clear_password_error(self):
        if self.password_error_label:
            self.password_error_label.destroy()
            self.password_error_label = None
        self.password_entry.configure(highlightbackground=Colors.BORDER_DEFAULT, highlightcolor=Colors.BORDER_FOCUS)
    
    def _on_login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        
        email_valid, email_error = Validators.validate_email(email)
        if not email_valid:
            self._show_email_error(email_error)
            return
        
        password_valid, password_error = Validators.validate_password(password)
        if not password_valid:
            self._show_password_error(password_error)
            return
        
        self.login_button.configure(state="disabled", text=Messages.LOGIN_LOGGING_IN)
        
        def do_login():
            student = self.db.login(email, password)
            self.root.after(0, lambda: self._handle_login_result(student))
        
        threading.Thread(target=do_login, daemon=True).start()
    
    def _handle_login_result(self, student):
        self.login_button.configure(state="normal", text=Messages.LOGIN_BUTTON)
        
        if student:
            self.on_login_success(student)
            self.root.destroy()
        else:
            self.toast_manager.show_error(Messages.LOGIN_FAILED)
    
    def _show_error_toast(self, message):
        # Legacy method - now uses advanced toast manager
        self.toast_manager.show_error(message)
    
    
    def run(self):
        self.root.mainloop()