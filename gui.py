import os, sys
from pathlib import Path
from fnmatch import fnmatch
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QTreeView,
    QListWidget, QListWidgetItem, QMessageBox, QSplitter,
    QAbstractItemView, QTabWidget, QProgressBar, QCheckBox
)
from PyQt6.QtGui import QStandardItemModel, QStandardItem, QPalette, QColor, QIcon
from PyQt6.QtCore import Qt, QTimer, QFileSystemWatcher
from main import PackWorker, load_settings, save_settings

STYLESHEET = """
* {
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
    color: #1a1a1a;
    background-color: #ffffff;
}
QMainWindow { background-color: #ffffff; }
QSplitter::handle:horizontal { background-color: #e0e0e0; width: 1px; }
#headerBar { background-color: #f6f6f6; border-bottom: 1px solid #e0e0e0; }
#headerTitle { color: #1a1a1a; font-size: 14px; font-weight: bold; background: transparent; }
#leftPanel { background-color: #ffffff; border-right: 1px solid #e0e0e0; }
#sectionLabel { color: #666666; font-size: 11px; font-weight: bold; background: transparent; }
#fieldLabel { color: #333333; font-size: 12px; background: transparent; }
#fieldInput { background-color: #ffffff; border: 1px solid #d0d0d0; padding: 5px 8px; color: #1a1a1a; font-size: 13px; }
#fieldInput:focus { border-color: #404040; }
#fieldInput.error { border: 2px solid #cc3333; background-color: #fff5f5; }
#browseBtn { background-color: #f0f0f0; border: 1px solid #d0d0d0; color: #333333; font-size: 12px; padding: 5px 12px; }
#browseBtn:hover { background-color: #e4e4e4; }
#bottomBar { background-color: #f6f6f6; border-top: 1px solid #e0e0e0; }
#statusLabel { color: #555555; font-size: 12px; background: transparent; }
#statusLabel.success { color: #007700; font-weight: bold; }
#statusLabel.error { color: #cc0000; font-weight: bold; }
#statusLabel.working { color: #336699; }
#packBtn { background-color: #2a2a2a; border: none; color: #ffffff; font-size: 13px; font-weight: bold; padding: 8px 24px; }
#packBtn:hover { background-color: #404040; }
#packBtn:disabled { background-color: #cccccc; color: #999999; }
#rightPanel { background-color: #ffffff; }
#searchBox { background-color: #ffffff; border: 1px solid #d0d0d0; padding: 6px 8px; color: #1a1a1a; font-size: 13px; }
#searchBox:focus { border-color: #404040; }
QTreeView { background-color: #ffffff; border: none; outline: none; font-size: 13px; }
QTreeView::item { padding: 3px 4px; color: #1a1a1a; }
QTreeView::item:hover { background-color: #f0f0f0; }
QTreeView::item:selected { background-color: #e0e0e8; }
QTreeView::indicator { width: 14px; height: 14px; border: 1px solid #aaaaaa; background-color: #ffffff; }
QTreeView::indicator:checked { background-color: #555555; border-color: #555555; }
QScrollBar:vertical { background: #ffffff; width: 12px; }
QScrollBar::handle:vertical { background: #d0d0d0; min-height: 20px; }
QScrollBar::handle:vertical:hover { background: #b0b0b0; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: #ffffff; height: 12px; }
QScrollBar::handle:horizontal { background: #d0d0d0; min-width: 20px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
#treeFooter { background-color: #f6f6f6; border-top: 1px solid #e0e0e0; padding: 6px 8px; }
#fileCount { color: #333333; font-size: 12px; background: transparent; }
#fileCount.hasFiles { color: #007700; font-weight: bold; }
#microBtn { background-color: #f0f0f0; border: 1px solid #d0d0d0; color: #333333; font-size: 12px; padding: 4px 14px; }
#microBtn:hover { background-color: #e4e4e4; }
#filterBox { background-color: #ffffff; border: 1px solid #d0d0d0; padding: 5px 8px; color: #1a1a1a; font-size: 12px; }
#filterBox:focus { border-color: #404040; }
#filterHint { color: #999999; font-size: 11px; background: transparent; }
QMessageBox { background-color: #ffffff; }
QMessageBox QLabel { color: #1a1a1a; font-size: 13px; }
QMessageBox QPushButton { background-color: #2a2a2a; border: none; color: #ffffff; font-weight: bold; font-size: 13px; padding: 6px 14px; min-width: 80px; }
QMessageBox QPushButton:hover { background-color: #404040; }
QTabWidget::pane { border: 1px solid #e0e0e0; background: #ffffff; margin-top: -1px; }
QTabBar::tab { background: #f0f0f0; border: 1px solid #e0e0e0; border-bottom: none; padding: 5px 18px; font-size: 12px; color: #555555; margin-right: 2px; }
QTabBar::tab:selected { background: #ffffff; color: #1a1a1a; font-weight: bold; border-top: 2px solid #2a2a2a; }
QTabBar::tab:hover:!selected { background: #e8e8e8; }
QListWidget { background-color: #ffffff; border: none; outline: none; font-size: 13px; }
QListWidget::item { padding: 3px 4px; color: #1a1a1a; }
QListWidget::item:hover { background-color: #f0f0f0; }
QListWidget::item:selected { background-color: #e0e0e8; }
QListWidget::indicator { width: 14px; height: 14px; border: 1px solid #aaaaaa; background-color: #ffffff; }
QListWidget::indicator:checked { background-color: #555555; border-color: #555555; }
#filesList { background-color: #fafafa; border: 1px solid #e8e8e8; font-size: 12px; font-family: "Consolas", "Courier New", monospace; }
#filesList::item { padding: 2px 8px; color: #444444; border: none; }
#filesList::item:hover { background-color: #fafafa; }
QProgressBar { background-color: #e8e8e8; border: none; border-radius: 3px; height: 6px; text-align: center; }
QProgressBar::chunk { background-color: #555555; border-radius: 3px; }
#progressBarContainer { background: transparent; padding: 0px; }
#compileCheckbox { color: #333333; font-size: 12px; background: transparent; spacing: 6px; }
#compileCheckbox::indicator { width: 15px; height: 15px; border: 1px solid #aaaaaa; background-color: #ffffff; border-radius: 2px; }
#compileCheckbox::indicator:checked { background-color: #555555; border-color: #555555; image: none; }
#compileHint { color: #999999; font-size: 11px; background: transparent; }
#modeBox { background-color: #fafafa; border: 1px solid #e0e0e0; border-radius: 4px; padding: 6px 8px; }
"""

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def matches_filter(filename, patterns):
    if not patterns: return False
    name_lower = filename.lower()
    for p in patterns:
        p = p.strip().lower()
        if not p: continue
        if fnmatch(name_lower, p): return True
    return False


class CustomTreeView(QTreeView):
    _CHECKBOX_W = 22

    def mouseDoubleClickEvent(self, event):
        index = self.indexAt(event.pos())
        if index.isValid():
            item = self.model().itemFromIndex(index)
            if item:
                vrect = self.visualRect(index)
                in_checkbox = vrect.left() <= event.pos().x() <= vrect.left() + self._CHECKBOX_W
                if in_checkbox:
                    return
                path = item.data(Qt.ItemDataRole.UserRole) or ''
                if os.path.isdir(path):
                    self.setExpanded(index, not self.isExpanded(index))
                    return
        super().mouseDoubleClickEvent(event)


class ModPackerUI(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self._app      = app
        self._building = False
        self._path_to_item = {}
        self._field_inputs = {}
        self._refreshing_recent = False

        self._dot_timer = QTimer(self)
        self._dot_count = 0
        self._dot_timer.timeout.connect(self._tick_packing)

        self._error_clear_timer = QTimer(self)
        self._error_clear_timer.setSingleShot(True)
        self._error_clear_timer.timeout.connect(self._clear_field_errors)

        self.fs_watcher = QFileSystemWatcher(self)
        self.fs_watcher.directoryChanged.connect(self._handle_disk_change)
        self.fs_watcher.fileChanged.connect(self._handle_disk_change)

        self._recent_poll_timer = QTimer(self)
        self._recent_poll_timer.setInterval(5000)
        self._recent_poll_timer.timeout.connect(self._periodic_recent_refresh)

        self._disk_change_timer = QTimer(self)
        self._disk_change_timer.setSingleShot(True)
        self._disk_change_timer.timeout.connect(self._refresh_recent_tab)

        self.setWindowTitle('Mod Packer')
        self.resize(1020, 660)
        self.setMinimumSize(800, 520)
        self.setWindowIcon(QIcon(resource_path("bee.ico")))

        self.settings = load_settings()
        self._build_ui()
        self._apply_style()

        if self.proj_input.text():
            self.load_project_tree()

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(self._mk_header())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._mk_left())
        splitter.addWidget(self._mk_right())
        splitter.setSizes([360, 660])
        main_layout.addWidget(splitter, 1)

    def _mk_header(self):
        bar = QWidget(); bar.setObjectName('headerBar'); bar.setFixedHeight(36)
        layout = QHBoxLayout(bar); layout.setContentsMargins(12, 0, 12, 0)
        title = QLabel('MOD PACKER'); title.setObjectName('headerTitle')
        layout.addWidget(title); layout.addStretch()
        return bar

    def _mk_left(self):
        panel = QWidget(); panel.setObjectName('leftPanel')
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 0)
        layout.setSpacing(4)

        sec = QLabel('SETTINGS'); sec.setObjectName('sectionLabel'); layout.addWidget(sec)
        layout.addWidget(self._field('GDRE Path',    self.settings.get('gdre_path', ''),          is_file=True))
        layout.addWidget(self._field('Project Root', self.settings.get('proj_dir', ''),            cb=self.load_project_tree))
        layout.addWidget(self._field('Export Dir',   self.settings.get('output_dir', '')))
        layout.addWidget(self._field('Mod Name',     self.settings.get('mod_name', 'MyMod.pck'),   no_browse=True))
        layout.addWidget(self._field('Engine Ver',   self.settings.get('godot_version', '4.6.0'), no_browse=True))

        layout.addSpacing(4)
        sec_mode = QLabel('SCRIPT MODE'); sec_mode.setObjectName('sectionLabel'); layout.addWidget(sec_mode)

        mode_box = QWidget(); mode_box.setObjectName('modeBox')
        mode_layout = QVBoxLayout(mode_box)
        mode_layout.setContentsMargins(8, 6, 8, 6)
        mode_layout.setSpacing(3)

        self.compile_checkbox = QCheckBox('Compile .gd  →  .gdc')
        self.compile_checkbox.setObjectName('compileCheckbox')
        self.compile_checkbox.setChecked(self.settings.get('compile_gd', True))
        mode_layout.addWidget(self.compile_checkbox)

        layout.addWidget(mode_box)

        layout.addSpacing(4)
        sec2 = QLabel('EXCLUDE FILTER'); sec2.setObjectName('sectionLabel'); layout.addWidget(sec2)
        self.filter_input = QLineEdit(self.settings.get('exclude_filter', '*.uid, *.import'))
        self.filter_input.setObjectName('filterBox')
        self.filter_input.setPlaceholderText('*.uid, *.import')
        self._filter_timer = QTimer(self); self._filter_timer.setSingleShot(True)
        self._filter_timer.timeout.connect(lambda: self.load_project_tree(preserve_checks=True))
        self.filter_input.textChanged.connect(lambda: self._filter_timer.start(400))
        layout.addWidget(self.filter_input)
        hint = QLabel('Comma-separated patterns to hide from tree')
        hint.setObjectName('filterHint'); layout.addWidget(hint)

        layout.addSpacing(4)
        sec3 = QLabel('FILES TO PACK'); sec3.setObjectName('sectionLabel'); layout.addWidget(sec3)
        self.files_list = QListWidget()
        self.files_list.setObjectName('filesList')
        self.files_list.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.files_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(self.files_list, 1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName('progressBarContainer')
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)

        bot = QWidget(); bot.setObjectName('bottomBar'); bot.setFixedHeight(48)
        bot_layout = QHBoxLayout(bot)
        bot_layout.setContentsMargins(10, 0, 10, 0); bot_layout.setSpacing(8)
        self.status_label = QLabel('Ready'); self.status_label.setObjectName('statusLabel')
        bot_layout.addWidget(self.status_label); bot_layout.addStretch()
        self.pack_btn = QPushButton('  PACK  ')
        self.pack_btn.setObjectName('packBtn'); self.pack_btn.setFixedWidth(110)
        self.pack_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pack_btn.clicked.connect(self.start_packing)
        bot_layout.addWidget(self.pack_btn)
        layout.addWidget(bot)

        return panel

    def _mk_right(self):
        panel = QWidget(); panel.setObjectName('rightPanel')
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10); layout.setSpacing(6)

        self.search_box = QLineEdit()
        self.search_box.setObjectName('searchBox')
        self.search_box.setPlaceholderText('Search files...')
        self.search_box.textChanged.connect(self._filter_both)
        layout.addWidget(self.search_box)

        self.tab_widget = QTabWidget()
        self.tab_widget.setObjectName('filesTabs')

        recent_tab = QWidget()
        recent_layout = QVBoxLayout(recent_tab)
        recent_layout.setContentsMargins(4, 6, 4, 4); recent_layout.setSpacing(0)
        self.recent_list = QListWidget()
        self.recent_list.setObjectName('recentList')
        self.recent_list.itemChanged.connect(self._recent_item_changed)
        recent_layout.addWidget(self.recent_list)
        self.tab_widget.addTab(recent_tab, 'Recent')

        tree_tab = QWidget()
        tree_layout = QVBoxLayout(tree_tab)
        tree_layout.setContentsMargins(4, 6, 4, 4); tree_layout.setSpacing(0)

        self.tree_view = CustomTreeView()
        self.tree_view.setHeaderHidden(True); self.tree_view.setAnimated(False)
        self.tree_view.setIndentation(16); self.tree_view.setUniformRowHeights(True)
        self.tree_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tree_model = QStandardItemModel()
        self.tree_model.itemChanged.connect(self._item_checked)
        self.tree_view.setModel(self.tree_model)
        tree_layout.addWidget(self.tree_view, 1)
        self.tab_widget.addTab(tree_tab, 'Tree')

        layout.addWidget(self.tab_widget, 1)

        footer = QWidget(); footer.setObjectName('treeFooter'); footer.setFixedHeight(34)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(8, 0, 8, 0); footer_layout.setSpacing(6)
        self.count_label = QLabel('0 files selected'); self.count_label.setObjectName('fileCount')
        footer_layout.addWidget(self.count_label); footer_layout.addStretch()
        all_btn  = QPushButton('All');  all_btn.setObjectName('microBtn');  all_btn.setFixedWidth(60)
        none_btn = QPushButton('None'); none_btn.setObjectName('microBtn'); none_btn.setFixedWidth(60)
        all_btn.clicked.connect(self._select_all); none_btn.clicked.connect(self._clear_all)
        footer_layout.addWidget(all_btn); footer_layout.addWidget(none_btn)
        layout.addWidget(footer)

        return panel

    def _field(self, label, value, is_file=False, cb=None, no_browse=False):
        row = QWidget(); layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0); layout.setSpacing(6)
        lbl = QLabel(label); lbl.setObjectName('fieldLabel'); lbl.setFixedWidth(90); layout.addWidget(lbl)
        inp = QLineEdit(value); inp.setObjectName('fieldInput'); layout.addWidget(inp, 1)
        inp.textChanged.connect(lambda: self._clear_single_error(inp))
        self._field_inputs[label] = inp
        if not no_browse:
            btn = QPushButton('...'); btn.setObjectName('browseBtn'); btn.setFixedWidth(36)
            def browse(_, _i=inp, _f=is_file, _c=cb):
                if _f: p, _ = QFileDialog.getOpenFileName(self, 'Select File', '', 'Executables (*.exe);;All Files (*)')
                else:  p = QFileDialog.getExistingDirectory(self, 'Select Folder')
                if p: _i.setText(p)
                if _c: _c()
            btn.clicked.connect(browse); layout.addWidget(btn)
        attr = label.lower().replace(' ', '_').replace('.', '')
        if attr == 'gdre_path':    self.gdre_input     = inp
        elif attr == 'project_root': self.proj_input   = inp
        elif attr == 'export_dir':   self.output_input = inp
        elif attr == 'mod_name':     self.mod_name_input = inp
        elif attr == 'engine_ver':   self.ver_input    = inp
        return row

    def _set_field_error(self, label):
        inp = self._field_inputs.get(label)
        if inp:
            inp.setProperty("class", "error")
            inp.style().unpolish(inp)
            inp.style().polish(inp)

    def _clear_single_error(self, inp):
        if inp.property("class") == "error":
            inp.setProperty("class", "")
            inp.style().unpolish(inp)
            inp.style().polish(inp)

    def _clear_field_errors(self):
        for label, inp in self._field_inputs.items():
            self._clear_single_error(inp)

    def load_project_tree(self, preserve_checks=False):
        path = self.proj_input.text()
        if not path or not os.path.exists(path):
            self._recent_poll_timer.stop()
            return

        existing_paths = self.fs_watcher.directories()
        if existing_paths:
            self.fs_watcher.removePaths(existing_paths)
        self.fs_watcher.addPath(path)

        self._recent_poll_timer.start()

        saved_paths = self._get_checked_paths() if preserve_checks else set()

        self._building = True
        self.tree_model.clear()
        self._path_to_item = {}
        patterns = self._get_exclude_patterns()
        self._populate(path, self.tree_model.invisibleRootItem(), patterns,
                       depth=0, saved_paths=saved_paths)
        self._building = False

        self._load_recent_list(saved_paths)
        self._update_files_list()
        self._update_count()

    def _populate(self, path, parent, patterns, depth=0, saved_paths=None):
        if saved_paths is None: saved_paths = set()
        if depth > 500: return
        try: entries = sorted(os.listdir(path))
        except PermissionError: return
        for name in entries:
            if name.startswith('.') or matches_filter(name, patterns): continue
            full   = os.path.join(path, name)
            is_dir = os.path.isdir(full)
            node   = QStandardItem(name)
            node.setCheckable(True)
            node.setData(full, Qt.ItemDataRole.UserRole)
            if is_dir:
                self._populate(full, node, patterns, depth + 1, saved_paths)
            node.setCheckState(Qt.CheckState.Checked if full in saved_paths
                               else Qt.CheckState.Unchecked)
            self._path_to_item[full] = node
            parent.appendRow(node)

    def _load_recent_list(self, checked_paths=None):
        if self._refreshing_recent:
            return
        self._refreshing_recent = True

        try:
            if checked_paths is None:
                checked_paths = set()
            proj_path = self.proj_input.text()
            if not proj_path or not os.path.exists(proj_path):
                return

            patterns = self._get_exclude_patterns()
            files = []

            dirs_stack = [proj_path]
            while dirs_stack:
                directory = dirs_stack.pop()
                try:
                    for entry in os.scandir(directory):
                        if entry.name.startswith('.') or matches_filter(entry.name, patterns):
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            dirs_stack.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            try:
                                files.append((entry.path, entry.stat().st_mtime))
                            except OSError:
                                pass
                except PermissionError:
                    pass

            files.sort(key=lambda x: x[1], reverse=True)

            root = Path(proj_path)

            search_text = self.search_box.text().lower().strip()

            self.recent_list.blockSignals(True)
            self.recent_list.clear()
            for abs_path, _ in files:
                try:
                    rel = str(Path(abs_path).relative_to(root))
                except ValueError:
                    rel = abs_path

                if search_text and search_text not in rel.lower():
                    continue

                it = QListWidgetItem(rel)
                it.setData(Qt.ItemDataRole.UserRole, abs_path)
                it.setCheckState(Qt.CheckState.Checked if abs_path in checked_paths
                                 else Qt.CheckState.Unchecked)
                self.recent_list.addItem(it)
            self.recent_list.blockSignals(False)
        finally:
            self._refreshing_recent = False

    def _handle_disk_change(self):
        if self._disk_change_timer.isActive():
            self._disk_change_timer.stop()
        self._disk_change_timer.start(500)

    def _periodic_recent_refresh(self):
        if self.tab_widget.currentIndex() != 0:
            return
        current_checks = self._get_checked_paths()
        self._load_recent_list(checked_paths=current_checks)

    def _refresh_recent_tab(self):
        if self.tab_widget.currentIndex() != 0:
            return
        current_checks = self._get_checked_paths()
        self._load_recent_list(checked_paths=current_checks)

    def _item_checked(self, item):
        if self._building: return
        state = item.checkState()
        self._building = True
        self._set_children(item, state)
        self._building = False
        self._sync_recent_from_tree()
        self._update_files_list()
        self._update_count()

    def _recent_item_changed(self, item):
        if self._building or self._refreshing_recent:
            return
        path  = item.data(Qt.ItemDataRole.UserRole)
        state = item.checkState()
        tree_item = self._path_to_item.get(path)
        if tree_item:
            self._building = True
            tree_item.setCheckState(state)
            self._building = False
        self._update_files_list()
        self._update_count()

    def _sync_recent_from_tree(self):
        checked = self._get_checked_paths()
        self.recent_list.blockSignals(True)
        for i in range(self.recent_list.count()):
            it   = self.recent_list.item(i)
            path = it.data(Qt.ItemDataRole.UserRole)
            it.setCheckState(Qt.CheckState.Checked if path in checked
                             else Qt.CheckState.Unchecked)
        self.recent_list.blockSignals(False)

    def _set_children(self, item, state):
        for i in range(item.rowCount()):
            c = item.child(i)
            c.setCheckState(state)
            self._set_children(c, state)

    def _select_all(self):
        self._building = True
        for i in range(self.tree_model.rowCount()):
            item = self.tree_model.item(i)
            item.setCheckState(Qt.CheckState.Checked)
            self._set_children(item, Qt.CheckState.Checked)
        self._building = False
        self._sync_recent_from_tree()
        self._update_files_list()
        self._update_count()

    def _clear_all(self):
        self._building = True
        for i in range(self.tree_model.rowCount()):
            item = self.tree_model.item(i)
            item.setCheckState(Qt.CheckState.Unchecked)
            self._set_children(item, Qt.CheckState.Unchecked)
        self._building = False
        self._sync_recent_from_tree()
        self._update_files_list()
        self._update_count()

    def _filter_both(self, text):
        self._filter_recent(text)
        self._filter_tree(text)

    def _filter_recent(self, text):
        text = text.lower().strip()
        for i in range(self.recent_list.count()):
            it = self.recent_list.item(i)
            it.setHidden(bool(text) and text not in it.text().lower())

    def _filter_tree(self, text):
        text = text.lower().strip()
        def process(item, ancestor_match=False):
            self_match = text in item.text().lower(); child_has_match = False
            for i in range(item.rowCount()):
                if process(item.child(i), ancestor_match or self_match): child_has_match = True
            visible = self_match or child_has_match or ancestor_match or not text
            parent = item.parent()
            pidx = parent.index() if parent else self.tree_model.invisibleRootItem().index()
            self.tree_view.setRowHidden(item.row(), pidx, not visible)
            if (self_match or ancestor_match or child_has_match) and text and item.rowCount() > 0:
                self.tree_view.expand(item.index())
            return self_match or child_has_match
        for i in range(self.tree_model.rowCount()): process(self.tree_model.item(i))

    def _get_exclude_patterns(self):
        raw = self.filter_input.text().strip()
        if not raw: return []
        return [p.strip() for p in raw.split(',') if p.strip()]

    def _get_checked_paths(self):
        checked = set()
        def recurse(item):
            if item.checkState() == Qt.CheckState.Checked:
                checked.add(item.data(Qt.ItemDataRole.UserRole))
            for i in range(item.rowCount()): recurse(item.child(i))
        for i in range(self.tree_model.rowCount()): recurse(self.tree_model.item(i))
        return checked

    def _checked_files(self):
        checked = []; root_text = self.proj_input.text()
        if not root_text: return checked
        root = Path(root_text)
        def recurse(item):
            if item.checkState() == Qt.CheckState.Checked:
                p = Path(item.data(Qt.ItemDataRole.UserRole))
                if p.is_file():
                    try: checked.append(str(p.relative_to(root)))
                    except ValueError: pass
            for i in range(item.rowCount()): recurse(item.child(i))
        for i in range(self.tree_model.rowCount()): recurse(self.tree_model.item(i))
        return checked

    def _update_files_list(self):
        self.files_list.clear()
        root_text = self.proj_input.text()
        if not root_text: return
        root = Path(root_text)
        for path_str in sorted(self._get_checked_paths()):
            p = Path(path_str)
            if p.is_file():
                try:
                    rel = str(p.relative_to(root))
                    self.files_list.addItem(rel)
                except ValueError:
                    pass

    def _update_count(self):
        n = self.files_list.count()
        self.count_label.setText(f'{n} file{"s" if n != 1 else ""} selected')
        if n > 0:
            self.count_label.setProperty("class", "hasFiles")
        else:
            self.count_label.setProperty("class", "")
        self.count_label.style().unpolish(self.count_label)
        self.count_label.style().polish(self.count_label)

    def start_packing(self):
        self._clear_field_errors()
        errors = []

        gdre = self.gdre_input.text().strip()
        if not gdre:
            errors.append(('GDRE Path', 'GDRE Tools path is not set.\n\nClick the "..." button next to "GDRE Path" to select the GDRE Tools executable.'))
        elif not os.path.isfile(gdre):
            errors.append(('GDRE Path', f'GDRE Tools executable not found at:\n{gdre}\n\nThe file does not exist or the path is invalid.'))

        proj = self.proj_input.text().strip()
        if not proj:
            errors.append(('Project Root', 'Project Root path is not set.\n\nClick the "..." button next to "Project Root" to select your Godot project folder.'))
        elif not os.path.isdir(proj):
            errors.append(('Project Root', f'Project folder not found at:\n{proj}\n\nThe directory does not exist or the path is invalid.'))

        out_dir = self.output_input.text().strip()
        if not out_dir:
            errors.append(('Export Dir', 'Export directory is not set.\n\nClick the "..." button next to "Export Dir" to select where the .pck file will be saved.'))
        elif not os.path.isdir(out_dir):
            errors.append(('Export Dir', f'Export directory not found at:\n{out_dir}\n\nThe directory does not exist or the path is invalid.'))

        if errors:
            for label, msg in errors:
                self._set_field_error(label)
            first_label, first_msg = errors[0]
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setWindowTitle('Missing Required Paths')
            msg_box.setText(first_msg)
            if len(errors) > 1:
                extra = '\n'.join([f'• {lbl}' for lbl, _ in errors[1:]])
                msg_box.setInformativeText(f'Also missing or invalid:\n{extra}')
            msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg_box.setDefaultButton(QMessageBox.StandardButton.Ok)
            msg_box.exec()
            return

        files = self._checked_files()
        if not files:
            QMessageBox.warning(self, 'Nothing Selected',
                                'No files are selected for packing.\n\n'
                                'Check the files you want to include in the .pck archive in the file tree on the right.')
            return

        compile_gd = self.compile_checkbox.isChecked()

        save_settings({
            'gdre_path':      self.gdre_input.text(),
            'proj_dir':       self.proj_input.text(),
            'output_dir':     self.output_input.text(),
            'mod_name':       self.mod_name_input.text(),
            'godot_version':  self.ver_input.text(),
            'exclude_filter': self.filter_input.text(),
            'compile_gd':     compile_gd,
        })
        self.pack_btn.setEnabled(False)
        self.pack_btn.setText('  ...  ')
        self._dot_count = 0
        self._dot_timer.start(350)
        self.progress_bar.show()
        self.progress_bar.setValue(0)

        self.worker = PackWorker(
            self.gdre_input.text(), self.ver_input.text(),
            self.mod_name_input.text(), self.output_input.text(),
            self.proj_input.text(), files, compile_gd
        )
        self.worker.log_signal.connect(self._log)
        self.worker.progress_signal.connect(self._on_progress)
        self.worker.finished_signal.connect(self._done)
        self.worker.start()

    def _on_progress(self, current, total):
        if total > 0:
            val = int(current / total * 100)
            self.progress_bar.setValue(val)

    def _tick_packing(self):
        self._dot_count = (self._dot_count + 1) % 4
        dots = '.' * self._dot_count
        self.status_label.setProperty("class", "working")
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.setText(f'Packing{dots}')

    def _done(self, ok):
        self._dot_timer.stop()
        self.pack_btn.setEnabled(True)
        self.pack_btn.setText('  PACK  ')
        self.progress_bar.hide()

        if ok:
            self.progress_bar.setValue(100)
            self.status_label.setProperty("class", "success")
            self.status_label.style().unpolish(self.status_label)
            self.status_label.style().polish(self.status_label)
            self.status_label.setText('Done!')

            mod_name = self.mod_name_input.text()
            if not mod_name.endswith('.pck'):
                mod_name += '.pck'
            out_path = os.path.join(self.output_input.text(), mod_name)
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Information)
            msg_box.setWindowTitle('Packing Complete')
            msg_box.setText('The mod archive was created successfully.')
            msg_box.setInformativeText(f'Output:\n{out_path}\n\n{self.files_list.count()} files packed.')
            msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg_box.setDefaultButton(QMessageBox.StandardButton.Ok)
            msg_box.exec()
        else:
            self.status_label.setProperty("class", "error")
            self.status_label.style().unpolish(self.status_label)
            self.status_label.style().polish(self.status_label)
            self.status_label.setText('Failed')

            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Critical)
            msg_box.setWindowTitle('Packing Failed')
            msg_box.setText('An error occurred while packing the mod archive.')
            msg_box.setInformativeText('Check the file tree and settings, then try again.')
            msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg_box.setDefaultButton(QMessageBox.StandardButton.Ok)
            msg_box.exec()

        QTimer.singleShot(4000, self._reset_status)

    def _reset_status(self):
        self.status_label.setProperty("class", "")
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.setText('Ready')

    def _log(self, text):
        pass

    def _apply_style(self):
        self._app.setStyleSheet(STYLESHEET)
        p = QPalette()
        p.setColor(QPalette.ColorRole.Window,           QColor('#ffffff'))
        p.setColor(QPalette.ColorRole.WindowText,       QColor('#1a1a1a'))
        p.setColor(QPalette.ColorRole.Base,             QColor('#ffffff'))
        p.setColor(QPalette.ColorRole.AlternateBase,    QColor('#ffffff'))
        p.setColor(QPalette.ColorRole.Text,             QColor('#1a1a1a'))
        p.setColor(QPalette.ColorRole.Button,           QColor('#f0f0f0'))
        p.setColor(QPalette.ColorRole.ButtonText,       QColor('#1a1a1a'))
        p.setColor(QPalette.ColorRole.Highlight,        QColor('#c0c0d0'))
        p.setColor(QPalette.ColorRole.HighlightedText,  QColor('#1a1a1a'))
        p.setColor(QPalette.ColorRole.PlaceholderText,  QColor('#999999'))
        p.setColor(QPalette.ColorRole.ToolTipBase,      QColor('#ffffff'))
        p.setColor(QPalette.ColorRole.ToolTipText,      QColor('#1a1a1a'))
        self._app.setPalette(p)

    def closeEvent(self, event):
        self._recent_poll_timer.stop()
        self._disk_change_timer.stop()
        save_settings({
            'gdre_path':      self.gdre_input.text(),
            'proj_dir':       self.proj_input.text(),
            'output_dir':     self.output_input.text(),
            'mod_name':       self.mod_name_input.text(),
            'godot_version':  self.ver_input.text(),
            'exclude_filter': self.filter_input.text(),
            'compile_gd':     self.compile_checkbox.isChecked(),
        })
        super().closeEvent(event)