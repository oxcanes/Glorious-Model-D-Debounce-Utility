# Glorious Model D – Debounce Utility

A small experimental Python utility for Windows that attempts to read and change the hardware debounce setting of the original wired Glorious Model D using HID feature reports.

## Overview

Debounce is the filtering of rapid electrical transitions produced by a mechanical switch. Lowering it may allow more switch transitions to register, but does not guarantee double-clicking or higher CPS. This utility sends configuration commands to the mouse itself; it does not inject clicks, intercept input, modify Windows mouse settings, flash firmware, or need to stay running afterward.

## Compatibility

| Device | Status |
| --- | --- |
| Original wired Glorious Model D (VID 258A, PID 0033) | Intended target; hardware operation not verified |
| Model O, O−, D− | Not verified; may require different protocol |
| Model D Wireless, D 2, other revisions | Not supported by this implementation |
| Other brands | Not supported |

The script is intended for Windows 10/11 with Python 3 and HIDAPI. Other operating systems are untested. Matching a VID/PID alone does not prove firmware compatibility. Do not change these IDs to target an unrelated mouse without verifying its protocol.

## Installation

1. Install Python 3 from https://www.python.org/downloads/windows/ if necessary.
2. Save `debounce.py` in a convenient folder, such as your Desktop.
3. Open Command Prompt and install the dependency:

```cmd
py -m pip install hidapi
```

The package is named `hidapi` but imported as `hid`. `time` is part of Python's standard library. Use the same Python interpreter for installation and execution.

## Usage

Close the Glorious configuration software, connect the mouse directly to USB, and run the script from its folder:

```cmd
cd /d "%USERPROFILE%\Desktop"
py debounce.py
```

If your Desktop is redirected to OneDrive or another folder, use that actual path instead.

The script defaults to `TARGET = 2`. Open it in a text editor to change this value before running.

| TARGET | Intended debounce |
| ---: | --- |
| 2 | 2 ms (experimental, unofficial) |
| 4 | 4 ms |
| 8 | 8 ms |
| 16 | 16 ms |

These are intended values, not confirmed settings for every firmware. Use positive even integers within the intended 2–16 ms range. The current script does not validate the target. Odd values are truncated by integer division; zero encodes the read command rather than a confirmed zero-debounce setting.


The actual usage page and path may differ. `SUCCESS!` means the returned value matched the requested setting; it does not independently prove the physical debounce timing or persistence after reconnecting.

## How it works

1. Enumerates HID devices matching vendor ID `0x258A` and product ID `0x0033`.
2. Selects collections with `interface_number == 1` and prints their interface, usage page and path.
3. Opens each candidate collection.
4. Sends a read request `[5, 26, 0, 0, 0, 0]`, waits 100 ms, and tries to retrieve feature report 5. It tries buffer sizes 520, 521, 64, 6 and 1024 bytes, repeating the read request for each attempt.
5. Accepts a response only when it has at least three bytes and begins with `[5, 26]`. Interprets the third byte as a debounce value in units of 2 ms.
6. Writes `[5, 26, TARGET // 2, 0, 0, 0]` only after a successful read, then waits 200 ms.
7. Reads back the setting. Stops on a matching value; otherwise tries the next candidate. Closes the HID handle after each attempt.


## Restoring the previous setting

Record the original value printed by the script before changing it. Set `TARGET` back to that value and run the utility again, or restore a supported debounce value using the official Glorious software. A USB reconnect is not guaranteed to reset the configuration. The script does not create a backup or automatically roll back a failed write.


