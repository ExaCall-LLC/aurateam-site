#!/bin/bash
# AuraTeam plugin for coding apps — macOS installer starter. https://aurateam.ai
#   curl -fsSL https://aurateam.ai/install.sh | bash
# Fetches the pinned release installer from github.com/ExaCall-LLC/aurateam-plugin, checks its SHA-256, and runs it.
# Everything is inside main(), so a cut-off download runs nothing.
main() {
  set -euo pipefail
  local VERSION="0.3.0"
  local INSTALLER_SHA256="0412e80a81d60e4c613a98f27e03c6af19d2775ddd7c31df269384f831b7803d"
  local url="https://raw.githubusercontent.com/ExaCall-LLC/aurateam-plugin/v${VERSION}/install.sh"
  [ "$(uname -s)" = "Darwin" ] || { echo "AuraTeam: macOS only for now." >&2; return 1; }
  [ "$(id -u)" != "0" ] || { echo "AuraTeam: run it as yourself, without sudo." >&2; return 1; }
  AURATEAM_WORK=$(mktemp -d); local work="$AURATEAM_WORK"
  trap 'rm -rf "$AURATEAM_WORK"' EXIT
  /usr/bin/curl -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 120 -o "$work/install.sh" "$url" \
    || { echo "AuraTeam: could not download the installer ($VERSION)." >&2; return 1; }
  local got; got=$(/usr/bin/shasum -a 256 "$work/install.sh" | /usr/bin/awk '{print $1}')
  [ "$got" = "$INSTALLER_SHA256" ] || { echo "AuraTeam: the installer's checksum does not match; nothing was run." >&2; return 1; }
  if { : </dev/tty; } 2>/dev/null; then
    /bin/bash "$work/install.sh" "$@" </dev/tty
  else
    /bin/bash "$work/install.sh" "$@"
  fi
}
main "$@"
