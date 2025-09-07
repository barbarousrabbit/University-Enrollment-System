import json
import os
import random
import string
from dataclasses import dataclass, field, asdict
from typing import List, Optional
from pathlib import Path
from typing import Tuple
try:
    # Use dedicated password utils to avoid hard dependency on bcrypt
    from password_utils import hash_password as _hash_password_util, verify_password as _verify_password_util  # type: ignore
except Exception:
    # Fallback in worst case: define local no-op that raises clear error on use
    def _hash_password_util(password: str) -> str:  # type: ignore
        raise RuntimeError("Password hashing utilities unavailable. Ensure 'password_utils.py' exists.")

    def _verify_password_util(password: str, password_hash: str) -> bool:  # type: ignore
        raise RuntimeError("Password hashing utilities unavailable. Ensure 'password_utils.py' exists.")
from datetime import datetime
from resources import Messages


@dataclass
class Subject:
    id: int
    mark: int
    grade: str
    
    def __post_init__(self):
        if not (1 <= self.id <= 999):
            raise ValueError("Subject ID must be between 1 and 999")
        if not (25 <= self.mark <= 100):
            raise ValueError("Mark must be between 25 and 100")
        self.grade = self.calculate_grade()
    
    def calculate_grade(self) -> str:
        if self.mark < 50:
            return "Z"
        elif self.mark < 65:
            return "P"
        elif self.mark < 75:
            return "C"
        elif self.mark < 85:
            return "D"
        else:
            return "HD"
    
    def to_dict(self):
        return {
            "id": self.id,
            "mark": self.mark,
            "grade": self.grade
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            mark=data["mark"],
            grade=data["grade"]
        )


@dataclass
class Student:
    id: str
    name: str
    email: str
    password_hash: str
    subjects: List[Subject] = field(default_factory=list)
    
    def __post_init__(self):
        if len(self.id) != 6 or not self.id.isdigit():
            raise ValueError("Student ID must be exactly 6 digits")
        if len(self.subjects) > 4:
            raise ValueError("Maximum 4 subjects allowed")
    
    def can_enroll(self) -> bool:
        return len(self.subjects) < 4
    
    def get_average_mark(self) -> float:
        if not self.subjects:
            return 0.0
        return sum(s.mark for s in self.subjects) / len(self.subjects)
    
    def get_highest_mark(self) -> int:
        if not self.subjects:
            return 0
        return max(s.mark for s in self.subjects)
    
    def add_subject(self, subject: Subject) -> bool:
        if not self.can_enroll():
            return False
        if any(s.id == subject.id for s in self.subjects):
            return False
        self.subjects.append(subject)
        return True
    
    def remove_subject(self, subject_id: int) -> bool:
        for i, subject in enumerate(self.subjects):
            if subject.id == subject_id:
                self.subjects.pop(i)
                return True
        return False
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "password": self.password_hash,
            "subjects": [s.to_dict() for s in self.subjects]
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            name=data["name"],
            email=data["email"],
            password_hash=data["password"],
            subjects=[Subject.from_dict(s) for s in data.get("subjects", [])]
        )


class StudentDatabase:
    def __init__(self):
        self.app_data_dir = Path(os.environ.get('APPDATA', '')) / 'StudentEnrollmentSystem'
        self.data_file = self.app_data_dir / 'students.data'
        self.config_file = self.app_data_dir / 'config.json'
        self.logs_dir = self.app_data_dir / 'logs'
        self.students: List[Student] = []
        self._ensure_directories()
        self.load_data()
    
    def _ensure_directories(self):
        self.app_data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
    
    def load_data(self):
        # Ensure data_file is Path object
        from pathlib import Path
        data_file = Path(self.data_file) if isinstance(self.data_file, str) else self.data_file
        
        if data_file.exists():
            try:
                with open(data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data.get('version') == '1.0':
                        self.students = [Student.from_dict(s) for s in data.get('students', [])]
            except Exception as e:
                self.students = []
        else:
            self.save_data()
    
    def save_data(self):
        data = {
            'version': '1.0',
            'students': [s.to_dict() for s in self.students]
        }
        
        # Ensure data_file is Path object
        from pathlib import Path
        data_file = Path(self.data_file) if isinstance(self.data_file, str) else self.data_file
        temp_file = data_file.with_suffix('.tmp')
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            temp_file.replace(data_file)
            self.create_backup()
        except Exception as e:
            if temp_file.exists():
                temp_file.unlink()
            raise
    
    def create_backup(self):
        # Ensure data_file is Path object
        from pathlib import Path
        data_file = Path(self.data_file) if isinstance(self.data_file, str) else self.data_file
        
        if not data_file.exists():
            return
        
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        backup_file = data_file.parent / f"students.data.{timestamp}.bak"
        
        try:
            with open(data_file, 'rb') as src:
                with open(backup_file, 'wb') as dst:
                    dst.write(src.read())
            
            backups = sorted(data_file.parent.glob('students.data.*.bak'))
            while len(backups) > 5:
                backups[0].unlink()
                backups.pop(0)
        except Exception as e:
            pass
    
    def generate_student_id(self) -> str:
        while True:
            new_id_num = random.randint(1, 999999)
            new_id = str(new_id_num).zfill(6)
            if not any(s.id == new_id for s in self.students):
                return new_id
    
    def hash_password(self, password: str) -> str:
        return _hash_password_util(password)
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        return _verify_password_util(password, password_hash)
    
    def register_student(self, name: str, email: str, password: str) -> tuple[bool, str, Optional[str]]:
        email = email.strip().lower()
        
        if self.get_student_by_email(email):
            return False, Messages.REGISTER_EMAIL_EXISTS, None
        
        student_id = self.generate_student_id()
        password_hash = self.hash_password(password)
        
        try:
            student = Student(
                id=student_id,
                name=name,
                email=email,
                password_hash=password_hash
            )
            self.students.append(student)
            self.save_data()
            return True, Messages.REGISTER_SUCCESS.format(student_id), student_id
        except Exception as e:
            return False, Messages.REGISTER_FAILED, None
    
    def login(self, email: str, password: str) -> Optional[Student]:
        email = email.strip().lower()
        student = self.get_student_by_email(email)
        
        if student and self.verify_password(password, student.password_hash):
            return student
        
        return None
    
    def get_student_by_email(self, email: str) -> Optional[Student]:
        email = email.lower()
        for student in self.students:
            if student.email.lower() == email:
                return student
        return None
    
    def get_student_by_id(self, student_id: str) -> Optional[Student]:
        for student in self.students:
            if student.id == student_id:
                return student
        return None
    
    def update_password(self, student: Student, new_password: str) -> bool:
        try:
            student.password_hash = self.hash_password(new_password)
            self.save_data()
            return True
        except Exception as e:
            return False
    
    def delete_students(self, student_ids: List[str]) -> bool:
        try:
            self.students = [s for s in self.students if s.id not in student_ids]
            self.save_data()
            return True
        except Exception as e:
            return False
    
    def clear_all_data(self) -> bool:
        try:
            self.students = []
            self.save_data()
            return True
        except Exception as e:
            return False
    
    def search_students(self, query: str) -> List[Student]:
        query = query.strip().lower()
        if not query:
            return self.students
        
        results = []
        for student in self.students:
            if (query in student.id.lower() or
                query in student.name.lower() or
                query in student.email.lower()):
                results.append(student)
        return results
    
    def filter_by_grade(self, grade_filter: str) -> List[Student]:
        if grade_filter == "ALL":
            return self.students
        elif grade_filter == "PASS":
            return [s for s in self.students if any(sub.grade in ["P", "C", "D", "HD"] for sub in s.subjects)]
        elif grade_filter == "FAIL":
            return [s for s in self.students if any(sub.grade == "Z" for sub in s.subjects)]
        return self.students
    
