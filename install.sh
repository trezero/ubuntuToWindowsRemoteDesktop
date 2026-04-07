#!/usr/bin/env bash
#
# install.sh — Install the RemoteDesk Manager desktop launcher.
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DESKTOP_FILE="$SCRIPT_DIR/remotedesk_manager.desktop"
DEST_DIR="$HOME/.local/share/applications"

# ------------------------------------------------------------------
# 1. Check conda environment
# ------------------------------------------------------------------
echo "Checking conda environment 'remotedesk'..."

CONDA_BASE="${HOME}/miniconda3"
if [ ! -d "$CONDA_BASE" ]; then
    CONDA_BASE="${HOME}/anaconda3"
fi

if [ ! -f "$CONDA_BASE/etc/profile.d/conda.sh" ]; then
    echo "ERROR: conda installation not found at ~/miniconda3 or ~/anaconda3." >&2
    exit 1
fi

# shellcheck source=/dev/null
source "$CONDA_BASE/etc/profile.d/conda.sh"

if ! conda env list 2>/dev/null | grep -qw "remotedesk"; then
    echo "ERROR: Conda environment 'remotedesk' does not exist." >&2
    echo "Create it with: conda create -n remotedesk python=3.10" >&2
    exit 1
fi

echo "  Found conda env 'remotedesk'."

# ------------------------------------------------------------------
# 2. Check required Python packages inside the env
# ------------------------------------------------------------------
echo "Checking required Python packages..."

conda activate remotedesk

REQUIRED_PACKAGES=("PySide6" "sqlalchemy" "keyring" "secretstorage" "PIL")
MISSING=()

for pkg in "${REQUIRED_PACKAGES[@]}"; do
    if ! python -c "import $pkg" 2>/dev/null; then
        MISSING+=("$pkg")
    fi
done

if [ ${#MISSING[@]} -gt 0 ]; then
    echo "ERROR: The following packages could not be imported in the 'remotedesk' env:" >&2
    for pkg in "${MISSING[@]}"; do
        echo "  - $pkg" >&2
    done
    echo "" >&2
    echo "Install them with: pip install -r $SCRIPT_DIR/requirements.txt" >&2
    exit 1
fi

echo "  All required packages are importable."

# ------------------------------------------------------------------
# 3. Check desktop file exists
# ------------------------------------------------------------------
if [ ! -f "$DESKTOP_FILE" ]; then
    echo "ERROR: Desktop file not found: $DESKTOP_FILE" >&2
    exit 1
fi

# ------------------------------------------------------------------
# 4. Copy desktop file
# ------------------------------------------------------------------
echo "Installing desktop launcher..."

mkdir -p "$DEST_DIR"
cp "$DESKTOP_FILE" "$DEST_DIR/"

echo "  Copied to $DEST_DIR/remotedesk_manager.desktop"

# ------------------------------------------------------------------
# 5. Update desktop database
# ------------------------------------------------------------------
if command -v update-desktop-database &>/dev/null; then
    update-desktop-database "$DEST_DIR" 2>/dev/null || true
    echo "  Desktop database updated."
fi

# ------------------------------------------------------------------
# 6. Done
# ------------------------------------------------------------------
echo ""
echo "============================================"
echo "  RemoteDesk Manager installed successfully!"
echo "============================================"
echo ""
echo "You can now launch it from:"
echo "  - Your application menu (search for 'RemoteDesk')"
echo "  - The command line:"
echo "    conda activate remotedesk && python $SCRIPT_DIR/app/main.py"
echo ""
