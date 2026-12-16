"""The package builder: private mail addresses stop it (also inside Office files) and are never echoed; its name,
the GADM maps and the delivery folders the report and the deck come from."""
import importlib.util
import io
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("make_package", ROOT / "scripts" / "make_package.py")
mp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mp)

# built at run time so that no address (or provider domain) is written into the repository
ADDRESS = ("ornek.kisi" + "@" + "gmail" + "." + "com").encode()


def test_address_is_found_and_not_echoed():
    hits = mp.mail_hits("notlar.md", b"iletisim: " + ADDRESS + b"\n")
    assert hits == ["notlar.md: @gmail"]
    assert all("ornek" not in h for h in hits)


def test_provider_name_alone_is_not_an_address():
    assert mp.mail_hits("a.md", b"Gmail ile giris; outlook takvimi; yahoo finans") == []


def test_address_inside_a_docx_member_is_found():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:     # compressed, as in a real Office file
        z.writestr("docProps/core.xml", b"<dc:creator>" + ADDRESS + b"</dc:creator>")
        z.writestr("word/document.xml", b"<w:t>temiz metin</w:t>")
    assert mp.mail_hits("rapor.docx", buf.getvalue()) == ["rapor.docx!docProps/core.xml: @gmail"]


def test_package_name_comes_from_the_report_cover():
    assert mp.package_name() == "BMU1417_23080410017_92.zip"


def test_gadm_maps_go_into_the_package_even_when_git_ignores_them():
    names = mp.code_files()
    for f in mp.EXTRA_FILES:
        if (ROOT / f).is_file():
            assert f in names


def test_report_and_deck_come_from_the_delivery_folders(tmp_path):
    stem = mp.package_name()[:-len(".zip")]
    rap, sun = tmp_path / "rapor", tmp_path / "sunum"
    rap.mkdir()
    sun.mkdir()
    for p in (rap / f"{stem}_Rapor.docx", rap / f"{stem}_Rapor.pdf", sun / f"{stem}_Sunum.pdf"):
        p.write_bytes(b"x")
    entries = dict(mp.plan(rap, sun))
    assert entries[f"2-Rapor/{stem}_Rapor.docx"] == rap / f"{stem}_Rapor.docx"
    assert entries[f"2-Rapor/{stem}_Rapor.pdf"] == rap / f"{stem}_Rapor.pdf"
    assert entries[f"3-Sunum/{stem}_Sunum.pdf"] == sun / f"{stem}_Sunum.pdf"


def test_missing_report_stops_the_build(tmp_path):
    with pytest.raises(SystemExit, match="report missing"):
        mp.plan(tmp_path, tmp_path)
