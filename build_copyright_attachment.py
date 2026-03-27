#!/usr/bin/env python3
"""
build_copyright_attachment.py  v1.0
Philippine IPOPHL Class N Copyright Registration
Text Attachment Compiler (Deposit Copy Builder)

PURPOSE : Recursively compiles all text-based source files from a root
          project directory into a single formatted .txt deposit-copy
          attachment, split into IPOPHL size-compliant parts as needed.

USAGE   : Edit the CONFIG section below, then run:
              python build_copyright_attachment.py

OUTPUT  : <OUTPUT_BASE>_Part1.txt, _Part2.txt ... in <OUTPUT_DIR>
          <OUTPUT_BASE>_MANIFEST.txt  (table of contents + stats)

REF     : IPOPHL Memorandum Circular No. 2022-001 (e-Copyright system)
          RA 8293 (Intellectual Property Code of the Philippines)
          Class N = Literary Works incl. computer programs / source code

REQUIRES: Python 3.6+  (no third-party packages)
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# =============================================================================
#  SECTION 1 -- USER CONFIGURATION  (edit these before running)
# =============================================================================

# Root directory containing your project (str or Path)
ROOT_DIR = r"C:\MyProject"

# Base name for output files (no extension, no spaces recommended)
OUTPUT_BASE = "CopyrightDeposit"

# Directory where output files will be written (created if absent)
OUTPUT_DIR = r"C:\MyProject\_copyright_output"

# ---- IPOPHL portal upload size limit per file (bytes) ----
# IPOPHL e-Copyright system enforces ~10 MB per attachment.
# Default is 9,437,184 bytes (9 MB) -- a safe margin under 10 MB.
# Adjust if IPOPHL updates their limit.
SIZE_LIMIT = 9_437_184

# ---- File extensions to INCLUDE (lowercase, with leading dot) ----
# Add or remove extensions matching your Class N work (source code, docs, etc.)
INCLUDE_EXTS = {
    ".txt", ".md", ".html", ".htm", ".css",
    ".js", ".ts", ".jsx", ".tsx",
    ".py", ".java", ".c", ".cpp", ".h", ".cs",
    ".php", ".rb", ".go", ".rs",
    ".bat", ".cmd", ".sh", ".sql",
    ".xml", ".json", ".yaml", ".yml",
    ".ini", ".cfg", ".conf", ".env",
    ".csv", ".asm", ".vbs", ".ps1",
    ".r", ".m", ".swift", ".kt", ".dart",
    ".lua", ".pl", ".ex", ".exs",
    ".clj", ".scala", ".groovy",
}

# ---- Directory names to SKIP (exact folder name match, case-insensitive) ----
SKIP_DIRS = {
    "node_modules", ".git", ".svn", ".hg",
    "__pycache__", ".venv", "venv",
    "dist", "build", "bin", "obj",
    ".vs", ".idea", ".vscode",
    "_copyright_output",
}

# ---- Work / Registration metadata (appears in every part header) ----
WORK_TITLE   = "[Title of Work]"
AUTHOR_NAME  = "[Author / Applicant Full Name]"
AUTHOR_ADDR  = "[Address]"
YEAR_CREATED = "[Year]"
IPOPHL_APP   = "[Application No. or PENDING]"

# =============================================================================
#  SECTION 2 -- INTERNAL HELPERS  (do not edit below this line)
# =============================================================================

SEP_WIDE = "=" * 80
SEP_FILE = "~" * 80
SEP_DASH = "-" * 40
NOW      = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

PART_HEADER_TEMPLATE = """\
{sep}
 IPOPHL CLASS N COPYRIGHT REGISTRATION -- DEPOSIT COPY
 {title}
{sep}
 Author / Applicant : {author}
 Address            : {address}
 Year of Creation   : {year}
 IPOPHL App. No.    : {appno}
 Part               : {part}
 Generated          : {now}
 Source Root        : {root}
{sep}
 NOTICE: This deposit copy was compiled automatically from source files
 in the above directory.  It constitutes the work submitted for copyright
 registration under RA 8293 (IP Code of the Philippines), Section 191.
{sep}

""".format

PART_FOOTER_TEMPLATE = """
{sep}
 END OF PART {part}
 {title}
 {author}
{sep}
""".format


def part_path(part_num: int) -> Path:
    return Path(OUTPUT_DIR) / f"{OUTPUT_BASE}_Part{part_num}.txt"


def open_part(part_num: int):
    """Create a new part file and write its header. Returns open file handle."""
    p = part_path(part_num)
    fh = open(p, "w", encoding="utf-8", errors="replace")
    fh.write(PART_HEADER_TEMPLATE(
        sep=SEP_WIDE, title=WORK_TITLE, author=AUTHOR_NAME,
        address=AUTHOR_ADDR, year=YEAR_CREATED, appno=IPOPHL_APP,
        part=part_num, now=NOW, root=str(ROOT_DIR),
    ))
    return fh


def close_part(fh, part_num: int):
    """Write the part footer and close the file handle."""
    fh.write(PART_FOOTER_TEMPLATE(
        sep=SEP_WIDE, part=part_num,
        title=WORK_TITLE, author=AUTHOR_NAME,
    ))
    fh.close()


def should_skip_dir(dirpath: Path, root: Path) -> bool:
    """Return True if any component of dirpath (relative to root) is in SKIP_DIRS."""
    try:
        rel = dirpath.relative_to(root)
    except ValueError:
        return False
    return any(part.lower() in {d.lower() for d in SKIP_DIRS} for part in rel.parts)


def should_skip_file(filepath: Path, root: Path, out_dir: Path) -> tuple[bool, str]:
    """
    Return (skip: bool, reason: str).
    reason is empty string when skip is False.
    """
    # Already in the output directory
    try:
        filepath.relative_to(out_dir)
        return True, "inside output dir"
    except ValueError:
        pass

    # Inside an excluded directory
    if should_skip_dir(filepath.parent, root):
        return True, "excluded dir"

    # Extension not in the include list
    if filepath.suffix.lower() not in INCLUDE_EXTS:
        return True, "extension not included"

    # Empty file
    size = filepath.stat().st_size
    if size == 0:
        return True, "empty file"

    # File alone exceeds the part size limit
    if size > SIZE_LIMIT:
        return True, f"exceeds size limit ({size:,} bytes)"

    return False, ""


def format_bytes(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:,.1f} {unit}" if unit != "B" else f"{n:,} {unit}"
        n /= 1024
    return f"{n:,.1f} TB"


# =============================================================================
#  SECTION 3 -- MAIN
# =============================================================================

def main():
    root    = Path(ROOT_DIR).resolve()
    out_dir = Path(OUTPUT_DIR).resolve()
    manifest_path = out_dir / f"{OUTPUT_BASE}_MANIFEST.txt"

    # ---- Validate ----
    print()
    print("  " + "=" * 60)
    print("   IPOPHL Class N Copyright Registration - Attachment Builder")
    print("  " + "=" * 60)
    print(f"   Root    : {root}")
    print(f"   Output  : {out_dir}")
    print(f"   Limit   : {SIZE_LIMIT:,} bytes per part")
    print("  " + "=" * 60)
    print()

    if not root.is_dir():
        print(f"  [ERROR] ROOT_DIR does not exist: {root}")
        print("          Please edit the CONFIG section and try again.")
        sys.exit(1)

    out_dir.mkdir(parents=True, exist_ok=True)

    # ---- Scan and compile ----
    print(f"  [INFO] Scanning {root} ...")
    print()

    part_num     = 1
    current_size = 0
    total_files  = 0
    total_bytes  = 0
    skipped      = 0
    toc_entries  = []  # list of (part_num, rel_path_str, size)

    current_fh = open_part(part_num)
    SEPARATOR_OVERHEAD = 512  # bytes reserved per file for separator block

    # os.walk lets us prune entire subtrees before descending
    for dirpath_str, dirnames, filenames in os.walk(root):
        dirpath = Path(dirpath_str)

        # Prune excluded directories in-place so os.walk never descends into them
        dirnames[:] = [
            d for d in dirnames
            if d.lower() not in {s.lower() for s in SKIP_DIRS}
            and not (dirpath / d).resolve().is_relative_to(out_dir)
        ]
        dirnames.sort()  # deterministic order

        for filename in sorted(filenames):
            filepath = (dirpath / filename).resolve()

            skip, reason = should_skip_file(filepath, root, out_dir)
            if skip:
                if reason.startswith("exceeds size limit"):
                    print(f"  [WARN] File {reason} -- skipped: {filepath}")
                skipped += 1
                continue

            size = filepath.stat().st_size
            rel  = str(filepath.relative_to(root))

            # Roll to a new part if this file would overflow the current one
            if current_size + size + SEPARATOR_OVERHEAD > SIZE_LIMIT:
                close_part(current_fh, part_num)
                part_num    += 1
                current_size = 0
                current_fh   = open_part(part_num)
                print(f"  [INFO] Opened Part {part_num}")

            # Write separator block
            current_fh.write("\n")
            current_fh.write(SEP_FILE + "\n")
            current_fh.write(f"  FILE  : {rel}\n")
            current_fh.write(f"  SIZE  : {size:,} bytes\n")
            current_fh.write(SEP_FILE + "\n\n")

            # Append file content
            try:
                text = filepath.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                print(f"  [WARN] Could not read {filepath}: {exc}")
                skipped += 1
                continue

            current_fh.write(text)
            if not text.endswith("\n"):
                current_fh.write("\n")

            # Update counters
            current_size += size + SEPARATOR_OVERHEAD
            total_files  += 1
            total_bytes  += size
            toc_entries.append((part_num, rel, size))

            print(f"  [OK]   {filename}  ({size:,} bytes)  -> Part{part_num}")

    close_part(current_fh, part_num)

    # ---- Write manifest ----
    print()
    print("  [INFO] Writing manifest...")

    with open(manifest_path, "w", encoding="utf-8") as mf:

        # Header
        mf.write(SEP_WIDE + "\n")
        mf.write(" IPOPHL CLASS N COPYRIGHT REGISTRATION -- DEPOSIT COPY MANIFEST\n")
        mf.write(SEP_WIDE + "\n\n")
        mf.write(f"  Title of Work   : {WORK_TITLE}\n")
        mf.write(f"  Author/Applicant: {AUTHOR_NAME}\n")
        mf.write(f"  Address         : {AUTHOR_ADDR}\n")
        mf.write(f"  Year of Creation: {YEAR_CREATED}\n")
        mf.write(f"  IPOPHL App. No. : {IPOPHL_APP}\n")
        mf.write(f"  Generated       : {NOW}\n")
        mf.write(f"  Builder Script  : build_copyright_attachment.py v1.0\n\n")

        # Summary
        mf.write("  COMPILATION SUMMARY\n")
        mf.write("  " + SEP_DASH + "\n")
        mf.write(f"  Source Root     : {root}\n")
        mf.write(f"  Total Parts     : {part_num}\n")
        mf.write(f"  Total Files     : {total_files}\n")
        mf.write(f"  Total Bytes     : {total_bytes:,}  ({format_bytes(total_bytes)})\n")
        mf.write(f"  Skipped Items   : {skipped}\n")
        mf.write(f"  Size Limit/Part : {SIZE_LIMIT:,} bytes\n\n")

        mf.write("  INCLUDED FILE TYPES:\n")
        mf.write("  " + "  ".join(sorted(INCLUDE_EXTS)) + "\n\n")

        mf.write("  EXCLUDED DIRECTORIES:\n")
        mf.write("  " + "  ".join(sorted(SKIP_DIRS)) + "\n\n")

        # Table of contents
        mf.write(SEP_WIDE + "\n")
        mf.write(" TABLE OF CONTENTS\n")
        mf.write(SEP_WIDE + "\n\n")

        current_part_label = None
        for (pnum, rel, sz) in toc_entries:
            label = f"Part{pnum}"
            if label != current_part_label:
                if current_part_label is not None:
                    mf.write("\n")
                mf.write(f"  [ {label} ]\n")
                mf.write("  " + SEP_DASH + "\n")
                current_part_label = label
            mf.write(f"    {rel}  ({sz:,} bytes)\n")

        # Submission instructions
        mf.write("\n")
        mf.write(SEP_WIDE + "\n")
        mf.write(" SUBMISSION INSTRUCTIONS\n")
        mf.write(SEP_WIDE + "\n\n")
        mf.write("  1. Log in to the IPOPHL e-Copyright portal:\n")
        mf.write("     https://ecopyright.ipophl.gov.ph\n\n")
        mf.write("  2. Select Class N -- Literary Works.\n\n")
        mf.write("  3. Upload files in the following order:\n")
        mf.write(f"     1.  {OUTPUT_BASE}_MANIFEST.txt    (attach first as cover/TOC)\n")
        for p in range(1, part_num + 1):
            mf.write(f"     {p + 1}.  {OUTPUT_BASE}_Part{p}.txt\n")
        mf.write("\n")
        mf.write(f"  4. Each file must be under 10 MB. Parts generated by this script\n")
        mf.write(f"     are capped at {SIZE_LIMIT:,} bytes (~9 MB) for upload margin.\n\n")
        mf.write("  5. Retain originals and this manifest for your records.\n\n")
        mf.write("  LEGAL NOTICE\n")
        mf.write("  " + SEP_DASH[:12] + "\n")
        mf.write("  Copyright subsists in original works under Section 172 of RA 8293\n")
        mf.write("  (Intellectual Property Code of the Philippines).  Registration is\n")
        mf.write("  not a condition of copyright protection but constitutes prima facie\n")
        mf.write("  evidence of ownership.\n\n")
        mf.write(SEP_WIDE + "\n")

    # ---- Final report ----
    print()
    print("  " + "=" * 60)
    print("   BUILD COMPLETE")
    print("  " + "=" * 60)
    print(f"   Output directory : {out_dir}")
    print(f"   Parts generated  : {part_num}")
    print(f"   Files compiled   : {total_files}")
    print(f"   Total size       : {total_bytes:,} bytes  ({format_bytes(total_bytes)})")
    print(f"   Files skipped    : {skipped}")
    print("  " + "=" * 60)
    print()
    print("   Attach files to your IPOPHL Class N application in this order:")
    print(f"     1.  {OUTPUT_BASE}_MANIFEST.txt")
    for p in range(1, part_num + 1):
        print(f"     {p + 1}.  {OUTPUT_BASE}_Part{p}.txt")
    print()
    print("   IMPORTANT: Verify each part is under 10 MB before uploading.")
    print()


if __name__ == "__main__":
    main()
