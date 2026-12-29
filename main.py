
import os
import sys
import shutil
import subprocess
import ctypes
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QComboBox,
    QFileDialog, QMessageBox, QProgressBar, QFrame
)
from PySide6.QtCore import Qt


APP_NAME = "BABAR MULTI WINDOWS USB"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(APP_NAME)
        self.resize(750, 720)
        self.setMinimumSize(600, 600)

        self.iso_files = {
            "Windows 7": "",
            "Windows 10": "",
            "Windows 11": ""
        }

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: #101827;
                color: white;
                font-family: Arial;
                font-size: 14px;
            }
            QLabel#heading {
                color: #f5c75e;
                font-size: 25px;
                font-weight: bold;
            }
            QLabel#subheading {
                color: #b8c6d9;
                font-size: 13px;
            }
            QFrame#panel {
                background: #1b2940;
                border: 1px solid #344968;
                border-radius: 12px;
            }
            QPushButton {
                background: #1769aa;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #2588d5;
            }
            QPushButton#gold {
                background: #d9a936;
                color: #172033;
                font-size: 16px;
                padding: 15px;
            }
            QPushButton#gold:hover {
                background: #f0c65c;
            }
            QComboBox {
                background: #263750;
                color: white;
                padding: 10px;
                border: 1px solid #526b8b;
                border-radius: 7px;
            }
            QProgressBar {
                background: #263750;
                border: 1px solid #526b8b;
                border-radius: 6px;
                height: 18px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: #22a06b;
                border-radius: 5px;
            }
        """)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 22, 25, 22)

        heading = QLabel("BABAR MULTI WINDOWS USB")
        heading.setObjectName("heading")
        heading.setAlignment(Qt.AlignCenter)
        layout.addWidget(heading)

        subtitle = QLabel(
            "Create one USB for Windows 7, Windows 10 and Windows 11"
        )
        subtitle.setObjectName("subheading")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        # USB selection
        usb_panel = QFrame()
        usb_panel.setObjectName("panel")
        usb_layout = QVBoxLayout(usb_panel)

        usb_layout.addWidget(QLabel("STEP 1 — SELECT USB DRIVE"))

        usb_row = QHBoxLayout()
        self.usb_combo = QComboBox()
        usb_row.addWidget(self.usb_combo)

        refresh = QPushButton("Refresh USB")
        refresh.clicked.connect(self.refresh_drives)
        usb_row.addWidget(refresh)

        usb_layout.addLayout(usb_row)
        layout.addWidget(usb_panel)

        # ISO selection
        iso_panel = QFrame()
        iso_panel.setObjectName("panel")
        iso_layout = QVBoxLayout(iso_panel)
        iso_layout.addWidget(QLabel("STEP 2 — SELECT WINDOWS ISO FILES"))

        self.iso_labels = {}

        for name in self.iso_files:
            row = QHBoxLayout()
            label = QLabel(name + ": Not selected")
            label.setWordWrap(True)
            self.iso_labels[name] = label

            button = QPushButton("Select ISO")
            button.clicked.connect(
                lambda checked=False, n=name: self.select_iso(n)
            )

            row.addWidget(label, 1)
            row.addWidget(button)
            iso_layout.addLayout(row)

        layout.addWidget(iso_panel)

        # Ventoy selection
        ventoy_panel = QFrame()
        ventoy_panel.setObjectName("panel")
        ventoy_layout = QVBoxLayout(ventoy_panel)

        ventoy_layout.addWidget(QLabel("STEP 3 — VENTOY ENGINE"))

        self.ventoy_label = QLabel("Ventoy2Disk.exe: Not selected")
        self.ventoy_label.setWordWrap(True)
        ventoy_layout.addWidget(self.ventoy_label)

        ventoy_button = QPushButton("Select Ventoy2Disk.exe")
        ventoy_button.clicked.connect(self.select_ventoy)
        ventoy_layout.addWidget(ventoy_button)

        layout.addWidget(ventoy_panel)

        # Action buttons
        self.install_button = QPushButton(
            "1. INSTALL VENTOY ON USB"
        )
        self.install_button.clicked.connect(self.install_ventoy)
        layout.addWidget(self.install_button)

        self.copy_button = QPushButton(
            "2. COPY WINDOWS ISO FILES TO USB"
        )
        self.copy_button.setObjectName("gold")
        self.copy_button.clicked.connect(self.copy_isos)
        layout.addWidget(self.copy_button)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.status = QLabel(
            "Ready. Select your USB, ISO files and Ventoy engine."
        )
        self.status.setWordWrap(True)
        self.status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status)

        footer = QLabel("Developed by Babar Nazeer | 03056673257")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color:#d9b85b; padding:8px;")
        layout.addWidget(footer)

        self.ventoy_exe = ""
        self.refresh_drives()

    def refresh_drives(self):
        self.usb_combo.clear()

        if os.name != "nt":
            self.status.setText("This application requires Windows.")
            return

        try:
            command = [
                "powershell", "-NoProfile", "-Command",
                "Get-CimInstance Win32_LogicalDisk "
                "| Where-Object {$_.DriveType -eq 2} "
                "| ForEach-Object { $_.DeviceID + ' - ' + $_.VolumeName }"
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=15
            )

            for line in result.stdout.splitlines():
                if line.strip():
                    self.usb_combo.addItem(line.strip())

            if self.usb_combo.count() == 0:
                self.status.setText("No removable USB drive detected.")
            else:
                self.status.setText("USB drives detected.")

        except Exception as e:
            self.status.setText("USB detection error: " + str(e))

    def select_iso(self, name):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select " + name + " ISO",
            "",
            "ISO Files (*.iso)"
        )

        if path:
            self.iso_files[name] = path
            self.iso_labels[name].setText(
                name + ": " + os.path.basename(path)
            )

    def select_ventoy(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Ventoy2Disk.exe",
            "",
            "Windows Application (*.exe)"
        )

        if path:
            if os.path.basename(path).lower() != "ventoy2disk.exe":
                QMessageBox.warning(
                    self, "Wrong file",
                    "Please select the official Ventoy2Disk.exe."
                )
                return

            self.ventoy_exe = path
            self.ventoy_label.setText(
                "Ventoy2Disk.exe: " + path
            )

    def selected_drive(self):
        value = self.usb_combo.currentText()

        if not value:
            return ""

        return value.split(" - ")[0].strip()

    def install_ventoy(self):
        drive = self.selected_drive()

        if not drive:
            QMessageBox.warning(
                self, "USB missing",
                "Please connect and select a USB drive."
            )
            return

        if not self.ventoy_exe or not os.path.isfile(self.ventoy_exe):
            QMessageBox.warning(
                self, "Ventoy missing",
                "Please select the official Ventoy2Disk.exe."
            )
            return

        answer = QMessageBox.warning(
            self,
            "IMPORTANT DATA WARNING",
            f"Ventoy installation can erase ALL data on the USB.\n\n"
            f"Selected drive: {drive}\n\n"
            "Back up your USB first. Make absolutely sure this is "
            "the correct USB drive.\n\nContinue to open Ventoy installer?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            return

        try:
            # Open official Ventoy installer with administrator permission.
            result = ctypes.windll.shell32.ShellExecuteW(
                None,
                "runas",
                self.ventoy_exe,
                "",
                os.path.dirname(self.ventoy_exe),
                1
            )

            if result <= 32:
                raise RuntimeError("Could not start Ventoy installer.")

            QMessageBox.information(
                self,
                "Ventoy opened",
                "Ventoy installer has been opened.\n\n"
                "Check the selected USB drive carefully inside Ventoy, "
                "then install it there.\n\n"
                "After Ventoy installation finishes, return here "
                "and press the COPY ISO button."
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Error", str(e)
            )

    def copy_isos(self):
        drive = self.selected_drive()

        if not drive or not os.path.isdir(drive + "\\"):
            QMessageBox.warning(
                self, "USB missing",
                "Please select a connected USB drive."
            )
            return

        selected = [
            (name, path)
            for name, path in self.iso_files.items()
            if path
        ]

        if not selected:
            QMessageBox.warning(
                self, "ISO missing",
                "Please select at least one Windows ISO."
            )
            return

        for name, path in selected:
            if not os.path.isfile(path):
                QMessageBox.warning(
                    self, "File missing",
                    name + " ISO file cannot be found."
                )
                return

        answer = QMessageBox.question(
            self,
            "Confirm ISO Copy",
            "Copy selected Windows ISO files to:\n"
            + drive + "\\\n\n"
            "This will not install Ventoy or format the USB.\n"
            "Continue?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            return

        try:
            self.copy_button.setEnabled(False)
            self.progress.setValue(0)

            total = len(selected)

            for index, (name, path) in enumerate(selected, start=1):
                filename = os.path.basename(path)
                destination = os.path.join(drive + "\\", filename)

                self.status.setText("Copying " + name + "...")
                QApplication.processEvents()

                shutil.copy2(path, destination)

                self.progress.setValue(int(index * 100 / total))
                QApplication.processEvents()

            self.status.setText("All selected ISO files copied successfully!")

            QMessageBox.information(
                self,
                "Success",
                "Windows ISO files copied successfully!\n\n"
                "Safely eject the USB before using it."
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Copy error", str(e)
            )
            self.status.setText("Copy failed.")

        finally:
            self.copy_button.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
