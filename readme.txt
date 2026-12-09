HOTS Uninstaller v1.2
=====================

A desktop application for removing programs completely - including the
files and registry entries they leave behind.
Part of the HOTS Tools family (Handy OS Tools Suite). Free and open-source,
released under GPLv3.


OVERVIEW
--------
HOTS Uninstaller lists every program registered in Windows, removes it with
its own uninstaller, and then scans for the leftovers (folders, files,
registry keys, services) so you can review and clean them up. It also
manages Microsoft Store apps, startup entries and junk files, and can
record exactly what an installer adds to your system.

Nothing is deleted without a review step, and registry keys are backed up
before they are removed.

Requires Windows 10 or Windows 11 (64-bit). Must be run as Administrator.
The installer / shortcut is already configured to request this
automatically.


MAIN FEATURES
-------------
- Full list of installed programs with live search, sorting and details
  (publisher, version, size, install date); recent installs are grouped
  at the top
- Native uninstall in one click, with an optional system restore point
  created first (on by default)
- Leftover scan after uninstalling: folders, files, registry keys,
  services and shortcut-history entries that probably belong to the
  program. You choose what to delete
  - nothing is selected for you, and the select-all button ticks only the
    high-confidence items; items with no independent link to the program
    are marked "uncertain" and user data (bookmarks, passwords) is flagged
    separately - both have to be ticked by hand
  - protected system folders and registry keys, links/junctions and files
    of other installed packages are skipped
  - files in use are scheduled for deletion on the next restart
  - every registry key is backed up before it is removed
- Forced removal of ghost entries: programs whose uninstaller no longer
  exists can be cleaned out of the list (registry entry only, with a
  backup)
- Windows Apps: uninstall Microsoft Store (UWP) apps, with warnings for
  core Windows components and an option to show hidden components and
  apps of other accounts
- Hide programs and Windows Apps: right-click > Hide removes an entry
  from the list; a button in the top bar shows the hidden ones in a
  separate "Hidden" group, where "Remove from hidden" brings them back.
  The leftover scan still knows hidden programs are installed
- Startup manager: registry Run keys, Startup folders, scheduled tasks,
  services and Store app startup tasks. Disabling is reversible and uses
  Windows' own startup switch; entries can also be removed (services can
  only be switched on/off)
- Junk files: 20 categories (temp files, Windows Update cache, crash
  dumps, error reports, logs, browser cache, thumbnails, Prefetch, GPU
  shader cache (DirectX, NVIDIA, AMD, Intel), app caches, developer tool
  caches (npm, pip, Yarn, NuGet and more), Recycle Bin and more). A
  select-all switch in the scan settings turns on the default
  categories. Opt-in extras: browser history, Windows.old and old restore
  points. Nothing is deleted automatically; optional Recycle Bin mode
- Install Monitor: takes a snapshot of the registry and disk, runs the
  installer (.exe or .msi) and finishes on its own when the installation
  settles. Records added registry entries, files and folders, services,
  scheduled tasks and install folders outside the usual locations. The
  log is used automatically when you later uninstall that program
- Registry backups: restore any removed key with one click; backups are
  integrity-checked; up to 50 are kept
- Uninstall history: programs removed through the app, kept for 3 months
- "Remove with HOTS" for portable .exe files: removes the file and its
  traces (shortcuts, Prefetch, registry history) without touching the
  folder it sits in (the right-click entry is an optional setup choice,
  on by default)
- Light and dark themes with 6 accent colors, Mica or Acrylic backdrop
  and an optional glow effect
- Built-in update checker (via GitHub Releases); checks on startup by
  default, can be switched off in Options > Updates
- License and third-party notices available from the About page
- Available in 8 languages: English, Polish, French, German, Spanish,
  Russian, Italian, Portuguese (the app starts in your Windows language
  when it is supported)


SAFETY
------
- Nothing is removed without a review step and your confirmation
- System-critical folders and registry keys are always off-limits, as are
  links and junctions
- Nothing is pre-selected, and items that are only possibly related are
  never included by the select-all button
- System services are never touched; a leftover service is removed only
  if it is an application service whose program file no longer exists
- The data folder, backups and logs are validated before the elevated app
  reads or deletes anything
- The only network request the app makes on its own is the update check
  against GitHub Releases (on by default, can be switched off in
  Options > Updates). No telemetry, no account, no ads

Removing the wrong thing can still break a program. Keep the
restore-point option on for anything important.


WHAT'S NEW IN 1.2
-----------------
- Home page: a new start page with four tiles - Programs, Windows Apps,
  Startup and Junk Files. Each shows live numbers (installed and new
  programs and apps, enabled and new startup entries, the space you
  can free) and opens the matching page when clicked. The Junk Files
  tile shows the result of your last scan; nothing is scanned until you
  press Scan. A "Show on startup" switch in the corner of the page
  chooses whether the program opens on Home or on Programs
- Hide apps: any program or Microsoft Store app can be hidden from its
  list with right-click > Hide. A new button in the top bar shows the
  hidden ones in a separate "Hidden" group at the bottom of the list,
  where "Remove from hidden" brings them back. Hiding only changes the
  view: hidden apps are not counted on the Home tiles, but the leftover
  scan still knows they are installed
- Startup: a new "New" group at the top for entries HOTS Uninstaller
  saw for the first time in the last 14 days, also counted on the Home
  tile. The Home tile now updates right after you disable, enable or
  remove an entry
- Glow on every page: the soft accent glow from Home now sits behind
  the whole window and is controlled by Options > Appearance > Glow.
  It has the same strength in the light and the dark theme
- Self-protection: HOTS Uninstaller no longer offers to uninstall
  itself while it is running: its entry stays in the Programs list with
  a greyed-out trash icon and no uninstall item in the context menu
  (use Windows Settings > Apps instead)
- Developer tool caches: a new junk category for the caches of npm,
  pip, Yarn, pnpm, NuGet, Go, Bun and uv. It is off by default and the
  caches are deleted permanently, because the tools download them
  again when needed
- Scan engine: minor improvements to leftover detection and to
  uninstalling programs with non-standard uninstall commands
- Space Grotesk: the Home page uses this font (SIL Open Font License
  1.1)
- Several fixes and stability improvements


DISCLAIMER
----------
HOTS Uninstaller is provided in good faith but without any warranty. The
author is not responsible for any damage, data loss, system issues, or
other consequences resulting from the use of this application.
Uninstalling programs and deleting files and registry entries can affect
how Windows and other software work - review every list before you
confirm. You use this software at your own risk.


BUG REPORTS
-----------
Found a bug? In the app open About -> Copy diagnostics and paste the
result into your report (github.com/darsono6/HOTS-Uninstaller/issues or
email). It contains the app and Windows version and the end of the error
log; your user name and computer name are replaced. The log may include
names of programs you uninstalled - you can review it before pasting.


SUPPORT
-------
If HOTS Uninstaller saves you time, or you'd simply like to say thanks:

  Ko-fi:   ko-fi.com/darsono
  PayPal:  paypal.me/darsonodark
  Email:   hots.support@gmail.com
  www:     hotstools.com

No registration required. Any amount is appreciated.


LICENSE
-------
GNU General Public License v3.0
(c) 2026 Darsono
