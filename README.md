# aurateam.ai

The one-page site at https://aurateam.ai and its installer starter (`install.sh`), served by nginx.
`install.sh` fetches the pinned installer of github.com/ExaCall-LLC/aurateam-plugin and checks its SHA-256 before running it.
Updating the plugin version: change `VERSION` and `INSTALLER_SHA256` in `install.sh`.
