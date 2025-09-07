import tkinter as tk
from tkinter import messagebox
import threading
from validators import Validators
from styles import Colors, Fonts, WindowSizes, get_button_style, get_input_style, get_label_style
from resources import Messages


class RegisterWindow:
    def __init__(self, db, on_close_callback):
        self.db = db
        self.on_close_callback = on_close_callback
        self.root = tk.Toplevel()
        self.root.title(Messages.REGISTER_TITLE)
        self.root.configure(bg=Colors.BACKGROUND)
        
        self._setup_window()
        self._create_widgets()
        self._bind_events()
        
        self.error_labels = {}
    
    def _setup_window(self):
        self.root.geometry(f"{WindowSizes.REGISTER_WIDTH}x{WindowSizes.REGISTER_HEIGHT}")
        self.root.minsize(WindowSizes.REGISTER_MIN_WIDTH, WindowSizes.REGISTER_MIN_HEIGHT)
        
        try:
            self.root.iconbitmap("assets/University Enrollment.ico")
        except:
            pass
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - WindowSizes.REGISTER_WIDTH) // 2
        y = (screen_height - WindowSizes.REGISTER_HEIGHT) // 2
        self.root.geometry(f"{WindowSizes.REGISTER_WIDTH}x{WindowSizes.REGISTER_HEIGHT}+{x}+{y}")
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_widgets(self):
        main_frame = tk.Frame(self.root, bg=Colors.BACKGROUND)
        main_frame.pack(expand=True, fill="both", padx=50, pady=30)
        
        header_frame = tk.Frame(main_frame, bg=Colors.BACKGROUND)
        header_frame.pack(fill="x", pady=(0, 20))
        
        back_button = tk.Label(header_frame, text=Messages.REGISTER_BACK, fg=Colors.PRIMARY, bg=Colors.BACKGROUND,
                              font=(Fonts.FAMILY, Fonts.BODY_SIZE), cursor="hand2")
        back_button.pack(side="left")
        back_button.bind("<Button-1>", lambda e: self._on_close())
        
        title_label = tk.Label(main_frame, text=Messages.REGISTER_WELCOME, **get_label_style("title"))
        title_label.pack(pady=(0, 30))
        
        name_label = tk.Label(main_frame, text=Messages.REGISTER_NAME_LABEL, **get_label_style())
        name_label.pack(anchor="w", pady=(0, 5))
        
        self.name_entry = tk.Entry(main_frame, **get_input_style())
        self.name_entry.pack(fill="x", pady=(0, 5), ipady=8)
        
        self.name_error_frame = tk.Frame(main_frame, bg=Colors.BACKGROUND, height=20)
        self.name_error_frame.pack(fill="x", pady=(0, 10))
        
        email_label = tk.Label(main_frame, text=Messages.REGISTER_EMAIL_LABEL, **get_label_style())
        email_label.pack(anchor="w", pady=(0, 5))
        
        self.email_entry = tk.Entry(main_frame, **get_input_style())
        self.email_entry.pack(fill="x", pady=(0, 5), ipady=8)
        
        self.email_error_frame = tk.Frame(main_frame, bg=Colors.BACKGROUND, height=20)
        self.email_error_frame.pack(fill="x", pady=(0, 10))
        
        password_label = tk.Label(main_frame, text=Messages.REGISTER_PASSWORD_LABEL, **get_label_style())
        password_label.pack(anchor="w", pady=(0, 5))
        
        self.password_entry = tk.Entry(main_frame, show="*", **get_input_style())
        self.password_entry.pack(fill="x", pady=(0, 5), ipady=8)
        
        self.password_strength_label = tk.Label(main_frame, text="", bg=Colors.BACKGROUND)
        self.password_strength_label.pack(anchor="w", pady=(0, 5))
        
        self.password_error_frame = tk.Frame(main_frame, bg=Colors.BACKGROUND, height=20)
        self.password_error_frame.pack(fill="x", pady=(0, 10))
        
        confirm_label = tk.Label(main_frame, text=Messages.REGISTER_CONFIRM_LABEL, **get_label_style())
        confirm_label.pack(anchor="w", pady=(0, 5))
        
        self.confirm_entry = tk.Entry(main_frame, show="*", **get_input_style())
        self.confirm_entry.pack(fill="x", pady=(0, 5), ipady=8)
        
        self.confirm_error_frame = tk.Frame(main_frame, bg=Colors.BACKGROUND, height=20)
        self.confirm_error_frame.pack(fill="x", pady=(0, 20))
        
        self.register_button = tk.Button(main_frame, text=Messages.REGISTER_BUTTON, command=self._on_register, **get_button_style("primary"))
        self.register_button.pack(fill="x", pady=(10, 0))
    
    def _bind_events(self):
        self.name_entry.bind("<FocusOut>", lambda e: self._validate_name())
        self.email_entry.bind("<FocusOut>", lambda e: self._validate_email())
        self.password_entry.bind("<FocusOut>", lambda e: self._validate_password())
        self.confirm_entry.bind("<FocusOut>", lambda e: self._validate_confirm())
        
        self.name_entry.bind("<KeyRelease>", lambda e: self._clear_error("name"))
        self.email_entry.bind("<KeyRelease>", lambda e: self._clear_error("email"))
        self.password_entry.bind("<KeyRelease>", lambda e: self._update_password_strength())
        self.confirm_entry.bind("<KeyRelease>", lambda e: self._clear_error("confirm"))
        
        self.root.bind("<Return>", lambda e: self._on_register())
    
    def _validate_name(self):
        name = self.name_entry.get()
        valid, error = Validators.validate_name(name)
        
        if not valid:
            self._show_error("name", error)
        else:
            self._clear_error("name")
        
        return valid
    
    def _validate_email(self):
        email = self.email_entry.get()
        valid, error = Validators.validate_email(email)
        
        if not valid and email:
            self._show_error("email", error)
        else:
            self._clear_error("email")
        
        return valid
    
    def _validate_password(self):
        password = self.password_entry.get()
        valid, error = Validators.validate_password(password)
        
        if not valid and password:
            self._show_error("password", error)
        else:
            self._clear_error("password")
        
        self._update_password_strength()
        return valid
    
    def _validate_confirm(self):
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        valid, error = Validators.validate_confirm_password(password, confirm)
        
        if not valid and confirm:
            self._show_error("confirm", error)
        else:
            self._clear_error("confirm")
        
        return valid
    
    def _update_password_strength(self):
        password = self.password_entry.get()
        strength = Validators.get_password_strength(password)
        
        if not password:
            self.password_strength_label.configure(text="")
            return
        
        if strength == "weak":
            self.password_strength_label.configure(text=Messages.PASSWORD_STRENGTH_WEAK, fg=Colors.ERROR)
        elif strength == "medium":
            self.password_strength_label.configure(text=Messages.PASSWORD_STRENGTH_MEDIUM, fg=Colors.WARNING)
        else:
            self.password_strength_label.configure(text=Messages.PASSWORD_STRENGTH_STRONG, fg=Colors.SUCCESS)
        
        self._clear_error("password")
    
    def _show_error(self, field, error):
        self._clear_error(field)
        
        frames = {
            "name": self.name_error_frame,
            "email": self.email_error_frame,
            "password": self.password_error_frame,
            "confirm": self.confirm_error_frame
        }
        
        entries = {
            "name": self.name_entry,
            "email": self.email_entry,
            "password": self.password_entry,
            "confirm": self.confirm_entry
        }
        
        if field in frames:
            error_label = tk.Label(frames[field], text=error, **get_label_style("error"))
            error_label.pack(anchor="w")
            self.error_labels[field] = error_label
            
            if field in entries:
                entries[field].configure(highlightbackground=Colors.BORDER_ERROR, highlightcolor=Colors.BORDER_ERROR)
    
    def _clear_error(self, field):
        if field in self.error_labels:
            self.error_labels[field].destroy()
            del self.error_labels[field]
        
        entries = {
            "name": self.name_entry,
            "email": self.email_entry,
            "password": self.password_entry,
            "confirm": self.confirm_entry
        }
        
        if field in entries:
            entries[field].configure(highlightbackground=Colors.BORDER_DEFAULT, highlightcolor=Colors.BORDER_FOCUS)
    
    def _on_register(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        name_valid, name_error = Validators.validate_name(name)
        if not name_valid:
            self._show_error("name", name_error)
            return
        
        email_valid, email_error = Validators.validate_email(email)
        if not email_valid:
            self._show_error("email", email_error)
            return
        
        password_valid, password_error = Validators.validate_password(password)
        if not password_valid:
            self._show_error("password", password_error)
            return
        
        confirm_valid, confirm_error = Validators.validate_confirm_password(password, confirm)
        if not confirm_valid:
            self._show_error("confirm", confirm_error)
            return
        
        self.register_button.configure(state="disabled", text=Messages.REGISTER_REGISTERING)
        
        def do_register():
            success, message, student_id = self.db.register_student(name, email, password)
            self.root.after(0, lambda: self._handle_register_result(success, message))
        
        threading.Thread(target=do_register, daemon=True).start()
    
    def _handle_register_result(self, success, message):
        self.register_button.configure(state="normal", text=Messages.REGISTER_BUTTON)
        
        if success:
            messagebox.showinfo("Success", message)
            self._on_close()
        else:
            if Messages.REGISTER_EMAIL_EXISTS in message:
                self._show_error("email", message)
            else:
                messagebox.showerror("Error", message)
    
    def _on_close(self):
        self.root.destroy()
        if self.on_close_callback:
            self.on_close_callback()
