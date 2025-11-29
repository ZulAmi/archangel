#!/usr/bin/env python3
"""
Arch Linux Package Installer GUI
A graphical interface to help users select and install packages without typing commands manually.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Set, Any

# Try PyQt5 first (preferred), fall back to Tkinter
try:
    from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QTabWidget, QCheckBox, QScrollArea, QPushButton,
        QLabel, QLineEdit, QTextEdit, QMessageBox, QProgressBar,
        QSplitter, QGridLayout, QComboBox, QFileDialog
    )
    from PyQt5.QtCore import Qt
    from PyQt5.QtGui import QFont
    USE_PYQT = True
    USE_TK = False
except ImportError:
    USE_PYQT = False
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, scrolledtext, filedialog
        USE_TK = True
    except ImportError:
        USE_TK = False
        print("Error: Neither PyQt5 nor Tkinter is installed.")
        print("Install PyQt5: sudo pacman -S python-pyqt5")
        print("Or Tkinter: sudo pacman -S tk")
        sys.exit(1)


# AUR-only packages (cannot be installed with pacman directly)
AUR_PACKAGES = {
    "brave-bin", "google-chrome", "librewolf-bin", "sublime-text-4",
    "zed-editor", "spotify", "onlyoffice-bin", "notion-app",
    "proton-ge-custom-bin", "heroic-games-launcher-bin", "snapd",
    "yay", "paru", "slack-desktop", "zoom", "teams-for-linux", "bottles"
}


# Package categories with common packages
PACKAGE_CATEGORIES = {
    "Desktop Environments": {
        "description": "Full desktop environment suites",
        "packages": {
            "gnome": "GNOME Desktop Environment",
            "plasma-meta": "KDE Plasma Desktop",
            "xfce4": "XFCE4 Desktop Environment",
            "cinnamon": "Cinnamon Desktop",
            "mate": "MATE Desktop Environment",
            "lxqt": "LXQt Desktop Environment",
            "budgie-desktop": "Budgie Desktop",
            "deepin": "Deepin Desktop Environment",
            "i3-wm": "i3 Tiling Window Manager",
            "sway": "Sway Wayland Compositor",
            "hyprland": "Hyprland Dynamic Tiling WM",
            "openbox": "Openbox Window Manager",
            "awesome": "Awesome Window Manager",
            "bspwm": "BSPWM Tiling WM",
        }
    },
    "Display Managers": {
        "description": "Login screen managers",
        "packages": {
            "gdm": "GNOME Display Manager",
            "sddm": "Simple Desktop Display Manager",
            "lightdm": "Light Display Manager",
            "lightdm-gtk-greeter": "LightDM GTK Greeter",
            "ly": "TUI Display Manager",
            "lxdm": "LXDE Display Manager",
        }
    },
    "Web Browsers": {
        "description": "Internet browsers",
        "packages": {
            "firefox": "Mozilla Firefox",
            "chromium": "Chromium Browser",
            "brave-bin": "Brave Browser (AUR)",
            "google-chrome": "Google Chrome (AUR)",
            "vivaldi": "Vivaldi Browser",
            "opera": "Opera Browser",
            "librewolf-bin": "LibreWolf (AUR)",
            "torbrowser-launcher": "Tor Browser Launcher",
            "qutebrowser": "Keyboard-driven Browser",
        }
    },
    "Terminal Emulators": {
        "description": "Terminal applications",
        "packages": {
            "alacritty": "Alacritty GPU Terminal",
            "kitty": "Kitty Terminal",
            "terminator": "Terminator",
            "tilix": "Tilix Terminal",
            "konsole": "KDE Konsole",
            "gnome-terminal": "GNOME Terminal",
            "xfce4-terminal": "XFCE Terminal",
            "st": "Suckless Terminal",
            "foot": "Wayland Terminal",
            "wezterm": "WezTerm",
        }
    },
    "File Managers": {
        "description": "File management applications",
        "packages": {
            "nautilus": "GNOME Files",
            "dolphin": "KDE Dolphin",
            "thunar": "XFCE Thunar",
            "nemo": "Nemo File Manager",
            "pcmanfm": "PCManFM",
            "ranger": "Ranger CLI File Manager",
            "lf": "LF Terminal File Manager",
            "mc": "Midnight Commander",
            "nnn": "NNN File Manager",
            "yazi": "Yazi Terminal File Manager",
        }
    },
    "Text Editors & IDEs": {
        "description": "Code and text editors",
        "packages": {
            "vim": "Vim Editor",
            "neovim": "Neovim",
            "emacs": "GNU Emacs",
            "code": "Visual Studio Code (OSS)",
            "sublime-text-4": "Sublime Text 4 (AUR)",
            "gedit": "GNOME Text Editor",
            "kate": "KDE Kate Editor",
            "mousepad": "XFCE Mousepad",
            "nano": "GNU Nano",
            "helix": "Helix Editor",
            "zed-editor": "Zed Editor (AUR)",
        }
    },
    "Development Tools": {
        "description": "Programming and development",
        "packages": {
            "git": "Git Version Control",
            "base-devel": "Base Development Tools",
            "gcc": "GNU C Compiler",
            "clang": "LLVM C Compiler",
            "cmake": "CMake Build System",
            "meson": "Meson Build System",
            "python": "Python 3",
            "python-pip": "Python Pip",
            "nodejs": "Node.js",
            "npm": "Node Package Manager",
            "rust": "Rust Programming Language",
            "go": "Go Programming Language",
            "docker": "Docker Containers",
            "docker-compose": "Docker Compose",
            "podman": "Podman Containers",
        }
    },
    "Multimedia": {
        "description": "Audio, video, and graphics",
        "packages": {
            "vlc": "VLC Media Player",
            "mpv": "MPV Media Player",
            "gimp": "GNU Image Manipulation",
            "inkscape": "Inkscape Vector Graphics",
            "kdenlive": "KDE Video Editor",
            "obs-studio": "OBS Studio",
            "audacity": "Audacity Audio Editor",
            "blender": "Blender 3D",
            "krita": "Krita Digital Painting",
            "darktable": "Darktable Photo Editor",
            "rhythmbox": "Rhythmbox Music Player",
            "spotify-launcher": "Spotify Launcher",
            "spotify": "Spotify (AUR)",
            "ffmpeg": "FFmpeg Media Tools",
        }
    },
    "Office & Productivity": {
        "description": "Office applications",
        "packages": {
            "libreoffice-fresh": "LibreOffice Fresh",
            "libreoffice-still": "LibreOffice Still",
            "onlyoffice-bin": "OnlyOffice (AUR)",
            "okular": "KDE Document Viewer",
            "evince": "GNOME Document Viewer",
            "thunderbird": "Thunderbird Email",
            "obsidian": "Obsidian Notes",
            "notion-app": "Notion (AUR)",
            "calibre": "Calibre E-book Manager",
        }
    },
    "Gaming": {
        "description": "Gaming platforms and tools",
        "packages": {
            "steam": "Steam Gaming Platform",
            "lutris": "Lutris Game Manager",
            "wine": "Wine Compatibility Layer",
            "wine-staging": "Wine Staging",
            "winetricks": "Winetricks",
            "gamemode": "Feral GameMode",
            "mangohud": "MangoHud Overlay",
            "proton-ge-custom-bin": "Proton GE (AUR)",
            "heroic-games-launcher-bin": "Heroic Games Launcher (AUR)",
            "bottles": "Bottles Wine Manager (AUR)",
        }
    },
    "System Utilities": {
        "description": "System tools and utilities",
        "packages": {
            "htop": "Htop Process Viewer",
            "btop": "Btop Resource Monitor",
            "neofetch": "Neofetch System Info",
            "fastfetch": "Fastfetch System Info",
            "baobab": "Disk Usage Analyzer",
            "gparted": "GParted Partition Editor",
            "timeshift": "Timeshift Backup",
            "tlp": "TLP Power Management",
            "powertop": "PowerTOP",
            "flatpak": "Flatpak Package Manager",
            "snapd": "Snap Package Manager (AUR)",
            "yay": "Yay AUR Helper (AUR)",
            "paru": "Paru AUR Helper (AUR)",
            "reflector": "Mirrorlist Manager",
        }
    },
    "Networking": {
        "description": "Network tools and applications",
        "packages": {
            "networkmanager": "NetworkManager",
            "network-manager-applet": "NM Applet",
            "bluez": "Bluetooth Support",
            "bluez-utils": "Bluetooth Utilities",
            "blueman": "Bluetooth Manager",
            "openssh": "OpenSSH",
            "curl": "cURL",
            "wget": "Wget",
            "rsync": "Rsync",
            "filezilla": "FileZilla FTP",
            "remmina": "Remmina Remote Desktop",
            "wireguard-tools": "WireGuard VPN",
            "openvpn": "OpenVPN",
        }
    },
    "Fonts": {
        "description": "System fonts",
        "packages": {
            "ttf-dejavu": "DejaVu Fonts",
            "ttf-liberation": "Liberation Fonts",
            "noto-fonts": "Google Noto Fonts",
            "noto-fonts-emoji": "Noto Emoji Fonts",
            "ttf-fira-code": "Fira Code",
            "ttf-jetbrains-mono": "JetBrains Mono",
            "ttf-hack": "Hack Font",
            "ttf-cascadia-code": "Cascadia Code",
            "ttf-nerd-fonts-symbols": "Nerd Fonts Symbols",
            "ttf-meslo-nerd": "Meslo Nerd Font",
        }
    },
    "Communication": {
        "description": "Chat and communication apps",
        "packages": {
            "discord": "Discord",
            "telegram-desktop": "Telegram Desktop",
            "signal-desktop": "Signal Desktop",
            "slack-desktop": "Slack (AUR)",
            "element-desktop": "Element Matrix Client",
            "zoom": "Zoom (AUR)",
            "teams-for-linux": "Microsoft Teams (AUR)",
            "hexchat": "HexChat IRC",
            "irssi": "Irssi IRC Client",
        }
    },
    "Security": {
        "description": "Security and privacy tools",
        "packages": {
            "ufw": "Uncomplicated Firewall",
            "gufw": "UFW GUI",
            "firewalld": "FirewallD",
            "keepassxc": "KeePassXC Password Manager",
            "bitwarden": "Bitwarden Password Manager",
            "gnupg": "GnuPG Encryption",
            "veracrypt": "VeraCrypt Encryption",
            "clamav": "ClamAV Antivirus",
            "fail2ban": "Fail2Ban",
            "firejail": "Firejail Sandbox",
        }
    },
    "Shells & CLI Tools": {
        "description": "Shells and command-line utilities",
        "packages": {
            "zsh": "Z Shell",
            "fish": "Fish Shell",
            "bash-completion": "Bash Completion",
            "zsh-autosuggestions": "Zsh Autosuggestions",
            "zsh-syntax-highlighting": "Zsh Syntax Highlighting",
            "starship": "Starship Prompt",
            "tmux": "Tmux Terminal Multiplexer",
            "screen": "GNU Screen",
            "fzf": "Fuzzy Finder",
            "ripgrep": "Ripgrep Search",
            "fd": "FD Find Alternative",
            "bat": "Bat Cat Alternative",
            "exa": "Exa ls Alternative",
            "eza": "Eza ls Alternative",
            "zoxide": "Zoxide CD Alternative",
            "thefuck": "TheFuck Command Corrector",
        }
    },
}


class PackageInstallerPyQt(QMainWindow):
    """PyQt5-based Package Installer GUI"""
    
    def __init__(self):
        super().__init__()
        self.selected_packages: Set[str] = set()
        self.checkboxes: Dict[str, QCheckBox] = {}
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Arch Linux Package Installer")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(900, 600)
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        
        # Header
        header = QLabel("🐧 Arch Linux Package Installer")
        header.setFont(QFont("Sans", 18, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("color: #1793d1; padding: 10px;")
        main_layout.addWidget(header)
        
        # Search bar
        search_layout = QHBoxLayout()
        search_label = QLabel("🔍 Search:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type to filter packages...")
        self.search_input.textChanged.connect(self.filter_packages)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        main_layout.addLayout(search_layout)
        
        # Create splitter for tabs and output
        splitter = QSplitter(Qt.Vertical)
        
        # Tab widget for categories
        self.tab_widget = QTabWidget()
        self.create_category_tabs()
        splitter.addWidget(self.tab_widget)
        
        # Output section
        output_widget = QWidget()
        output_layout = QVBoxLayout(output_widget)
        
        output_label = QLabel("📋 Selected Packages & Output:")
        output_label.setFont(QFont("Sans", 10, QFont.Bold))
        output_layout.addWidget(output_label)
        
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setMaximumHeight(150)
        self.output_text.setStyleSheet("background-color: #1e1e1e; color: #00ff00; font-family: monospace;")
        output_layout.addWidget(self.output_text)
        
        splitter.addWidget(output_widget)
        splitter.setSizes([600, 150])
        
        main_layout.addWidget(splitter)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)
        
        # Bottom buttons
        button_layout = QHBoxLayout()
        
        # Selected count label
        self.count_label = QLabel("Selected: 0 packages")
        self.count_label.setFont(QFont("Sans", 10))
        button_layout.addWidget(self.count_label)
        
        button_layout.addStretch()
        
        # Helper selection dropdown
        helper_layout = QHBoxLayout()
        helper_label = QLabel("Install with:")
        self.helper_combo = QComboBox()
        self.helper_combo.addItems(["pacman", "yay", "paru"])
        helper_layout.addWidget(helper_label)
        helper_layout.addWidget(self.helper_combo)
        button_layout.addLayout(helper_layout)
        
        # Buttons
        select_all_btn = QPushButton("Select All")
        select_all_btn.clicked.connect(self.select_all)
        
        deselect_all_btn = QPushButton("Deselect All")
        deselect_all_btn.clicked.connect(self.deselect_all)
        
        # Save/Load buttons
        save_btn = QPushButton("💾 Save Config")
        save_btn.clicked.connect(self.save_config)
        save_btn.setStyleSheet(
            "background-color: #2d7d46; color: white; padding: 8px 16px;")
        
        load_btn = QPushButton("📂 Load Config")
        load_btn.clicked.connect(self.load_config)
        load_btn.setStyleSheet(
            "background-color: #7d6d2d; color: white; padding: 8px 16px;")
        
        generate_btn = QPushButton("📋 Generate Command")
        generate_btn.clicked.connect(self.generate_command)
        generate_btn.setStyleSheet(
            "background-color: #4a90d9; color: white; padding: 8px 16px;")
        
        install_btn = QPushButton("⚡ Install Selected")
        install_btn.clicked.connect(self.install_packages)
        install_btn.setStyleSheet(
            "background-color: #1793d1; color: white; "
            "padding: 8px 16px; font-weight: bold;")
        
        button_layout.addWidget(select_all_btn)
        button_layout.addWidget(deselect_all_btn)
        button_layout.addWidget(save_btn)
        button_layout.addWidget(load_btn)
        button_layout.addWidget(generate_btn)
        button_layout.addWidget(install_btn)
        
        main_layout.addLayout(button_layout)
        
        # Apply dark theme
        self.apply_dark_theme()
    
    def apply_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2b2b2b;
            }
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QTabWidget::pane {
                border: 1px solid #444;
                background-color: #2b2b2b;
            }
            QTabBar::tab {
                background-color: #3c3c3c;
                color: #ffffff;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background-color: #1793d1;
            }
            QCheckBox {
                color: #ffffff;
                padding: 4px;
            }
            QCheckBox:hover {
                background-color: #3c3c3c;
            }
            QLineEdit {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #555;
                padding: 6px;
                border-radius: 4px;
            }
            QPushButton {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #555;
                padding: 6px 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #4c4c4c;
            }
            QScrollArea {
                border: none;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #444;
                margin-top: 10px;
                padding-top: 10px;
                border-radius: 4px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QComboBox {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #555;
                padding: 4px;
                border-radius: 4px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3c3c3c;
                color: #ffffff;
                selection-background-color: #1793d1;
            }
            QProgressBar {
                border: 1px solid #555;
                border-radius: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #1793d1;
            }
        """)
    
    def create_category_tabs(self):
        for category, data in PACKAGE_CATEGORIES.items():
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            
            container = QWidget()
            layout = QGridLayout(container)
            layout.setSpacing(8)
            
            # Add description
            desc_label = QLabel(f"📦 {data['description']}")
            desc_label.setStyleSheet("color: #888; padding: 5px;")
            layout.addWidget(desc_label, 0, 0, 1, 3)
            
            row = 1
            col = 0
            for pkg_name, pkg_desc in data["packages"].items():
                checkbox = QCheckBox(f"{pkg_name}\n  {pkg_desc}")
                checkbox.setToolTip(f"Package: {pkg_name}\n{pkg_desc}")
                checkbox.stateChanged.connect(lambda state, pkg=pkg_name: self.toggle_package(pkg, state))
                
                self.checkboxes[pkg_name] = checkbox
                layout.addWidget(checkbox, row, col)
                
                col += 1
                if col > 2:
                    col = 0
                    row += 1
            
            # Add stretch at bottom
            layout.setRowStretch(row + 1, 1)
            
            scroll.setWidget(container)
            self.tab_widget.addTab(scroll, category)
    
    def toggle_package(self, package: str, state: int):
        if state == Qt.Checked:
            self.selected_packages.add(package)
        else:
            self.selected_packages.discard(package)
        self.update_count()
    
    def update_count(self):
        count = len(self.selected_packages)
        self.count_label.setText(f"Selected: {count} package{'s' if count != 1 else ''}")
    
    def filter_packages(self, text: str):
        text = text.lower()
        for pkg_name, checkbox in self.checkboxes.items():
            visible = text in pkg_name.lower() or text in checkbox.text().lower()
            checkbox.setVisible(visible)
    
    def select_all(self):
        for pkg_name, checkbox in self.checkboxes.items():
            if checkbox.isVisible():
                checkbox.setChecked(True)
    
    def deselect_all(self):
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(False)
    
    def generate_command(self):
        if not self.selected_packages:
            QMessageBox.warning(self, "No Packages", "Please select at least one package.")
            return
        
        helper = self.helper_combo.currentText()
        
        # Check for AUR packages when using pacman
        aur_selected = self.selected_packages & AUR_PACKAGES
        official_packages = self.selected_packages - AUR_PACKAGES
        
        if helper == "pacman" and aur_selected:
            QMessageBox.warning(self, "AUR Packages Detected",
                f"The following packages are AUR-only and cannot be installed with pacman:\n\n"
                f"{', '.join(sorted(aur_selected))}\n\n"
                "Please use 'yay' or 'paru' instead, or deselect these packages.")
            return
        
        packages = " ".join(sorted(self.selected_packages))
        
        if helper == "pacman":
            command = f"sudo pacman -S {packages}"
        else:
            command = f"{helper} -S {packages}"
        
        self.output_text.setPlainText(f"Generated command:\n\n{command}")
        
        # Show package breakdown
        if aur_selected and official_packages:
            self.output_text.append(f"\n\n📦 Official packages: {len(official_packages)}")
            self.output_text.append(f"📦 AUR packages: {len(aur_selected)}")
        
        # Copy to clipboard
        clipboard = QApplication.clipboard()
        clipboard.setText(command)
        
        QMessageBox.information(self, "Command Generated", 
            "Command has been generated and copied to clipboard!\n\n"
            "You can paste it in your terminal with Ctrl+V")
    
    def install_packages(self):
        if not self.selected_packages:
            QMessageBox.warning(self, "No Packages", "Please select at least one package.")
            return
        
        helper = self.helper_combo.currentText()
        
        # Check for AUR packages when using pacman
        aur_selected = self.selected_packages & AUR_PACKAGES
        
        if helper == "pacman" and aur_selected:
            QMessageBox.warning(self, "AUR Packages Detected",
                f"The following packages are AUR-only and cannot be installed with pacman:\n\n"
                f"{', '.join(sorted(aur_selected))}\n\n"
                "Please use 'yay' or 'paru' instead, or deselect these packages.")
            return
        
        packages = " ".join(sorted(self.selected_packages))
        
        # Show confirmation with package breakdown
        aur_count = len(aur_selected)
        official_count = len(self.selected_packages) - aur_count
        
        confirm_msg = f"Install {len(self.selected_packages)} package(s) using {helper}?"
        if aur_count > 0:
            confirm_msg += f"\n\n📦 Official: {official_count} | AUR: {aur_count}"
        confirm_msg += f"\n\nPackages:\n{packages[:500]}{'...' if len(packages) > 500 else ''}"
        
        result = QMessageBox.question(self, "Confirm Installation",
            confirm_msg, QMessageBox.Yes | QMessageBox.No)
        
        if result != QMessageBox.Yes:
            return
        
        if helper == "pacman":
            command = f"sudo pacman -S --noconfirm {packages}"
        else:
            command = f"{helper} -S --noconfirm {packages}"
        
        self.output_text.setPlainText(f"Running: {command}\n\nOpening terminal...")
        
        # Open in terminal
        terminal_commands = [
            f'kitty -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'alacritty -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'gnome-terminal -- bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'konsole -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'xfce4-terminal -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'xterm -e bash -c "{command}; read -p \'Press Enter to close...\'"',
        ]
        
        for term_cmd in terminal_commands:
            try:
                subprocess.Popen(term_cmd, shell=True)
                self.output_text.append(f"\n✓ Opened terminal with installation command")
                return
            except Exception:
                continue
        
        # Fallback - just run in background
        self.output_text.append("\nNo terminal found. Copying command to clipboard instead.")
        clipboard = QApplication.clipboard()
        clipboard.setText(command)
        QMessageBox.information(self, "Terminal Not Found",
            "Could not find a terminal emulator.\n"
            "The command has been copied to your clipboard.\n"
            "Please open a terminal and paste the command.")
    
    def save_config(self):
        """Save selected packages to a JSON config file."""
        if not self.selected_packages:
            QMessageBox.warning(self, "No Packages",
                "Please select at least one package to save.")
            return
        
        # Create config data
        config = {
            "name": "Arch Linux Package Config",
            "created": datetime.now().isoformat(),
            "package_count": len(self.selected_packages),
            "packages": sorted(list(self.selected_packages)),
            "helper": self.helper_combo.currentText()
        }
        
        # Open save dialog
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Package Configuration",
            str(Path.home() / "arch_packages.json"),
            "JSON Files (*.json);;All Files (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    json.dump(config, f, indent=2)
                
                self.output_text.setPlainText(
                    f"✅ Configuration saved to:\n{file_path}\n\n"
                    f"Packages saved: {len(self.selected_packages)}")
                
                QMessageBox.information(self, "Config Saved",
                    f"Saved {len(self.selected_packages)} packages to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Save Error",
                    f"Failed to save configuration:\n{str(e)}")
    
    def load_config(self):
        """Load selected packages from a JSON config file."""
        # Open load dialog
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Load Package Configuration",
            str(Path.home()),
            "JSON Files (*.json);;All Files (*)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r') as f:
                config = json.load(f)
            
            # Validate config
            if "packages" not in config:
                raise ValueError("Invalid config: 'packages' key not found")
            
            packages = config.get("packages", [])
            helper = config.get("helper", "pacman")
            
            # Deselect all first
            self.deselect_all()
            
            # Select packages from config
            loaded_count = 0
            not_found = []
            
            for pkg in packages:
                if pkg in self.checkboxes:
                    self.checkboxes[pkg].setChecked(True)
                    loaded_count += 1
                else:
                    not_found.append(pkg)
            
            # Set helper
            idx = self.helper_combo.findText(helper)
            if idx >= 0:
                self.helper_combo.setCurrentIndex(idx)
            
            # Show results
            msg = f"✅ Loaded {loaded_count} packages from config"
            if not_found:
                msg += f"\n\n⚠️ {len(not_found)} packages not in list:\n"
                msg += ", ".join(not_found[:10])
                if len(not_found) > 10:
                    msg += f"... and {len(not_found) - 10} more"
            
            self.output_text.setPlainText(msg)
            
            created = config.get("created", "Unknown")
            QMessageBox.information(self, "Config Loaded",
                f"Loaded {loaded_count} packages\n"
                f"Config created: {created}")
                
        except json.JSONDecodeError:
            QMessageBox.critical(self, "Load Error",
                "Invalid JSON file. Please select a valid config file.")
        except Exception as e:
            QMessageBox.critical(self, "Load Error",
                f"Failed to load configuration:\n{str(e)}")


class PackageInstallerTk:
    """Tkinter-based Package Installer GUI (fallback)"""
    
    def __init__(self):
        self.selected_packages: Set[str] = set()
        self.checkboxes: Dict[str, Any] = {}
        self.checkbox_widgets: Dict[str, Any] = {}
        
        self.root = tk.Tk()
        self.root.title("Arch Linux Package Installer")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)
        
        # Configure dark theme
        self.style = ttk.Style()
        self.root.configure(bg='#2b2b2b')
        
        self.init_ui()
    
    def init_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header = tk.Label(main_frame, text="🐧 Arch Linux Package Installer",
                         font=("Sans", 18, "bold"), fg="#1793d1", bg="#2b2b2b")
        header.pack(pady=10)
        
        # Search frame
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(search_frame, text="🔍 Search:").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_packages)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=50)
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Notebook (tabs)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.create_category_tabs()
        
        # Output frame
        output_frame = ttk.Frame(main_frame)
        output_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(output_frame, text="📋 Selected Packages & Output:").pack(anchor=tk.W)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, height=6, 
                                                      bg="#1e1e1e", fg="#00ff00",
                                                      font=("Monospace", 10))
        self.output_text.pack(fill=tk.X, pady=5)
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Count label
        self.count_var = tk.StringVar(value="Selected: 0 packages")
        count_label = ttk.Label(button_frame, textvariable=self.count_var)
        count_label.pack(side=tk.LEFT, padx=5)
        
        # Helper dropdown
        ttk.Label(button_frame, text="Install with:").pack(side=tk.LEFT, padx=5)
        self.helper_var = tk.StringVar(value="pacman")
        helper_combo = ttk.Combobox(button_frame, textvariable=self.helper_var,
                                    values=["pacman", "yay", "paru"], width=10)
        helper_combo.pack(side=tk.LEFT, padx=5)
        
        # Buttons
        ttk.Button(button_frame, text="Select All",
                   command=self.select_all).pack(side=tk.LEFT, padx=3)
        ttk.Button(button_frame, text="Deselect All",
                   command=self.deselect_all).pack(side=tk.LEFT, padx=3)
        ttk.Button(button_frame, text="💾 Save",
                   command=self.save_config).pack(side=tk.LEFT, padx=3)
        ttk.Button(button_frame, text="📂 Load",
                   command=self.load_config).pack(side=tk.LEFT, padx=3)
        ttk.Button(button_frame, text="📋 Generate",
                   command=self.generate_command).pack(side=tk.LEFT, padx=3)
        ttk.Button(button_frame, text="⚡ Install",
                   command=self.install_packages).pack(side=tk.LEFT, padx=3)
    
    def create_category_tabs(self):
        for category, data in PACKAGE_CATEGORIES.items():
            # Create frame with canvas for scrolling
            tab_frame = ttk.Frame(self.notebook)
            self.notebook.add(tab_frame, text=category)
            
            canvas = tk.Canvas(tab_frame, bg="#2b2b2b", highlightthickness=0)
            scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e, c=canvas: c.configure(scrollregion=c.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Description
            desc_label = ttk.Label(scrollable_frame, text=f"📦 {data['description']}")
            desc_label.grid(row=0, column=0, columnspan=3, sticky="w", pady=5)
            
            row = 1
            col = 0
            for pkg_name, pkg_desc in data["packages"].items():
                var = tk.BooleanVar()
                checkbox = ttk.Checkbutton(scrollable_frame, 
                                           text=f"{pkg_name} - {pkg_desc}",
                                           variable=var,
                                           command=lambda p=pkg_name, v=var: self.toggle_package(p, v))
                checkbox.grid(row=row, column=col, sticky="w", padx=5, pady=2)
                
                self.checkboxes[pkg_name] = var
                self.checkbox_widgets[pkg_name] = checkbox
                
                col += 1
                if col > 2:
                    col = 0
                    row += 1
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Bind mousewheel
            canvas.bind_all("<MouseWheel>", lambda e, c=canvas: c.yview_scroll(int(-1*(e.delta/120)), "units"))
    
    def toggle_package(self, package: str, var: Any) -> None:
        if var.get():
            self.selected_packages.add(package)
        else:
            self.selected_packages.discard(package)
        self.update_count()
    
    def update_count(self):
        count = len(self.selected_packages)
        self.count_var.set(f"Selected: {count} package{'s' if count != 1 else ''}")
    
    def filter_packages(self, *args):
        text = self.search_var.get().lower()
        for pkg_name, widget in self.checkbox_widgets.items():
            if text in pkg_name.lower() or text in widget.cget("text").lower():
                widget.grid()
            else:
                widget.grid_remove()
    
    def select_all(self):
        for pkg_name, var in self.checkboxes.items():
            widget = self.checkbox_widgets[pkg_name]
            if widget.winfo_ismapped():
                var.set(True)
                self.selected_packages.add(pkg_name)
        self.update_count()
    
    def deselect_all(self):
        for pkg_name, var in self.checkboxes.items():
            var.set(False)
        self.selected_packages.clear()
        self.update_count()
    
    def generate_command(self):
        if not self.selected_packages:
            messagebox.showwarning("No Packages", "Please select at least one package.")
            return
        
        helper = self.helper_var.get()
        
        # Check for AUR packages when using pacman
        aur_selected = self.selected_packages & AUR_PACKAGES
        official_packages = self.selected_packages - AUR_PACKAGES
        
        if helper == "pacman" and aur_selected:
            messagebox.showwarning("AUR Packages Detected",
                f"The following packages are AUR-only and cannot be installed with pacman:\n\n"
                f"{', '.join(sorted(aur_selected))}\n\n"
                "Please use 'yay' or 'paru' instead, or deselect these packages.")
            return
        
        packages = " ".join(sorted(self.selected_packages))
        
        if helper == "pacman":
            command = f"sudo pacman -S {packages}"
        else:
            command = f"{helper} -S {packages}"
        
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, f"Generated command:\n\n{command}")
        
        # Show package breakdown
        if aur_selected and official_packages:
            self.output_text.insert(tk.END, f"\n\n📦 Official packages: {len(official_packages)}")
            self.output_text.insert(tk.END, f"\n📦 AUR packages: {len(aur_selected)}")
        
        # Copy to clipboard
        self.root.clipboard_clear()
        self.root.clipboard_append(command)
        
        messagebox.showinfo("Command Generated",
            "Command has been generated and copied to clipboard!\n\n"
            "You can paste it in your terminal with Ctrl+V")
    
    def install_packages(self):
        if not self.selected_packages:
            messagebox.showwarning("No Packages", "Please select at least one package.")
            return
        
        helper = self.helper_var.get()
        
        # Check for AUR packages when using pacman
        aur_selected = self.selected_packages & AUR_PACKAGES
        
        if helper == "pacman" and aur_selected:
            messagebox.showwarning("AUR Packages Detected",
                f"The following packages are AUR-only and cannot be installed with pacman:\n\n"
                f"{', '.join(sorted(aur_selected))}\n\n"
                "Please use 'yay' or 'paru' instead, or deselect these packages.")
            return
        
        packages = " ".join(sorted(self.selected_packages))
        
        # Show confirmation with package breakdown
        aur_count = len(aur_selected)
        official_count = len(self.selected_packages) - aur_count
        
        confirm_msg = f"Install {len(self.selected_packages)} package(s) using {helper}?"
        if aur_count > 0:
            confirm_msg += f"\n\n📦 Official: {official_count} | AUR: {aur_count}"
        confirm_msg += f"\n\nPackages:\n{packages[:500]}{'...' if len(packages) > 500 else ''}"
        
        result = messagebox.askyesno("Confirm Installation", confirm_msg)
        
        if not result:
            return
        
        if helper == "pacman":
            command = f"sudo pacman -S --noconfirm {packages}"
        else:
            command = f"{helper} -S --noconfirm {packages}"
        
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, f"Running: {command}\n\nOpening terminal...")
        
        terminal_commands = [
            f'kitty -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'alacritty -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'gnome-terminal -- bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'konsole -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'xfce4-terminal -e bash -c "{command}; read -p \'Press Enter to close...\'"',
            f'xterm -e bash -c "{command}; read -p \'Press Enter to close...\'"',
        ]
        
        for term_cmd in terminal_commands:
            try:
                subprocess.Popen(term_cmd, shell=True)
                self.output_text.insert(tk.END, "\n\n✓ Opened terminal with installation command")
                return
            except Exception:
                continue
        
        self.output_text.insert(tk.END, "\n\nNo terminal found. Copying command to clipboard instead.")
        self.root.clipboard_clear()
        self.root.clipboard_append(command)
        messagebox.showinfo("Terminal Not Found",
            "Could not find a terminal emulator.\n"
            "The command has been copied to your clipboard.\n"
            "Please open a terminal and paste the command.")
    
    def save_config(self):
        """Save selected packages to a JSON config file."""
        if not self.selected_packages:
            messagebox.showwarning("No Packages",
                "Please select at least one package to save.")
            return
        
        # Create config data
        config = {
            "name": "Arch Linux Package Config",
            "created": datetime.now().isoformat(),
            "package_count": len(self.selected_packages),
            "packages": sorted(list(self.selected_packages)),
            "helper": self.helper_var.get()
        }
        
        # Open save dialog
        file_path = filedialog.asksaveasfilename(
            title="Save Package Configuration",
            initialfile="arch_packages.json",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    json.dump(config, f, indent=2)
                
                self.output_text.delete(1.0, tk.END)
                self.output_text.insert(tk.END,
                    f"✅ Configuration saved to:\n{file_path}\n\n"
                    f"Packages saved: {len(self.selected_packages)}")
                
                messagebox.showinfo("Config Saved",
                    f"Saved {len(self.selected_packages)} packages to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Save Error",
                    f"Failed to save configuration:\n{str(e)}")
    
    def load_config(self):
        """Load selected packages from a JSON config file."""
        # Open load dialog
        file_path = filedialog.askopenfilename(
            title="Load Package Configuration",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r') as f:
                config = json.load(f)
            
            # Validate config
            if "packages" not in config:
                raise ValueError("Invalid config: 'packages' key not found")
            
            packages = config.get("packages", [])
            helper = config.get("helper", "pacman")
            
            # Deselect all first
            self.deselect_all()
            
            # Select packages from config
            loaded_count = 0
            not_found = []
            
            for pkg in packages:
                if pkg in self.checkboxes:
                    self.checkboxes[pkg].set(True)
                    self.selected_packages.add(pkg)
                    loaded_count += 1
                else:
                    not_found.append(pkg)
            
            self.update_count()
            
            # Set helper
            self.helper_var.set(helper)
            
            # Show results
            self.output_text.delete(1.0, tk.END)
            msg = f"✅ Loaded {loaded_count} packages from config"
            if not_found:
                msg += f"\n\n⚠️ {len(not_found)} packages not in list:\n"
                msg += ", ".join(not_found[:10])
                if len(not_found) > 10:
                    msg += f"... and {len(not_found) - 10} more"
            self.output_text.insert(tk.END, msg)
            
            created = config.get("created", "Unknown")
            messagebox.showinfo("Config Loaded",
                f"Loaded {loaded_count} packages\n"
                f"Config created: {created}")
                
        except json.JSONDecodeError:
            messagebox.showerror("Load Error",
                "Invalid JSON file. Please select a valid config file.")
        except Exception as e:
            messagebox.showerror("Load Error",
                f"Failed to load configuration:\n{str(e)}")
    
    def run(self):
        self.root.mainloop()


def main():
    print("=" * 60)
    print("  Arch Linux Package Installer GUI")
    print("=" * 60)
    
    if USE_PYQT:
        print("Using PyQt5 interface...")
        app = QApplication(sys.argv)
        window = PackageInstallerPyQt()
        window.show()
        sys.exit(app.exec_())
    elif USE_TK:
        print("PyQt5 not found, using Tkinter interface...")
        print("For better experience, install PyQt5: sudo pacman -S python-pyqt5")
        app = PackageInstallerTk()
        app.run()
    else:
        print("No GUI toolkit available!")
        sys.exit(1)


if __name__ == "__main__":
    main()
