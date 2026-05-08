#!/usr/bin/env bash
# install-cursor.sh
#
# Install the Cursor editor on a Debian/Ubuntu Linux machine using the
# official APT repository (preferred) or a local .deb file.
#
# Usage:
#   ./install-cursor.sh                 # add APT repo and install
#   ./install-cursor.sh --deb FILE.deb  # install from a downloaded .deb
#   ./install-cursor.sh --uninstall     # remove Cursor
#   ./install-cursor.sh --help
#
# The script is idempotent: re-running it will not duplicate the APT
# source list or re-import the signing key.

set -euo pipefail

KEYRING_DIR="/etc/apt/keyrings"
KEYRING_FILE="${KEYRING_DIR}/cursor.gpg"
SOURCES_FILE="/etc/apt/sources.list.d/cursor.list"
KEY_URL="https://downloads.cursor.com/keys/anysphere.asc"
REPO_LINE="deb [arch=amd64,arm64 signed-by=${KEYRING_FILE}] https://downloads.cursor.com/aptrepo stable main"
DOWNLOAD_PAGE="https://www.cursor.com/downloads"

log()  { printf '\033[1;34m[cursor-install]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[cursor-install]\033[0m %s\n' "$*" >&2; }
err()  { printf '\033[1;31m[cursor-install]\033[0m %s\n' "$*" >&2; }

usage() {
    sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
    exit "${1:-0}"
}

require_cmd() {
    if ! command -v "$1" >/dev/null 2>&1; then
        err "Required command not found: $1"
        err "Install it first (e.g. 'sudo apt install $1') and re-run."
        exit 1
    fi
}

run_root() {
    if [[ $EUID -eq 0 ]]; then
        "$@"
    else
        sudo "$@"
    fi
}

check_os() {
    if [[ ! -r /etc/os-release ]]; then
        err "Cannot read /etc/os-release; this script targets Debian/Ubuntu."
        exit 1
    fi
    # shellcheck disable=SC1091
    . /etc/os-release
    case "${ID:-}:${ID_LIKE:-}" in
        debian:*|ubuntu:*|*:*debian*|*:*ubuntu*) ;;
        *)
            warn "Detected '${ID:-unknown}'. This script is designed for Debian/Ubuntu;"
            warn "continuing, but APT operations may not work."
            ;;
    esac
}

check_arch() {
    local arch
    arch="$(dpkg --print-architecture 2>/dev/null || echo unknown)"
    case "$arch" in
        amd64|arm64)
            log "Detected architecture: ${arch}"
            ;;
        *)
            err "Unsupported architecture: ${arch}"
            err "Cursor's APT repo provides only amd64 and arm64 builds."
            exit 1
            ;;
    esac
}

setup_repo() {
    require_cmd curl
    require_cmd gpg

    log "Ensuring keyring directory exists at ${KEYRING_DIR}"
    run_root install -d -m 0755 "${KEYRING_DIR}"

    if [[ -s "${KEYRING_FILE}" ]]; then
        log "Cursor signing key already present: ${KEYRING_FILE}"
    else
        log "Importing Cursor signing key from ${KEY_URL}"
        local tmp
        tmp="$(mktemp)"
        trap 'rm -f "${tmp}"' EXIT
        curl -fsSL "${KEY_URL}" -o "${tmp}"
        run_root bash -c "gpg --dearmor < '${tmp}' > '${KEYRING_FILE}'"
        run_root chmod 0644 "${KEYRING_FILE}"
        rm -f "${tmp}"
        trap - EXIT
    fi

    if [[ -f "${SOURCES_FILE}" ]] && grep -Fqx "${REPO_LINE}" "${SOURCES_FILE}"; then
        log "APT source already configured: ${SOURCES_FILE}"
    else
        log "Writing APT source list: ${SOURCES_FILE}"
        echo "${REPO_LINE}" | run_root tee "${SOURCES_FILE}" >/dev/null
    fi
}

apt_install() {
    log "Running apt update"
    run_root apt-get update
    log "Installing cursor"
    run_root apt-get install -y cursor
}

deb_install() {
    local deb="$1"
    if [[ ! -f "${deb}" ]]; then
        err "File not found: ${deb}"
        err "Download the .deb from ${DOWNLOAD_PAGE} and pass its path with --deb."
        exit 1
    fi
    log "Installing from local .deb: ${deb}"
    run_root apt-get install -y "${deb}"
}

uninstall() {
    log "Removing cursor package (if installed)"
    run_root apt-get remove -y cursor || true
    if [[ -f "${SOURCES_FILE}" ]]; then
        log "Removing ${SOURCES_FILE}"
        run_root rm -f "${SOURCES_FILE}"
    fi
    if [[ -f "${KEYRING_FILE}" ]]; then
        log "Removing ${KEYRING_FILE}"
        run_root rm -f "${KEYRING_FILE}"
    fi
    log "Done. Run 'sudo apt update' to refresh package lists."
}

verify() {
    if command -v cursor >/dev/null 2>&1; then
        log "Installed: $(cursor --version 2>/dev/null | head -n1 || echo 'cursor')"
        log "Launch it from a terminal with: cursor"
    else
        warn "'cursor' command not found on PATH after install."
        warn "Try opening a new terminal, or check: dpkg -L cursor | grep bin/"
    fi
}

main() {
    local mode="apt"
    local deb_path=""

    while [[ $# -gt 0 ]]; do
        case "$1" in
            -h|--help)      usage 0 ;;
            --uninstall)    mode="uninstall"; shift ;;
            --deb)
                mode="deb"
                deb_path="${2:-}"
                if [[ -z "${deb_path}" ]]; then
                    err "--deb requires a file path argument."
                    exit 2
                fi
                shift 2
                ;;
            *)
                err "Unknown argument: $1"
                usage 2
                ;;
        esac
    done

    check_os

    case "${mode}" in
        uninstall)
            uninstall
            ;;
        deb)
            check_arch
            deb_install "${deb_path}"
            verify
            ;;
        apt)
            check_arch
            setup_repo
            apt_install
            verify
            ;;
    esac
}

main "$@"
