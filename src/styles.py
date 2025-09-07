class Colors:
    PRIMARY = "#667EEA"
    PRIMARY_GRADIENT_END = "#764BA2"
    BACKGROUND = "#FFFFFF"
    CARD_BACKGROUND = "#FAFAFA"
    TEXT_PRIMARY = "#1A1A1A"
    TEXT_SECONDARY = "#6B7280"
    TEXT_DISABLED = "#9CA3AF"
    SUCCESS = "#10B981"
    ERROR = "#EF4444"
    WARNING = "#F59E0B"
    INFO = "#3B82F6"
    BORDER_DEFAULT = "#E5E7EB"
    BORDER_FOCUS = "#667EEA"
    BORDER_ERROR = "#EF4444"
    INPUT_PLACEHOLDER = "#9CA3AF"
    TABLE_HEADER_BG = "#F9FAFB"
    TABLE_ROW_HOVER = "#F9FAFB"
    TABLE_ROW_SELECTED = "#EFF6FF"
    TABLE_DIVIDER = "#F3F4F6"
    BUTTON_SECONDARY_BG = "#F3F4F6"
    BUTTON_SECONDARY_TEXT = "#374151"
    BUTTON_DANGER = "#EF4444"
    INPUT_ERROR_BG = "#FEF2F2"
    SHADOW = "rgba(0,0,0,0.08)"


class Fonts:
    FAMILY = "Segoe UI Variable"
    FALLBACK = "Segoe UI"
    
    TITLE_SIZE = 24
    TITLE_WEIGHT = "bold"
    
    SUBTITLE_SIZE = 16
    SUBTITLE_WEIGHT = "normal"
    
    BODY_SIZE = 14
    BODY_WEIGHT = "normal"
    
    SMALL_SIZE = 12
    SMALL_WEIGHT = "normal"
    
    BUTTON_SIZE = 14
    BUTTON_WEIGHT = "normal"


class Dimensions:
    BORDER_RADIUS = 12
    INPUT_HEIGHT = 40
    BUTTON_HEIGHT = 40
    SMALL_BUTTON_HEIGHT = 28
    TABLE_ROW_HEIGHT = 48
    TABLE_HEADER_HEIGHT = 48
    
    SPACING_XS = 8
    SPACING_SM = 16
    SPACING_MD = 24
    SPACING_LG = 32
    
    INPUT_PADDING_X = 12
    INPUT_PADDING_Y = 0
    
    BORDER_WIDTH_DEFAULT = 1
    BORDER_WIDTH_FOCUS = 2
    BORDER_WIDTH_ERROR = 2
    
    MIN_WINDOW_WIDTH = 400
    MIN_WINDOW_HEIGHT = 500


class WindowSizes:
    LOGIN_WIDTH = 500
    LOGIN_HEIGHT = 700  # Increased to accommodate example account note
    LOGIN_MIN_WIDTH = 450
    LOGIN_MIN_HEIGHT = 650  # Increased minimum height as well
    
    REGISTER_WIDTH = 450
    REGISTER_HEIGHT = 650
    REGISTER_MIN_WIDTH = 400
    REGISTER_MIN_HEIGHT = 600
    
    STUDENT_PANEL_WIDTH = 900
    STUDENT_PANEL_HEIGHT = 650
    STUDENT_PANEL_MIN_WIDTH = 800
    STUDENT_PANEL_MIN_HEIGHT = 600
    
    ADMIN_PANEL_WIDTH = 1100
    ADMIN_PANEL_HEIGHT = 700
    ADMIN_PANEL_MIN_WIDTH = 1000
    ADMIN_PANEL_MIN_HEIGHT = 650


def get_button_style(button_type="primary"):
    if button_type == "primary":
        return {
            "bg": Colors.PRIMARY,
            "fg": Colors.BACKGROUND,
            "font": (Fonts.FAMILY, Fonts.BUTTON_SIZE, Fonts.BUTTON_WEIGHT),
            "relief": "flat",
            "cursor": "hand2",
            "activebackground": Colors.PRIMARY_GRADIENT_END,
            "activeforeground": Colors.BACKGROUND,
            "bd": 0,
            "pady": 10
        }
    elif button_type == "secondary":
        return {
            "bg": Colors.BUTTON_SECONDARY_BG,
            "fg": Colors.BUTTON_SECONDARY_TEXT,
            "font": (Fonts.FAMILY, Fonts.BUTTON_SIZE, Fonts.BUTTON_WEIGHT),
            "relief": "solid",
            "cursor": "hand2",
            "activebackground": Colors.BORDER_DEFAULT,
            "activeforeground": Colors.BUTTON_SECONDARY_TEXT,
            "bd": 1,
            "pady": 10
        }
    elif button_type == "danger":
        return {
            "bg": Colors.BUTTON_DANGER,
            "fg": Colors.BACKGROUND,
            "font": (Fonts.FAMILY, Fonts.BUTTON_SIZE, Fonts.BUTTON_WEIGHT),
            "relief": "flat",
            "cursor": "hand2",
            "activebackground": "#DC2626",
            "activeforeground": Colors.BACKGROUND,
            "bd": 0,
            "pady": 10
        }
    return {}


def get_input_style():
    return {
        "font": (Fonts.FAMILY, Fonts.BODY_SIZE, Fonts.BODY_WEIGHT),
        "bg": Colors.BACKGROUND,
        "fg": Colors.TEXT_PRIMARY,
        "insertbackground": Colors.TEXT_PRIMARY,
        "relief": "solid",
        "bd": Dimensions.BORDER_WIDTH_DEFAULT,
        "highlightthickness": 2,
        "highlightcolor": Colors.BORDER_FOCUS,
        "highlightbackground": Colors.BORDER_DEFAULT
    }


def get_label_style(style_type="normal"):
    if style_type == "title":
        return {
            "font": (Fonts.FAMILY, Fonts.TITLE_SIZE, Fonts.TITLE_WEIGHT),
            "bg": Colors.BACKGROUND,
            "fg": Colors.TEXT_PRIMARY
        }
    elif style_type == "subtitle":
        return {
            "font": (Fonts.FAMILY, Fonts.SUBTITLE_SIZE, Fonts.SUBTITLE_WEIGHT),
            "bg": Colors.BACKGROUND,
            "fg": Colors.TEXT_PRIMARY
        }
    elif style_type == "error":
        return {
            "font": (Fonts.FAMILY, Fonts.SMALL_SIZE, Fonts.SMALL_WEIGHT),
            "bg": Colors.BACKGROUND,
            "fg": Colors.ERROR
        }
    elif style_type == "success":
        return {
            "font": (Fonts.FAMILY, Fonts.BODY_SIZE, Fonts.BODY_WEIGHT),
            "bg": Colors.BACKGROUND,
            "fg": Colors.SUCCESS
        }
    else:
        return {
            "font": (Fonts.FAMILY, Fonts.BODY_SIZE, Fonts.BODY_WEIGHT),
            "bg": Colors.BACKGROUND,
            "fg": Colors.TEXT_PRIMARY
        }