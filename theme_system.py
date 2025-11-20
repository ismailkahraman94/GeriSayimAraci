from kivy.utils import get_color_from_hex

class ThemeManager:
    def __init__(self):
        self.current_theme = "dark"
        self.themes = {
            "dark": {
                "bg": get_color_from_hex("#121212"),
                "surface": get_color_from_hex("#1E1E1E"),
                "surface_light": get_color_from_hex("#2D2D2D"),
                "primary": get_color_from_hex("#FF5252"),  # Red for Pomodoro
                "secondary": get_color_from_hex("#69F0AE"), # Green for Break
                "text": get_color_from_hex("#FFFFFF"),
                "text_secondary": get_color_from_hex("#B0B0B0"),
                "accent": get_color_from_hex("#448AFF"), # Blue
                "input_bg": get_color_from_hex("#2C2C2C"),
                "success": get_color_from_hex("#00C853"),
                "warning": get_color_from_hex("#FFD600"),
                "error": get_color_from_hex("#D50000"),
                "border": get_color_from_hex("#333333"),
            },
            "light": {
                "bg": get_color_from_hex("#F5F5F5"),
                "surface": get_color_from_hex("#FFFFFF"),
                "surface_light": get_color_from_hex("#F0F0F0"),
                "primary": get_color_from_hex("#D32F2F"),
                "secondary": get_color_from_hex("#388E3C"),
                "text": get_color_from_hex("#212121"),
                "text_secondary": get_color_from_hex("#757575"),
                "accent": get_color_from_hex("#2962FF"),
                "input_bg": get_color_from_hex("#EEEEEE"),
                "success": get_color_from_hex("#00C853"),
                "warning": get_color_from_hex("#FFD600"),
                "error": get_color_from_hex("#D50000"),
                "border": get_color_from_hex("#E0E0E0"),
            }
        }

    def get_colors(self):
        return self.themes[self.current_theme]

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        return self.current_theme
