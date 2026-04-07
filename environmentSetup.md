Set up the development environment on this Ubuntu 22.04 system for building a Python 3.10 + PySide6 desktop application. This must be done before any application code is written.

Important: Do not skip steps or assume tools are already installed. Verify each step before moving on.

## 1. Install Miniconda

- Download the latest Miniconda installer for Linux x86_64 from the official Anaconda repository
- Install it to `~/miniconda3` with defaults, accepting the license non-interactively
- Initialize conda for bash (`conda init bash`)
- Verify `conda --version` works after sourcing the updated shell profile
- Do NOT add conda-forge as a default channel globally — use it per-environment as needed

## 2. Create the project conda environment

- Create a conda environment named `remotedesk` with Python 3.10
- Activate it and verify `python --version` reports 3.10.x
- Install the following Python packages via pip inside the conda env:
  - PySide6 (Qt6 Python bindings for the GUI)
  - SQLAlchemy (ORM for SQLite metadata)
  - keyring (secure credential storage via Secret Service / libsecret)
  - SecretStorage (backend for keyring on Linux/GNOME)
  - Pillow (image handling for icons if needed)
- Verify imports work:
  ```
  python -c "import PySide6; import sqlalchemy; import keyring; print('All imports OK')"
  ```

## 3. Install system-level dependencies via apt

These are required for PySide6, xfreerdp, and desktop integration:

```bash
sudo apt update
sudo apt install -y \
  freerdp2-x11 \
  libxcb-xinerama0 \
  libxcb-cursor0 \
  libxkbcommon0 \
  libgl1-mesa-glx \
  libegl1 \
  libdbus-1-3 \
  gnome-keyring \
  libsecret-1-0 \
  libsecret-1-dev \
  openssh-client \
  gnome-terminal \
  zenity
```

After installation:
- Verify `xfreerdp --version` works and note whether it is FreeRDP 2.x or 3.x
- Verify `ssh -V` works
- Verify `gnome-terminal --version` works
- Check if `xfreerdp3` also exists (some systems have both)

## 4. Verify keyring backend is secure

Run inside the conda env:
```python
python -c "
import keyring
backend = keyring.get_keyring()
print(f'Keyring backend: {backend}')
name = type(backend).__name__
assert 'Plaintext' not in name, 'INSECURE: Plaintext keyring backend detected'
print('Keyring backend is secure')
"
```

If the backend is `PlaintextKeyring`, the GNOME Keyring daemon may not be running. Troubleshoot:
```bash
eval $(dbus-launch --sh-syntax)
gnome-keyring-daemon --unlock --start
```
Then re-test.

## 5. Verify the Wayland/X11 environment for PySide6

This system runs a Wayland session with X11 fallback. Verify PySide6 can create a window:

```python
python -c "
import sys
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv)
from PySide6.QtCore import QSysInfo
print(f'Platform: {app.platformName()}')
screen = app.primaryScreen()
print(f'Screen: {screen.name()} {screen.size().width()}x{screen.size().height()}')
print(f'Device pixel ratio: {screen.devicePixelRatio()}')
app.quit()
print('PySide6 GUI test passed')
"
```

If this fails on Wayland, test with the X11 backend:
```bash
QT_QPA_PLATFORM=xcb python -c "from PySide6.QtWidgets import QApplication; app = QApplication([]); print('xcb OK'); app.quit()"
```

Document which platform backend works and whether `QT_QPA_PLATFORM` needs to be set.

## 6. Create a conda activation script for the project

Create a file at the project root called `activate_env.sh`:

```bash
#!/bin/bash
# Activate the remotedesk conda environment for development
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
eval "$(~/miniconda3/bin/conda shell.bash hook)"
conda activate remotedesk
echo "Environment 'remotedesk' activated (Python $(python --version 2>&1 | cut -d' ' -f2))"
cd "$SCRIPT_DIR"
```

Make it executable: `chmod +x activate_env.sh`

## 7. Summary verification checklist

Before reporting success, confirm ALL of these:

- [ ] `conda --version` works
- [ ] `conda activate remotedesk` works
- [ ] `python --version` inside the env reports 3.10.x
- [ ] `python -c "import PySide6, sqlalchemy, keyring"` succeeds
- [ ] `xfreerdp --version` works (note version: 2.x or 3.x)
- [ ] `ssh -V` works
- [ ] `gnome-terminal --version` works
- [ ] Keyring backend is not Plaintext
- [ ] PySide6 can detect screen resolution (note if Wayland or X11 backend is used)

Report the xfreerdp version number — this is critical for the application prompt since FreeRDP 2.x and 3.x have different flag syntax.

## Troubleshooting

If PySide6 installation fails with missing Qt libraries:
```bash
sudo apt install -y qt6-base-dev libqt6opengl6-dev
```

If `freerdp2-x11` is unavailable, try:
```bash
sudo apt install -y freerdp2-x11 || sudo apt install -y freerdp3-x11
```

If gnome-keyring is not unlocking properly in the session:
```bash
# Check if the keyring daemon is running
ps aux | grep gnome-keyring
# If not, start it
gnome-keyring-daemon --start --components=secrets
```
