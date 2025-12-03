import sys
from blogging.configuration import Configuration
from blogging.controller import Controller
from blogging.gui.login_view import LoginView
from blogging.gui.blog_list_view import BlogListView
from blogging.gui.post_view import PostView
from blogging.exception.invalid_logout_exception import InvalidLogoutException
from blogging.exception.illegal_access_exception import IllegalAccessException
from PyQt6.QtCore import QSize
from PyQt6.QtWidgets import QApplication, QMainWindow, QMenu, QMenuBar, QMessageBox, QStackedWidget


class BloggingGUI(QMainWindow):
    """
    Main application window. Hosts the stacked views (login, blogs) and spawns a separate window for posts.
    """

    def __init__(self):
        super().__init__()
        # set autosave to True to ensure persistence is working
        self.configuration = Configuration()
        self.configuration.__class__.autosave = True

        self.controller = Controller()

        self.setWindowTitle("Blogging System")
        self.setMinimumSize(QSize(300, 200))

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.post_window = None

        self.login_view = LoginView(
            controller=self.controller,
            on_logged_in=self._on_logged_in,
            on_logged_out=self._handle_logout,
        )
        self.blog_list_view = BlogListView(
            controller=self.controller,
            on_open_posts=self._open_post_view,
            on_logout=self._handle_logout,
        )

        self.stack.addWidget(self.login_view)       # index 0
        self.stack.addWidget(self.blog_list_view)   # index 1
        self.stack.setCurrentWidget(self.login_view)

        self._build_menu()
        self._centered = False

    def _build_menu(self):
        menubar = QMenuBar()
        file_menu = QMenu("File", self)

        logout_action = file_menu.addAction("Logout")
        logout_action.triggered.connect(self._handle_logout)

        quit_action = file_menu.addAction("Quit")
        quit_action.triggered.connect(self.close)

        menubar.addMenu(file_menu)
        self.setMenuBar(menubar)

    def _on_logged_in(self, username: str):
        self.setWindowTitle(f"Blogging System - {username}")
        self.stack.setCurrentWidget(self.blog_list_view)
        self.blog_list_view.refresh_status(f"Logged in as {username}")

    def _open_post_view(self):
        # Ensure a current blog is selected before opening post view
        if not self.controller.current_blog:
            QMessageBox.warning(self, "No Blog Selected", "Select a blog first.")
            return
        if not self.post_window or not self.post_window.isVisible():
            self.post_window = PostWindow(
                controller=self.controller,
                on_finish=self._finish_post_view,
            )
        self.post_window.refresh(self.controller.current_blog)
        self.post_window.show()
        self.post_window.raise_()
        self.post_window.activateWindow()

    def _finish_post_view(self):
        # Called when posts window finishes or is closed.
        if self.post_window:
            self.post_window = None
        self.stack.setCurrentWidget(self.blog_list_view)
        self.blog_list_view.refresh_status("Returned from editing posts.")

    def _handle_logout(self):
        try:
            self.controller.logout()
        except InvalidLogoutException:
            # Already logged out; just continue
            pass
        if self.post_window:
            self.post_window.close()
            self.post_window = None
        self.login_view.reset()
        self.blog_list_view.reset()
        self.setWindowTitle("Blogging System")
        self.stack.setCurrentWidget(self.login_view)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._centered:
            self._center_on_screen()
            self._centered = True

    def _center_on_screen(self):
        # Center the window on the primary screen.
        screen = self.screen() or self.windowHandle().screen()
        if not screen:
            return
        geo = self.frameGeometry()
        geo.moveCenter(screen.availableGeometry().center())
        self.move(geo.topLeft())


class PostWindow(QMainWindow):
    """
    Separate window that hosts post editing for the current blog.
    """

    def __init__(self, controller, on_finish):
        super().__init__()
        self.controller = controller
        self.on_finish = on_finish
        self._notified = False
        self._centered = False

        self.setWindowTitle("Posts")
        self.setMinimumSize(QSize(400, 150))

        self.post_view = PostView(
            controller=self.controller,
            on_finish_editing=self._finish_from_view,
        )
        self.setCentralWidget(self.post_view)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._centered:
            self._center_on_screen()
            self._centered = True

    def refresh(self, current_blog):
        self.post_view.reset()
        self.post_view.refresh_status(current_blog)

    def _finish_from_view(self):
        # Triggered by the finish button inside the post view.
        self.close()

    def closeEvent(self, event):
        self.post_view.reset()
        if not self._notified and self.on_finish:
            self._notified = True
            self.on_finish()
        super().closeEvent(event)

    def _center_on_screen(self):
        # Center the window on the primary screen.
        screen = self.screen() or self.windowHandle().screen()
        if not screen:
            return
        geo = self.frameGeometry()
        geo.moveCenter(screen.availableGeometry().center())
        self.move(geo.topLeft())


def main():
    app = QApplication(sys.argv)
    window = BloggingGUI()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
    
