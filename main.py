import sys
import json
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTableWidget, QTableWidgetItem,
    QPushButton, QVBoxLayout, QWidget, QHBoxLayout, QLineEdit,
    QMessageBox, QInputDialog, QLabel
)
from PyQt6.QtCore import Qt

FILE = "students.json"

# ------------------- JSON Load/Save -------------------
def load_students():
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as f:
                students = json.load(f)
                # Backward compatibility for old keys
                for s in students:
                    if "Depertment Name" in s:
                        s["Department"] = s.pop("Depertment Name")
                    elif "Depertment" in s:
                        s["Department"] = s.pop("Depertment")
                return students
        except json.JSONDecodeError:
            return []
    return []

def save_students(students):
    with open(FILE, "w") as f:
        json.dump(students, f, indent=4)

# ------------------- Main Application -------------------
class StudentApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎓 Modern Student Management System")
        self.setGeometry(200, 100, 950, 550)

        # Search Bar
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Name / Roll / Department...")
        self.search_input.textChanged.connect(self.search_student)
        search_layout.addWidget(QLabel("Search:"))
        search_layout.addWidget(self.search_input)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Department", "Student Name", "Roll",
            "Registration", "Blood Group", "Shift", "Phone Number"
        ])
        self.table.setSelectionBehavior(self.table.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(self.table.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        # Buttons
        button_layout = QHBoxLayout()
        self.add_btn = QPushButton("➕ Add Student")
        self.add_btn.clicked.connect(self.add_student)
        self.update_btn = QPushButton("✏️ Update Student")
        self.update_btn.clicked.connect(self.update_student)
        self.delete_btn = QPushButton("🗑️ Delete Student")
        self.delete_btn.clicked.connect(self.delete_student)
        self.theme_btn = QPushButton("🌗 Toggle Theme")
        self.theme_btn.clicked.connect(self.toggle_theme)

        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.update_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.theme_btn)

        # Main Layout
        main_layout = QVBoxLayout()
        main_layout.addLayout(search_layout)
        main_layout.addWidget(self.table)
        main_layout.addLayout(button_layout)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Default Theme
        self.is_dark = True
        self.apply_dark_theme()

        # Load data
        self.load_table()

    # ------------------- Table Load / Refresh -------------------
    def load_table(self, students=None):
        if students is None:
            students = load_students()
        self.table.setRowCount(len(students))
        for row, s in enumerate(students):
            self.table.setItem(row, 0, QTableWidgetItem(s.get("Department", "")))
            self.table.setItem(row, 1, QTableWidgetItem(s.get("Student Name", "")))
            self.table.setItem(row, 2, QTableWidgetItem(s.get("Roll", "")))
            self.table.setItem(row, 3, QTableWidgetItem(s.get("Registration", "")))
            self.table.setItem(row, 4, QTableWidgetItem(s.get("Blood Group", "")))
            self.table.setItem(row, 5, QTableWidgetItem(s.get("Shift", "")))
            self.table.setItem(row, 6, QTableWidgetItem(s.get("Phone Number", "")))

    # ------------------- Core Functions -------------------
    def add_student(self):
        Department, ok1 = QInputDialog.getText(self, "Add Student", "Enter Department:")
        Student_name, ok2 = QInputDialog.getText(self, "Add Student", "Enter Student Name:")
        Roll, ok3 = QInputDialog.getText(self, "Add Student", "Enter Roll:")
        Registration, ok4 = QInputDialog.getText(self, "Add Student", "Enter Registration:")
        Blood_group, ok5 = QInputDialog.getText(self, "Add Student", "Enter Blood Group:")
        Shift, ok6 = QInputDialog.getText(self, "Add Student", "Enter Shift:")
        Phone_number, ok7 = QInputDialog.getText(self, "Add Student", "Enter Phone Number:")

        if ok1 and ok2 and ok3 and ok4:
            students = load_students()
            if any(s.get("Roll") == Roll for s in students):
                QMessageBox.warning(self, "Error", "Roll number already exists!")
                return
            students.append({
                "Department": Department,
                "Student Name": Student_name,
                "Roll": Roll,
                "Registration": Registration,
                "Blood Group": Blood_group,
                "Shift": Shift,
                "Phone Number": Phone_number
            })
            save_students(students)
            self.load_table()

    def update_student(self):
        row = self.table.currentRow()
        if row >= 0:
            students = load_students()
            roll = self.table.item(row, 2).text()
            student = next((s for s in students if s.get("Roll") == roll), None)
            if not student:
                QMessageBox.warning(self, "Error", "Student not found!")
                return

            Department, ok1 = QInputDialog.getText(self, "Update Student", "Department:", text=student.get("Department", ""))
            Student_name, ok2 = QInputDialog.getText(self, "Update Student", "Student Name:", text=student.get("Student Name", ""))
            Registration, ok3 = QInputDialog.getText(self, "Update Student", "Registration:", text=student.get("Registration", ""))
            Blood_group, ok4 = QInputDialog.getText(self, "Update Student", "Blood Group:", text=student.get("Blood Group", ""))
            Shift, ok5 = QInputDialog.getText(self, "Update Student", "Shift:", text=student.get("Shift", ""))
            Phone_number, ok6 = QInputDialog.getText(self, "Update Student", "Phone Number:", text=student.get("Phone Number", ""))

            if ok1 and ok2 and ok3:
                student["Department"] = Department
                student["Student Name"] = Student_name
                student["Registration"] = Registration
                student["Blood Group"] = Blood_group
                student["Shift"] = Shift
                student["Phone Number"] = Phone_number

                save_students(students)
                self.load_table()
        else:
            QMessageBox.warning(self, "Error", "Please select a student to update")

    def delete_student(self):
        row = self.table.currentRow()
        if row >= 0:
            students = load_students()
            roll = self.table.item(row, 2).text()
            confirm = QMessageBox.question(
                self, "Delete Student",
                f"Are you sure you want to delete student with Roll {roll}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if confirm == QMessageBox.StandardButton.Yes:
                students = [s for s in students if s.get("Roll") != roll]
                save_students(students)
                self.load_table()
        else:
            QMessageBox.warning(self, "Error", "Please select a student to delete")

    # ------------------- Search Function -------------------
    def search_student(self):
        keyword = self.search_input.text().lower()
        students = load_students()
        filtered = [s for s in students if
                    keyword in s.get("Student Name", "").lower() or
                    keyword in s.get("Roll", "").lower() or
                    keyword in s.get("Department", "").lower()]
        self.load_table(filtered)

    # ------------------- Theme Toggle -------------------
    def toggle_theme(self):
        if self.is_dark:
            self.apply_light_theme()
        else:
            self.apply_dark_theme()
        self.is_dark = not self.is_dark

    def apply_dark_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                color: #f8f8f2;
                font-size: 14px;
            }
            QLineEdit {
                background-color: #2c2c2c;
                border: 2px solid #444;
                padding: 5px;
                border-radius: 5px;
            }
            QPushButton {
                background-color: #444;
                color: #fff;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #666;
            }
            QTableWidget {
                background-color: #2c2c2c;
                gridline-color: #555;
                alternate-background-color: #3c3c3c;
            }
        """)

    def apply_light_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
                color: #222;
                font-size: 14px;
            }
            QLineEdit {
                background-color: #fff;
                border: 2px solid #ccc;
                padding: 5px;
                border-radius: 5px;
            }
            QPushButton {
                background-color: #1976d2;
                color: white;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #125aa0;
            }
            QTableWidget {
                background-color: #fff;
                gridline-color: #ccc;
                alternate-background-color: #eaeaea;
            }
        """)

# ------------------- Run Application -------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StudentApp()
    window.show()
    sys.exit(app.exec())
