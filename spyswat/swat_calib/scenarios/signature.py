"""Fingerprint the input files of a scenario's base TxtInOut directory.

``ScenarioBatch`` stores one fingerprint per scenario name so ``resume=True`` notices when
a scenario's inputs were edited between two runs. Only file stats are read (a TxtInOut
folder can be many GB); files that SWAT writes and the worker manifest are skipped.
"""
import hashlib
import json

from spyswat.swat_calib.core.workingFolder_manager import _SWAT_WRITTEN, input_stats

UNREADABLE_PREFIX = "unreadable:"


def txinout_fingerprint(directory, ignore=_SWAT_WRITTEN) -> str:
    """SHA-1 hex digest of the sorted ``(name, size, mtime_ns)`` list of input files.

    Changes when an input file is added, removed, resized or re-written (new mtime), and
    stays the same when only files that SWAT writes or the worker manifest change. A missing
    or unreadable directory never raises: it gives the stable sentinel
    ``unreadable:<ExceptionName>``, so a batch with a broken scenario base still runs its
    other jobs (each job's failure stays in its own result) and ``resume`` compares the
    sentinel like any other value.
    """
    try:  # boundary: io
        stats = [(name, *stats) for name, stats in input_stats(directory, ignore).items()]
    except OSError as exc:
        return f"{UNREADABLE_PREFIX}{type(exc).__name__}"
    payload = json.dumps(stats, sort_keys=True)
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()
