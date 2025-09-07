"""
Advanced Toast Notification Manager
Implements INT-001 enhanced toast features with stacking and hover pause
"""

import tkinter as tk
from typing import List, Optional
import threading
from datetime import datetime
from resources import Messages


class ToastNotification:
    """Individual toast notification with enhanced features"""
    
    def __init__(self, parent_window, message: str, toast_type: str = "info", duration: int = 3000):
        self.parent_window = parent_window
        self.message = message
        self.toast_type = toast_type
        self.duration = duration
        self.window: Optional[tk.Toplevel] = None
        self.dismiss_timer: Optional[str] = None
        self.is_hovered = False
        
        # Toast colors based on type
        self.colors = {
            "info": {"bg": "#3B82F6", "fg": "#FFFFFF", "icon": "ℹ️"},
            "success": {"bg": "#10B981", "fg": "#FFFFFF", "icon": "✅"},
            "warning": {"bg": "#F59E0B", "fg": "#FFFFFF", "icon": "⚠️"},
            "error": {"bg": "#EF4444", "fg": "#FFFFFF", "icon": "❌"}
        }
    
    def show(self, position_y: int):
        """Display toast at specified Y position"""
        if not self.parent_window.winfo_exists():
            return
        
        self.window = tk.Toplevel(self.parent_window)
        self.window.overrideredirect(True)
        self.window.attributes('-topmost', True)
        
        # Configure toast appearance
        color_config = self.colors.get(self.toast_type, self.colors["info"])
        self.window.configure(bg=color_config["bg"])
        
        # Create main frame with rounded appearance
        main_frame = tk.Frame(self.window, bg=color_config["bg"], padx=16, pady=12)
        main_frame.pack(fill="both", expand=True)
        
        # Icon and message layout
        content_frame = tk.Frame(main_frame, bg=color_config["bg"])
        content_frame.pack(fill="x")
        
        # Icon
        icon_label = tk.Label(content_frame, text=color_config["icon"], 
                             bg=color_config["bg"], fg=color_config["fg"],
                             font=("Segoe UI Variable", 14))
        icon_label.pack(side="left", padx=(0, 8))
        
        # Message
        msg_label = tk.Label(content_frame, text=self.message,
                           bg=color_config["bg"], fg=color_config["fg"],
                           font=("Segoe UI Variable", 14), wraplength=250,
                           justify="left")
        msg_label.pack(side="left", fill="x", expand=True)
        
        # Close button (for manual close enhancement)
        close_button = tk.Label(content_frame, text="×",
                               bg=color_config["bg"], fg=color_config["fg"],
                               font=("Segoe UI Variable", 16, "bold"),
                               cursor="hand2", padx=8)
        close_button.pack(side="right")
        close_button.bind("<Button-1>", lambda e: self.dismiss())
        
        # Position toast
        self.window.update_idletasks()
        width = self.window.winfo_reqwidth()
        height = self.window.winfo_reqheight()
        
        screen_width = self.parent_window.winfo_screenwidth()
        x = screen_width - width - 20  # 20px from right edge
        y = position_y
        
        self.window.geometry(f"{width}x{height}+{x}+{y}")
        
        # Hover pause functionality
        self._bind_hover_events()
        
        # Auto-dismiss timer
        self._start_dismiss_timer()
        
        # Slide-in animation
        self._animate_slide_in(screen_width, x)
        
        pass
    
    def _bind_hover_events(self):
        """Bind hover events to pause/resume auto-dismiss"""
        def on_enter(event):
            self.is_hovered = True
            self._cancel_dismiss_timer()
        
        def on_leave(event):
            self.is_hovered = False
            self._start_dismiss_timer()
        
        # Bind to all widgets in toast
        self._bind_recursive(self.window, on_enter, on_leave)
    
    def _bind_recursive(self, widget, on_enter, on_leave):
        """Recursively bind hover events to all widgets"""
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
        
        for child in widget.winfo_children():
            self._bind_recursive(child, on_enter, on_leave)
    
    def _start_dismiss_timer(self):
        """Start the auto-dismiss timer"""
        if self.window and self.window.winfo_exists():
            self.dismiss_timer = self.window.after(self.duration, self.dismiss)
    
    def _cancel_dismiss_timer(self):
        """Cancel the auto-dismiss timer"""
        if self.dismiss_timer and self.window and self.window.winfo_exists():
            self.window.after_cancel(self.dismiss_timer)
            self.dismiss_timer = None
    
    def _animate_slide_in(self, start_x: int, end_x: int):
        """Animate toast sliding in from right"""
        if not self.window or not self.window.winfo_exists():
            return
        
        steps = 10
        step_size = (start_x - end_x) // steps
        current_x = start_x
        
        def slide_step():
            nonlocal current_x
            if not self.window or not self.window.winfo_exists():
                return
            
            current_x -= step_size
            if current_x <= end_x:
                current_x = end_x
            
            height = self.window.winfo_height()
            y = int(self.window.geometry().split('+')[2])
            self.window.geometry(f"+{current_x}+{y}")
            
            if current_x > end_x:
                self.window.after(20, slide_step)
        
        slide_step()
    
    def dismiss(self):
        """Dismiss the toast notification"""
        if self.window and self.window.winfo_exists():
            self._cancel_dismiss_timer()
            
            # Slide-out animation
            self._animate_slide_out()
        
        pass
    
    def _animate_slide_out(self):
        """Animate toast sliding out to right"""
        if not self.window or not self.window.winfo_exists():
            return
        
        start_x = self.window.winfo_x()
        screen_width = self.parent_window.winfo_screenwidth()
        steps = 8
        step_size = (screen_width - start_x) // steps
        current_x = start_x
        
        def slide_step():
            nonlocal current_x
            if not self.window or not self.window.winfo_exists():
                return
            
            current_x += step_size
            height = self.window.winfo_height()
            y = int(self.window.geometry().split('+')[2])
            self.window.geometry(f"+{current_x}+{y}")
            
            if current_x < screen_width:
                self.window.after(15, slide_step)
            else:
                self.window.destroy()
        
        slide_step()


class ToastManager:
    """
    Advanced Toast Manager with stacking and duplicate merging
    Implements INT-001 enhanced features
    """
    
    def __init__(self, parent_window):
        self.parent_window = parent_window
        self.active_toasts: List[ToastNotification] = []
        self.max_toasts = 3  # Maximum visible toasts
        self.base_y = 20  # Starting Y position
        self.toast_spacing = 80  # Spacing between toasts
        self.message_counts = {}  # For duplicate merging
    
    def show_toast(self, message: str, toast_type: str = "info", duration: int = 3000):
        """Show toast with enhanced features"""
        
        # Duplicate merging enhancement
        if message in self.message_counts:
            self.message_counts[message] += 1
            merged_message = f"{message} (×{self.message_counts[message]})"
            
            # Find and update existing toast
            for toast in self.active_toasts:
                if toast.message.startswith(message):
                    # Update existing toast instead of creating new one
                    self._update_existing_toast(toast, merged_message)
                    return
        else:
            self.message_counts[message] = 1
        
        # Remove oldest toast if at maximum capacity
        if len(self.active_toasts) >= self.max_toasts:
            oldest_toast = self.active_toasts.pop(0)
            oldest_toast.dismiss()
            self._reposition_toasts()
        
        # Create new toast
        toast = ToastNotification(self.parent_window, message, toast_type, duration)
        self.active_toasts.append(toast)
        
        # Calculate position
        position_y = self.base_y + (len(self.active_toasts) - 1) * self.toast_spacing
        toast.show(position_y)
        
        # Clean up when toast is dismissed
        def cleanup_toast():
            if toast in self.active_toasts:
                self.active_toasts.remove(toast)
                self._reposition_toasts()
                
                # Clean up message count
                original_msg = message
                if original_msg in self.message_counts:
                    self.message_counts[original_msg] -= 1
                    if self.message_counts[original_msg] <= 0:
                        del self.message_counts[original_msg]
        
        # Schedule cleanup
        self.parent_window.after(duration + 1000, cleanup_toast)
        
        pass
    
    def _update_existing_toast(self, toast: ToastNotification, new_message: str):
        """Update existing toast with new message"""
        if toast.window and toast.window.winfo_exists():
            # Find message label and update it
            for widget in toast.window.winfo_children():
                for child in widget.winfo_children():
                    for grandchild in child.winfo_children():
                        if isinstance(grandchild, tk.Label) and grandchild.cget("text") != "×":
                            if not grandchild.cget("text").startswith(("ℹ️", "✅", "⚠️", "❌")):
                                grandchild.configure(text=new_message)
                                toast.message = new_message
                                
                                # Reset dismiss timer
                                toast._cancel_dismiss_timer()
                                toast._start_dismiss_timer()
                                return
    
    def _reposition_toasts(self):
        """Reposition remaining toasts after dismissal"""
        for i, toast in enumerate(self.active_toasts):
            new_y = self.base_y + i * self.toast_spacing
            if toast.window and toast.window.winfo_exists():
                current_geometry = toast.window.geometry()
                x = current_geometry.split('+')[1]
                toast.window.geometry(f"+{x}+{new_y}")
    
    def clear_all_toasts(self):
        """Clear all active toasts"""
        for toast in self.active_toasts[:]:
            toast.dismiss()
        self.active_toasts.clear()
        self.message_counts.clear()
    
    def show_info(self, message: str):
        """Show info toast"""
        self.show_toast(message, "info")
    
    def show_success(self, message: str):
        """Show success toast"""
        self.show_toast(message, "success")
    
    def show_warning(self, message: str):
        """Show warning toast"""
        self.show_toast(message, "warning")
    
    def show_error(self, message: str):
        """Show error toast"""
        self.show_toast(message, "error")


# Global toast manager instance
_toast_manager = None

def get_toast_manager(parent_window) -> ToastManager:
    """Get or create global toast manager instance"""
    global _toast_manager
    if _toast_manager is None or not parent_window.winfo_exists():
        _toast_manager = ToastManager(parent_window)
    return _toast_manager