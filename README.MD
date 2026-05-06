#!/usr/bin/env python3
# =============================================================================
# download_wrt.py
#
# Downloads Windows Repair Toolbox from MajorGeeks.
# By default only downloads the zip. Use flags to also extract and/or run.
#
# SYNTAX:
#   python download_wrt.py [-x] [-r [args...]]
#
# FLAGS:
#   -x            extract the zip to a folder named after it after downloading
#   -r [args...]  extract (implies -x) then launch the exe, forwarding any
#                 remaining arguments to it
#
# USAGE:
#   python download_wrt.py                   # download zip only
#   python download_wrt.py -x                # download and extract
#   python download_wrt.py -x -r            # download, extract, and run
#   python download_wrt.py -r               # same (extract implied by -r)
#   python download_wrt.py -r /silent       # run with /silent passed to exe
#
# NOTES:
#   - No third-party dependencies — standard library only
#   - The zip is always left in place after extraction
#   - If MajorGeeks changes their page structure the link-finder may need updating
# =============================================================================
