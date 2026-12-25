"""scripts/check_real_project.py agrees with a right library and notices a wrong one.

The synthetic outputs follow the FORMAT statements of SWAT itself, not the tables of the library.
"""
import importlib.util
import logging
import re
import subprocess
import sys
from pathlib import Path

import pytest
from test_working_folder import build_txinout

from spyswat import SWATProject
from spyswat.swat_calib.utils.output_mapping_info import ReachMapping, SubbasinMapping

NAN = float("nan")
SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_real_project.py"
# Names of the variables in header.f of SWAT 2012, in the order in which SWAT prints them.
RCH_NAMES = (
    "FLOW_INcms|FLOW_OUTcms|EVAPcms|TLOSScms|SED_INtons|SED_OUTtons|SEDCONCmg/L|ORGN_INkg|ORGN_OUTkg|"
    "ORGP_INkg|ORGP_OUTkg|NO3_INkg|NO3_OUTkg|NH4_INkg|NH4_OUTkg|NO2_INkg|NO2_OUTkg|MINP_INkg|"
    "MINP_OUTkg|CHLA_INkg|CHLA_OUTkg|CBOD_INkg|CBOD_OUTkg|DISOX_INkg|DISOX_OUTkg|SOLPST_INmg|"
    "SOLPST_OUTmg|SORPST_INmg|SORPST_OUTmg|REACTPSTmg|VOLPSTmg|SETTLPSTmg|RESUSP_PSTmg|DIFFUSEPSTmg|"
    "REACBEDPSTmg|BURYPSTmg|BED_PSTmg|BACTP_OUTct|BACTLP_OUTct|CMETAL#1kg|CMETAL#2kg|CMETAL#3kg|"
    "TOT Nkg|TOT Pkg|NO3ConcMg/l|WTMPdegc"
).split("|")
SUB_NAMES = (
    "PRECIPmm|SNOMELTmm|PETmm|ETmm|SWmm|PERCmm|SURQmm|GW_Qmm|WYLDmm|SYLDt/ha|ORGNkg/ha|ORGPkg/ha|"
    "NSURQkg/ha|SOLPkg/ha|SEDPkg/ha|LAT Q(mm)|LATNO3kg/h|GWNO3kg/ha|CHOLAmic/L|CBODU mg/L|"
    "DOXQ mg/L|TNO3kg/ha|QTILEmm|TVAPkg/ha"
).split("|")
HRU_NAMES = (
    "PRECIPmm|SNOFALLmm|SNOMELTmm|IRRmm|PETmm|ETmm|SW_INITmm|SW_ENDmm|PERCmm|GW_RCHGmm|DA_RCHGmm|"
    "REVAPmm|SA_IRRmm|DA_IRRmm|SA_STmm|DA_STmm|SURQ_GENmm|SURQ_CNTmm|TLOSSmm|LATQGENmm|GW_Qmm|WYLDmm|"
    "DAILYCN|TMP_AVdgC|TMP_MXdgC|TMP_MNdgC|SOL_TMPdgC|SOLARMJ/m2|SYLDt/ha|USLEt/ha|N_APPkg/ha|"
    "P_APPkg/ha|NAUTOkg/ha|PAUTOkg/ha|NGRZkg/ha|PGRZkg/ha|NCFRTkg/ha|PCFRTkg/ha|NRAINkg/ha|NFIXkg/ha|"
    "F-MNkg/ha|A-MNkg/ha|A-SNkg/ha|F-MPkg/ha|AO-LPkg/ha|L-APkg/ha|A-SPkg/ha|DNITkg/ha|NUPkg/ha|"
    "PUPkg/ha|ORGNkg/ha|ORGPkg/ha|SEDPkg/ha|NSURQkg/ha|NLATQkg/ha|NO3Lkg/ha|NO3GWkg/ha|SOLPkg/ha|"
    "P_GWkg/ha|W_STRS|TMP_STRS|N_STRS|P_STRS|BIOMt/ha|LAI|YLDt/ha|BACTPct|BACTLPct|WTAB_CLIm|WTAB_SOLm|"
    "SNOmm|CMUPkg/ha|CMTOTkg/ha|QTILEmm|TNO3kg/ha|LNO3kg/ha|GW_Q_Dmm|LATQCNTmm|TVAPkg/ha"
).split("|")
SED_NAMES = (
    "SED_INtons|SED_OUTtons|SAND_INtons|SAND_OUTtons|SILT_INtons|SILT_OUTtons|CLAY_INtons|CLAY_OUTtons|"
    "SMAG_INtons|SMAG_OUTtons|LAG_INtons|LAG_OUTtons|GRA_INtons|GRA_OUTtons|CH_BNKtons|CH_BEDtons|"
    "CH_DEPtons|FP_DEPtons|TSSmg/L"
).split("|")


def e12(value: float) -> str:
    return f"{value:12.4E}"


def e10_5(value: float) -> str:
    """Fortran e10.5: no zero before the point, so it touches the month in front of it."""
    mantissa, exponent = f"{value:.4E}".split("E")
    return f".{mantissa.replace('.', '')}E{int(exponent) + 1:+03d}"


def steps(monthly: bool):
    """(MON as printed, number of the step) for the year 2000."""
    if not monthly:
        return [(str(day), day) for day in range(1, 367)]
    # 12 months, the year, and the average year, where MON is the number of years as f4.1
    return [(str(month), month) for month in range(1, 13)] + [("2000", 13), ("1.0", 14)]


def write_outputs(folder: Path, monthly: bool) -> None:
    """Outputs of two reaches, subbasins and HRUs; the variables have different values."""
    head = [""] * 8
    rch = [*head, "       RCH      GIS   MON     AREAkm2" + "".join(f"{n:>12}" for n in RCH_NAMES)]
    sub = [*head, "       SUB      GIS  MON   AREAkm2" + "".join(f"{n:>10}" for n in SUB_NAMES)]
    hru = [*head, "LULC  HRU       GIS  SUB  MGT  MON   AREAkm2" + "".join(f"{n:>10}" for n in HRU_NAMES)]
    sed = ["         RCH      GIS   MON     AREAkm2 " + " ".join(SED_NAMES)]
    for mon, step in steps(monthly):
        for unit in (1, 2):
            v = [1 + k + unit / 10 + step / 10000 for k in range(80)]
            area, f3 = e10_5(12.345 * unit), [f"{x:10.3f}" for x in v]
            rch.append(f"REACH {unit:4d}        0 {mon:>5}" + "".join(map(e12, v[:47])))
            sed.append(f"REACH {unit:6d}        0 {mon:>5}" + "".join(map(e12, v[:20])))
            sub.append(f"BIGSUB{unit:5d}        0 {mon:>4}" + area + "".join(f3[:18]) + " " + e10_5(0.5)
                       + "".join(f"{x:10.3E}" for x in v[19:24]))
            hru.append(f"AGRR{unit:5d} 00001000{unit}{unit:5d}    0 {mon:>4}" + area + "".join(f3[:66])
                       + f" {e10_5(0.25)} {e10_5(0.75)}" + "".join(f"{x:10.3E}" for x in v[68:76]) + "".join(f3[76:79]))
    for name, lines in (("output.rch", rch), ("output.sub", sub), ("output.hru", hru), ("output.sed", sed)):
        (folder / name).write_text("\n".join(lines) + "\n")


@pytest.fixture
def script():
    spec = importlib.util.spec_from_file_location("check_real_project", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def set_cio(source: Path, line: int, value: int) -> None:
    cio = (source / "file.cio").read_text().splitlines()
    cio[line] = f"{'':12s}{value:4d}    | value"
    (source / "file.cio").write_text("\n".join(cio) + "\n")


@pytest.fixture
def check(script, tmp_path, monkeypatch, capsys):
    """Run the script on a synthetic project; return (exit code, screen, details file)."""
    source = build_txinout(tmp_path, with_outputs=False)
    set_cio(source, 7, 1)                             # NBYR: one year
    exe = tmp_path / "swat.exe"
    exe.write_text("")
    monkeypatch.chdir(tmp_path)

    def run(monthly=False, extra=(), swat=write_outputs):
        if monthly:
            set_cio(source, 58, 0)                    # IPRINT: monthly
        monkeypatch.setattr(SWATProject, "run", lambda self: swat(Path(self.txinout.directory), monthly))
        code = script.main(["--txtinout", str(source), "--swat-exe", str(exe), "--work", str(tmp_path / "work"), *extra])
        details = tmp_path / "work" / "details.txt"
        printed = capsys.readouterr()
        return code, printed.out + printed.err, details.read_text(encoding="utf-8") if details.exists() else ""
    run.source = source
    return run


@pytest.mark.parametrize("text, numbers", [
    ("   123.456-1234.567", [123.456, -1234.567]),                   # f10.3, touching
    ("123456.789234567.890", [123456.789, 234567.890]),
    (" 0.123E+03-0.456E+02", [123.0, -45.6]),                        # e10.3, touching
    ("  0.2746-139  0.1000E+01", [2.746e-140, 1.0]),                 # Fortran drops the E
    ("**********     1.500", [NAN, 1.5]),
    ("********************     1.500", [NAN, NAN, 1.5]),              # two fields that are too narrow
    ("**********-1234.567", [NAN, -1234.567]),
    ("123456.789**********", [123456.789, NAN]),
])
def test_split_numbers(script, text, numbers):
    assert script.split_numbers(text, 10) == pytest.approx(numbers, nan_ok=True, abs=0)


def test_split_numbers_of_twelve_characters(script):
    assert script.split_numbers("*" * 24 + "  0.1000E+01", 12) == pytest.approx([NAN, NAN, 1.0], nan_ok=True, abs=0)


@pytest.mark.parametrize("line, ids", [
    ("AGRR    9 000070002    7    0    3.15968E+01", ("AGRR", "9", "000070002", "7", "0", "3")),
    ("AGRR12345 00007000210000    0 2000.15968E+01", ("AGRR", "12345", "000070002", "10000", "0", "2000")),
])
def test_hru_numbers_may_touch(script, line, ids):
    assert script._FILES["output.hru"][1].match(line).groups() == ids


@pytest.mark.parametrize("column, names, place", [
    ("SNO", ["SNOFALLmm", "SNOMELTmm"], None),                       # not another variable with the same start
    ("GW_Q", ["GW_Q_Dmm", "GW_Qmm"], 1),
    ("LATQ", ["LATQCNTmm", "LATQGENmm"], 1),
    ("LATQ", ["SEDPkg/ha", "LAT Q(mm)"], 1),
    ("BACTP", ["BACTLPct", "BACTPct"], 1),
])
def test_find_variable(script, column, names, place):
    assert script.find_variable(column, names) == place


@pytest.mark.parametrize("monthly", [False, True])
def test_a_right_library_passes(check, monthly):
    before = {p.name: p.read_bytes() for p in check.source.iterdir()}
    code, screen, _ = check(monthly)
    assert code == 0, screen
    assert "PROBLEM" not in screen and "not compared" not in screen
    for name in ("output.rch", "output.sub", "output.hru") + (() if monthly else ("output.sed",)):
        assert f"OK       {name}: values" in screen
    assert "OK       output.rch: dates" in screen
    if not monthly:                                   # the folder of the user stays as it was
        assert {p.name: p.read_bytes() for p in check.source.iterdir()} == before


def swap(monkeypatch, mapping, first, second):
    table = {name: dict(info) for name, info in mapping._MAPPING.items()}
    table[first]["colspec"], table[second]["colspec"] = table[second]["colspec"], table[first]["colspec"]
    monkeypatch.setattr(mapping, "_MAPPING", table)


@pytest.mark.parametrize("mapping, first, second, name", [
    (ReachMapping, "FLOW_INcms", "FLOW_OUTcms", "output.rch"), (SubbasinMapping, "PET", "ET", "output.sub")])
def test_two_exchanged_columns_are_noticed(check, monkeypatch, mapping, first, second, name):
    swap(monkeypatch, mapping, first, second)
    code, screen, details = check()
    assert code == 1
    assert f"PROBLEM  {name}: values" in screen and first in screen and second in screen
    assert "line 10" in details


def test_a_wrong_month_is_noticed(check, monkeypatch):
    monkeypatch.setitem(SubbasinMapping._MAPPING["AREAkm2"], "colspec", (26, 35))       # the error of 0.3.2
    code, screen, _ = check()
    assert code == 1 and "AREAkm2" in screen


def test_dates_that_do_not_fit_are_noticed(check):
    def one_day_less(folder, monthly):
        write_outputs(folder, monthly)
        lines = (folder / "output.rch").read_text().splitlines()
        (folder / "output.rch").write_text("\n".join(lines[:-2]) + "\n")
    code, screen, _ = check(swat=one_day_less)
    assert code == 1 and "PROBLEM  output.rch: dates" in screen


def test_the_screen_shows_no_value_and_no_path(check, monkeypatch, tmp_path):
    swap(monkeypatch, ReachMapping, "FLOW_INcms", "FLOW_OUTcms")
    _, screen, details = check()
    assert re.search(r"\d\.\d", screen) is None and str(tmp_path) not in screen
    assert re.search(r"in the file 2\.1\d+, from SpySWAT 3\.1\d+", details)


def test_a_swat_run_without_new_outputs_is_noticed(check):
    code, screen, _ = check(swat=lambda folder, monthly: None)
    assert code == 1 and "PROBLEM  SWAT run" in screen


def test_years_that_swat_skips_are_no_problem(check):
    for line, value in ((7, 2), (8, 1999), (59, 1)):  # NBYR, IYR, NYSKIP: 1999 is not printed
        set_cio(check.source, line, value)
    code, screen, _ = check()
    assert code == 0, screen


def test_yearly_print_is_skipped_and_no_success(check):
    set_cio(check.source, 58, 2)
    code, screen, _ = check()
    assert code == 1 and "yearly print" in screen and "nothing was compared" in screen
    assert "could not be read" not in screen


@pytest.mark.parametrize("extra", [[], ["--max-mb", "0.001"]])
def test_no_compared_file_is_no_success(check, extra):
    if extra:
        write_outputs(check.source, False)
    code, screen, _ = check(extra=["--no-run", *extra])
    assert code == 1 and "nothing was compared" in screen and "reads the same" not in screen


def test_a_column_that_swat_does_not_name_is_a_problem(check):
    def other_header(folder, monthly):
        write_outputs(folder, monthly)
        text = (folder / "output.sub").read_text()
        (folder / "output.sub").write_text(text.replace("    PETmm", "  OTHERmm"))
    code, screen, _ = check(swat=other_header)
    assert code == 1 and "PROBLEM  output.sub: columns that SWAT does not name in its header line: PET" in screen


def test_an_unexpected_error_shows_no_path(check):
    write_outputs(check.source, False)
    set_cio(check.source, 58, 7)                      # unknown print code: the message of the library holds the path
    folder = Path.cwd()
    code, screen, details = check(extra=["--no-run"])
    assert code == 1 and "ValueError" in screen
    assert "file.cio" in details and str(check.source) not in screen
    assert Path.cwd() == folder and logging.root.manager.disable == logging.NOTSET


def test_the_work_folder_may_not_lie_in_the_project(check, script, tmp_path, capsys):
    inside = check.source / "check"
    assert script.main(["--txtinout", str(check.source), "--work", str(inside), "--no-run"]) == 2
    assert not inside.exists() and "inside" in capsys.readouterr().out


def test_an_unreadable_work_folder_shows_no_path(check, script, tmp_path, monkeypatch, capsys):
    work = tmp_path / "locked"
    work.mkdir()

    def refuse(folder):
        raise PermissionError(13, "Access is denied", str(folder))
    monkeypatch.setattr(Path, "iterdir", refuse)
    assert script.main(["--txtinout", str(check.source), "--work", str(work), "--no-run"]) == 2
    printed = capsys.readouterr()
    assert "PermissionError" in printed.out and str(tmp_path) not in printed.out + printed.err


def test_messages_of_swat_go_to_the_log(script, tmp_path, capfd):
    with script.send_child_output_to(tmp_path / "swat.log"):
        subprocess.run([sys.executable, "-c", "import os; os.write(1, b'to out '); os.write(2, b'to err')"], check=True)
    print("back")
    screen = "".join(capfd.readouterr())
    assert (tmp_path / "swat.log").read_text() == "to out to err"
    assert "back" in screen and "to out" not in screen and "to err" not in screen


def test_a_work_folder_in_use_is_refused(check, tmp_path):
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "mine.txt").write_text("keep")
    code, screen, _ = check()
    assert code == 2 and "empty" in screen
    assert [p.name for p in (tmp_path / "work").iterdir()] == ["mine.txt"]


def test_existing_outputs_can_be_checked_without_a_run(check):
    write_outputs(check.source, False)
    before = {p.name: p.read_bytes() for p in check.source.iterdir()}
    code, screen, _ = check(extra=["--no-run"], swat=lambda folder, monthly: pytest.fail("SWAT was started"))
    assert code == 0, screen
    assert {p.name: p.read_bytes() for p in check.source.iterdir()} == before
