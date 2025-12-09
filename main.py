import sys
import os
import re
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QTableWidgetItem,
    QLineEdit, QLabel, QMessageBox
)
from PySide6.QtUiTools import loadUiType

from services.file_loader import load_files
from services.validator import validate_file_entries
from services.renamer import rename_files
from PySide6.QtCore import Qt
from PySide6.QtCore import QSettings


UI_CLASS, _ = loadUiType("ui/main_window.ui")

s = QSettings("BulkRenamer", "App")
print("TEST:", s.value("last_folder"))

class MainWindow(QMainWindow, UI_CLASS):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.settings = QSettings("BulkRenamer", "App")

        # last_folder = self.settings.value("last_folder", "")
        self.last_folder = self.settings.value("last_folder", "")

        # if last_folder:
        #     self.lblFolder.setText(f"Zvolený priečinok: {last_folder}")

        self.resize(1400, 800)
        self.setMinimumSize(1000, 700)


        self.tableFiles.setColumnWidth(0, 500)
        self.tableFiles.setColumnWidth(1, 500)
        self.tableFiles.setColumnWidth(2, 100)
        self.tableFiles.setColumnWidth(3, 100)

        self.entries = []
        self.folder_path = ""

        # Buttons
        self.btnSelectFolder.clicked.connect(self.select_folder)
        self.btnSave.clicked.connect(self.save_changes)
        self.btnReset.clicked.connect(self.reset_changes)

        self.btnReplace.clicked.connect(self.apply_find_replace)

        print("LBL EXISTS?", hasattr(self, "lblFolder"))



    # -------------------------------
    # SELECT FOLDER
    # -------------------------------
    def select_folder(self):
        # folder = QFileDialog.getExistingDirectory(self, "Vybrať priečinok")
        folder = QFileDialog.getExistingDirectory(
            self,
            "Vybrať priečinok",
            self.last_folder if self.last_folder else ""
        )

        if not folder:
            return
        
        self.settings.setValue("last_folder", folder)

        self.folder_path = folder
        self.lblFolder.setText(f"Zvolený priečinok: {folder}")

        self.entries = load_files(folder)
        self.populate_table()

    # -------------------------------
    # POPULATE TABLE
    # -------------------------------
    def populate_table(self):
        table = self.tableFiles
        table.clearContents()
        table.setRowCount(len(self.entries))

        for row, entry in enumerate(self.entries):

            # Original name (read-only)
            item_original = QTableWidgetItem(entry.original_name)
            item_original.setFlags(item_original.flags() & ~Qt.ItemIsEditable)
            table.setItem(row, 0, item_original)

            # New name (editable field)
            editor = QLineEdit(entry.new_name)
            editor.textChanged.connect(self.on_name_changed)
            table.setCellWidget(row, 1, editor)

            # Extension (read-only)
            item_ext = QTableWidgetItem(entry.extension)
            item_ext.setFlags(item_ext.flags() & ~Qt.ItemIsEditable)
            table.setItem(row, 2, item_ext)

            # Status label
            lbl = QLabel("OK")
            lbl.setStyleSheet("color: green;")
            table.setCellWidget(row, 3, lbl)

    # -------------------------------
    # HANDLE NAME CHANGE
    # -------------------------------
    def on_name_changed(self):
        table = self.tableFiles
        for row, entry in enumerate(self.entries):
            new_name = table.cellWidget(row, 1).text()
            entry.new_name = new_name

        validate_file_entries(self.entries)

        # refresh statuses
        for row, entry in enumerate(self.entries):
            lbl: QLabel = table.cellWidget(row, 3)
            if entry.is_valid:
                lbl.setText("OK")
                lbl.setStyleSheet("color: green;")
            else:
                lbl.setText(entry.error_message)
                lbl.setStyleSheet("color: red;")

    # -------------------------------
    # RESET CHANGES
    # -------------------------------
    def reset_changes(self):
        for entry in self.entries:
            entry.new_name = entry.original_name
        self.populate_table()

    # -------------------------------
    # SAVE (RENAME)
    # -------------------------------
    def save_changes(self):
        # Check if valid
        validate_file_entries(self.entries)

        invalids = [e for e in self.entries if not e.is_valid]
        if invalids:
            QMessageBox.critical(self, "Chyba", "Niektoré názvy sú neplatné!")
            return

        try:
            rename_files(self.entries)
            QMessageBox.information(self, "Hotovo", "Súbory boli úspešne premenované.")
        except Exception as e:
            QMessageBox.critical(self, "Chyba", str(e))

    def apply_find_replace(self):
        find = self.txtFind.text()
        replace = self.txtReplace.text()

        if not self.entries:
            return

        table = self.tableFiles

        for row, entry in enumerate(self.entries):
            current = entry.new_name  # veľmi dôležité → pracujeme s Novým názvom

            # aplikujeme regexp
            try:
                new_value = re.sub(find, replace, current)
            except re.error:
                QMessageBox.warning(self, "Regex chyba", "Regexp výraz je neplatný.")
                return

            entry.new_name = new_value

            # aktualizujeme bunku v tabuľke
            editor = table.cellWidget(row, 1)
            editor.blockSignals(True)
            editor.setText(new_value)
            editor.blockSignals(False)

        # validácia po úprave
        validate_file_entries(self.entries)
        self.refresh_status_column()


    def refresh_status_column(self):
        table = self.tableFiles

        for row, entry in enumerate(self.entries):
            label = table.cellWidget(row, 3)
            if entry.is_valid:
                label.setText("OK")
                label.setStyleSheet("color: green;")
            else:
                label.setText(entry.error_message)
                label.setStyleSheet("color: red;")


# -------------------------------
# MAIN
# -------------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
