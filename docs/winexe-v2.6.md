# `/winexe` (v2.6 and unreleased improvements)

`/winexe` offers Add and Remove. `/winexe add` opens a GTK window to select an existing Windows `.exe`.
Executable and custom icon browsing use Luciole's FileChooser portal on Eva's
Niri desktop; the GNOME portal and its Nautilus dependency are retained for
other desktop capabilities such as screen sharing.
It detects system Wine or a working user-local Wine installation (including
`~/.local/opt/wine-*/usr/bin/wine`). If none exists on Arch, the user may
explicitly approve installing the official Wine package; otherwise the window
reports the missing prerequisite. Setup creates a dedicated prefix for this
application. It does not install application-specific DLLs or claim that every
Windows program will work.

The chosen file is run through that prefix before registration. Process
startup alone is not proof of success: the user must confirm that the program
worked fully. No launcher is written before that confirmation. Afterward the
window proposes a name (the executable's filename by default) and attempts
to extract an icon from its embedded resources when `wrestool` is available.
The user may edit the name or select another PNG image; a generic
icon is used when extraction fails.

On final save, create a per-user `.desktop` entry, persist the Wine executable,
environment, prefix and original `.exe` path, and copy the launch helper into
the user's XDG data directory. The saved entry runs the original file from
its containing directory; moving or deleting the `.exe` breaks the shortcut.
Do not copy the `.exe` (sibling DLLs and assets may be required). A failed
test, cancellation, failed setup, or declined confirmation must create no
launcher entry. Never execute untrusted `.exe` files without the user's
explicit test action.

`/winexe remove` searches only managed launcher entries. After a confirmation
window, it removes the desktop shortcut and its managed metadata/icon. It
does not delete the original executable or the dedicated Wine prefix (including
saves), so removing a shortcut does not destroy application data. On Eva's Niri
desktop the GTK confirmation window floats and closes automatically on a
successful add or remove; failures remain open for correction.
