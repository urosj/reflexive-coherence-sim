#!/usr/bin/env python3
"""Recursively rewrite .npz archives with a chosen ZIP storage mode.

NumPy .npz files are ZIP archives containing .npy members. This tool preserves
the archive entries and rewrites each file using ZIP_DEFLATED compression at a
low compression level by default, or ZIP_STORED when --store is requested. It
streams members instead of loading arrays.
"""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path


COPY_BUFFER_SIZE = 8 * 1024 * 1024


@dataclass(frozen=True)
class CompressionResult:
    path: Path
    old_size: int
    new_size: int
    replaced: bool
    skipped_larger: bool


def _archive_compression_types(path: Path) -> set[int]:
    with zipfile.ZipFile(path, "r") as archive:
        return {info.compress_type for info in archive.infolist() if not info.is_dir()}


def _format_bytes(size: int) -> str:
    units = ["B", "KiB", "MiB", "GiB", "TiB"]
    value = float(size)
    for unit in units:
        if abs(value) < 1024.0 or unit == units[-1]:
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.2f} {unit}"
        value /= 1024.0
    return f"{size} B"


def _clone_zip_info(info: zipfile.ZipInfo, *, compression: int) -> zipfile.ZipInfo:
    cloned = zipfile.ZipInfo(filename=info.filename, date_time=info.date_time)
    cloned.comment = info.comment
    cloned.extra = info.extra
    cloned.internal_attr = info.internal_attr
    cloned.external_attr = info.external_attr
    cloned.create_system = info.create_system
    cloned.compress_type = compression
    return cloned


def _copy_member(
    source: zipfile.ZipFile,
    target: zipfile.ZipFile,
    info: zipfile.ZipInfo,
    *,
    compression: int,
) -> None:
    new_info = _clone_zip_info(info, compression=compression)
    if info.is_dir():
        target.writestr(new_info, b"")
        return

    with source.open(info, "r") as src, target.open(new_info, "w") as dst:
        shutil.copyfileobj(src, dst, length=COPY_BUFFER_SIZE)


def _recompress_archive(
    path: Path,
    *,
    compression: int,
    level: int,
    dry_run: bool,
    skip_if_larger: bool,
) -> CompressionResult:
    before = path.stat()
    old_size = before.st_size
    tmp_fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".recompressing",
        dir=path.parent,
    )
    os.close(tmp_fd)
    tmp_path = Path(tmp_name)

    try:
        with zipfile.ZipFile(path, "r") as source:
            zip_kwargs = {
                "compression": compression,
                "allowZip64": True,
            }
            if compression == zipfile.ZIP_DEFLATED:
                zip_kwargs["compresslevel"] = level
            with zipfile.ZipFile(tmp_path, "w", **zip_kwargs) as target:
                target.comment = source.comment
                for info in source.infolist():
                    _copy_member(source, target, info, compression=compression)

        new_size = tmp_path.stat().st_size
        skipped_larger = skip_if_larger and new_size > old_size

        if dry_run or skipped_larger:
            tmp_path.unlink(missing_ok=True)
            return CompressionResult(
                path=path,
                old_size=old_size,
                new_size=new_size,
                replaced=False,
                skipped_larger=skipped_larger,
            )

        os.replace(tmp_path, path)
        os.chmod(path, stat.S_IMODE(before.st_mode))
        return CompressionResult(
            path=path,
            old_size=old_size,
            new_size=new_size,
            replaced=True,
            skipped_larger=False,
        )
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def _iter_npz_files(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() == ".npz"
    )


def _print_result(
    root: Path,
    result: CompressionResult,
    *,
    dry_run: bool,
    replaced_status: str,
) -> None:
    rel_path = result.path.relative_to(root)
    delta = result.old_size - result.new_size
    if result.old_size:
        pct = (delta / result.old_size) * 100.0
    else:
        pct = 0.0

    if result.skipped_larger:
        status = "SKIP-LARGER"
    elif dry_run:
        status = "DRY-RUN"
    elif result.replaced:
        status = replaced_status
    else:
        status = "SKIPPED"

    print(
        f"[{status}] {rel_path} "
        f"{_format_bytes(result.old_size)} -> {_format_bytes(result.new_size)} "
        f"(saved {_format_bytes(delta)}, {pct:.2f}%)"
    )


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Recursively find .npz files below a directory and rewrite them "
            "with ZIP_DEFLATED compression or ZIP_STORED no-compression mode."
        )
    )
    parser.add_argument("directory", help="Directory to scan recursively.")
    parser.add_argument(
        "--level",
        type=int,
        default=1,
        choices=range(0, 10),
        metavar="0-9",
        help="ZIP deflate compression level to use. Default: 1.",
    )
    parser.add_argument(
        "--store",
        action="store_true",
        help="Rewrite archives with ZIP_STORED entries instead of compression.",
    )
    parser.add_argument(
        "--force-store",
        action="store_true",
        help=(
            "Required with --store. Rewriting to ZIP_STORED usually increases "
            "archive size."
        ),
    )
    parser.add_argument(
        "--only-stored",
        action="store_true",
        help="Only rewrite archives whose members are currently all ZIP_STORED.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help=(
            "Build temporary compressed archives for size estimates, but do "
            "not replace original files."
        ),
    )
    parser.add_argument(
        "--skip-if-larger",
        action="store_true",
        help="Do not replace a file if the recompressed archive is larger.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress per-file output and print only the final summary.",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    if args.store and not args.force_store:
        print(
            "[ERROR] --store rewrites archives without compression and usually "
            "increases size. Re-run with --force-store if that is intentional.",
            file=sys.stderr,
        )
        return 2

    root = Path(args.directory).expanduser().resolve()

    if not root.exists():
        print(f"[ERROR] Directory does not exist: {root}", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"[ERROR] Not a directory: {root}", file=sys.stderr)
        return 2

    files = _iter_npz_files(root)
    compression = zipfile.ZIP_STORED if args.store else zipfile.ZIP_DEFLATED
    mode = "ZIP_STORED" if args.store else "ZIP_DEFLATED"
    replaced_status = "STORED" if args.store else "COMPRESSED"
    print(f"[NPZ] Root: {root}")
    print(f"[NPZ] Found {len(files)} .npz file(s)")
    print(f"[NPZ] Mode: {mode}")
    if compression == zipfile.ZIP_DEFLATED:
        print(f"[NPZ] Compression level: {args.level}")

    total_old = 0
    total_new = 0
    replaced = 0
    skipped_larger = 0
    skipped_mode = 0
    failed = 0

    for path in files:
        if args.only_stored:
            try:
                compression_types = _archive_compression_types(path)
            except zipfile.BadZipFile:
                failed += 1
                print(f"[ERROR] Bad ZIP/NPZ archive: {path}", file=sys.stderr)
                continue
            except Exception as exc:  # pragma: no cover - defensive CLI boundary.
                failed += 1
                print(f"[ERROR] Failed to inspect {path}: {exc}", file=sys.stderr)
                continue

            if compression_types != {zipfile.ZIP_STORED}:
                skipped_mode += 1
                continue

        try:
            result = _recompress_archive(
                path,
                compression=compression,
                level=args.level,
                dry_run=args.dry_run,
                skip_if_larger=args.skip_if_larger,
            )
        except zipfile.BadZipFile:
            failed += 1
            print(f"[ERROR] Bad ZIP/NPZ archive: {path}", file=sys.stderr)
            continue
        except Exception as exc:  # pragma: no cover - defensive CLI boundary.
            failed += 1
            print(f"[ERROR] Failed to recompress {path}: {exc}", file=sys.stderr)
            continue

        total_old += result.old_size
        total_new += result.new_size
        if result.replaced:
            replaced += 1
        if result.skipped_larger:
            skipped_larger += 1
        if not args.quiet:
            _print_result(
                root,
                result,
                dry_run=args.dry_run,
                replaced_status=replaced_status,
            )

    total_delta = total_old - total_new
    if total_old:
        total_pct = (total_delta / total_old) * 100.0
    else:
        total_pct = 0.0

    print(
        "[SUMMARY] "
        f"old={_format_bytes(total_old)} "
        f"new={_format_bytes(total_new)} "
        f"saved={_format_bytes(total_delta)} "
        f"({total_pct:.2f}%) "
        f"replaced={replaced} "
        f"skipped_larger={skipped_larger} "
        f"skipped_mode={skipped_mode} "
        f"failed={failed}"
    )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
