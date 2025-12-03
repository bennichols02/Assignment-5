from blogging.exception.duplicate_login_exception import DuplicateLoginException
from blogging.exception.invalid_login_exception import InvalidLoginException
from blogging.exception.invalid_logout_exception import InvalidLogoutException
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QWidget,
)


class LoginView(QWidget):
    """
    Login/logout UI. Emits callbacks on successful login or logout.
    """

    def __init__(self, controller, on_logged_in, on_logged_out=None):
        super().__init__()
        self.controller = controller
        self.on_logged_in = on_logged_in
        self.on_logged_out = on_logged_out

        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.status_label = QLabel("Please log in to continue.")

        self.logout_button = QPushButton("Quit")
        self.logout_button.setEnabled(True)
        self.login_button = QPushButton("Login")

        self._build_layout()
        self._configure_tab_order()

    def _build_layout(self):
        layout = QGridLayout()
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setVerticalSpacing(6)
        self.setLayout(layout)

        heading = QLabel("Blogging System")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(heading, 0, 0, 1, 2)

        layout.addWidget(QLabel("Username:"), 1, 0)
        layout.addWidget(self.username_input, 1, 1)

        layout.addWidget(QLabel("Password:"), 2, 0)
        layout.addWidget(self.password_input, 2, 1)

        self.login_button.setAutoDefault(True)
        self.login_button.setDefault(True)
        self.login_button.clicked.connect(self._login_clicked)
        layout.addWidget(self.login_button, 3, 1)

        self.logout_button.clicked.connect(self._quit_clicked)
        layout.addWidget(self.logout_button, 3, 0)

        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label, 4, 0, 1, 2)

        self.password_input.returnPressed.connect(self._login_clicked)

    def _login_clicked(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            self._show_error("Username and password are required.")
            return

        try:
            self.controller.login(username, password)
        except DuplicateLoginException:
            self._show_error("User already logged in.")
            return
        except InvalidLoginException:
            self._show_error("Login incorrect. Please try again.")
            return

        self.status_label.setText(f"Logged in as {username}")
        self.password_input.clear()
        self.logout_button.setEnabled(True)
        if self.on_logged_in:
            self.on_logged_in(username)

    def _quit_clicked(self):
        try:
            self.controller.logout()
        except InvalidLogoutException:
            # Already logged out; still proceed to quit.
            pass
        app = QApplication.instance()
        if app:
            app.quit()

    def _show_error(self, message: str):
        QMessageBox.warning(self, "Login Failed", message)
        self.status_label.setText(message)
        self.password_input.clear()

    def reset(self):
        self.username_input.clear()
        self.password_input.clear()
        self.status_label.setText("Please log in to continue.")
        # Keep quit available even after logging out
        self.logout_button.setEnabled(True)

    def _configure_tab_order(self):
        # Explicit tab order to include buttons
        QWidget.setTabOrder(self.username_input, self.password_input)
        QWidget.setTabOrder(self.password_input, self.login_button)
        QWidget.setTabOrder(self.login_button, self.logout_button)

    def sizeHint(self):
        # Keep the login view compact vertically
        return QSize(450, 170)
