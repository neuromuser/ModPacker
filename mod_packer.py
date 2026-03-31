import sys
from PyQt6.QtWidgets import QApplication
from gui import ModPackerUI

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    win = ModPackerUI(app)
    win.show()
    sys.exit(app.exec())