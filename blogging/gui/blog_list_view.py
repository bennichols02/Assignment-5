from blogging.exception.illegal_access_exception import IllegalAccessException
from blogging.exception.illegal_operation_exception import IllegalOperationException
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItem, QStandardItemModel
from PyQt6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
    QHeaderView,
    QInputDialog,
    QDialog,
    QDialogButtonBox,
    QVBoxLayout as QVLayout,
)


class BlogListView(QWidget):
    """
    Blog management view: create/search/retrieve/update/delete blogs and set current blog for post editing.
    """

    def __init__(self, controller, on_open_posts, on_logout):
        super().__init__()
        self.controller = controller
        self.on_open_posts = on_open_posts
        self.on_logout = on_logout

        self.status_label = QLabel("Manage blogs. Select a blog to edit posts.")
        self.table_view = QTableView()

        self._build_layout()
        self._setup_table()

    def _build_layout(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        self.status_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.status_label)

        buttons_row_one = QHBoxLayout()
        add_btn = QPushButton("Add new blog")
        add_btn.clicked.connect(self._create_blog)
        add_btn.setAutoDefault(False)
        add_btn.setDefault(False)
        add_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_one.addWidget(add_btn)

        search_btn = QPushButton("Search blog by ID")
        search_btn.clicked.connect(self._search_blog)
        search_btn.setAutoDefault(False)
        search_btn.setDefault(False)
        search_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_one.addWidget(search_btn)

        retrieve_btn = QPushButton("Retrieve blogs by name")
        retrieve_btn.clicked.connect(self._retrieve_blogs)
        retrieve_btn.setAutoDefault(False)
        retrieve_btn.setDefault(False)
        retrieve_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_one.addWidget(retrieve_btn)

        layout.addLayout(buttons_row_one)

        buttons_row_two = QHBoxLayout()
        change_btn = QPushButton("Change blog data")
        change_btn.clicked.connect(self._update_blog)
        change_btn.setAutoDefault(False)
        change_btn.setDefault(False)
        change_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_two.addWidget(change_btn)

        remove_btn = QPushButton("Remove blog")
        remove_btn.clicked.connect(self._delete_blog)
        remove_btn.setAutoDefault(False)
        remove_btn.setDefault(False)
        remove_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_two.addWidget(remove_btn)

        list_btn = QPushButton("List all blogs")
        list_btn.clicked.connect(self._list_all)
        list_btn.setAutoDefault(False)
        list_btn.setDefault(False)
        list_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_two.addWidget(list_btn)

        layout.addLayout(buttons_row_two)

        buttons_row_three = QHBoxLayout()
        choose_btn = QPushButton("Choose current blog")
        choose_btn.clicked.connect(self._choose_current_blog)
        choose_btn.setAutoDefault(False)
        choose_btn.setDefault(False)
        choose_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_three.addWidget(choose_btn)

        edit_btn = QPushButton("Edit blog")
        edit_btn.clicked.connect(self._open_posts)
        edit_btn.setAutoDefault(False)
        edit_btn.setDefault(False)
        edit_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_three.addWidget(edit_btn)

        logout_btn = QPushButton("Log out")
        logout_btn.clicked.connect(self.on_logout)
        logout_btn.setAutoDefault(False)
        logout_btn.setDefault(False)
        logout_btn.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        buttons_row_three.addWidget(logout_btn)

        layout.addLayout(buttons_row_three)

    def _setup_table(self):
        self.table_view.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        self.table_view.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table_view.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        header = self.table_view.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setMinimumSectionSize(120)
        self._populate_table([])

    def _create_blog(self):
        blog_id = self._prompt_int("Add new blog", "Blog ID")
        if blog_id is None:
            return
        name = self._prompt_text("Add new blog", "Blog name")
        if name is None:
            return
        url = self._prompt_text("Add new blog", "Blog URL")
        if url is None:
            return
        email = self._prompt_text("Add new blog", "Blog email")
        if email is None:
            return
        try:
            self.controller.create_blog(blog_id, name, url, email)
            self._show_message("A new blog has been created.")
        except IllegalAccessException:
            self._show_error("Must login first.")
        except IllegalOperationException:
            self._show_error("A blog with that ID already exists.")

    def _search_blog(self):
        blog_id = self._prompt_int("Search blog", "Blog ID")
        if blog_id is None:
            return
        try:
            blog = self.controller.search_blog(blog_id)
            self._populate_table([blog] if blog else [])
            if blog:
                self.refresh_status(f"Found blog ID {blog_id}.")
                self._show_blog_details(blog)
            else:
                self.refresh_status("No blog with that ID.")
        except IllegalAccessException:
            self._show_error("Must login first.")

    def _retrieve_blogs(self):
        term = self._prompt_text("Retrieve blogs", "Name contains")
        if term is None:
            return
        try:
            blogs = self.controller.retrieve_blogs(term)
            self._populate_table(blogs)
            self._show_table_dialog(blogs, f"Blogs matching '{term}'")
            if blogs:
                self.refresh_status(f"Retrieved {len(blogs)} blog(s) matching '{term}'.")
            else:
                self.refresh_status("No blogs match that name.")
        except IllegalAccessException:
            self._show_error("Must login first.")

    def _update_blog(self):
        original_id = self._prompt_int("Change blog data", "Blog ID to update")
        if original_id is None:
            return
        try:
            existing_blog = self.controller.search_blog(original_id)
            if not existing_blog:
                self._show_error("Blog not found.")
                return
        except IllegalAccessException:
            self._show_error("Must login first.")
            return
        new_id = self._prompt_int("Change blog data", "New blog ID", original_id)
        if new_id is None:
            return
        name = self._prompt_text("Change blog data", "New name (leave blank to keep)")
        if name is None:
            return
        url = self._prompt_text("Change blog data", "New URL (leave blank to keep)")
        if url is None:
            return
        email = self._prompt_text("Change blog data", "New email (leave blank to keep)")
        if email is None:
            return
        # Preserve existing values when inputs are left blank
        name = name if name.strip() else existing_blog.name
        url = url if url.strip() else existing_blog.url
        email = email if email.strip() else existing_blog.email
        try:
            self.controller.update_blog(original_id, new_id, name, url, email)
            display_name = name or f"ID {original_id}"
            self._show_message(f"{display_name} has been edited.")
        except IllegalAccessException:
            self._show_error("Must login first.")
        except IllegalOperationException:
            self._show_error("Cannot update blog (ID in use or current blog).")

    def _delete_blog(self):
        blog_id = self._prompt_int("Remove blog", "Blog ID to delete")
        if blog_id is None:
            return
        try:
            blog = self.controller.search_blog(blog_id)
            blog_name = blog.name if blog else f"ID {blog_id}"
            if not blog:
                self._show_error("Blog not found.")
                return
            confirm = QMessageBox.question(
                self,
                "Confirm deletion",
                f"Are you sure you want to delete {blog_name}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if confirm != QMessageBox.StandardButton.Yes:
                self.refresh_status("Deletion cancelled.")
                return
            self.controller.delete_blog(blog_id)
            self._show_message(f"{blog_name} has been deleted.")
        except IllegalAccessException:
            self._show_error("Must login first.")
        except IllegalOperationException:
            self._show_error("Cannot delete that blog (maybe current blog?).")

    def _list_all(self):
        try:
            blogs = self.controller.list_blogs()
            self._populate_table(blogs)
            self._show_table_dialog(blogs, "All Blogs")
            if blogs:
                self.refresh_status(f"Listing {len(blogs)} blog(s).")
            else:
                self.refresh_status("No blogs registered.")
        except IllegalAccessException:
            self._show_error("Must login first.")

    def _set_current_blog(self):
        blog_id = self._prompt_int("Edit blog", "Blog ID to edit")
        if blog_id is None:
            return
        try:
            self.controller.set_current_blog(blog_id)
            blog = self.controller.get_current_blog()
            self._show_message(f"Current blog set to {self._format_blog(blog)}")
            return True
        except IllegalAccessException:
            self._show_error("Must login first.")
        except IllegalOperationException:
            self._show_error("Cannot set that blog (not found?).")
        return False

    def _choose_current_blog(self):
        self._set_current_blog()

    def _open_posts(self):
        try:
            current_blog = self.controller.get_current_blog()
        except IllegalAccessException:
            self._show_error("Must login first.")
            return

        if not current_blog:
            if not self._set_current_blog():
                return
        if self.on_open_posts:
            self.on_open_posts()

    def _show_message(self, message: str):
        QMessageBox.information(self, "Blogging System", message)

    def _show_error(self, message: str):
        QMessageBox.warning(self, "Blogging System", message)

    def _format_blog(self, blog):
        return f"Blog {blog.id}: {blog.name} ({blog.url}) <{blog.email}>"

    def _populate_table(self, blogs):
        model = QStandardItemModel(len(blogs), 4)
        model.setHorizontalHeaderLabels(["ID", "Name", "URL", "Email"])
        for row, blog in enumerate(blogs):
            model.setItem(row, 0, QStandardItem(str(blog.id)))
            model.setItem(row, 1, QStandardItem(blog.name))
            model.setItem(row, 2, QStandardItem(blog.url))
            model.setItem(row, 3, QStandardItem(blog.email))
        self.table_view.setModel(model)

    def _show_table_dialog(self, blogs, title):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        layout = QVLayout(dialog)
        table = QTableView(dialog)
        table.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        header = table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setMinimumSectionSize(120)

        model = QStandardItemModel(len(blogs), 4)
        model.setHorizontalHeaderLabels(["ID", "Name", "URL", "Email"])
        for row, blog in enumerate(blogs):
            model.setItem(row, 0, QStandardItem(str(blog.id)))
            model.setItem(row, 1, QStandardItem(blog.name))
            model.setItem(row, 2, QStandardItem(blog.url))
            model.setItem(row, 3, QStandardItem(blog.email))
        table.setModel(model)

        layout.addWidget(table)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        dialog.resize(700, 400)
        dialog.exec()

    def _show_blog_details(self, blog):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Blog ID {blog.id}")
        layout = QFormLayout(dialog)
        layout.addRow("ID", QLabel(str(blog.id)))
        layout.addRow("Name", QLabel(blog.name))
        layout.addRow("URL", QLabel(blog.url))
        layout.addRow("Email", QLabel(blog.email))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addRow(buttons)
        dialog.setLayout(layout)
        dialog.exec()

    def refresh_status(self, message: str):
        self.status_label.setText(message)

    def reset(self):
        self.status_label.setText("Manage blogs. Select a blog to edit posts.")
        self._populate_table([])

    def _prompt_int(self, title, label, default=0):
        value, ok = QInputDialog.getInt(self, title, label, default)
        return value if ok else None

    def _prompt_text(self, title, label):
        value, ok = QInputDialog.getText(self, title, label)
        if not ok:
            return None
        return value
