# University Enrollment System

## System Overview
A Python-based university course enrollment management system with CLI and GUI applications, featuring Fluent Design style interface, supporting student enrollment management and administrator system management functions.

## System Requirements
- Operating System: Windows 10 (1903+) / Windows 11
- Python Version: 3.8+
- Memory: Minimum 2GB RAM, Recommended 4GB RAM
- Resolution: Recommended 1920×1080

## Installation Steps

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the program:

### CLI Application (Student/Administrator Dual System)
```bash
# Interactive mode
python CLIUniApp.py

# Administrator mode
python CLIUniApp.py --admin

# Command line registration
python CLIUniApp.py register "Name" "email@university.com" "Password123"
```

### GUI Application (Registered Students Only)
```bash
python GUIUniApp.py
```

## Dual Entry System Description

### CLIUniApp (Command Line Main Application)
- **Student Features**: Registration, Login, Course Enrollment, Course Withdrawal, Password Change
- **Administrator Features**: View Students, Search and Filter, Delete Students, Clear Data
- **Command Line Registration**: `CLIUniApp register <name> <email> <password>`
- **Administrator Entry**: `CLIUniApp --admin`

### GUIUniApp (Graphical Interface Application)
- **For registered students only**
- **No registration function** (Register through CLIUniApp)
- **No administrator interface** (Administrators use CLIUniApp)
- **Fluent Design style interface**

## Email Validation Rules
- Domain must be @university.com
- Supported formats: `name@university.com` or `name.surname@university.com`
- Case insensitive

## Password Rules
- Must start with an uppercase letter
- Must contain at least 5 letters
- Must contain at least 3 digits
- Example: Admin12345

## Student ID Generation
- Range: 1-999999
- Format: 6-digit string (zero-padded on the left)
- Example: 2340 → "002340"

## Grading System
- HD (High Distinction): ≥85 points
- D (Distinction): 75-84 points
- C (Credit): 65-74 points
- P (Pass): 50-64 points
- Z (Fail): <50 points

## Data Storage
- Data file location: %APPDATA%/StudentEnrollmentSystem/students.data
- Data format: JSON
- Automatic backup: Keep last 5 backups
- CLI and GUI share the same data file

## Default Administrator Account
- Email: admin.user@university.com
- Password: Admin12345

## Usage Examples

### 1. Register New Student (CLI)
```bash
python CLIUniApp.py register "John Smith" "john.smith@university.com" "Student123"
```

### 2. Student Login (GUI)
```bash
python GUIUniApp.py
# Use registered account to login
```

### 3. Administrator Operations (CLI)
```bash
python CLIUniApp.py --admin
# Login with admin.user@university.com
```

## Technology Stack
- Python 3.8+
- Tkinter (GUI Framework)
- bcrypt (Password Encryption)
- openpyxl (Excel Export)

## Testing
Run system tests:
```bash
python test_system.py
```

## Important Notes
- Registration is only available through CLIUniApp
- GUI application is for registered students only
- Administrator functions are only available in CLIUniApp
- Passwords are encrypted using bcrypt
- All dangerous operations require confirmation
- Supports automatic data backup and recovery