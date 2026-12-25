"""Compare what SpySWAT reads with what SWAT wrote, on a real project of your own.

    python scripts/check_real_project.py --txtinout D:/SWAT/TxtInOut --swat-exe D:/SWAT/swat.exe --work D:/SWAT/check

The script copies the input files to ``<work>/TxtInOut``, runs SWAT there once and reads every output twice: with
SpySWAT, and by itself. Its own reading takes the order of the variables from the header line that SWAT prints, never
the column tables of SpySWAT. Your TxtInOut is only read.

The screen shows names and OK, PROBLEM or SKIPPED, no value and no path, so it can be passed on. The lines and values
behind a problem go to ``<work>/details.txt`` and the messages of SWAT to ``<work>/swat.log``: keep both on your computer.

``--no-run`` compares the outputs that are already in TxtInOut; SWAT is not started and nothing is copied.
Exit code: 0 everything that was compared agrees, 1 at least one problem or nothing compared, 2 could not start.
"""
import argparse
import logging
import os
import re
import shutil
import sys
import time
import warnings
from contextlib import contextmanager
from pathlib import Path

import numpy as np

_OUTPUTS = ("output.*", "watout.dat")
_MON = r"(\d+(?:\.\d)?)(?=\s|\.\d{5}E)"     # e10.5 prints the area without a zero, right behind the month
# Identifiers at the start of a data line, after the FORMAT statements of SWAT; width of a name in the header line
# (None: the names are separated by blanks).
_FILES = {
    "output.rch": (("RCH", "GIS", "MON"), re.compile(rf"REACH\s*(\d+)\s+(\d+)\s+{_MON}"), 12),
    "output.sub": (("SUB", "GIS", "MON"), re.compile(rf"BIGSUB\s*(\d+)\s+(\d+)\s+{_MON}"), 10),
    "output.hru": (("LULC", "HRU", "GIS", "SUB", "MGT", "MON"),
                   re.compile(rf"(.{{4}})\s*(\d+)\s+(\d{{1,9}})\s*(\d+)\s+(\d+)\s+{_MON}"), 10),     # GIS: a5,a4
    "output.sed": (("RCH", "GIS", "MON"), re.compile(rf"REACH\s*(\d+)\s+(\d+)\s+{_MON}"), None),
}
# Numbers that fill their whole field touch each other: f10.3, e10.3, or an exponent without its E.
_TOUCHING = r"[-+]?\d*\.(?:\d+E[-+]\d{2}|\d+[-+]\d{3}(?![\d.])|\d{3})"
_NO_E = re.compile(r"(\.\d+)([-+]\d{3})$")
# What SWAT may print behind the SpySWAT name of a variable: its unit, or the rest of LATQGENmm.
_UNITS = ("", "MM", "M", "THA", "KGHA", "KGH", "CT", "PCT", "DGC", "MJM2", "GENMM")


class Report:
    """Short results on the screen, everything else in the details file."""

    def __init__(self, path: Path):
        self.path = path
        self.problems = 0
        self.compared: list[str] = []

    def ok(self, text: str) -> None:
        print(f"OK       {text}")

    def skipped(self, text: str) -> None:
        print(f"SKIPPED  {text}")

    def problem(self, text: str, details: str = "") -> None:
        self.problems += 1
        print(f"PROBLEM  {text}")
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(f"{text}\n{details}\n\n")


def get_plain_name(name: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def split_numbers(text: str, width: int) -> list[float]:
    """The numbers of a line; NaN for a field of ``width`` stars (a number too large for its field)."""
    try:  # boundary: parse
        return [float(token) for token in text.split()]
    except ValueError:
        numbers = []            # rare: take the fields of this line apart
    for token in text.split():
        parts = [token]
        if token.count(".") > 1 or "*" in token:
            found = re.findall(rf"\*{{{width}}}|{_TOUCHING}", token)
            parts = found if "".join(found) == token else parts
        for part in parts:
            part = _NO_E.sub(r"\1E\2", part)
            is_number = re.fullmatch(r"[-+]?\d*\.?\d+(?:E[-+]?\d+)?", part) is not None
            numbers.append(float(part) if is_number else float("nan"))
    return numbers


def read_header(path: Path, width: int | None) -> tuple[int, list[str]]:
    """(number of the header line, names of the variables that follow the area)."""
    with open(path, encoding="latin-1") as f:
        for number, line in zip(range(1, 20), f):
            if "AREAkm2" in line:
                names = line.rstrip()[line.index("AREAkm2") + 7:]
                if width is None:
                    return number, names.split()
                return number, [names[i:i + width].strip() for i in range(0, len(names), width)]
    raise ValueError("no header line with AREAkm2")


def find_variable(column: str, names: list[str]) -> int | None:
    """Position of a SpySWAT column among the names SWAT printed (they carry the unit: ETmm, SYLDt/ha)."""
    wanted = {get_plain_name(column) + unit for unit in _UNITS}
    found = [i for i, name in enumerate(names) if get_plain_name(name) in wanted]
    return found[0] if len(found) == 1 else None


def read_raw(path: Path, columns: list[str]) -> tuple[dict, list[str], np.ndarray]:
    """Read ``columns`` without the tables of SpySWAT: ({column: values}, columns not found, line numbers)."""
    id_names, id_pattern, width = _FILES[path.name]
    header, names = read_header(path, width)
    places = {"AREAkm2": 0}
    for column in columns:
        place = find_variable(column, names)
        if column not in id_names and column not in places and place is not None:
            places[column] = place + 1
    missing = [c for c in columns if c not in places and c not in id_names]
    texts, numbers, lines = [], [], []
    with open(path, encoding="latin-1") as f:
        for number, line in enumerate(f, start=1):
            if number <= header or not line.strip():
                continue
            ids = id_pattern.match(line)
            if ids is None:
                raise ValueError(f"line {number} has no known identifiers: {line[:60]!r}")
            values = split_numbers(line[ids.end():], width or 12)
            if len(values) <= max(places.values()):
                raise ValueError(f"line {number} has only {len(values)} numbers: {line[:60]!r}")
            texts.append(ids.groups())
            numbers.append(np.array([values[i] for i in places.values()], dtype=np.float32))
            lines.append(number)
    if not lines:
        raise ValueError("no data lines")
    table = np.array(numbers)
    raw = {name: table[:, i] for i, name in enumerate(places)}
    for i, name in enumerate(id_names):
        column = [t[i].strip() for t in texts]
        raw[name] = np.array(column) if name == "LULC" else np.array(column, dtype=np.float32)
    return raw, missing, np.array(lines)


def select_months(raw: dict, unit: str) -> np.ndarray:
    """True for the monthly rows: no yearly rows, and not the last block with the average year."""
    keep = raw["MON"] <= 12
    keep[-len(np.unique(raw[unit])):] = False
    return keep


def compare_values(name: str, frame, raw: dict, lines: np.ndarray) -> list[str]:
    """One text for each column of ``frame`` that differs from ``raw``."""
    problems = []
    for column in frame.columns:
        if column not in raw:
            continue
        mine, theirs = raw[column], frame[column].to_numpy()
        if column == "LULC":
            different = mine != theirs.astype(str)
        else:
            different = ~((mine == theirs) | (np.isnan(mine) & np.isnan(theirs)))
        if different.any():
            i = int(np.argmax(different))
            problems.append(f"{column}: {int(different.sum())} of {len(mine)} rows differ; first at line {lines[i]} of "
                            f"{name}: in the file {mine[i]}, from SpySWAT {theirs[i]}")
    return problems


def check_dates(project, frame, unit: str) -> str:
    """Empty when the dates of the project fit the rows of the first unit, else the reason."""
    freq = project.FileCIO.get_iprint()
    dates = project.get_date_range(freq)
    printed = frame.loc[frame[unit] == frame[unit].iloc[0], "MON"].to_numpy()
    if len(printed) != len(dates):
        return f"{len(printed)} rows for one {unit}, but file.cio gives {len(dates)} dates ({dates[0]} to {dates[-1]})"
    wanted = dates.month if freq == "MS" else dates.dayofyear
    wrong = np.nonzero(printed != wanted.to_numpy())[0]
    if wrong.size:
        return f"row {wrong[0]} of one {unit} is step {printed[wrong[0]]}, but its date is {dates[wrong[0]]}"
    return ""


def check_output(project, folder: Path, name: str, max_mb: float, report: Report) -> None:
    path = folder / name
    if not path.is_file():
        report.skipped(f"{name}: SWAT did not write it")
        return
    if path.stat().st_size > max_mb * 1e6:
        report.skipped(f"{name}: larger than --max-mb {max_mb:g}")
        return
    freq = project.FileCIO.get_iprint()
    if name == "output.sed" and freq != "D":
        report.skipped(f"{name}: SpySWAT reads it for daily print only")
        return
    if freq == "YS":
        report.skipped(f"{name}: yearly print (IPRINT = 2) is not covered by this check")
        return
    unit = {"output.sub": "SUB", "output.hru": "HRU"}.get(name, "RCH")
    report.compared.append(name)
    try:  # boundary: ui
        frame = getattr(project.Output, f"read_{name[-3:]}")()
        raw, missing, lines = read_raw(path, list(frame.columns))
    except Exception as exc:
        report.problem(f"{name}: could not be read ({type(exc).__name__}, see details.txt)", str(exc))
        return
    if freq == "MS":
        keep = select_months(raw, unit)
        raw, lines = {column: values[keep] for column, values in raw.items()}, lines[keep]
    if len(lines) != len(frame):
        report.problem(f"{name}: number of rows", f"in the file {len(lines)}, from SpySWAT {len(frame)}")
        return
    problems = compare_values(name, frame, raw, lines)
    compared = len(frame.columns) - len(missing)
    if problems:
        report.problem(f"{name}: values of {', '.join(p.split(':')[0] for p in problems)}", "\n".join(problems))
    else:
        report.ok(f"{name}: values of {compared} columns agree")
    if missing:
        report.problem(f"{name}: columns that SWAT does not name in its header line: {', '.join(missing)}")
    reason = check_dates(project, frame, unit)
    if reason:
        report.problem(f"{name}: dates do not fit the simulation period in file.cio", reason)
    else:
        report.ok(f"{name}: dates fit file.cio")


def get_file_stats(folder: Path) -> dict:
    return {p.name: (p.stat().st_size, p.stat().st_mtime_ns) for p in folder.iterdir() if p.is_file()}


@contextmanager
def send_child_output_to(path: Path):
    """Programs started inside the block write to ``path``: the messages of SWAT may hold names and paths."""
    sys.stdout.flush()
    sys.stderr.flush()
    with open(path, "ab") as f:
        saved = os.dup(1), os.dup(2)
        os.dup2(f.fileno(), 1)
        os.dup2(f.fileno(), 2)
    try:
        yield
    finally:
        for number, copy in zip((1, 2), saved, strict=True):
            os.dup2(copy, number)
            os.close(copy)


def run_swat(project, folder: Path, report: Report) -> bool:
    """Run SWAT once; False when it failed or wrote no new output.rch."""
    print("Running SWAT once in the copy; this takes as long as one normal run (progress: swat.log) ...", flush=True)
    start = time.time()
    try:  # boundary: ui
        with send_child_output_to(report.path.with_name("swat.log")):
            project.run()
        project.Output.check_complete(".rch")
    except Exception as exc:
        report.problem(f"SWAT run: no usable output.rch ({type(exc).__name__}, see details.txt)", str(exc))
        return False
    if (folder / "output.rch").stat().st_mtime < start - 2:
        report.problem("SWAT run: output.rch is older than the run")
        return False
    report.ok("SWAT run: finished with a complete output.rch")
    return True


def parse_arguments(argv) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--txtinout", type=Path, required=True, help="your TxtInOut; it is only read")
    parser.add_argument("--work", type=Path, required=True, help="new or empty folder for the copy and details.txt")
    parser.add_argument("--swat-exe", type=Path, help="SWAT executable (not needed with --no-run)")
    parser.add_argument("--no-run", action="store_true", help="compare the outputs that are already in TxtInOut")
    parser.add_argument("--max-mb", type=float, default=300, help="skip larger output files (default 300)")
    return parser.parse_args(argv)


def find_reason_not_to_start(args: argparse.Namespace) -> str:
    if not (args.txtinout / "file.cio").is_file():
        return "--txtinout is not a TxtInOut folder: it has no file.cio"
    if args.work.exists() and (not args.work.is_dir() or any(args.work.iterdir())):
        return "--work has to be a new or an empty folder"
    if args.txtinout.resolve() in (args.work.resolve(), *args.work.resolve().parents):
        return "--work must not be inside TxtInOut"
    if not args.no_run and (args.swat_exe is None or not args.swat_exe.is_file()):
        return "--swat-exe has to name your SWAT executable (or use --no-run)"
    return ""


def check_project(source: Path, work: Path, exe: Path, args: argparse.Namespace, report: Report) -> None:
    """Copy, run and compare. SpySWAT is imported here, from the repository that holds this script."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from spyswat import SWATProject

    before = get_file_stats(source)
    folder = source
    if not args.no_run:
        folder = work / "TxtInOut"
        print("Copying the input files ...", flush=True)
        shutil.copytree(source, folder, ignore=shutil.ignore_patterns(*_OUTPUTS))
    project = SWATProject(folder, work / "parallel", exe)
    if args.no_run or run_swat(project, folder, report):
        for name in _FILES:
            check_output(project, folder, name, args.max_mb, report)
        if not report.compared:
            report.problem("nothing was compared")
    if get_file_stats(source) == before:
        report.ok("your TxtInOut is unchanged")
    else:
        report.problem("your TxtInOut changed during the check (another program?)")


def main(argv=None) -> int:
    args = parse_arguments(argv)
    try:  # boundary: ui
        reason = find_reason_not_to_start(args)
    except OSError as exc:
        reason = f"a folder cannot be read ({type(exc).__name__})"
    if reason:
        print(f"Cannot start: {reason}")
        return 2
    source, work = args.txtinout.resolve(), args.work.resolve()
    exe = args.swat_exe.resolve() if args.swat_exe else work / "not-needed.exe"
    old_folder = Path.cwd()
    try:  # boundary: ui
        work.mkdir(parents=True, exist_ok=True)
        os.chdir(work)                      # SpySWAT writes logs/ into the current folder
    except OSError as exc:
        print(f"Cannot start: the work folder cannot be used ({type(exc).__name__})")
        return 2
    logging.disable(logging.CRITICAL)       # the messages of SpySWAT hold paths
    report = Report(work / "details.txt")
    try:  # boundary: ui
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            check_project(source, work, exe, args, report)
    except Exception as exc:
        report.problem(f"the check stopped ({type(exc).__name__}, see details.txt)", str(exc))
    finally:
        logging.disable(logging.NOTSET)
        os.chdir(old_folder)
    print()
    if report.problems:
        print(f"Result: {report.problems} problem(s). Lines and values are in details.txt in the work folder.")
        return 1
    print(f"Result: SpySWAT reads the same as SWAT wrote in {', '.join(report.compared)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
