"""What a batch reads from the output files of SWAT: the request, and the table of one run.

Every request has one flat name: ``FLOW_OUTcms`` for output.rch, ``sub.WYLD``, ``hru.ET`` or
``sed.SED_OUTtons`` for the other files. The columns of a table are ``<name>@<number>``.
"""
from collections.abc import Mapping

import numpy as np
import pandas as pd

from spyswat.swat_calib.core import OutputFileManager, TxInOut
from spyswat.swat_calib.io import FileCIO
from spyswat.swat_calib.io.mapping_output import OutputFileReader

ALL = "all"
Numbers = list[int] | str                      # reach, subbasin or HRU numbers, or ALL
# output file -> (column with the number, what it numbers, name of that column level in a result)
FILES = {"rch": ("RCH", "reach", "reach"), "sub": ("SUB", "subbasin", "sub"),
         "hru": ("HRU", "HRU", "hru"), "sed": ("RCH", "reach", "reach")}


def get_name(file: str, variable: str) -> str:
    return variable if file == "rch" else f"{file}.{variable}"


def split_name(name: str) -> tuple[str, str]:
    """``"sub.WYLD"`` -> ``("sub", "WYLD")``; a name without a file belongs to output.rch."""
    file, _, variable = name.rpartition(".")
    return file or "rch", variable


def _has_values(file: str, variable: str) -> bool:
    info = OutputFileReader.MAPPING_CLASSES[f".{file}"].get_column_info(variable)
    return info is not None and info.get("category") not in ("identifier", "time")


def _check_variable(file: str, variable: str) -> None:
    if _has_values(file, variable):
        return
    others = [f for f in FILES if f != file and _has_values(f, variable)]
    hint = f"; it is in {', '.join(others)}: outputs={{{others[0]!r}: {{{variable!r}: ...}}}}" if others else ""
    raise ValueError(f"output.{file} has no variable {variable!r} that a batch can read{hint}")


def _normalise_numbers(name: str, numbers) -> Numbers:
    if isinstance(numbers, str):
        if numbers != ALL:
            raise ValueError(f"outputs: {name!r} needs a list of numbers or {ALL!r}, got {numbers!r}")
        return ALL
    if isinstance(numbers, (int, np.integer)):
        numbers = [numbers]
    unique = list(dict.fromkeys(int(n) for n in numbers))
    if not unique:
        raise ValueError(f"No reaches, subbasins or HRUs given for output {name!r}")
    return unique


def normalise_outputs(outputs: Mapping) -> dict[str, Numbers]:
    """``{variable: numbers}`` (output.rch) and ``{file: {variable: numbers}}`` -> ``{flat name: numbers}``."""
    result: dict[str, Numbers] = {}
    for key, value in outputs.items():
        if isinstance(value, Mapping):
            if key not in FILES:
                raise ValueError(f"outputs: unknown output file {key!r}; use one of {', '.join(FILES)}")
            if not value:
                raise ValueError(f"outputs: no variable given for output file {key!r}")
            file, variables = key, value
        elif key in FILES:
            raise ValueError(f"outputs: {key!r} needs {{variable: numbers or {ALL!r}}}, got {value!r}")
        else:
            file, variables = "rch", {key: value}
        for variable, numbers in variables.items():
            _check_variable(file, variable)
            name = get_name(file, variable)
            if name in result:
                raise ValueError(f"outputs: {variable!r} of output.{file} is given twice")
            result[name] = _normalise_numbers(name, numbers)
    if not result:
        raise ValueError("outputs must name at least one variable")
    return result


def _read_file(output: OutputFileManager, file: str, wanted: dict[str, Numbers], freq: str,
               dates: pd.DatetimeIndex) -> dict[str, tuple[list[int], np.ndarray]]:
    """{variable: (numbers, values by date and number)} of one output file."""
    id_column, word, _ = FILES[file]
    rows = getattr(output, f"read_{file}")(columns=list(wanted))
    ids = rows[id_column].to_numpy().astype(int)
    width = len(np.unique(ids))                      # rows of one date
    if not width or len(rows) != width * len(dates):
        raise ValueError(f"output.{file} has {len(rows)} rows for {width} {word} numbers but file.cio ({freq}) "
                         f"implies {len(dates)} dates ({dates[0].date()} .. {dates[-1].date()})")
    ids = ids.reshape(-1, width)
    if (ids != ids[0]).any():
        raise ValueError(f"output.{file} does not list the same {word} numbers for every date")
    printed = rows["MON"].to_numpy().astype(int).reshape(-1, width)
    expected = np.asarray(dates.dayofyear if freq == "D" else dates.month)
    if (printed != expected[:, None]).any():
        i = int(np.argmax((printed != expected[:, None]).any(axis=1)))
        raise ValueError(f"output.{file} does not fit the period in file.cio ({freq}): the row of {dates[i].date()} "
                         f"has {printed[i].min()} in the column MON, expected {expected[i]}")
    place = {int(n): i for i, n in enumerate(ids[0])}
    tables = {}
    for variable, numbers in wanted.items():
        chosen = list(place) if isinstance(numbers, str) else numbers
        missing = [n for n in chosen if n not in place]
        if missing:
            raise ValueError(f"{word} {missing[0]} not found in output.{file}")
        values = rows[variable].to_numpy().astype(float).reshape(-1, width)
        tables[variable] = chosen, values[:, [place[n] for n in chosen]]
    return tables


def build_table(folder: str, outputs: dict[str, Numbers]) -> pd.DataFrame:
    """date x ``<name>@<number>`` table of the run in ``folder``; every file is read once."""
    txinout = TxInOut(folder)
    cio = FileCIO(txinout)
    freq = cio.get_iprint()
    dates = cio.get_date_range_sim(freq)
    manager = OutputFileManager(txinout, use_cache=False)
    by_file: dict[str, dict[str, Numbers]] = {}
    for name, numbers in outputs.items():
        file, variable = split_name(name)
        by_file.setdefault(file, {})[variable] = numbers
    tables = {file: _read_file(manager, file, wanted, freq, dates) for file, wanted in by_file.items()}
    labels, blocks = [], []
    for name in outputs:                             # columns in the order of the request
        file, variable = split_name(name)
        numbers, values = tables[file][variable]
        labels += [f"{name}@{n}" for n in numbers]
        blocks.append(values)
    return pd.DataFrame(np.hstack(blocks), columns=labels, index=pd.Index(dates, name="date"))
