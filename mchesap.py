from PySide6.QtGui import QFont, QFontDatabase, QIcon, QPalette, QBrush, QImage, QPainter, QColor
import os
import ctypes

# Set decimal precision
getcontext().prec = 28

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class McButton(QPushButton):
    def __init__(self, text, parent=None, is_action=False):
        super().__init__(text, parent)
        self.is_action = is_action
        self.setFixedSize(60, 60)
        self.update_style()

    def update_style(self):
        # Minecraft button style: Multi-layered sharp edges for 3D effect
        # Base: #8b8b8b
        # Top-Left highlight: #ffffff
        # Bottom-Right shadow: #404040
        # Darker border: #000000
        
        bg_color = "#4a4a4a" if self.is_action else "#8b8b8b"
        hover_color = "#5a5a5a" if self.is_action else "#a0a0a0"
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: 4px solid black;
                border-top-color: #ffffff;
                border-left-color: #ffffff;
                border-bottom-color: #404040;
                border-right-color: #404040;
                font-size: 18px;
                font-weight: bold;
                outline: none;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                border-top-color: #404040;
                border-left-color: #404040;
                border-bottom-color: #ffffff;
                border-right-color: #ffffff;
                padding-top: 4px;
                padding-left: 4px;
            }}
        """)

class McHesap(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("McHesap")
        self.setFixedSize(360, 560)
        
        self.first_operand = None
        self.pending_operation = None
        self.new_number = True
        
        self.init_ui()
        self.set_default_background()
        self.set_window_icon()

    def set_window_icon(self):
        icon_path = resource_path("mchesapicon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Title
        title_label = QLabel("McHESAP")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                color: #f0f0f0;
                font-size: 32px;
                font-weight: bold;
                letter-spacing: 4px;
                qproperty-alignment: 'AlignCenter';
                text-shadow: 4px 4px #404040;
            }
        """)
        # Note: Qt doesn't support text-shadow in QSS directly like CSS.
        # We can implement it via QGraphicsDropShadowEffect.
        from PySide6.QtWidgets import QGraphicsDropShadowEffect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(0)
        shadow.setOffset(4, 4)
        shadow.setColor(QColor("#373737"))
        title_label.setGraphicsEffect(shadow)
        
        main_layout.addWidget(title_label)

        # Display area container
        display_frame = QFrame()
        display_frame.setStyleSheet("""
            QFrame {
                background-color: #000000;
                border: 4px solid #555555;
            }
        """)
        display_layout = QVBoxLayout(display_frame)
        display_layout.setContentsMargins(5, 5, 5, 5)

        self.display = QLineEdit("0")
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignRight)
        self.display.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                color: #e0e0e0;
                border: none;
                font-size: 32px;
                selection-background-color: #555555;
            }
        """)
        display_layout.addWidget(self.display)
        main_layout.addWidget(display_frame)

        # Buttons grid
        grid = QGridLayout()
        grid.setSpacing(10)
        
        buttons = [
            ('AC', 0, 0, True), ('C', 0, 1, True), ('/', 0, 2, True), ('*', 0, 3, True),
            ('7', 1, 0, False), ('8', 1, 1, False), ('9', 1, 2, False), ('-', 1, 3, True),
            ('4', 2, 0, False), ('5', 2, 1, False), ('6', 2, 2, False), ('+', 2, 3, True),
            ('1', 3, 0, False), ('2', 3, 1, False), ('3', 3, 2, False), ('=', 3, 3, True),
            ('0', 4, 0, False), ('.', 4, 1, False), ('BG', 4, 2, True)
        ]

        for text, r, c, is_act in buttons:
            btn = McButton(text, is_action=is_act)
            if text == '=':
                grid.addWidget(btn, r, c, 2, 1)
                btn.setFixedHeight(130)
            elif text == '0':
                grid.addWidget(btn, r, c, 1, 1)
            else:
                grid.addWidget(btn, r, c)
            
            if text == 'BG':
                btn.clicked.connect(self.change_background)
            elif text == 'C':
                btn.clicked.connect(self.clear_entry)
            elif text == 'AC':
                btn.clicked.connect(self.clear_all)
            elif text == '=':
                btn.clicked.connect(self.calculate)
            elif text in '+-*/':
                btn.clicked.connect(lambda checked, t=text: self.operation_clicked(t))
            else:
                btn.clicked.connect(lambda checked, t=text: self.number_clicked(t))

        main_layout.addLayout(grid)
        self.setLayout(main_layout)

    def set_default_background(self):
        # Create a Minecraft grass/dirt block pattern
        bg = QImage(128, 128, QImage.Format_RGB32)
        painter = QPainter(bg)
        
        # Colors
        dirt_color = QColor("#866043")
        dark_dirt = QColor("#604431")
        light_dirt = QColor("#a67954")
        grass_color = QColor("#5ba339")
        dark_grass = QColor("#4a852e")
        light_grass = QColor("#76c44a")
        
        # Draw Dirt
        painter.fillRect(0, 0, 128, 128, dirt_color)
        
        import random
        random.seed(42)
        for _ in range(200):
            x = (random.randint(0, 31) * 4) % 128
            y = (random.randint(0, 31) * 4) % 128
            c = random.choice([dark_dirt, light_dirt])
            painter.fillRect(x, y, 4, 4, c)
            
        # Draw Grass Top (only for the very top or as a tile)
        # We'll make it a tile that has grass on top 8 pixels
        painter.fillRect(0, 0, 128, 16, grass_color)
        # Grass noise
        for _ in range(100):
            x = (random.randint(0, 31) * 4) % 128
            y = (random.randint(0, 3) * 4) % 16
            c = random.choice([dark_grass, light_grass])
            painter.fillRect(x, y, 4, 4, c)
            
        painter.end()
        
        palette = self.palette()
        brush = QBrush(bg)
        palette.setBrush(QPalette.Window, brush)
        self.setPalette(palette)
        self.setAutoFillBackground(True)

    def change_background(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Arka Plan Seç", "", "Resim Dosyaları (*.png *.jpg *.jpeg *.bmp)")
        if file_path:
            img = QImage(file_path)
            if not img.isNull():
                palette = self.palette()
                palette.setBrush(QPalette.Window, QBrush(img.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)))
                self.setPalette(palette)

    def number_clicked(self, digit):
        if self.new_number:
            self.display.setText("")
            self.new_number = False
        
        current = self.display.text()
        if digit == '.' and '.' in current:
            return
            
        if current == "0" and digit != ".":
            self.display.setText(digit)
        else:
            self.display.setText(current + digit)

    def operation_clicked(self, op):
        try:
            val = Decimal(self.display.text())
            if self.first_operand is not None and not self.new_number:
                self.calculate()
                self.first_operand = Decimal(self.display.text())
            else:
                self.first_operand = val
                
            self.pending_operation = op
            self.new_number = True
        except Exception:
            self.display.setText("Error")

    def calculate(self):
        if self.pending_operation is None or self.first_operand is None:
            return

        try:
            second_operand = Decimal(self.display.text())
            result = 0
            
            if self.pending_operation == '+':
                result = self.first_operand + second_operand
            elif self.pending_operation == '-':
                result = self.first_operand - second_operand
            elif self.pending_operation == '*':
                result = self.first_operand * second_operand
            elif self.pending_operation == '/':
                if second_operand == 0:
                    self.display.setText("Infinity")
                    self.clear_all_internal()
                    return
                result = self.first_operand / second_operand

            # Remove trailing zeros for display
            # Convert to float for simpler scientific notation or use normalize
            res_str = format(result.normalize(), 'f')
            if '.' in res_str:
                res_str = res_str.rstrip('0').rstrip('.')
            if len(res_str) > 15:
                res_str = format(result, 'g')
                
            self.display.setText(res_str)
            self.first_operand = result
            self.pending_operation = None
            self.new_number = True
        except Exception:
            self.display.setText("Error")
            self.clear_all_internal()

    def clear_entry(self):
        self.display.setText("0")
        self.new_number = True

    def clear_all(self):
        self.clear_entry()
        self.clear_all_internal()

    def clear_all_internal(self):
        self.first_operand = None
        self.pending_operation = None
        self.new_number = True

if __name__ == "__main__":
    # Taskbar icon fix for Windows
    try:
        myappid = 'com.mchesap.calculator.1.0'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except Exception:
        pass

    app = QApplication(sys.argv)
    
    # Load Minecraft font
    font_path = resource_path("Minecraft.ttf")
    font_id = QFontDatabase.addApplicationFont(font_path)
    if font_id != -1:
        minecraft_font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
        # Set as default font for the app
        app.setFont(QFont(minecraft_font_family, 12))
        
        # Update specific styles to use the new font
        custom_qss = f"""
            * {{
                font-family: '{minecraft_font_family}';
            }}
            QLabel {{
                font-size: 32px;
            }}
            QLineEdit {{
                font-size: 32px;
            }}
            QPushButton {{
                font-size: 18px;
            }}
        """
        app.setStyleSheet(custom_qss)
    
    window = McHesap()
    window.show()
    sys.exit(app.exec())
