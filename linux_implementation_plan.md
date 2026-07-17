# Add VNC Support for Linux Systems

Currently, selecting "Linux" as a system type defaults to an SSH connection strictly built via `Terminal Launcher`, opening a terminal window and terminating SSH if it fails. The user requested VNC connections for the Ubuntu machine.

This plan will introduce `Linux (VNC)` as a dedicated connection type (separate from SSH), and wire up VNC viewer logic utilizing `remmina` or `vncviewer`.

## Proposed Changes

---

### UI Dropdown & Constants

#### [MODIFY] [app/models/system_entry.py](file:///home/winadmin/projects/ubuntuToWindowsRemoteDesktop/app/models/system_entry.py)
- Expand `VALID_SYSTEM_TYPES` to include `linux_vnc`.

#### [MODIFY] [app/config.py](file:///home/winadmin/projects/ubuntuToWindowsRemoteDesktop/app/config.py)
- Update `DEFAULT_PORTS` dictionary to set `linux_vnc` connection default port to `5900` instead of SSH's `22` or Windows' `3389`.

#### [MODIFY] [app/ui/add_edit_dialog.py](file:///home/winadmin/projects/ubuntuToWindowsRemoteDesktop/app/ui/add_edit_dialog.py)
- Update `_SYSTEM_TYPES` tuples to rename `("Linux", "linux")` into `("Linux (SSH)", "linux")` and explicitly add `("Linux (VNC)", "linux_vnc")`
- Keep existing form fields but direct the selection correctly.

---

### Connectivity & Service Logic

#### [MODIFY] [app/services/dependency_service.py](file:///home/winadmin/projects/ubuntuToWindowsRemoteDesktop/app/services/dependency_service.py)
- In `get_missing_for_connection()`, verify missing dependencies for `linux_vnc` and `macos` to ensure either `remmina` or `vncviewer` binaries exist natively. If neither is found, instruct the user to `sudo apt install remmina` or `tigervnc-viewer`.

#### [MODIFY] [app/services/connection_service.py](file:///home/winadmin/projects/ubuntuToWindowsRemoteDesktop/app/services/connection_service.py)
- Complete the unimplemented method `build_vnc_command(self, entry, password=None)`.
- If `remmina` is installed, structure the VNC intent as `remmina -c vnc://username:password@host:port`.
- Sub-fallback if it's strictly `vncviewer`, building the invocation for it (`vncviewer host::port`).

#### [MODIFY] [app/ui/main_window.py](file:///home/winadmin/projects/ubuntuToWindowsRemoteDesktop/app/ui/main_window.py)
- Remove the macOS restriction which forces an immediate exit modal.
- Include a specific `_connect_vnc()` method identical to RDP that reads user parameters/passwords safely from keyring.
- Wire `linux_vnc` and `macos` to launch the resolved VNC command properly.

## User Review Required
> [!IMPORTANT]
> Since we are modifying your DB's logic context on-the-fly, existing entries stored as `linux` will functionally stay SSH until you manually *Edit* and switch them to `Linux (VNC)`. Is this acceptable, or would you like a one-time automatic DB migration to switch all existing `linux` profiles to `linux_vnc`?

## Verification Plan

### Automated/Manual Verification
1. I will programmatically edit one specific profile `"WhiteSHarkAI_Ubuntu22"` to change its system type from `"linux"` to `"linux_vnc"` via the SQLite DB as an immediate helper for you.
2. The UI dropdowns should populate successfully to demonstrate dual-method capabilities correctly.
3. Once completed via Python mock execution checks, I'll pass control to you asking for a manual validation test locally through the UI.
