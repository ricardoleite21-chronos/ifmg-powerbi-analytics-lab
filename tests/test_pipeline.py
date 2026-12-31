"""Exercise CLI and preparation with purpose-built synthetic fixtures."""
import csv
import json
import runpy
import sys
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal

import openpyxl
import pytest

from src import prepare, validate, build_report


def fixtures(tmp):
    geo = tmp / "countries.csv"
    geo.write_text(
        "Continent,Region Name,Intermediate Region Name,Land Locked Developing Countries (LLDC),Sub-region Code\n"
        "América,Sul,,x,001\nAmérica,Sul,,x,002\nEuropa,Europa,,,\n", encoding="cp1252"
    )
    facts = tmp / "facts.csv"
    facts.write_text("url;source_name;categories;video_link\n"
                     "private1;A;;\nprivate2;A;;link\nprivate3;B;C;  \n", encoding="utf-8-sig")
    finance = tmp / "finance.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.append(["Segment","Country","Product","Discount Band","Units Sold","Sales","Profit","Year","Month Number","Month Name"])
    ws.append(["government","Canada","Paseo","None",2,10.12525,3.12535,2014,1,"January"])
    ws.append(["government","Canada","Paseo","None",3,20.0001,-1.0001,2014,1,"January"])
    ws.append(["government","Canada","Montana","High",99,400,400,2014,1,"January"])
    ws.append([None]*10)
    ws.append(["enterprise","France","Paseo","Low",1,4,2,2014,2,"February"])
    wb.save(finance)
    wb.close()
    return geo, facts, finance


def test_prepare_cli(tmp_path, capsys):
    geo, facts, finance = fixtures(tmp_path)
    out = tmp_path / "output"
    args = ["prepare.py","--countries",str(geo),"--fact-checks",str(facts),
            "--finance",str(finance),"--out",str(out)]
    with patch.object(sys, "argv", args):
        runpy.run_path(str(prepare.__file__), run_name="__main__")
    result, message = capsys.readouterr().out.rsplit("Shareable aggregate", 1)
    assert json.loads(result) == {"geography":[3,2],"fact_checks":[3,1],"finance":[4,3]}
    assert "No private text or URLs copied" in message
    with (out/"geography.csv").open(encoding="utf-8") as f:
        geography=list(csv.DictReader(f))
    assert geography == [
        {"Continent":"América","Region Name":"Sul","Intermediate Region Name":"(blank)",
         "Land Locked Developing Countries (LLDC)":"x","Country entries":"2"}]
    text = (out/"fact_checks.csv").read_text()
    assert "private" not in text and "A,(blank),2,1" in text and "B,C,1,0" in text
    with (out/"finance.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==2
    gov = next(r for r in rows if r["Segment"]=="GOVERNMENT")
    assert gov["Discount Band"] == "Not applicable"
    assert gov["Transactions"] == "2"
    assert gov["Units Sold"] == "5"
    assert Decimal(gov["Sales"]) == Decimal("30.1253")
    assert Decimal(gov["Profit"]) == Decimal("2.1253")
    assert all(r["Product"]!="Montana" for r in rows)


def test_blank_url(tmp_path):
    p = tmp_path/"bad.csv"
    p.write_text("url;source_name;categories;video_link\n;A;B;\n")
    with pytest.raises(ValueError, match="Missing or duplicate"):
        prepare.prepare_fact_checks(p,tmp_path/"must-not-exist.csv")
    assert not (tmp_path/"must-not-exist.csv").exists()


def test_validate_cli(capsys):
    runpy.run_path(str(validate.__file__),run_name="__main__")
    assert json.loads(capsys.readouterr().out) == json.loads((validate.ROOT/"docs/validation.json").read_text())


def test_validate_detects_changed_totals(monkeypatch):
    data=validate.metrics()
    data["finance"]["transactions"]-=1
    monkeypatch.setattr(validate,"metrics",lambda:data)
    with pytest.raises(SystemExit,match="Reconciliation failed"):
        validate.main()


def test_generation_reproducible(tmp_path,monkeypatch):
    original=build_report.TARGET
    target=tmp_path/"powerbi"
    monkeypatch.setattr(build_report,"TARGET",target)
    monkeypatch.setattr(build_report,"MODEL",target/"Analytics.SemanticModel")
    monkeypatch.setattr(build_report,"REPORT",target/"Analytics.Report")
    expected={p.relative_to(original):p.read_bytes() for p in original.rglob("*") if p.is_file()}
    build_report.build()
    for _ in range(2):
        assert {p.relative_to(target):p.read_bytes() for p in target.rglob("*") if p.is_file()}==expected
        build_report.build()


def test_bad_visuals(tmp_path,monkeypatch):
    monkeypatch.setattr(build_report,"REPORT",tmp_path)
    with pytest.raises(ValueError,match="Unknown field"):
        build_report.projection("Finance","Nonexistent")
    with pytest.raises(ValueError,match="outside page"):
        build_report.page("bad","bad","Finance",[build_report.card("Out","Total sales",1200)])
    with pytest.raises(ValueError,match="overlap"):
        build_report.page("overlap","overlap","Finance",[
            build_report.card("First","Total sales",16),build_report.card("Second","Total profit",16)])
