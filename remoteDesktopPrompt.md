Build a production-quality desktop application for Ubuntu 22.04 called RemoteDesk Manager.

Prerequisites (verified via environmentSetup.md):
- Conda 26.1.1 is installed at ~/miniconda3
- A conda environment named `remotedesk` with Python 3.10.20 is active
- PySide6 6.10.2, SQLAlchemy 2.0.48, keyring 25.7.0, SecretStorage 3.5.0, and Pillow 12.1.1 are installed via pip in the conda env
- Keyring backend is `SecretService.Keyring` (secure, via gnome-keyring)
- System packages installed: freerdp2-x11, gnome-terminal 3.44.0, OpenSSH 8.9p1, zenity, gnome-keyring
- FreeRDP version: **2.6.1** (2.x) — `xfreerdp3` is not available on Ubuntu 22.04 without a PPA
- PySide6 runs natively on **Wayland** (platform: `wayland`, screen: eDP-1, 1920x1200, devicePixelRatio: 1.0) — `QT_QPA_PLATFORM=xcb` is NOT needed
- Activate the conda environment before starting: `source ~/miniconda3/etc/profile.d/conda.sh && conda activate remotedesk`

Important implementation constraints:
- Do not use Electron. Use Python 3.10 and PySide6 for a lightweight, native-feeling Ubuntu desktop application.
- Use xfreerdp (or xfreerdp3) for Windows connections, and design the launcher so per-system advanced flags can be added later.
- Target Python 3.10 specifically. Do not use Python 3.11+ features (no `tomllib`, no `ExceptionGroup`, no `TaskGroup`).
- All code must run within the `remotedesk` conda environment.

Objective:
Create a local desktop application for Ubuntu 22.04 Desktop that allows users to save, manage, and launch remote connections to Windows, Linux, and macOS systems from a clean graphical interface. The application must integrate with the Ubuntu desktop so it can be launched from the app launcher and pinned to the left sidebar like a normal installed app.

High-level UX:
- The user launches the app from Ubuntu.
- The main window shows a grid of tiles/cards representing saved remote systems.
- Each tile should display:
  - Friendly system name
  - OS type icon and label
  - Hostname or IP address
  - Username
  - Optional notes or tags
  - Connect button
  - Edit action
  - Delete action
- There should be a prominent "+" button to add a new system.
- The app should feel clean, modern, and native enough for Ubuntu desktop use.

Supported connection targets for v1:
- Windows:
  - Use RDP via xfreerdp or xfreerdp3 (detect which is available at runtime)
- Linux:
  - Support SSH terminal launch in v1
  - Architecture should allow VNC or RDP support later
- macOS:
  - Design the model/UI to support it
  - Implement VNC-based screen sharing in v1 only if practical
  - If not practical, stub it cleanly and document it

Security and storage requirements:
- Use SQLite only for non-secret metadata
- Never store raw passwords in SQLite
- Store credentials securely using the Ubuntu keyring / Secret Service API via Python keyring/libsecret integration
- At startup, verify the keyring backend is secure (e.g., `SecretService` or `kwallet`). If the active backend is `PlaintextKeyring` or any insecure fallback, warn the user with a dialog and refuse to store credentials. Log which backend was detected.
- If secure credential storage is not available, fail safely and clearly rather than silently storing secrets insecurely
- Do not expose secrets in logs, error messages, or debug output

SQLite metadata should include at least:
- id
- friendly_name
- system_type (enum: windows, linux, macos)
- hostname
- port
- username
- notes
- tags (comma-separated or JSON list)
- display_preferences (JSON: fullscreen, resolution, dynamic_resize, multi_monitor)
- advanced_flags (JSON: per-system xfreerdp/ssh flags)
- created_at
- updated_at

Connection requirements:

1. Windows / RDP

- This system has FreeRDP **2.6.1** (2.x only). `xfreerdp3` is not available on Ubuntu 22.04 without adding a PPA.
- Use FreeRDP 2.x flag syntax: `/v:host /u:user /p:pass /w:1920 /h:1080 /dynamic-resolution /clipboard /cert-ignore`
- Still implement a FreeRDP version detector that runs once at startup and caches the result, so the app is forward-compatible if 3.x becomes available (e.g., after an OS upgrade to 24.04). FreeRDP 3.x uses `/cert:ignore` instead of `/cert-ignore` and has other flag differences.
- The detector should check for `xfreerdp3` first, then `xfreerdp`, parse the version string, and cache the major version
- Launch xfreerdp using safe subprocess execution with explicit argument arrays (never shell=True)
- Do not build commands by shell string concatenation

- Password handling strategy (security-sensitive):
  - xfreerdp accepts passwords via `/p:password` on the command line, which is briefly visible in the process list (/proc)
  - This is the standard approach used by all major RDP managers on Linux — document this tradeoff in the README
  - Always use subprocess with an argument list (not shell=True) to avoid shell history exposure
  - Never log the password or include it in error messages
  - If a future version of xfreerdp supports stdin password passing, add support for it

- Default RDP flags for a good out-of-box experience:
  - `/sec:nla,tls` — required for connecting to most modern Windows hosts (Windows 10/11, Server 2016+, domain-joined machines)
  - `/cert-ignore` (2.x) — accept certificates on first connection to avoid cryptic TLS errors. For future 3.x support, use `/cert:tofu` instead.
  - `/dynamic-resolution` — allow the remote session to resize with the window
  - `/clipboard` — enable clipboard sharing
  - `/gfx` or `/gfx:RFX` — better graphics pipeline where supported
  - `/f` — fullscreen by default (make configurable per-system)

- Screen resolution strategy:
  - This system runs **Wayland** natively (XDG_SESSION_TYPE=wayland). PySide6 correctly detects the screen via the `wayland` platform plugin (verified: eDP-1, 1920x1200, devicePixelRatio 1.0).
  - Use PySide6 `QScreen` to detect the primary screen resolution. Account for `devicePixelRatio` — on this system it's 1.0 but may differ on HiDPI setups.
  - If `QScreen` reports unreliable values (e.g., 0x0), fall back to reading `xrandr` output.
  - Prefer `/dynamic-resolution` so the session adapts to window resizing, with the detected resolution as the initial `/w:` and `/h:` values.

- Architect support for future per-system advanced flags such as:
  - /dynamic-resolution
  - /multimon
  - /clipboard
  - /gfx
  - /f
  - custom port
  - /gateway (future RD Gateway support)
  - /drive (future drive redirection)
  - /audio (future audio redirection)
- In v1, provide sensible defaults, but structure code so per-system flags can be edited in the UI without redesigning the app. Store advanced flags as a JSON object in SQLite.

2. Linux / SSH

- Launch SSH in a terminal window using gnome-terminal
- Use the modern `gnome-terminal -- ssh -l user -p port host` syntax (NOT the deprecated `-e` flag which produces warnings)
- Detect available terminal emulators in preference order: gnome-terminal, konsole, xfce4-terminal, xterm
- Allow the user to configure their preferred terminal in app settings
- Use stored host, port, and username
- Use safe subprocess execution (argument arrays, not shell strings)
- Keep implementation simple and reliable for v1

3. macOS

- Support VNC client launch if practical (using `vncviewer` or Remmina)
- If not practical for v1, model it cleanly in the UI and backend with a clear "not yet supported" state and a disabled Connect button with tooltip explanation

Desktop integration requirements:
- Include a .desktop launcher file that:
  - Activates the conda environment before launching the app
  - Uses `Exec=bash -c "source ~/miniconda3/etc/profile.d/conda.sh && conda activate remotedesk && python /path/to/app/main.py"`
  - Points to the application icon
  - Sets appropriate categories (Network, RemoteAccess, Utility)
  - Includes StartupWMClass for proper taskbar grouping
- Include an SVG application icon for best scaling across display densities (Wayland HiDPI). Fall back to a 256x256 PNG if SVG generation isn't practical.
- Include installation instructions so the app appears in the Ubuntu launcher and can be pinned to the sidebar
- Include an install script that copies the .desktop file to `~/.local/share/applications/` and validates the icon path

UI requirements:
- Use Python 3.10 + PySide6
- PySide6 renders correctly on Wayland on this system. Only fall back to `QT_QPA_PLATFORM=xcb` if issues are reported at runtime.
- The main window should use a card/tile layout with a responsive grid that adjusts to window width
- Include:
  - "Add System" button (prominent, top of window or floating action button)
  - Search/filter bar that filters tiles by name, hostname, tags, or system type
  - Per-tile: connect, edit, delete actions
  - Toolbar or menu with: Settings, About, Quit
- Use dialogs or forms for add/edit workflows
- Window should remember size and position across sessions (store in app settings via QSettings or SQLite)
- Show useful validation and error dialogs (non-blocking where possible)
- Show friendly messages for:
  - Missing backend tools (with install instructions in the message)
  - Bad credentials (suggest checking password in keyring)
  - Host unreachable (suggest checking hostname/IP and network)
  - Unsupported connection type
  - Connection launch failure (include the exit code if available)
- Include an "About" dialog showing app name, version, and Python/Qt versions
- Support a `--version` CLI flag that prints the version and exits

Connection launching — async behavior:
- Launch all connections (xfreerdp, SSH) asynchronously using QProcess or a background thread so the main UI remains responsive
- Show a brief "Connecting to {name}..." status indicator (statusbar message or transient overlay) while the connection is launching
- If the connection process exits with a non-zero code within the first few seconds, show an error dialog with the exit code and stderr output
- Do not block the main event loop waiting for a connection to complete

Dependency/tool detection:
At startup and before each connection, detect and handle:
- xfreerdp or xfreerdp3 for Windows RDP (note which version)
- ssh client
- gnome-terminal (or configured terminal emulator) for Linux SSH launch
- VNC client (vncviewer, remmina) if macOS/VNC is implemented
If a required tool is missing, show a clear message in the UI that includes the apt install command to fix it. Document all install steps in the README for Ubuntu 22.04.

Technical expectations:
- Use Python 3.10 and PySide6
- Use SQLAlchemy for SQLite access (not raw SQL)
- Use a clean modular project structure
- Prefer maintainable, practical code over clever code
- Include basic logging (to stderr and optionally to `~/.local/share/remotedesk-manager/app.log`)
- Handle errors explicitly with user-friendly messages
- Keep code readable and organized
- Include type hints on public method signatures

Project structure:
The application lives in the repository root (not a subdirectory). Use this structure, refining as needed:

```
README.md
requirements.txt
install.sh
activate_env.sh
remotedesk_manager.desktop
assets/
  icon.svg
  icon.png (fallback)
app/
  __init__.py          (contains __version__ = "1.0.0")
  main.py              (entry point, arg parsing, QApplication setup)
  config.py            (paths, defaults, app metadata)
  models/
    __init__.py
    system_entry.py    (SQLAlchemy model)
  db/
    __init__.py
    session.py         (engine, session factory)
    init_db.py         (create tables, migrations)
  services/
    __init__.py
    credential_service.py   (keyring read/write/delete, backend validation)
    connection_service.py   (build + launch xfreerdp, ssh, vnc commands)
    freerdp_detector.py     (detect xfreerdp version, cache result)
    dependency_service.py   (check for required system tools)
    settings_service.py     (app-level preferences via QSettings or JSON)
  ui/
    __init__.py
    main_window.py     (main window, toolbar, tile grid, search bar)
    add_edit_dialog.py (add/edit system form dialog)
    system_tile.py     (individual card/tile widget)
    about_dialog.py    (about dialog)
    message_helpers.py (reusable error/info/confirm dialogs)
    styles.py          (QSS stylesheets or style constants)
  utils/
    __init__.py
    validators.py      (hostname, port, name validation)
    screen_info.py     (resolution detection, Wayland/X11 aware)
    terminal_launcher.py (detect and launch terminal emulators)
    paths.py           (XDG-compliant data/config paths)
tests/
  __init__.py
  test_validators.py
  test_connection_command_builders.py
  test_freerdp_detector.py
  test_credential_service.py (mock keyring tests)
```

Functional requirements in detail:

A. Home screen
- Display all saved systems as tiles/cards in a responsive grid
- Each tile should include:
  - Friendly name (large, prominent)
  - System type icon (use simple built-in Qt icons or unicode symbols: Windows, Linux, macOS)
  - Hostname/IP
  - Username
  - Optional note preview (truncated to ~50 chars)
  - Connect button (primary action, visually prominent)
  - Edit button (icon or text)
  - Delete button (icon or text, with confirmation dialog)
- If no systems exist yet, show a clean empty state with a welcome message and prominent "Add Your First System" button
- Tiles should be visually distinct by system type (subtle color coding or icon differentiation)

B. Add/edit system dialog
Fields:
- Friendly name (text input)
- System type dropdown: Windows, Linux, macOS
- Hostname or IP (text input)
- Port (numeric input, auto-populated with default for type: 3389 for Windows, 22 for Linux, 5900 for macOS)
- Username (text input)
- Password (password input with show/hide toggle) — save/update action writes to keyring
- Notes (multiline text area)
- Advanced flags (text input or structured editor for JSON key-value pairs)
- Display preferences section (visible when system type is Windows):
  - Fullscreen checkbox
  - Dynamic resolution checkbox
  - Resolution override (width x height, optional)
  - Multi-monitor checkbox

Validation:
- Friendly name required (non-empty after trim)
- Hostname/IP required (basic format validation — no spaces, reasonable characters)
- Username required
- Port must be numeric, 1-65535 if provided
- Show inline validation errors clearly (red text below field, not just a popup)

C. Persistence
- Save metadata in SQLite via SQLAlchemy
- Save credentials in keyring using a consistent key format: `remotedesk-manager/{system_id}`
- Editing a system should preserve existing credentials if the password field is left blank, or update them if a new password is provided
- Deleting a system should remove the associated credential from keyring (no confirmation needed beyond the delete confirmation)
- Database file location: `~/.local/share/remotedesk-manager/systems.db`

D. Connection launching
- Build connection arguments in dedicated service methods, separated by connection type
- Separate command construction from command execution — the builder returns a list of args, the executor runs it
- Include test coverage for connection command builders (test the arg list output, not the actual subprocess)
- Never pass secrets through shell expansion
- xfreerdp password handling: pass via `/p:` in the argument array (subprocess list, not shell). Document the /proc visibility tradeoff in README.
- On connection failure, capture stderr and present a readable error message

E. Settings and future-proofing
- Store user-level app settings in `~/.config/remotedesk-manager/settings.json` or via QSettings:
  - Window geometry (position, size)
  - Preferred terminal emulator
  - Default fullscreen behavior
  - Default dynamic resolution on/off
  - Theme preference (if practical)
- Design for future additions:
  - Tags/groups with visual grouping on home screen
  - Recent connections list
  - Import/export bookmarks (JSON format)
  - Linux VNC/RDP connections
  - macOS support improvements
  - Per-system display settings
  - Multi-monitor preferences
  - SSH key-based auth (no password needed)
  - Connection health check / ping before connect

Acceptance criteria:
- App runs on Ubuntu 22.04 Desktop (verified on Wayland; should also work under X11)
- App can be launched like a normal application from the Ubuntu launcher
- User can add, edit, and delete saved systems
- Saved systems appear as tiles/cards in the main UI
- Credentials are stored in the system keyring, not in SQLite
- Keyring backend is validated as secure at startup
- User can connect to a Windows host using xfreerdp (2.6.1), with correct flags for FreeRDP 2.x (and forward-compatible 3.x detection)
- Windows sessions launch with NLA support and sensible defaults (dynamic resolution, clipboard, certificate handling)
- Windows sessions use screen resolution detection that works correctly on Wayland
- User can launch an SSH session to a Linux host using gnome-terminal (modern syntax, not deprecated -e flag)
- Connections launch asynchronously without freezing the UI
- Missing dependencies are detected and surfaced with install instructions
- App includes --version flag and About dialog
- Codebase is modular and maintainable
- README explains install, usage, dependencies, and known tradeoffs clearly

What I want from you:
1. First, propose the exact repo/file structure you will use (may refine the structure above)
2. Then implement the application fully
3. Include all relevant source files
4. Include the SQLAlchemy model and database initialization
5. Include the keyring credential handling with backend validation
6. Include connection launching services with FreeRDP 2.x/3.x version detection
7. Include the .desktop launcher file configured for the conda environment
8. Include install/run instructions in README
9. Include the install script (should validate conda env exists, copy .desktop file, set permissions)
10. Include tests for: validators, connection command builders, FreeRDP version detection, credential service (mocked)

Coding style and delivery expectations:
- Be decisive and practical
- Do not ask unnecessary follow-up questions
- If something is not practical for v1, stub it cleanly and document it
- Prefer a working, maintainable v1 over an overbuilt design
- Keep implementation grounded in Ubuntu 22.04 desktop reality
- Optimize for local usage, reliability, and security
- Use type hints on public APIs
- Keep functions focused — no method should exceed ~80 lines
