import re
from typing import Tuple, Optional
from resources import Messages


class Validators:
    EMAIL_PATTERN = r'^[^@\s]+@university\.com$'
    PASSWORD_PATTERN = r'^[A-Z][a-zA-Z]{4,}[0-9]{3,}$'

    @staticmethod
    def validate_email(email: str) -> Tuple[bool, Optional[str]]:
        if not email:
            return False, Messages.VALIDATION_EMPTY_EMAIL

        email = email.strip()

        if not email.lower().endswith('@university.com'):
            return False, Messages.VALIDATION_INVALID_EMAIL_DOMAIN

        if not re.match(Validators.EMAIL_PATTERN, email, re.IGNORECASE):
            return False, Messages.VALIDATION_INVALID_EMAIL_FORMAT

        return True, None

    @staticmethod
    def validate_password(password: str) -> Tuple[bool, Optional[str]]:
        if not password:
            return False, Messages.VALIDATION_EMPTY_PASSWORD

        if not re.match(Validators.PASSWORD_PATTERN, password):
            return False, Messages.VALIDATION_INVALID_PASSWORD

        return True, None

    @staticmethod
    def get_password_strength(password: str) -> str:
        if not password:
            return "weak"

        if not re.match(Validators.PASSWORD_PATTERN, password):
            return "weak"

        if len(password) < 10:
            return "medium"

        return "strong"

    @staticmethod
    def validate_confirm_password(password: str, confirm_password: str) -> Tuple[bool, Optional[str]]:
        if not confirm_password:
            return False, Messages.VALIDATION_CONFIRM_PASSWORD_EMPTY

        if password != confirm_password:
            return False, Messages.VALIDATION_PASSWORD_MISMATCH

        return True, None

    @staticmethod
    def validate_name(name: str) -> Tuple[bool, Optional[str]]:
        if not name or not name.strip():
            return False, Messages.VALIDATION_EMPTY_NAME

        if len(name.strip()) < 2:
            return False, Messages.VALIDATION_SHORT_NAME

        return True, None

