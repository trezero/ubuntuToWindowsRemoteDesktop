# RemoteDesk Manager

A PySide6 desktop application for managing and launching remote desktop
connections (RDP, SSH) from Ubuntu Linux to Windows, Linux, and macOS systems.

![Screenshot placeholder](assets/screenshot.png)

---

## Prerequisites

- **Ubuntu 22.04** (or compatible Debian-based distribution)
- **Miniconda / Anaconda** with a `remotedesk` environment
- **Python 3.10+**
- **FreeRDP** (`xfreerdp`) for RDP connections
- **A secure keyring backend** (gnome-keyring, KWallet, etc.)

### System packages

```bash
sudo apt update
sudo apt install \
    freerdp2-x11 \
    gnome-keyring \
    libsecret-1-0 \
    openssh-client
```

On Ubuntu 24.04+, FreeRDP 3.x is available instead:

```bash
sudo apt install freerdp3-x11
```

---

## Installation

### 1. Clone the repository

```bash
git clone <repo-url> ~/projects/ubuntuToWindowsRemoteDesktop
cd ~/projects/ubuntuToWindowsRemoteDesktop
```

### 2. Create the conda environment

```bash
conda create -n remotedesk python=3.10 -y
conda activate remotedesk
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install the desktop launcher

```bash
chmod +x install.sh
./install.sh
```

This copies a `.desktop` file into `~/.local/share/applications/` so the app
appears in your application menu.

---

## Usage

### From the application menu

Search for **RemoteDesk Manager** in your desktop environment's app launcher.

### From the command line

```bash
conda activate remotedesk
python app/main.py
```

### CLI flags

| Flag        | Description                                      |
|-------------|--------------------------------------------------|
| `--version` | Print `RemoteDesk Manager v<version>` and exit   |
| `--help`    | Show usage information                           |

---

## FreeRDP version notes

RemoteDesk Manager supports both FreeRDP 2.x and 3.x. The version is
auto-detected at startup.

| Ubuntu version | FreeRDP | Package            |
|----------------|---------|--------------------|
| 22.04 LTS      | 2.x     | `freerdp2-x11`    |
| 24.04 LTS+     | 3.x     | `freerdp3-x11`    |

Key differences handled automatically:

- **Certificate handling**: `--cert-ignore` (v2) vs `--cert:ignore` (v3)
- **Binary name**: `xfreerdp` (v2) vs `xfreerdp3` (v3)

---

## Known tradeoffs

- **RDP password visibility**: The xfreerdp password is passed via the `/p:`
  command-line flag, which is briefly visible in `/proc/<pid>/cmdline`. This is
  the standard approach used by Linux RDP managers (including Remmina). There is
  no stdin-based alternative in FreeRDP 2.x.

- **macOS VNC**: VNC connections to macOS systems are not yet implemented in
  v1. The UI allows adding macOS entries but connecting will show an error.

---

## Troubleshooting

### Keyring: "Insecure Keyring Backend" error

The app requires a secure keyring (gnome-keyring or KWallet). If you see this
error:

```bash
sudo apt install gnome-keyring
# Log out and back in, or run:
eval "$(dbus-launch --sh-syntax)"
```

For headless / SSH sessions, you may need to unlock the keyring manually:

```bash
echo "" | gnome-keyring-daemon --unlock
```

### PySide6: Wayland vs X11

PySide6 supports Wayland natively. If you encounter rendering issues, force
X11 mode:

```bash
QT_QPA_PLATFORM=xcb python app/main.py
```

### Missing dependencies at startup

Run `install.sh` to verify all Python packages are importable. For system
packages:

```bash
# Check FreeRDP
xfreerdp --version

# Check SSH
ssh -V

# Check keyring tools
python -c "import keyring; print(keyring.get_keyring())"
```

### Database issues

The SQLite database is stored at `~/.local/share/remotedesk-manager/systems.db`.
To reset it, delete the file and restart the app:

```bash
rm ~/.local/share/remotedesk-manager/systems.db
```

---

## Project structure

```
ubuntuToWindowsRemoteDesktop/
├── app/
│   ├── __init__.py              # Package init, __version__
│   ├── config.py                # Paths, constants, defaults
│   ├── main.py                  # Application entry point
│   ├── db/
│   │   ├── init_db.py           # Table creation
│   │   └── session.py           # SQLAlchemy engine & session
│   ├── models/
│   │   └── system_entry.py      # ORM model for saved systems
│   ├── services/
│   │   ├── connection_service.py    # RDP/SSH command builder
│   │   ├── credential_service.py    # Keyring integration
│   │   ├── dependency_service.py    # External tool checks
│   │   ├── freerdp_detector.py      # FreeRDP binary detection
│   │   └── settings_service.py      # QSettings persistence
│   ├── ui/
│   │   └── main_window.py       # Main application window
│   └── utils/
│       ├── paths.py             # Path utilities
│       ├── screen_info.py       # Screen resolution detection
│       ├── terminal_launcher.py # Terminal emulator helpers
│       └── validators.py        # Input validation
├── assets/
│   └── icon.svg                 # Application icon
├── install.sh                   # Desktop launcher installer
├── remotedesk_manager.desktop   # Freedesktop launcher file
├── requirements.txt             # Python dependencies
└── README.md
```

---

## License

*License information to be added.*
