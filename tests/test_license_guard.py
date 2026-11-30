import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from src.utils import license_guard as lg  # noqa: E402


def test_parquet_metadata_stamp(tmp_path):
    p = lg.write_parquet(pd.DataFrame({"a": [1, 2]}), tmp_path / "x.parquet")
    meta = pq.read_schema(p).metadata
    assert meta[lg.STAMP_KEY.encode()] == lg.LICENSE_ID.encode()
    assert lg.verify_stamp(p)


def test_figure_png_svg_stamp(tmp_path):
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])
    paths = lg.save_figure(fig, tmp_path / "fig", dpi=72)
    plt.close(fig)
    assert {p.suffix for p in paths} == {".png", ".svg"}
    assert all(lg.verify_stamp(p) for p in paths)


def test_html_json_csv_md(tmp_path):
    h = tmp_path / "m.html"
    h.write_text("<html><head></head><body><p>x</p></body></html>", encoding="utf-8")
    lg.stamp_file(h)
    assert lg.verify_stamp(h) and "NC-SA" in h.read_text(encoding="utf-8")
    j = lg.write_json({"k": 1}, tmp_path / "m.json")
    assert json.loads(j.read_text(encoding="utf-8"))["_license"]["commercial_use"] == "prohibited"
    c = lg.write_csv(pd.DataFrame({"a": [1]}), tmp_path / "t.csv")
    assert lg.verify_stamp(c)
    m = tmp_path / "r.md"
    m.write_text("# R", encoding="utf-8")
    lg.stamp_file(m)
    lg.stamp_file(m)  # idempotent
    assert m.read_text(encoding="utf-8").count(lg.STAMP_KEY) == 1


def test_audit_finds_unstamped(tmp_path):
    (tmp_path / "bad.md").write_text("plain", encoding="utf-8")
    rep = lg.audit([tmp_path])
    assert not rep["stamped"].all()
    assert lg.stamp_tree([tmp_path]) == 1
    assert lg.audit([tmp_path])["stamped"].all()
    assert lg.main(["--audit", str(tmp_path)]) == 0


def test_docx_core_properties_stamp(tmp_path):
    import docx

    p = tmp_path / "r.docx"
    docx.Document().save(str(p))
    lg.stamp_file(p)
    assert lg.verify_stamp(p)
    assert len(docx.Document(str(p)).core_properties.comments) <= 255
