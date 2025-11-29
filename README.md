# PackageParty

A simple GUI for selecting and installing Arch Linux packages. Check boxes instead of typing commands.

## Features

- Browse packages by category
- Search for specific packages
- Supports pacman, yay, and paru
- Save and load package selections
- Warns you when selecting AUR packages with pacman

## Included Categories

- Desktop Environments (GNOME, KDE, XFCE, i3, Hyprland, etc.)
- Display Managers
- Web Browsers
- Terminal Emulators
- File Managers
- Text Editors & IDEs
- Development Tools
- Multimedia
- Office & Productivity
- Gaming
- System Utilities
- Networking
- Fonts
- Communication
- Security
- Shells & CLI Tools

## Installation

```bash
sudo pacman -S python python-pyqt5
```

Or with Tkinter as fallback:

```bash
sudo pacman -S python tk
```

## Usage

```bash
python arch_package_installer.py
```

1. Browse categories using the tabs
2. Check the packages you want
3. Select your package manager (pacman/yay/paru)
4. Click "Install Selected" or "Generate Command"

### Save/Load Config

Save your package selection to a JSON file and load it on another machine or after a reinstall.

## AUR Packages

Packages marked with "(AUR)" require an AUR helper like yay or paru. The app will warn you if you try to install AUR packages with pacman.

## Adding Packages

Edit `PACKAGE_CATEGORIES` in the script:

```python
"Category Name": {
    "description": "Category description",
    "packages": {
        "package-name": "Package description",
    }
}
```

## Requirements

- Python 3
- PyQt5 (preferred) or Tkinter

## License

MIT
# archangel
