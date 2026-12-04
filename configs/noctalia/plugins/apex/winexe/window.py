#!/usr/bin/env python3
"""Explicit test-and-confirm workflow for Windows app launcher creation."""

import os
from pathlib import Path
import subprocess
import sys
import threading
import uuid

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gio, GLib, Gtk

import backend


class Window:
    def __init__(self, app, accent):
        self.app = app
        self.exe = None
        self.wine = backend.detect_wine()
        self.prefix = None
        self.busy = False
        self.tested = False
        self.confirmed = False
        self.window = Gtk.ApplicationWindow(application=app, title="Add Windows app")
        app.hold()
        self.window.connect("destroy", lambda *_: app.release())
        self.window.set_default_size(520, 330)
        self.window.add_css_class("eva-winexe")
        css = Gtk.CssProvider()
        if len(accent) == 7 and accent.startswith("#"):
            try:
                int(accent[1:], 16)
                css.load_from_data(
                    f"window.eva-winexe {{ background-color: #0B0E13; color: #FFFFFF;"
                    f" border: 2px solid {accent}; }}"
                    "window.eva-winexe headerbar { background-color: #0B0E13; color: #FFFFFF; }"
                )
                Gtk.StyleContext.add_provider_for_display(
                    self.window.get_display(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
                )
            except ValueError:
                pass
        header = Gtk.HeaderBar()
        header.set_title_widget(Gtk.Label(label="Windows app · Wine"))
        self.window.set_titlebar(header)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        for edge in ("top", "bottom", "start", "end"):
            getattr(box, f"set_margin_{edge}")(20)
        self.window.set_child(box)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.path_label = Gtk.Label(label="No executable selected", xalign=0, ellipsize=3)
        self.path_label.set_hexpand(True)
        row.append(self.path_label)
        self.choose = Gtk.Button(label="Choose .exe…")
        self.choose.connect("clicked", self.choose_file)
        row.append(self.choose)
        box.append(row)

        self.status = Gtk.Label(label="", xalign=0, wrap=True)
        box.append(self.status)
        self.setup = Gtk.Button(label="Install Wine (requires authentication)")
        self.setup.connect("clicked", self.install)
        box.append(self.setup)

        self.test = Gtk.Button(label="Test-run with Wine")
        self.test.connect("clicked", self.start_test)
        box.append(self.test)
        self.success = Gtk.CheckButton(label="I tested the app and it worked fully")
        self.success.connect("toggled", self.confirm_success)
        box.append(self.success)
        self.name = Gtk.Entry(placeholder_text="App name")
        self.name.connect("changed", lambda *_: self.update())
        box.append(self.name)
        self.icon = Gtk.Entry(placeholder_text="Optional PNG icon (auto-detect when available)")
        self.icon.connect("changed", lambda *_: self.update())
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.icon.set_hexpand(True)
        row.append(self.icon)
        browse_icon = Gtk.Button(label="Browse…")
        browse_icon.connect("clicked", self.choose_icon)
        row.append(browse_icon)
        box.append(row)
        self.save = Gtk.Button(label="Create app launcher")
        self.save.add_css_class("suggested-action")
        self.save.connect("clicked", self.create)
        box.append(self.save)
        self.update()
        self.window.present()

    def update(self):
        self.setup.set_visible(not self.wine and backend.is_arch())
        self.choose.set_sensitive(not self.busy)
        self.setup.set_sensitive(not self.busy)
        self.test.set_sensitive(bool(self.exe and self.wine and not self.busy))
        self.success.set_sensitive(self.tested and not self.busy)
        editable = self.confirmed and not self.busy
        self.name.set_sensitive(editable)
        self.icon.set_sensitive(editable)
        self.save.set_sensitive(editable and bool(self.name.get_text().strip()))
        if not self.wine and not self.busy:
            self.status.set_label(
                "Wine not found. Approve installation below to continue."
                if backend.is_arch() else "Wine not found. Install Wine for this system, then reopen /winexe."
            )
        elif self.wine and not self.exe and not self.busy:
            self.status.set_label(f"Using Wine: {self.wine}")

    def work(self, action, done):
        self.busy = True
        self.update()

        def run():
            try:
                result, error = action(), None
            except Exception as exc:
                result, error = None, str(exc)
            GLib.idle_add(done, result, error)

        threading.Thread(target=run, daemon=True).start()

    def choose_file(self, *_):
        chooser = Gtk.FileChooserNative.new(
            "Choose Windows executable", self.window, Gtk.FileChooserAction.OPEN,
            "Choose", "Cancel",
        )
        filter_exe = Gtk.FileFilter()
        filter_exe.set_name("Windows executables (*.exe)")
        filter_exe.add_pattern("*.exe")
        filter_exe.add_pattern("*.EXE")
        chooser.add_filter(filter_exe)

        def selected(dialog, response):
            if response != Gtk.ResponseType.ACCEPT:
                return
            file = dialog.get_file()
            try:
                exe = backend.check_exe(file.get_path())
            except (OSError, ValueError, TypeError) as exc:
                self.status.set_label(str(exc))
                return
            self.exe = exe
            self.prefix = backend.app_home() / "prefixes" / uuid.uuid4().hex
            self.tested = False
            self.confirmed = False
            self.success.set_active(False)
            self.name.set_text(backend.suggested_name(exe))
            self.path_label.set_label(str(exe))
            self.update()

        chooser.connect("response", selected)
        chooser.show()

    def choose_icon(self, *_):
        chooser = Gtk.FileChooserNative.new(
            "Choose PNG icon", self.window, Gtk.FileChooserAction.OPEN,
            "Choose", "Cancel",
        )
        png = Gtk.FileFilter()
        png.set_name("PNG images")
        png.add_mime_type("image/png")
        chooser.add_filter(png)

        def selected(dialog, response):
            if response == Gtk.ResponseType.ACCEPT:
                file = dialog.get_file()
                if file and file.get_path():
                    self.icon.set_text(file.get_path())

        chooser.connect("response", selected)
        chooser.show()

    def install(self, *_):
        dialog = Gtk.AlertDialog(
            message="Install system Wine?",
            detail="This runs pkexec pacman -S --needed wine. Your password may be requested. No package is installed without your approval.",
            buttons=["Cancel", "Install"],
            cancel_button=0, default_button=0,
        )
        dialog.choose(self.window, None, self.install_choice)

    def install_choice(self, dialog, result):
        try:
            accepted = dialog.choose_finish(result) == 1
        except GLib.Error:
            return
        if not accepted:
            return
        self.status.set_label("Installing Wine…")

        def done(wine, error):
            self.busy = False
            self.wine = wine
            self.update()
            self.status.set_label(error or f"Wine ready: {wine}")

        self.work(backend.install_wine, done)

    def start_test(self, *_):
        self.tested = False
        self.confirmed = False
        self.success.set_active(False)
        self.status.set_label("Preparing a separate Wine prefix; first run may take a while…")
        wine, prefix, exe = self.wine, self.prefix, self.exe

        def action():
            backend.prepare_prefix(wine, prefix)
            return backend.start_exe(wine, prefix, exe)

        def done(process, error):
            self.busy = False
            if not error:
                self.tested = True
                self.status.set_label(
                    "Test started. Try the app. Check the box only if it works fully; "
                    "closing the app after testing is OK."
                )
                GLib.timeout_add(1500, self.check_process, process)
            else:
                self.status.set_label(f"Test failed: {error}")
            self.update()

        self.work(action, done)

    def check_process(self, process):
        result = process.poll()
        if result is not None and not self.confirmed:
            self.status.set_label(
                f"Test process exited (code {result}). Confirm only if the app worked fully."
            )
        return False

    def confirm_success(self, button):
        self.confirmed = self.tested and button.get_active()
        if self.confirmed:
            self.status.set_label(
                "Name and icon are editable. Keep the .exe and its nearby files in place."
            )
        self.update()

    def create(self, *_):
        if not (self.tested and self.confirmed and self.exe and self.wine):
            return
        self.status.set_label("Creating desktop entry…")
        exe, wine, prefix = self.exe, self.wine, self.prefix
        name, icon = self.name.get_text(), self.icon.get_text().strip()

        def done(entry, error):
            self.busy = False
            self.update()
            if error:
                self.status.set_label(f"Could not create launcher: {error}")
            else:
                self.status.set_label(f"Added to your app launcher: {name}")
                self.save.set_sensitive(False)
                self.confirmed = False

        self.work(lambda: backend.save(exe, wine, prefix, name, icon), done)


def main():
    app = Gtk.Application(application_id="dev.apex.NoctaliaWinexe", flags=Gio.ApplicationFlags.NON_UNIQUE)
    windows = []
    app.connect("activate", lambda instance: windows.append(
        Window(instance, sys.argv[1] if len(sys.argv) > 1 else "#D95757")
    ))
    app.run([])


if __name__ == "__main__":
    main()
