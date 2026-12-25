"""Readers on lines laid out like SWAT writes them (FORMATs of revision 695, and REACH i4 of 670)."""
import pytest

from spyswat.swat_calib.io.mapping_output import OutputFileReader
from spyswat.swat_calib.utils.output_mapping_info import SWATColumnMapping

F18 = "".join(f"{j + 0.5:10.3f}" for j in range(18))
F66 = "".join(f"{j + 0.5:10.3f}" for j in range(66))
E12 = "  0.1000E+01"

# ('BIGSUB',i5,1x,i8,1x,i4,e10.5,18f10.3,1x,e10.5,5e10.3)
SUB = "BIGSUB" + "    7" + "        0 " + "   3" + ".12345E+02" + F18 + " .00000E+00" + " 0.000E+00" * 5
# (a4,i5,1x,a5,a4,i5,1x,i4,1x,i4,e10.5,66f10.3,1x,e10.5,1x,e10.5,8e10.3,3f10.3)
HRU = ("AGRR" + "    9" + " 000070002" + "    7" + "    0 " + "   3" + ".15968E+01" + F66
       + " .00000E+00" * 2 + " 0.000E+00" * 8 + "     0.000" * 3)


def reach(width: int, values: list[str]) -> str:
    """('REACH ',i<width>,1x,i8,1x,i5,<n>e12.4)"""
    return f"REACH {12:{width}d}" + "        0 " + "    3" + "".join(values)


def read(tmp_path, name: str, line: str, header: int, columns):
    path = tmp_path / name
    path.write_text("\n" * header + line + "\n")
    return OutputFileReader(path).read(columns).iloc[0]


def test_sub_area_keeps_its_decimal_point(tmp_path):
    row = read(tmp_path, "output.sub", SUB, 9, ["SUB", "MON", "AREAkm2", "PRECIP", "LATNO3", "GWNO3"])
    assert row.tolist() == pytest.approx([7, 3, 12.345, 0.5, 16.5, 17.5])


def test_hru_land_use_is_text(tmp_path):
    row = read(tmp_path, "output.hru", HRU, 9, ["LULC", "HRU", "MON", "AREAkm2", "ET"])
    assert row["LULC"] == "AGRR"
    assert row[["HRU", "MON", "AREAkm2", "ET"]].tolist() == pytest.approx([9, 3, 1.5968, 5.5])


def test_hru_number_with_five_digits(tmp_path):
    row = read(tmp_path, "output.hru", HRU.replace("AGRR    9", "AGRR12345", 1), 9, ["HRU", "MON", "AREAkm2"])
    assert row.tolist() == pytest.approx([12345, 3, 1.5968])


def test_hru_all_columns(tmp_path):
    assert read(tmp_path, "output.hru", HRU, 9, None)["LULC"] == "AGRR"


@pytest.mark.parametrize("width", [4, 6])
def test_sed_reach_number_width(tmp_path, width):
    line = reach(width, [E12, "  0.2000E+01", "  0.3000E+01"] + [E12] * 17)
    row = read(tmp_path, "output.sed", line, 1, ["RCH", "MON", "AREAkm2", "SED_INtons", "SED_OUTtons"])
    assert row.tolist() == pytest.approx([12, 3, 1, 2, 3])


@pytest.mark.parametrize("width", [4, 5, 6])
def test_rch_keeps_the_minus_sign(tmp_path, width):
    line = reach(width, [E12, " -0.2000E+01", " -0.3000E+01"] + [E12] * 56)
    row = read(tmp_path, "output.rch", line, 9, ["RCH", "MON", "AREAkm2", "FLOW_INcms", "FLOW_OUTcms"])
    assert row.tolist() == pytest.approx([12, 3, 1, -2, -3])


def test_unknown_layout_is_refused(tmp_path):
    # calendar dates (ICALEN = 1): ('REACH ',i4,1x,i8,1x,i2,1x,i2,1x,i4,1x,59e12.4)
    line = "REACH   12        0  3 15 2000 " + E12 * 59
    with pytest.raises(ValueError, match="expected layout"):
        read(tmp_path, "output.rch", line, 9, ["RCH", "FLOW_OUTcms"])


class Sediment695(SWATColumnMapping):
    """A user's own table for output.sed of revision 695, written for SpySWAT 0.3.2."""

    _MAPPING = {"RCH": {"colspec": (6, 12)}, "MON": {"colspec": (22, 27)}, "SED_INtons": {"colspec": (39, 51)}}

    @classmethod
    def get_mapping(cls):
        return cls._MAPPING


def test_registered_mapping_with_its_own_width_is_not_shifted_twice(tmp_path, monkeypatch):
    monkeypatch.setitem(OutputFileReader.MAPPING_CLASSES, ".sed", Sediment695)
    line = reach(6, [E12, "  0.2000E+01"] + [E12] * 18)
    assert read(tmp_path, "output.sed", line, 1, None).tolist() == pytest.approx([12, 3, 2])


def test_registered_mapping_without_the_object_number_is_used_as_it_is(tmp_path, monkeypatch):
    mapping = type("OnlyValues", (Sediment695,), {"_MAPPING": {"SED_INtons": {"colspec": (39, 51)}}})
    monkeypatch.setitem(OutputFileReader.MAPPING_CLASSES, ".sed", mapping)
    line = reach(6, [E12, "  0.2000E+01"] + [E12] * 18)
    assert read(tmp_path, "output.sed", line, 1, None).tolist() == pytest.approx([2])
