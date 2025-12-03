from blogging.exception.illegal_access_exception import IllegalAccessException
from blogging.exception.no_current_blog_exception import NoCurrentBlogException
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QInputDialog,
    QPushButton,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)


class PostView(QWidget):
    """
    Post management for the current blog.
    """

    def __init__(self, controller, on_finish_editing):
        super().__init__()
        self.controller = controller
        self.on_finish_editing = on_finish_editing

        self.status_label = QLabel("Edit posts in the current blog.")

        self._build_layout()

    def _build_layout(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        self.status_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.status_label)

        self.setFixedHeight(150)

        actions_row = QHBoxLayout()
        create_btn = QPushButton("Create post")
        create_btn.setAutoDefault(False)
        create_btn.setDefault(False)
        create_btn.clicked.connect(self._create_post)
        actions_row.addWidget(create_btn)

        update_btn = QPushButton("Update post")
        update_btn.setAutoDefault(False)
        update_btn.setDefault(False)
        update_btn.clicked.connect(self._update_post)
        actions_row.addWidget(update_btn)

        delete_btn = QPushButton("Delete post")
        delete_btn.setAutoDefault(False)
        delete_btn.setDefault(False)
        delete_btn.clicked.connect(self._delete_post)
        actions_row.addWidget(delete_btn)

        layout.addLayout(actions_row)

        search_row = QHBoxLayout()
        retrieve_btn = QPushButton("Retrieve posts")
        retrieve_btn.setAutoDefault(False)
        retrieve_btn.setDefault(False)
        retrieve_btn.clicked.connect(self._retrieve_posts)
        search_row.addWidget(retrieve_btn)

        list_btn = QPushButton("List all posts")
        list_btn.setAutoDefault(False)
        list_btn.setDefault(False)
        list_btn.clicked.connect(self._list_posts)
        search_row.addWidget(list_btn)

        back_btn = QPushButton("Finish editing blog")
        back_btn.setAutoDefault(False)
        back_btn.setDefault(False)
        back_btn.clicked.connect(self._finish_editing)
        search_row.addWidget(back_btn)

        layout.addLayout(search_row)

    def _create_post(self):
        try:
            title = self._prompt_text("Create post", "Title")
            if title is None:
                return
            text = self._prompt_multiline_text("Create post", "Text")
            if text is None:
                return
            self.controller.create_post(title, text)
            self._show_message("Post created.")
            self._refresh_current_posts()
        except IllegalAccessException:
            self._show_error("Must login first.")
        except NoCurrentBlogException:
            self._show_error("Select a current blog before creating posts.")

    def _retrieve_posts(self):
        try:
            term = self._prompt_text("Retrieve posts", "Text contains")
            if term is None:
                return
            posts = self.controller.retrieve_posts(term)
            self._show_posts_dialog(posts, f"Posts matching '{term}'")
            if posts:
                self.refresh_status(f"Retrieved {len(posts)} post(s) matching '{term}'.")
            else:
                self.refresh_status("No posts match that text.")
        except IllegalAccessException:
            self._show_error("Must login first.")
        except NoCurrentBlogException:
            self._show_error("Select a current blog first.")

    def _update_post(self):
        try:
            code = self._prompt_int("Update post", "Post #")
            if code is None:
                return
            existing = self.controller.search_post(code)
            if not existing:
                self._show_error("Post not found.")
                return
            new_title = self._prompt_text("Update post", "New title (leave blank to keep)")
            if new_title is None:
                return
            new_text = self._prompt_multiline_text("Update post", "New text (leave blank to keep)")
            if new_text is None:
                return
            title = new_title if new_title.strip() else existing.title
            text = new_text if new_text.strip() else existing.text
            self.controller.update_post(code, title, text)
            self._show_message(f"Post #{code} updated.")
            self._refresh_current_posts()
        except IllegalAccessException:
            self._show_error("Must login first.")
        except NoCurrentBlogException:
            self._show_error("Select a current blog first.")

    def _delete_post(self):
        try:
            code = self._prompt_int("Delete post", "Post # to delete")
            if code is None:
                return
            post = self.controller.search_post(code)
            if not post:
                self._show_error("Post not found.")
                return
            confirm = QMessageBox.question(
                self,
                "Confirm deletion",
                f"Delete post #{code} ({post.title})?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if confirm != QMessageBox.StandardButton.Yes:
                self.refresh_status("Deletion cancelled.")
                return
            self.controller.delete_post(code)
            self._show_message(f"Post #{code} deleted.")
            self._refresh_current_posts()
        except IllegalAccessException:
            self._show_error("Must login first.")
        except NoCurrentBlogException:
            self._show_error("Select a current blog first.")

    def _list_posts(self):
        try:
            posts = self.controller.list_posts()
            self._show_posts_dialog(posts, "All Posts")
            if posts:
                self.refresh_status(f"Listing {len(posts)} post(s).")
            else:
                self.refresh_status("No posts in this blog.")
        except IllegalAccessException:
            self._show_error("Must login first.")
        except NoCurrentBlogException:
            self._show_error("Select a current blog first.")

    def _finish_editing(self):
        self.reset()
        if self.on_finish_editing:
            self.on_finish_editing()

    def _show_posts_dialog(self, posts, title):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)

        layout = QVBoxLayout(dialog)
        text_area = QPlainTextEdit(dialog)
        text_area.setReadOnly(True)
        text_area.setPlainText(self._format_posts(posts, title))
        layout.addWidget(text_area)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)

        dialog.resize(700, 400)
        dialog.exec()

    def _format_posts(self, posts, title):
        lines = [title]
        if posts:
            for post in posts:
                lines.extend(
                    [
                        f"Post #{post.code}, created - {post.creation_time}, changed - {post.update_time}",
                        "",
                        f"Title: {post.title}",
                        "",
                        str(post.text),
                        "",
                    ]
                )
        else:
            lines.append("No posts to display.")
        return "\n".join(lines)

    def _show_message(self, message: str):
        QMessageBox.information(self, "Blogging System", message)

    def _show_error(self, message: str):
        QMessageBox.warning(self, "Blogging System", message)

    def _prompt_int(self, title, label, default=0):
        value, ok = QInputDialog.getInt(self, title, label, default)
        return value if ok else None

    def _prompt_text(self, title, label):
        value, ok = QInputDialog.getText(self, title, label)
        if not ok:
            return None
        return value

    def _prompt_multiline_text(self, title, label, default=""):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)

        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(label))

        text_edit = QPlainTextEdit(dialog)
        text_edit.setPlainText(default)
        text_edit.setMinimumSize(400, 200)
        layout.addWidget(text_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        result = dialog.exec()
        if result == QDialog.DialogCode.Accepted:
            return text_edit.toPlainText()
        return None

    def refresh_status(self, current_blog):
        self.status_label.setText(f"Editing posts for blog {current_blog.id}: {current_blog.name}")

    def reset(self):
        self.status_label.setText("Edit posts in the current blog.")
        self.refresh_status = lambda current_blog=None: self.status_label.setText("Edit posts in the current blog.")
        # Preserve initial text when returning from post window
        self.status_label.setText("Edit posts in the current blog.")

    def _refresh_current_posts(self):
        try:
            self.controller.list_posts()
        except (IllegalAccessException, NoCurrentBlogException):
            pass
