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

import re
import sys
import subprocess
import urllib.request
import zipfile
from pathlib import Path

MIRROR_PAGE = "https://www.majorgeeks.com/mg/getmirror/windows_repair_toolbox,1.html"
REFERER     = "https://www.majorgeeks.com/files/details/windows_repair_toolbox.html"
UA          = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:150.0) Gecko/20100101 Firefox/150.0"

def fetch(url, referer=None):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "text/html,application/xhtml+xml,*/*;q=0.9")
    req.add_header("Accept-Language", "en-US,en;q=0.9")
    if referer:
        req.add_header("Referer", referer)
    with urllib.request.urlopen(req) as r:
        return r.read().decode("utf-8", errors="replace"), r.url

def find_direct_link(html, page_url):
    m = re.search(r'<meta[^>]+http-equiv=["\']?refresh["\']?[^>]+content=["\'][^;]*;\s*url=([^"\'>\s]+)', html, re.I)
    if m:
        return m.group(1).strip("'\"")
    m = re.search(r'href=["\']([^"\']+\.(?:zip|exe|msi|7z|rar))["\']', html, re.I)
    if m:
        link = m.group(1)
        if link.startswith("http"):
            return link
        from urllib.parse import urljoin
        return urljoin(page_url, link)
    m = re.search(r'https?://[^\s"\'<>]+\.(?:zip|exe|msi|7z)', html, re.I)
    if m:
        return m.group(0)
    return None

def download(url, dest, referer):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    req.add_header("Referer", referer)
    with urllib.request.urlopen(req) as r:
        total = int(r.headers.get("Content-Length", 0))
        done  = 0
        with open(dest, "wb") as f:
            while True:
                buf = r.read(65536)
                if not buf:
                    break
                f.write(buf)
                done += len(buf)
                if total:
                    print(f"\r  {done:,} / {total:,} bytes  ({done/total*100:.1f}%)", end="", flush=True)
        print()
    return done

def find_exe(directory):
    exes = list(directory.rglob("*.exe"))
    if not exes:
        return None
    exes.sort(key=lambda p: (len(p.parts), p.name.lower()))
    return exes[0]

def main():
    args = sys.argv[1:]
    do_extract = "-x" in args
    do_run     = "-r" in args

    if do_run:
        do_extract = True  # -r implies -x

    # collect anything after -r as exe args
    exe_args = []
    if do_run:
        r_idx = args.index("-r")
        exe_args = args[r_idx + 1:]

    step = 1
    total_steps = 2 + do_extract + do_run

    print(f"[{step}/{total_steps}] Fetching mirror page: {MIRROR_PAGE}")
    html, final_url = fetch(MIRROR_PAGE, referer=REFERER)
    step += 1

    print(f"[{step}/{total_steps}] Locating direct download link...")
    link = find_direct_link(html, final_url)
    if not link:
        print("ERROR: Could not find a download link in the mirror page.")
        sys.exit(1)
    print(f"       → {link}")

    filename = link.split("/")[-1].split("?")[0] or "windows_repair_toolbox.zip"
    zip_path  = Path(filename)
    step += 1

    print(f"[{step}/{total_steps}] Downloading → {zip_path}")
    download(link, zip_path, referer=final_url)

    if not do_extract:
        print(f"\nDone. {zip_path.resolve()}")
        return

    step += 1
    extract_dir = zip_path.with_suffix("")
    print(f"[{step}/{total_steps}] Extracting → {extract_dir}/")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_dir)

    if not do_run:
        print(f"\nDone. {extract_dir.resolve()}")
        return

    exe = find_exe(extract_dir)
    if not exe:
        print(f"ERROR: No .exe found in {extract_dir}.")
        sys.exit(1)

    print(f"\nLaunching: {exe} {' '.join(exe_args)}\n")
    import ctypes
    exe = exe.resolve()
    ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", str(exe), " ".join(exe_args) or None, str(exe.parent), 1)
    if ret <= 32:
        print(f"ERROR: ShellExecuteW failed with code {ret}")
    else:
        print(f"OK: ShellExecuteW returned {ret}")

if __name__ == "__main__":
    main()
