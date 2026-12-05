<h1 align="center">✦ Eva Linux v2.6.3</h1>

<p align="center">
  <strong>A script-based desktop setup installer transforming Arch Linux into an elegant, high-performance Wayland environment.</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://archlinux.org"><img src="https://img.shields.io/badge/Platform-Arch%20Linux%20%7C%20x86__64-brightgreen.svg" alt="Platform"></a>
  <a href="https://github.com/YaLixDee/niri"><img src="https://img.shields.io/badge/Compositor-Niri%2026.04-orange.svg" alt="Compositor"></a>
  <a href="https://github.com/noctalia-dev/noctalia"><img src="https://img.shields.io/badge/Shell-Noctalia%205-purple.svg" alt="Desktop Shell"></a>
  <a href="https://amanicx.github.io/eva-linux/"><img src="https://img.shields.io/badge/Website-amanicx.github.io%2Feva--linux-crimson.svg" alt="Official Website"></a>
</p>

<p align="center">
  <img src="assets/screenshots/desktop-v2-stable.png" alt="Eva Linux v2 Stable Desktop" width="95%" style="border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);" />
</p>

---

## ✦ Overview

**Eva Linux is NOT an ISO.** It is a modular, script-based desktop setup installer.

**v2.6.3:** Your Noctalia profile picture now syncs to the SilentSDDM
greeter automatically. Existing installs need the restricted helper upgrade
described under [Greeter profile picture](#2-noctalia-5-desktop-shell).

**v2.6.2:** Windows apps now live under `/packager install winexe` and
`/packager remove winexe`. Greeter presets moved to `/customization greeter`;
`/customization terminal` previews and selects installed Oh My Posh themes.
Web apps use the default browser. See [CHANGELOG.md](CHANGELOG.md) for the
complete release notes and upgrade details.

**v2.6 introduced Windows app support**, which tests a Windows `.exe` under Wine before
creating an app-launcher shortcut. It detects system and user-local Wine, asks
before installing Wine on Arch, and requires you to confirm that the test
worked. The `.exe` and its adjacent files must remain in their original place.

**v2.6.1 fixes:** Windows app install and removal add and remove managed shortcuts; removal keeps the
original `.exe` and Wine saves. The dialogs float and close on success, and
the executable/icon pickers use Luciole's file-chooser portal on Niri.
Nautilus remains installed as a dependency of the GNOME portal. See
[the workflow](docs/winexe-v2.6.md).

**v2.5 added greeter preset previews and selection, and consolidated package
management under `/packager`.** AUR installs support both `paru` and `yay`;
removal uses `pacman -Rns`. The wallpaper, desktop theme, Zsh prompt, and
Luciole additions remain included. See [CHANGELOG.md](CHANGELOG.md) for details.

> **Existing v2.0 installations:** Updating Git alone does not replace installed
> helpers or sudoers files. Remove the old wallpaper rule before using sync
> again; follow the [security upgrade instructions](docs/SECURITY.md).

### Upgrading from v2.0–v2.4

1. Save your files and review [backup and restore limits](docs/RESTORATION.md).
   The installer offers a desktop configuration backup; it is not a full-system
   rollback. Back up personal dotfiles and wallpapers separately.
2. If upgrading from v2.0, follow [the wallpaper security upgrade](docs/SECURITY.md)
   to remove the old passwordless `cp` rule before using wallpaper sync.
3. Re-run the v2.5 installer using the one-command option below, or check out
   `v2.5` and run `./setup.sh`. A Git update alone does not replace installed
   binaries, sudoers rules, services, or desktop configuration.
4. Keep the backup prompt enabled. Setup replaces shipped desktop configs,
   including Niri keybinds and Kitty settings. It preserves an existing
   `~/.zshrc` and does not uninstall Nautilus or Dolphin if already present.
   `Super + E` now opens Luciole; your existing file manager remains available.
5. Log out and back in after setup. Check `Super + E`, `Super + Enter`, the
    wallpaper picker, and the installer verification summary. On a fresh Arch
    install, test boot and login before relying on the machine.

If you only want the launcher features on an existing Eva desktop, run
`./bin/eva-noctalia-package-manager-install` and restart Noctalia. The script
preserves an unrelated existing Noctalia plugin registry and asks you to merge
it manually. Web apps use the default browser; official operations use the
Noctalia polkit agent, while AUR installation requires `paru` or `yay`.

`/customization greeter view` previews all 16 SilentSDDM presets without changing the login
screen; non-animated previews use your current Noctalia wallpaper.
`/customization greeter select` opens a separate confirmation window. Default layouts
and color presets sync your desktop wallpaper to SDDM and GRUB. Rei, Ken, and
Silvia retain their greeter videos while their still frames go to desktop and
GRUB. Eligible color presets offer an *optional* match to the closest installed
Noctalia community palette. On existing installations, install the root-owned
selector and updated wallpaper watcher before using **Apply**:

```bash
sudo install -o root -g root -m 755 bin/eva-greeter-select /usr/local/libexec/eva-greeter-select
sudo install -m 755 bin/eva-wallpaper-sync /usr/local/bin/eva-wallpaper-sync
systemctl --user restart eva-wallpaper-sync.service
```

These commands install code only; they do not select a preset. New full Eva
installations include the selector via the wallpaper module.

Luciole currently comes from the `luciole-git` AUR package when no official
`luciole` package exists. It is a developing upstream project; review the AUR
build script before installing it.

> **Official Website:** For interactive screenshots, system documentation, and architecture overviews, visit [amanicx.github.io/eva-linux](https://amanicx.github.io/eva-linux/).

Eva Linux transforms any compatible, minimal or existing **Arch Linux** installation into a cohesive, developer-grade desktop featuring:
- **Niri Compositor:** An infinite, scrollable-tiling Wayland window manager built with smooth physics and zero screen tearing.
- **Noctalia 5 Shell:** A modern QML desktop shell providing an interactive capsule top bar, system control center, and dynamic theming.
- **Interactive Keybind Overlay:** A native Wayland cheatsheet and live shortcut editor (`Super + Shift + /`) with real-time conflict detection and sandbox validation.
- **Kitty Terminal & LazyVim:** GPU-accelerated terminal paired with a full-featured Neovim development environment.
- **Zsh & Oh My Posh:** Kitty starts Zsh with the 1_shell prompt, completion, history, autosuggestions, and syntax highlighting. A fresh `~/.zshrc` is installed only when absent; existing shell files stay untouched. Add personal aliases to `~/.zshrc.local`.
- **Wallpapers & Theme:** Selects the Oasis Abyss community palette and current wallpaper by default. The one-command bootstrap fetches only that wallpaper; optionally fetch and install all 374 bundled wallpapers (roughly 827 MB). A standard full Git clone downloads all wallpapers regardless of installer choice.
- **Greeter Presets:** Preview or select any of 16 [SilentSDDM](https://github.com/uiriansan/SilentSDDM) presets; [HyperFluent](https://github.com/Coopydood/HyperFluent-GRUB-Theme) GRUB and the desktop follow the selected preset's wallpaper rules.
- **Automated Wallpaper Synchronization:** For non-animated presets, changing your desktop wallpaper in Noctalia updates SDDM and GRUB without running `grub-mkconfig`. Rei, Ken, and Silvia keep their greeter videos and use their bundled still frames on desktop and GRUB.
- **Greeter profile picture:** The Noctalia wallpaper watcher also copies your chosen `[shell] avatar_path` into SilentSDDM's account avatar when it changes. The image is cropped to a square 256px PNG; no private home-directory access is granted to SDDM. Fresh installations set this up automatically. Existing installations must update `/usr/local/bin/eva-wallpaper-sync`, `/usr/local/libexec/eva-wallpaper-install`, and their restricted `/etc/sudoers.d/eva-wallpaper-<username>` rule (the `avatar` helper argument), then restart `eva-wallpaper-sync.service`; a changed avatar appears on the next greeter session.

  To enable this on an existing Eva desktop, run from the repository root:

  ```bash
  sudo install -m 755 bin/eva-wallpaper-sync /usr/local/bin/eva-wallpaper-sync
  sudo install -o root -g root -m 755 bin/eva-wallpaper-install /usr/local/libexec/eva-wallpaper-install
  sudo install -d -o root -g root -m 755 /usr/share/sddm/faces
  rule="$(mktemp)"
  printf '%s ALL=(root) NOPASSWD: /usr/local/libexec/eva-wallpaper-install sddm, /usr/local/libexec/eva-wallpaper-install grub, /usr/local/libexec/eva-wallpaper-install avatar\n' "$(id -un)" > "$rule"
  sudo visudo -cf "$rule" && sudo install -o root -g root -m 440 "$rule" "/etc/sudoers.d/eva-wallpaper-$(id -un)"
  rm -f -- "$rule"
  systemctl --user restart eva-wallpaper-sync.service
  ```

---

## ✦ Key Features

### 1. Scrollable Tiling with Niri
- **Dynamic Columns:** Infinite horizontal desktop scrolling with column width presets (`33%`, `50%`, `66%`).
- **Hardware-Accelerated Blur:** Frosted glass blur behind overlays, popups, and floating windows.
- **Multi-Monitor:** Seamless workspace handling across multi-monitor setups.

### 2. Noctalia 5 Desktop Shell
- **Capsule Top Bar:** Clean top bar displaying launcher, wallpaper selector, active window title, clock, media widgets, and hardware stats.
- **Window decorations:** Niri requests no extra client-side titlebars when apps support it. Spotify's CEF titlebar needs a separate, optional shim (`configs/spotify/frameless.c` and `bin/eva-spotify-frameless`), built against matching CEF headers. The launcher checks the CEF build ID before loading it and falls back to unmodified Spotify after an update; remove `~/.local/share/applications/spotify.desktop` to disable the override.
- **Optional Spotify:** The installer asks whether to install Spotify (default: No); accepting installs the package, not the CEF shim. The frameless shim is a separate, version-specific manual workaround.
- **Web apps:** `/packager install` launches sites with the user's default browser. Chromium-family browsers use `--app` mode; other browsers open the URL normally. Browser sessions, sign-ins, and extensions remain in that browser's profile. Chromium app windows may display a browser title bar; there is no general frameless tiled-window switch. Previously managed shortcuts are backed up as `.desktop.browser-backup` when migrated.
- **Control Center:** Unified panel for Wi-Fi, Bluetooth, Audio sinks, Night Light, Caffeine, and power modes.
- **Material You / Community Themes:** Oasis Abyss is the default community palette; wallpaper-derived colors remain available in Noctalia Settings.
- **Launcher package manager:** `/packager` offers Install (official, AUR, terminal, web, and Windows apps) and Remove (packages, terminal, web, and Windows apps). Use `/packager install winexe` to test an `.exe` in its own Wine prefix and confirm before creating a launcher; `/packager remove winexe` removes only managed shortcuts, leaving executables and Wine data untouched. Package removal uses `pacman -Rns`; AUR installs via `paru` or `yay` automatically accept prompts and **skip PKGBUILD review**, so only install packages you trust. Web apps use the default browser. Reinstall the plugins with `bin/eva-noctalia-package-manager-install`.
- **Customization:** `/customization greeter` previews and selects SilentSDDM presets. `/customization terminal preview` lists the installed [Oh My Posh themes](https://github.com/JanDeDobbeleer/oh-my-posh/tree/main/themes) and renders each prompt in Kitty without applying it; `/customization terminal select` opens a Preview/Apply confirmation. Apply changes the prompt in **new Zsh sessions** only. It requires Eva's managed Zsh prompt block; the provider installer upgrades that exact block when present and never replaces an unrelated `~/.zshrc`. For a custom Zsh configuration, add `oh-my-posh init zsh --config "$HOME/.config/ohmyposh/current.omp.json"` yourself. Install the `oh-my-posh` package to obtain the bundled theme collection.

### 3. Native Keybind Cheatsheet & Live Editor
<p align="center">
  <img src="assets/screenshots/keybinds-popup.png" alt="Eva Linux Keybind Cheatsheet" width="85%" style="border-radius: 10px;" />
</p>

- **Shortcut:** Press `Super + Shift + /` anytime to toggle the cheatsheet overlay.
- **Search:** Instant fuzzy filtering by key name, category, or command.
- **Interactive Editing:** Click "Edit", press your desired shortcut on your keyboard, resolve conflicts (Replace or Swap), and apply changes live. The editor runs `niri validate` in a sandbox before saving to `~/.config/niri/keybinds.kdl`, automatically rolling back on error.

### 4. Restricted Wallpaper Synchronization
- The user-session watcher detects wallpaper changes made through Noctalia.
- **SilentSDDM:** Non-animated presets use `/usr/share/sddm/themes/silent/backgrounds/eva-wallpaper.jpg`; the three animated presets retain their videos.
- **HyperFluent GRUB:** Updates `/boot/grub/themes/hyperfluent/background.png` with the desktop wallpaper or the selected animated preset's still frame. Wallpaper sync never runs `grub-mkconfig`; initial GRUB theme installation does.
- Images are converted as your user and passed as bytes to a fixed-destination helper. There is no passwordless general-purpose `cp` grant. Failed configured backends return an error; absent optional themes are skipped.

### 5. Robust Backup & Restoration
- By default, snapshots the listed desktop configurations in `~/eva_backups/backup_YYYYMMDD_HHMMSS_XXXXXX/` with a manifest. Symlink contents are copied into independent snapshots.
- Run `eva-restore` to choose a snapshot and restore its user configurations. System reference copies are not automatically restored; this is not a package or full-system rollback.

---

## ✦ Installation

### Requirements
- **Operating System:** Arch Linux or Arch-based distribution (rolling release).
- **Architecture:** `x86_64`.
- **Permissions:** Standard user with `sudo` privileges.
- **Connectivity:** Active internet connection.
- **Bootstrap tools:** `bash`, `curl`, and `git` (`sudo pacman -S --needed git curl`).
- **Before installing:** Review the scripts and back up important data. Setup changes packages, services, and existing desktop configuration; test first in an Arch VM.

### Method 1: Quick Bootstrap (Latest main)
One command does the full setup; you do not need to clone the repository first.
The bootstrap fetches the repository itself. Review the script before piping it
to Bash. This URL installs the current GitHub `main`:

```bash
curl -fsSL https://raw.githubusercontent.com/AmanicX/eva-linux/main/install.sh | bash
```
To request the full wallpaper pack in the same one-line install:

```bash
curl -fsSL https://raw.githubusercontent.com/AmanicX/eva-linux/main/install.sh | bash -s -- --all-wallpapers
```

The installer asks whether to fetch all wallpapers; declining keeps only the
default. For non-interactive installs, `--yes` keeps only the default unless
`--all-wallpapers` is also specified. A regular Git clone downloads all tracked
wallpapers before the installer runs; use the one-command bootstrap to avoid that.

### Method 2: Manual Git Installation
Clone the repository and run the setup script:

```bash
git clone https://github.com/AmanicX/eva-linux.git
cd eva-linux
git switch --detach v2.5
./setup.sh
```

### Installer CLI Options
```bash
./setup.sh --help

Options:
  -y, --yes          Non-interactive mode (use recommended defaults for all prompts)
  --skip-update      Skip system update (pacman -Syu)
  --skip-backup      Skip configuration backup step
  --all-wallpapers   Download and install all wallpapers (~827 MB)
  -h, --help         Display usage information
```

`--yes` accepts recommended choices; sudo can still require authentication.
`--skip-update` assumes your package databases and system are already current.
NVIDIA DKMS setup is opt-in, even with `--yes`; confirm GPU/driver compatibility.
Matching kernel headers and successful module builds are checked before continuing.
Declining backup does not prevent existing configs from being overwritten.
See [docs/INSTALLER.md](docs/INSTALLER.md) for the current installer pipeline.

---

## ✦ Core Default Keybindings

| Shortcut | Action | Description |
|---|---|---|
| `Super + Shift + /` | **Keybind Cheatsheet** | Open the interactive shortcut overlay |
| `Super + Space` | **App Launcher** | Toggle Noctalia application menu |
| `Super + Alt + Space` | **Wallpaper Picker** | Open Noctalia wallpaper selector |
| `Super + Enter` | **Terminal** | Open Kitty GPU-accelerated terminal |
| `Super + B` | **Web Browser** | Launch default browser |
| `Super + E` | **File Manager** | Open Luciole |
| `Super + Q` | **Close Window** | Close the currently focused window |
| `Super + F` | **Maximize Column** | Toggle the focused column's maximized width |
| `Super + Shift + F` | **Fullscreen** | Toggle window fullscreen |
| `Super + Ctrl + V` | **Floating** | Toggle floating / tiling layout |
| `Alt + Tab` | **Window Switcher** | Open Wayland window switcher |
| `Print` | **Screenshot (Region)** | Interactive region selection screenshot |
| `Ctrl + Print` | **Screenshot (Full)** | Capture entire screen to `~/Pictures/Screenshots` |
| `Alt + Print` | **Screenshot (Window)** | Capture active window |
| `Super + 1–9` | **Workspaces** | Switch to workspace 1 through 9 |
| `Super + Shift + 1–9` | **Move Window** | Move one window to workspace 1 through 9 |
| `Super + Ctrl + 1–9` | **Move Column** | Move the whole column to workspace 1 through 9 |

---

## ✦ Optional Components

- **Eva Advanced AI Chatbot:** Multi-theme, memory-aware AI character and world chat studio. Can be installed during setup or skipped.
- **Browser Selection:** Choose between Firefox, Zen Browser, Brave, Chromium, Google Chrome, or Vivaldi during setup.
- **AUR Helper:** Automatic detection and selection between `yay` and `paru`.
- **Login and boot themes:** SDDM switching requires consent; the active session is not stopped. GRUB theming requires an existing GRUB installation. No Eva Plymouth theme is shipped in v2.2, so the existing splash is left unchanged.

## ✦ Validation

```bash
python3 -m unittest discover -s tests -v
niri validate -c configs/niri/config.kdl
```

The regression suite uses temporary homes and fake privileged commands; image
tests require Pillow. The isolated keybind tests use a real `niri validate`.
These checks do not replace a complete privileged installation and boot test
on your hardware.

Qt 6 keyboard-interaction tests and installer safety details:
[docs/INSTALLER.md](docs/INSTALLER.md). Keybind editing supports multiline
bindings, nested block comments and raw strings. Parser errors are reported;
advanced KDL constructs outside the supported subset must be edited manually.

---

## ✦ Upstream Attribution & Credits

Eva Linux is built upon exceptional projects by the open-source community:

- **[Niri](https://github.com/YaLixDee/niri)** by YaLixDee — Scrollable tiling Wayland compositor (GPL-3.0-or-later)
- **[Noctalia](https://github.com/noctalia-dev/noctalia)** by Clement Fombonne & team — Desktop shell environment (MIT)
- **[Quickshell](https://github.com/outfoxxed/quickshell)** by outfoxxed — Native Wayland QML toolkit (LGPL-3.0-only)
- **[SilentSDDM](https://github.com/uiriansan/SilentSDDM)** by uiriansan — Minimalist SDDM greeter (GPL-3.0-only)
- **[HyperFluent GRUB Theme](https://github.com/Coopydood/HyperFluent-GRUB-Theme)** by Coopydood — Modern GRUB theme (MIT)
- **[Kitty](https://github.com/kovidgoyal/kitty)** by Kovid Goyal — Fast GPU terminal (GPL-3.0-only)
- **[LazyVim](https://github.com/LazyVim/LazyVim)** by folke — Modular Neovim configuration (Apache-2.0)

---

## ✦ License

This project is licensed under the [MIT License](LICENSE).
Third-party themes and components retain their respective upstream licenses. See [CREDITS.md](CREDITS.md) for full details.
