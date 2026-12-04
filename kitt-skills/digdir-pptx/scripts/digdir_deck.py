#!/usr/bin/env python3
"""Bygg PowerPoint-presentasjoner fra Digdirs offisielle mal (Digdir-ppt-mal-2025.pptx).

Brukes på to måter:

1. Som bibliotek (anbefalt når du trenger tabeller, diagrammer eller egne figurer):

    import sys; sys.path.insert(0, "<skill-mappe>/scripts")
    from digdir_deck import *
    prs = new_deck()
    add_slide(prs, "Introslide #1", title="Tittel", placeholders={10: "Undertittel"})
    s = add_slide(prs, "Tittel + innhold", title="Hovedbudskap", body=["Punkt 1", "Punkt 2"])
    save(prs, "/mnt/user-data/outputs/deck.pptx")

2. Fra kommandolinjen med en JSON-spesifikasjon:

    python digdir_deck.py spec.json ut.pptx
    python digdir_deck.py --layouts          # list alle oppsett og plassholdere

Tekstinnhold (title, body, placeholders) kan være:
  * en streng ("\n" gir nytt avsnitt, **fet** gir fet skrift)
  * en liste der hvert element er en streng eller en dict:
        {"text": "...", "level": 1, "bold": true, "bullet": false}
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_DIR / "assets" / "Digdir-ppt-mal-2025.pptx"

# Digdirs farger etter profilveilederen (profilveileder.digdir.no/visuell-profil/farger).
# Emblemfargene mørk rød C2132C og mørk blå 0062B8 skal KUN brukes på emblemene og er derfor
# ikke med her. Grafikkfargene (korall, gul, blå) er bare godkjent for grafikk, aldri for tekst.
# Gul er ikke UU-godkjent: bruk den til flater og dekor, aldri som eneste bærer av informasjon.
COLORS = {
    # tekst og mørke flater
    "morkbla": "1E2B3C",    # «blåsvart»: tekstfarge i stedet for svart, mørke flater
    "gra": "65707D",        # UU-godkjent mot hvit (5:1): sekundærtekst, kilder, piler
    "hvit": "FFFFFF",
    # grafikkfarger (bare grafikk og store flater, ikke tekst)
    "korall": "F05F63",     # «rød» i profilen (RGB 240 95 99)
    "gul": "E5AA20",
    "bla": "1E98F5",
    # lyse flater, samme som bakgrunnene i malens fargede oppsett; blåsvart tekst på alle
    "lysbla": "D0E9FD",
    "lyskorall": "FCDEDE",
    "lysgul": "FAEDC1",
    "lysgra": "F3F4F4",
    "gralinje": "BFC4CA",   # diskrete linjer, rutenett og dempede diagramsøyler
}
# Statusfarger fra Designsystemet (Digdir-tema). base = markering/prikk, flate = bakgrunn,
# tekst = tekst på flaten. Bare til status (i rute, risiko, avvik), ikke til pynt.
STATUS = {
    "suksess":  {"base": "068718", "flate": "DAEDDD", "tekst": "023409"},
    "advarsel": {"base": "EA9B1B", "flate": "FAE6C6", "tekst": "3C2807"},
    "feil":     {"base": "C01B1B", "flate": "F8E4E4", "tekst": "590D0D"},
    "info":     {"base": "0A71C0", "flate": "DCEBF6", "tekst": "042D4D"},
    "noytral":  {"base": "65707D", "flate": "E7E9EA", "tekst": "1F2C3D"},
}
CHART_COLORS = ["1E2B3C", "1E98F5", "F05F63", "E5AA20", "65707D", "D0E9FD"]
SLIDE_W, SLIDE_H = 17.776, 10.0   # tommer
CONTENT = (1.2, 2.6, 15.4, 6.0)   # standard innholdsområde (x, y, b, h) under tittelen

EMU_PER_INCH = 914400
_ALIGN = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
_ANCHOR = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}


# --------------------------------------------------------------------------- oppsett

def new_deck(template: str | Path = TEMPLATE) -> Presentation:
    """Åpne malen og fjern eksempellysbildene, slik at alle masterne og oppsettene beholdes."""
    prs = Presentation(str(template))
    sld_id_lst = prs.slides._sldIdLst
    for sld_id in list(sld_id_lst):
        prs.part.drop_rel(sld_id.rId)
        sld_id_lst.remove(sld_id)
    return prs


def all_layouts(prs: Presentation):
    for master in prs.slide_masters:
        for layout in master.slide_layouts:
            yield layout


def get_layout(prs: Presentation, name: str):
    """Finn et oppsett ved eksakt navn (skiller ikke store/små bokstaver)."""
    wanted = name.strip().lower()
    for layout in all_layouts(prs):
        if layout.name.strip().lower() == wanted:
            return layout
    names = [l.name for l in all_layouts(prs)]
    close = [n for n in names if wanted.split(" ")[0] in n.lower()]
    raise KeyError(f"Fant ikke oppsettet '{name}'. Lignende: {close or names}")


def list_layouts(prs: Presentation | None = None) -> str:
    prs = prs or Presentation(str(TEMPLATE))
    lines = []
    for mi, master in enumerate(prs.slide_masters, 1):
        lines.append(f"== Master {mi}")
        for layout in master.slide_layouts:
            phs = []
            for ph in layout.placeholders:
                pf = ph.placeholder_format
                kind = str(pf.type).split(".")[-1].split(" ")[0]
                phs.append(f"{pf.idx}:{kind}")
            lines.append(f"  {layout.name}  [{', '.join(phs) or 'ingen plassholdere'}]")
    return "\n".join(lines)


# --------------------------------------------------------------------------- tekst

_BOLD_RE = re.compile(r"(\*\*.+?\*\*)")


def _add_runs(paragraph, text: str, bold: bool | None = None, size: float | None = None,
              color: str | None = None):
    parts = _BOLD_RE.split(text)
    for part in parts:
        if not part:
            continue
        is_bold = part.startswith("**") and part.endswith("**") and len(part) > 4
        run = paragraph.add_run()
        run.text = part[2:-2] if is_bold else part
        if is_bold or bold:
            run.font.bold = True
        if size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor.from_string(color)


def _normalize(content) -> list[dict]:
    if content is None:
        return []
    if isinstance(content, (str, int, float)):
        return [{"text": line} for line in str(content).split("\n")]
    if isinstance(content, dict):
        return [content]
    items = []
    for item in content:
        if isinstance(item, dict):
            items.append(item)
        else:
            items.append({"text": str(item)})
    return items


def _set_no_bullet(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    pPr.set("marL", "0")
    pPr.set("indent", "0")
    pPr.append(pPr.makeelement(qn("a:buNone"), {}))


def fill_text(shape, content, size: float | None = None):
    """Fyll en plassholder eller tekstboks. Beholder formatering fra oppsettet."""
    items = _normalize(content)
    tf = shape.text_frame
    # Tøm eksisterende avsnitt, men behold det første (det bærer bodyPr/lstStyle).
    for p in list(tf.paragraphs)[1:]:
        p._p.getparent().remove(p._p)
    first = tf.paragraphs[0]
    for r in list(first.runs):
        r._r.getparent().remove(r._r)
    base_pPr = copy.deepcopy(first._p.pPr) if first._p.pPr is not None else None
    for i, item in enumerate(items):
        p = first if i == 0 else tf.add_paragraph()
        if i > 0 and base_pPr is not None:
            p._p.insert(0, copy.deepcopy(base_pPr))  # behold f.eks. justering fra første avsnitt
        level = int(item.get("level", 0))
        if level:
            p.level = level
        if item.get("align"):
            p.alignment = _ALIGN[item["align"]]
        _add_runs(p, str(item.get("text", "")), bold=item.get("bold"),
                  size=item.get("size", size), color=item.get("color"))
        if item.get("bullet") is False:
            _set_no_bullet(p)
    return shape


def placeholder(slide, idx: int):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            return ph
    available = [ph.placeholder_format.idx for ph in slide.placeholders]
    raise KeyError(f"Plassholder {idx} finnes ikke på dette lysbildet. Tilgjengelige: {available}")


def _is_picture_ph(ph) -> bool:
    return "PICTURE" in str(ph.placeholder_format.type)


def fill_picture(slide, idx: int, image_path: str | Path):
    """Sett inn et bilde i en bildeplassholder. Bildet beskjæres til å fylle rammen."""
    ph = placeholder(slide, idx)
    return ph.insert_picture(str(image_path))


def remove_placeholder(slide, idx: int):
    ph = placeholder(slide, idx)
    ph._element.getparent().remove(ph._element)


def remove_empty_placeholders(slide):
    """Fjern plassholdere som ikke har fått innhold, så det ikke står igjen «Klikk for å legge til tekst»."""
    for ph in list(slide.placeholders):
        empty = False
        if _is_picture_ph(ph) and ph.__class__.__name__ == "PicturePlaceholder":
            empty = True  # en utfylt bildeplassholder blir en PlaceholderPicture
        elif ph.has_text_frame and not ph.text_frame.text.strip():
            empty = True
        if empty:
            ph._element.getparent().remove(ph._element)


def placeholder_box(slide, idx: int):
    """(x, y, w, h) i EMU for en plassholder, slik den er arvet fra oppsettet."""
    ph = placeholder(slide, idx)
    return ph.left, ph.top, ph.width, ph.height


# --------------------------------------------------------------------------- lysbilder

def add_slide(prs, layout_name: str, title=None, body=None, placeholders: dict | None = None,
              images: dict | None = None, notes: str | None = None, keep_empty: bool = False):
    """Legg til et lysbilde basert på et navngitt oppsett i malen.

    title        -> tittelplassholderen (idx 0)
    body         -> hovedinnholdet (idx 1, eller idx 10 hvis oppsettet ikke har idx 1)
    placeholders -> {idx: tekst} for alle andre tekstplassholdere
    images       -> {idx: bildefil eller illustrasjonsnummer (1 til 52)} for bildeplassholdere
    notes        -> talernotater
    """
    slide = prs.slides.add_slide(get_layout(prs, layout_name))
    idxs = {ph.placeholder_format.idx for ph in slide.placeholders}
    if title is not None:
        fill_text(placeholder(slide, 0), title)
    if body is not None:
        body_idx = 1 if 1 in idxs else 10
        fill_text(placeholder(slide, body_idx), body)
    for idx, content in (placeholders or {}).items():
        fill_text(placeholder(slide, int(idx)), content)
    for idx, path in (images or {}).items():
        if isinstance(path, int) or (isinstance(path, str) and path.isdigit()):
            path = illustration_path(int(path))  # tall = Digdir-illustrasjon nr.
        fill_picture(slide, int(idx), path)
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    if not keep_empty:
        remove_empty_placeholders(slide)
    return slide


# --------------------------------------------------------------------------- egne figurer

def _rgb(c: str) -> RGBColor:
    return RGBColor.from_string(COLORS.get(c, c))


def add_box(slide, box, content=None, fill: str | None = "lysbla", shape: str = "rounded",
            align: str = "left", anchor: str = "top", text_color: str = "morkbla",
            size: float | None = 24, margin: float = 0.3, line: str | None = None):
    """Kort, boks eller tekstfelt i Digdir-stil. box=(x, y, b, h) i tommer.
    fill: fargenavn fra COLORS, hex, eller None for gjennomsiktig.
    shape: rounded | rect | ellipse | text (ren tekstboks uten fyll)."""
    x, y, w, h = (Inches(v) for v in box)
    if shape == "text":
        shp = slide.shapes.add_textbox(x, y, w, h)
    else:
        kind = {"rounded": MSO_SHAPE.ROUNDED_RECTANGLE, "rect": MSO_SHAPE.RECTANGLE,
                "ellipse": MSO_SHAPE.OVAL}[shape]
        shp = slide.shapes.add_shape(kind, x, y, w, h)
        if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
            shp.adjustments[0] = 0.08
        shp.shadow.inherit = False
        if fill:
            shp.fill.solid()
            shp.fill.fore_color.rgb = _rgb(fill)
        else:
            shp.fill.background()
        if line:
            shp.line.color.rgb = _rgb(line)
            shp.line.width = Pt(2)
        else:
            shp.line.fill.background()
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = _ANCHOR[anchor]
    m = Inches(margin) if shape != "text" else 0
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = m
    if content is not None:
        items = _normalize(content)
        for it in items:
            it.setdefault("align", align)
            it.setdefault("color", COLORS.get(text_color, text_color))
        fill_text(shp, items, size=size)
    return shp


# --------------------------------------------------------------------------- tabeller og diagrammer

def _box_args(slide, box, in_placeholder):
    if in_placeholder is not None:
        x, y, w, h = placeholder_box(slide, in_placeholder)
        remove_placeholder(slide, in_placeholder)
        return x, y, w, h
    x, y, w, h = box
    return Inches(x), Inches(y), Inches(w), Inches(h)


def add_table(slide, rows: list[list], box=None, in_placeholder: int | None = None,
              col_widths: list[float] | None = None, font_size: float = 28,
              header: bool = True, header_color: str = COLORS["morkbla"],
              band_color: str = "F3F4F4"):
    """Tabell i Digdir-farger. box=(x, y, b, h) i tommer, eller in_placeholder=idx for å
    plassere tabellen der en plassholder står (plassholderen fjernes).
    En celle kan være {"text": "I rute", "status": "suksess"} (suksess | advarsel | feil | info |
    noytral): da får den statusflate, farget prikk og statustekstfarge."""
    x, y, w, h = _box_args(slide, box, in_placeholder)
    n_rows, n_cols = len(rows), max(len(r) for r in rows)
    gf = slide.shapes.add_table(n_rows, n_cols, x, y, w, Emu(min(h, Inches(0.7) * n_rows)))
    table = gf.table
    tblPr = table._tbl.tblPr
    for attr in ("bandRow", "firstRow"):
        tblPr.set(attr, "0")
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Emu(int(w * cw / total))
    for r, row in enumerate(rows):
        for c in range(n_cols):
            cell = table.cell(r, c)
            value = row[c] if c < len(row) else ""
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            is_header = header and r == 0
            st = STATUS.get(value.get("status")) if isinstance(value, dict) else None
            if st:  # statuscelle: farget prikk + tekst på statusflate
                dot = p.add_run(); dot.text = "● "; dot.font.size = Pt(font_size)
                dot.font.color.rgb = RGBColor.from_string(st["base"])
                _add_runs(p, str(value.get("text", "")), size=font_size, color=st["tekst"])
            else:
                _add_runs(p, str(value), bold=is_header, size=font_size,
                          color=COLORS["hvit"] if is_header else COLORS["morkbla"])
            cell.margin_left = cell.margin_right = Inches(0.12)
            cell.margin_top = cell.margin_bottom = Inches(0.06)
            cell.fill.solid()
            if st:
                cell.fill.fore_color.rgb = RGBColor.from_string(st["flate"])
            elif is_header:
                cell.fill.fore_color.rgb = RGBColor.from_string(header_color)
            elif (r % 2 == 0) if header else (r % 2 == 1):
                cell.fill.fore_color.rgb = RGBColor.from_string(band_color)
            else:
                cell.fill.fore_color.rgb = RGBColor.from_string(COLORS["hvit"])
    return gf


_CHART_TYPES = {
    "bar": XL_CHART_TYPE.BAR_CLUSTERED,
    "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
    "stacked_column": XL_CHART_TYPE.COLUMN_STACKED,
    "stacked_bar": XL_CHART_TYPE.BAR_STACKED,
    "line": XL_CHART_TYPE.LINE_MARKERS,
    "pie": XL_CHART_TYPE.PIE,
    "doughnut": XL_CHART_TYPE.DOUGHNUT,
}


def add_chart(slide, kind: str, categories: list, series: dict, box=None,
              in_placeholder: int | None = None, title: str | None = None,
              number_format: str = "General", font_size: float = 20, show_values: bool = True,
              highlight: int | list | None = None, highlight_color: str = "korall"):
    """Native PowerPoint-diagram i Digdir-farger.
    kind: bar | column | stacked_column | stacked_bar | line | pie | doughnut
    series: {"Serienavn": [verdier, ...]}
    highlight: indeks (eller liste) for kategorier som skal fremheves i en serie med én serie;
    de andre søylene dempes til grått, slik at leseren ser poenget med en gang."""
    x, y, w, h = _box_args(slide, box, in_placeholder)
    data = CategoryChartData()
    data.categories = categories
    for name, values in series.items():
        data.add_series(name, values)
    gf = slide.shapes.add_chart(_CHART_TYPES[kind], x, y, w, h, data)
    chart = gf.chart
    chart.font.size = Pt(font_size)
    chart.font.name = "Arial"
    chart.font.color.rgb = RGBColor.from_string(COLORS["morkbla"])
    if title:
        chart.has_title = True
        chart.chart_title.text_frame.text = title
        chart.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(font_size + 4)
        chart.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
    else:
        chart.has_title = False
    multi = len(series) > 1
    chart.has_legend = multi or kind in ("pie", "doughnut")
    if chart.has_legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
    plot = chart.plots[0]
    if kind in ("pie", "doughnut"):
        for i, point in enumerate(plot.series[0].points):
            point.format.fill.solid()
            point.format.fill.fore_color.rgb = RGBColor.from_string(CHART_COLORS[i % len(CHART_COLORS)])
    else:
        for i, s in enumerate(plot.series):
            color = RGBColor.from_string(CHART_COLORS[i % len(CHART_COLORS)])
            if kind == "line":
                s.format.line.color.rgb = color
                s.format.line.width = Pt(3)
                s.marker.format.fill.solid()
                s.marker.format.fill.fore_color.rgb = color
            else:
                s.format.fill.solid()
                s.format.fill.fore_color.rgb = color
        if highlight is not None and kind in ("bar", "column") and len(plot.series) == 1:
            marks = highlight if isinstance(highlight, (list, tuple)) else [highlight]
            for i, point in enumerate(plot.series[0].points):
                if i >= len(categories):
                    break
                point.format.fill.solid()
                point.format.fill.fore_color.rgb = _rgb(highlight_color if i in marks else "gralinje")
        if kind not in ("line",):
            plot.gap_width = 60
        va = chart.value_axis
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = RGBColor.from_string("D9DCE0")
        va.format.line.fill.background()
        va.tick_labels.number_format = number_format
        va.tick_labels.number_format_is_linked = False
        chart.category_axis.format.line.color.rgb = RGBColor.from_string("BFC4CA")
    if show_values:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format = number_format if kind not in ("pie", "doughnut") else "0%"
        dl.number_format_is_linked = kind not in ("pie", "doughnut") and number_format == "General"
        if kind in ("pie", "doughnut"):
            dl.show_percentage = True
            dl.show_value = False
            dl.font.color.rgb = RGBColor.from_string(COLORS["hvit"])
            dl.font.bold = True
        elif kind == "line":
            dl.position = XL_LABEL_POSITION.ABOVE
        elif kind in ("bar", "column"):
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
        elif kind.startswith("stacked"):
            dl.position = XL_LABEL_POSITION.CENTER
        dl.font.size = Pt(font_size)
    return gf


# --------------------------------------------------------------------------- Digdir-grafikk
# Ikoner, illustrasjoner og designelementer fra profilveilederen, og ferdige visuelle modeller
# (prosess, tidslinje, kort, lagmodell, matrise, nav og eiker, nøkkeltall, merkelapp, varselboks).
# Alle mål er i tommer. Standard innholdsområde er CONTENT = (1.2, 2.6, 15.4, 6.0).

import tempfile
import unicodedata
from pptx.enum.shapes import MSO_CONNECTOR

ASSETS = SKILL_DIR / "assets"
_ICON_SETS = ["strek", "felleslosninger", "infosikkerhet"]
_TMP = Path(tempfile.gettempdir()) / "digdir_assets"


def _slug(name: str) -> str:
    s = unicodedata.normalize("NFC", str(name)).lower().strip()
    s = s.replace("æ", "ae").replace("ø", "o").replace("å", "a")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return {"mal": "maal", "lås": "las"}.get(s, s)


def icon_path(name: str, icon_set: str | None = None) -> Path:
    """Finn ikonfil. name kan være «Forstørrelsesglass», «id-porten-bikube», «risiko-02-farge» osv."""
    slug = _slug(name)
    sets = [icon_set] if icon_set else _ICON_SETS
    for st in sets:
        p = ASSETS / "ikoner" / st / f"{slug}.png"
        if p.exists():
            return p
    for st in sets:  # infosikkerhet uten -farge/-hvit
        p = ASSETS / "ikoner" / st / f"{slug}-farge.png"
        if p.exists():
            return p
    alle = sorted(f"{q.parent.name}/{q.stem}" for st in sets for q in (ASSETS / "ikoner" / st).glob("*.png"))
    raise KeyError(f"Fant ikke ikonet '{name}'. Tilgjengelige: {alle}")


def _recolor(path: Path, color: str) -> Path:
    from PIL import Image
    _TMP.mkdir(parents=True, exist_ok=True)
    hexc = COLORS.get(color, color).upper()
    out = _TMP / f"{path.parent.name}-{path.stem}-{hexc}.png"
    if not out.exists():
        im = Image.open(path).convert("RGBA")
        rgb = tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4))
        solid = Image.new("RGBA", im.size, rgb + (255,))
        solid.putalpha(im.getchannel("A"))
        solid.save(out)
    return out


def add_icon(slide, name: str, x: float, y: float, size: float = 1.2, color: str | None = None,
             icon_set: str | None = None, align: str = "center"):
    """Sett inn et Digdir-ikon innenfor en kvadratisk ramme (x, y, size).
    color farger om strekikonene (f.eks. "hvit" på mørk flate, "bla" som aksent).
    align: center | left (venstrejuster i rammen, nyttig ved siden av tekst)."""
    from PIL import Image
    p = icon_path(name, icon_set)
    if color and p.parent.name == "strek":
        p = _recolor(p, color)
    w, h = Image.open(p).size
    scale = size / max(w, h)
    iw, ih = w * scale, h * scale
    ix = x if align == "left" else x + (size - iw) / 2
    iy = y + (size - ih) / 2
    pic = slide.shapes.add_picture(str(p), Inches(ix), Inches(iy), Inches(iw), Inches(ih))
    pic.name = f"Ikon {p.stem}"
    return pic


def _crop_to(path: Path, aspect: float, focus: str = "center") -> Path:
    from PIL import Image
    _TMP.mkdir(parents=True, exist_ok=True)
    im = Image.open(path)
    w, h = im.size
    if w / h > aspect:  # for bred: skjær sidene
        nw = int(h * aspect)
        left = {"left": 0, "right": w - nw}.get(focus, (w - nw) // 2)
        box = (left, 0, left + nw, h)
    else:
        nh = int(w / aspect)
        top = {"top": 0, "bottom": h - nh}.get(focus, (h - nh) // 2)
        box = (0, top, w, top + nh)
    out = _TMP / f"{path.stem}-{round(aspect, 3)}-{focus}{path.suffix}"
    im.crop(box).save(out, quality=88)
    return out


def illustration_path(nr: int) -> Path:
    return ASSETS / "illustrasjoner" / f"illustrasjon-{int(nr):02d}.jpg"


def add_illustration(slide, nr: int, box=(9.6, 2.6, 6.9, 6.0), focus: str = "center"):
    """Sett inn Digdir-illustrasjon nr. 1 til 52, beskåret til rammen box=(x, y, b, h).
    focus: center | left | right | top | bottom bestemmer hvilken del som beholdes."""
    x, y, w, h = box
    p = _crop_to(illustration_path(nr), w / h, focus)
    pic = slide.shapes.add_picture(str(p), Inches(x), Inches(y), Inches(w), Inches(h))
    pic.name = f"Illustrasjon {nr}"
    return pic


def fill_illustration(slide, idx: int, nr: int):
    """Sett en Digdir-illustrasjon inn i en bildeplassholder (beskjæres automatisk)."""
    return fill_picture(slide, idx, illustration_path(nr))


def add_design_element(slide, name: str = "korall-morkbla", corner: str = "bottom-right",
                       height: float = 4.5, bleed: float = 0.35):
    """Digdirs designelement (sirkel og kvadrat) som utsnitt i et hjørne.
    name: korall-morkbla | bla-morkbla | gul-morkbla | korall | gul | bla
    corner: bottom-right (anbefalt) | top-right | bottom-left
    bleed: andel av elementet som går ut over kanten (0 til 0,6). Bildet beskjæres ved kanten."""
    from PIL import Image
    src = ASSETS / "designelementer" / f"{name}.png"
    im = Image.open(src)
    w_px, h_px = im.size
    width = height * w_px / h_px
    x = SLIDE_W - width * (1 - bleed) if "right" in corner else -width * bleed
    y = SLIDE_H - height * (1 - bleed) if "bottom" in corner else -height * bleed
    # beskjær den delen som havner utenfor foilen
    vx0, vy0 = max(0.0, x), max(0.0, y)
    vx1, vy1 = min(SLIDE_W, x + width), min(SLIDE_H, y + height)
    px = w_px / width
    crop = (int((vx0 - x) * px), int((vy0 - y) * px), int((vx1 - x) * px), int((vy1 - y) * px))
    _TMP.mkdir(parents=True, exist_ok=True)
    out = _TMP / f"de-{name}-{corner}-{height}-{bleed}.png"
    im.crop(crop).save(out)
    pic = slide.shapes.add_picture(str(out), Inches(vx0), Inches(vy0), Inches(vx1 - vx0), Inches(vy1 - vy0))
    pic.name = f"Designelement {name}"
    return pic


def add_arrow(slide, x1, y1, x2, y2, color: str = "gra", width: float = 2.5, head: bool = True):
    """Rett pil eller linje mellom to punkter (tommer)."""
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = _rgb(color)
    c.line.width = Pt(width)
    if head:
        ln = c.line._get_or_add_ln()
        tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
        ln.append(tail)
    return c


def _item(it) -> dict:
    if isinstance(it, dict):
        return it
    if isinstance(it, (list, tuple)):
        return {"title": it[0], "text": it[1] if len(it) > 1 else ""}
    return {"title": str(it), "text": ""}


def _est_lines(text: str, width_in: float, size_pt: float, bold: bool = False) -> int:
    """Grovt anslag på antall linjer for Arial i en boks med gitt bredde."""
    per_line = max(1, int(width_in / (size_pt / 72 * (0.56 if bold else 0.52))))
    lines = 0
    for para in str(text).split("\n"):
        words, cur = para.split(), 0
        n = 1
        for wd in words:
            if cur and cur + 1 + len(wd) > per_line:
                n += 1
                cur = len(wd)
            else:
                cur += (1 if cur else 0) + len(wd)
        lines += n
    return lines


def _est_height(title, text, width, title_size, text_size, extra=0.0) -> float:
    h = extra + 0.7  # luft over og under
    if title:
        h += _est_lines(title, width, title_size, True) * title_size / 72 * 1.25
    if text:
        h += 0.1 + _est_lines(text, width, text_size) * text_size / 72 * 1.25
    return h


def add_badge(slide, text, x, y, d=0.85, fill="morkbla", color="hvit", size=28):
    """Rund nummerbrikke (f.eks. steg 1, 2, 3)."""
    return add_box(slide, (x, y, d, d), {"text": str(text), "bold": True}, fill=fill, shape="ellipse",
                   align="center", anchor="middle", text_color=color, size=size, margin=0)


def add_process(slide, steps, box=(1.2, 2.6, 15.4, 5.6), highlight: int | None = None, numbered: bool = True,
                fill: str = "lysbla", title_size: float = 32, text_size: float = 26, icon_size: float = 1.0,
                fit: bool = True):
    """Prosess med steg fra venstre mot høyre og piler imellom.
    steps: liste av «tittel», (tittel, tekst) eller {"title", "text", "icon"}.
    highlight: indeks for steget som skal fremheves («du er her»), de andre dempes."""
    x, y, w, h = box
    items = [_item(s) for s in steps]
    n = len(items)
    gap = 0.6
    cw = (w - gap * (n - 1)) / n
    if fit:
        top = (1.1 if numbered else 0) + (max((icon_size + 0.2) if it.get("icon") else 0 for it in items))
        need = max(_est_height(it.get("title"), it.get("text"), cw - 0.6, title_size, text_size, top + 0.35)
                   for it in items)
        h = min(h, max(need, 2.0))
    shapes = []
    for i, it in enumerate(items):
        cx = x + i * (cw + gap)
        on = highlight is None or highlight == i
        card_fill = "morkbla" if highlight == i else (fill if on else "lysgra")
        txt_color = "hvit" if highlight == i else "morkbla"
        top = 0.35
        if numbered:
            top += 0.95
        if it.get("icon"):
            top += icon_size + 0.2
        box_shape = add_box(slide, (cx, y, cw, h), None, fill=card_fill)
        shapes.append(box_shape)
        yy = y + 0.35
        if numbered:
            add_badge(slide, i + 1, cx + 0.3, yy, fill="bla" if highlight == i else "morkbla")
            yy += 1.1
        if it.get("icon"):
            add_icon(slide, it["icon"], cx + 0.3, yy, icon_size, color="hvit" if highlight == i else None,
                     align="left")
            yy += icon_size + 0.2
        content = [{"text": it.get("title", ""), "bold": True, "size": title_size}]
        if it.get("text"):
            content.append({"text": it["text"], "size": text_size})
        add_box(slide, (cx + 0.3, yy, cw - 0.6, y + h - yy - 0.2), content, fill=None, shape="text",
                text_color=txt_color)
        if i < n - 1:
            ax = cx + cw + 0.1
            add_arrow(slide, ax, y + h / 2, ax + gap - 0.2, y + h / 2, color="gra", width=4.5)
    return shapes


def add_timeline(slide, events, box=(1.2, 3.0, 15.4, 5.2), highlight: int | None = None,
                 when_size: float = 34, text_size: float = 26):
    """Vannrett tidslinje. events: liste av (når, tekst) eller {"title": når, "text": tekst}.
    highlight: indeks for hendelsen som skal fremheves (f.eks. «nå»)."""
    x, y, w, h = box
    items = [_item(e) for e in events]
    n = len(items)
    line_y = y + 1.35
    add_arrow(slide, x, line_y, x + w, line_y, color="gralinje", width=4, head=True)
    seg = w / n
    for i, it in enumerate(items):
        cx = x + seg * i + seg / 2
        hl = highlight == i
        d = 0.7 if hl else 0.5
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(line_y - d / 2), Inches(d), Inches(d))
        dot.shadow.inherit = False
        dot.fill.solid()
        dot.fill.fore_color.rgb = _rgb("korall" if hl else "hvit")
        dot.line.color.rgb = _rgb("korall" if hl else "morkbla")
        dot.line.width = Pt(4)
        add_box(slide, (cx - seg / 2 + 0.1, y, seg - 0.2, 0.9), {"text": it.get("title", ""), "bold": True},
                fill=None, shape="text", align="center", anchor="bottom", size=when_size)
        if it.get("text"):
            th = min(h - 2.0, _est_height(None, it["text"], seg - 0.7, 0, text_size) + 0.1)
            add_box(slide, (cx - seg / 2 + 0.15, line_y + 0.6, seg - 0.3, th), it["text"],
                    fill="lysbla" if hl else None, shape="rounded" if hl else "text", align="center",
                    size=text_size, margin=0.2)


def add_cards(slide, items, box=CONTENT, cols: int | None = None, fill: str = "lysbla",
              title_size: float = 34, text_size: float = 26, icon_size: float = 1.1,
              highlight: int | None = None, gap: float = 0.4, fit: bool = True):
    """Rutenett av kort. items: liste av «tittel», (tittel, tekst) eller
    {"title", "text", "icon", "fill"}. cols beregnes automatisk (maks 4 per rad).
    fit=True krymper høyden til innholdet (boksen er da en øvre grense)."""
    x, y, w, h = box
    its = [_item(i) for i in items]
    n = len(its)
    cols = cols or (n if n <= 4 else (3 if n in (5, 6, 9) else 4))
    rows = (n + cols - 1) // cols
    cw = (w - gap * (cols - 1)) / cols
    ch = (h - gap * (rows - 1)) / rows
    if fit:  # krymp kortene til innholdet, så det ikke blir store tomme flater
        need = max(_est_height(it.get("title"), it.get("text"), cw - 0.7, title_size, text_size,
                               (icon_size + 0.25) if it.get("icon") else 0) for it in its)
        ch = min(ch, max(need, 1.4))
    for i, it in enumerate(its):
        cx = x + (i % cols) * (cw + gap)
        cy = y + (i // cols) * (ch + gap)
        hl = highlight == i
        add_box(slide, (cx, cy, cw, ch), None, fill="morkbla" if hl else it.get("fill", fill))
        yy = cy + 0.35
        if it.get("icon"):
            add_icon(slide, it["icon"], cx + 0.35, yy, icon_size, color="hvit" if hl else None, align="left")
            yy += icon_size + 0.25
        content = [{"text": it.get("title", ""), "bold": True, "size": title_size}]
        if it.get("text"):
            content.append({"text": it["text"], "size": text_size})
        add_box(slide, (cx + 0.35, yy, cw - 0.7, cy + ch - yy - 0.2), content, fill=None, shape="text",
                text_color="hvit" if hl else "morkbla")


def add_layers(slide, layers, box=CONTENT, highlight: int | None = None, label_width: float = 4.7,
               title_size: float = 30, text_size: float = 26, gap: float = 0.15):
    """Lagmodell (f.eks. arkitekturlag fra brukerflate til data), øverste lag først.
    layers: liste av «navn», (navn, beskrivelse) eller {"title", "text", "icon"}.
    highlight: indeks for laget som skal fremheves; de andre dempes."""
    x, y, w, h = box
    its = [_item(l) for l in layers]
    n = len(its)
    lh = (h - gap * (n - 1)) / n
    for i, it in enumerate(its):
        ly = y + i * (lh + gap)
        hl = highlight == i
        dim = highlight is not None and not hl
        add_box(slide, (x, ly, w, lh), None, fill="morkbla" if hl else ("lysgra" if dim else "lysbla"),
                shape="rect")
        tx = x + 0.35
        if it.get("icon"):
            add_icon(slide, it["icon"], tx, ly + (lh - min(lh - 0.3, 0.9)) / 2, min(lh - 0.3, 0.9),
                     color="hvit" if hl else None)
            tx += 1.2
        c = "hvit" if hl else "morkbla"
        add_box(slide, (tx, ly, label_width, lh), {"text": it.get("title", ""), "bold": True}, fill=None,
                shape="text", anchor="middle", size=title_size, text_color=c)
        if it.get("text"):
            add_box(slide, (x + label_width + 0.6 + (1.2 if it.get("icon") else 0), ly,
                            w - label_width - 0.9 - (1.2 if it.get("icon") else 0), lh),
                    it["text"], fill=None, shape="text", anchor="middle", size=text_size, text_color=c)


def add_matrix(slide, quadrants, x_label: str = "", y_label: str = "", box=(2.2, 2.6, 13.4, 6.0),
               highlight: int | None = None, title_size: float = 32, text_size: float = 26):
    """2×2-matrise. quadrants i rekkefølgen øverst venstre, øverst høyre, nederst venstre,
    nederst høyre; hver som «tittel», (tittel, tekst) eller dict. Aksetekstene står langs
    venstre og nederste kant med piler i økende retning."""
    x, y, w, h = box
    gap = 0.25
    axis = 0.7
    qx, qy, qw, qh = x + axis, y, w - axis, h - axis
    cw, ch = (qw - gap) / 2, (qh - gap) / 2
    for i, q in enumerate(quadrants[:4]):
        it = _item(q)
        cx = qx + (i % 2) * (cw + gap)
        cy = qy + (i // 2) * (ch + gap)
        hl = highlight == i
        content = [{"text": it.get("title", ""), "bold": True, "size": title_size}]
        if it.get("text"):
            content.append({"text": it["text"], "size": text_size})
        add_box(slide, (cx, cy, cw, ch), content, fill="morkbla" if hl else it.get("fill", "lysbla"),
                text_color="hvit" if hl else "morkbla", size=text_size, margin=0.35)
    add_arrow(slide, qx - 0.25, qy + qh, qx - 0.25, qy, color="gra", width=3)
    add_arrow(slide, qx, qy + qh + 0.25, qx + qw, qy + qh + 0.25, color="gra", width=3)
    if x_label:
        add_box(slide, (qx, qy + qh + 0.3, qw, 0.5), x_label, fill=None, shape="text", align="center",
                size=24, text_color="gra")
    if y_label:
        tb = add_box(slide, (qx - 0.3 - qh / 2 - 0.25, qy + qh / 2 - 0.25, qh, 0.5), y_label, fill=None,
                     shape="text", align="center", size=24, text_color="gra")
        tb.rotation = 270


def add_hub(slide, center, spokes, box=CONTENT, spoke_w: float = 4.4, spoke_h: float = 1.35,
            size: float = 26, icons: bool = True):
    """Nav og eiker, f.eks. et økosystem rundt en felles kjerne.
    center: tekst i midten. spokes: liste av «tekst» eller {"title", "icon"} (3 til 8)."""
    import math
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    rx, ry = w / 2 - spoke_w / 2, h / 2 - spoke_h / 2
    its = [_item(s) for s in spokes]
    n = len(its)
    pos = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for px, py in pos:  # linjer først, så de havner bak
        add_arrow(slide, cx, cy, px, py, color="gralinje", width=3, head=False)
    d = min(3.4, h * 0.55)
    add_box(slide, (cx - d / 2, cy - d / 2, d, d), [{"text": t, "bold": True} for t in str(center).split("\n")],
            fill="morkbla", shape="ellipse", align="center", anchor="middle", text_color="hvit", size=size + 2,
            margin=0)
    for (px, py), it in zip(pos, its):
        add_box(slide, (px - spoke_w / 2, py - spoke_h / 2, spoke_w, spoke_h), None, fill="lysbla")
        tx = px - spoke_w / 2 + 0.25
        if icons and it.get("icon"):
            add_icon(slide, it["icon"], tx, py - 0.4, 0.8)
            tx += 1.0
        add_box(slide, (tx, py - spoke_h / 2, px + spoke_w / 2 - tx - 0.2, spoke_h),
                {"text": it.get("title", ""), "bold": True}, fill=None, shape="text", anchor="middle",
                size=size)


def add_keynumber(slide, number: str, label: str, box=(1.2, 2.6, 7.4, 6.0), fill: str | None = "lysbla",
                  number_size: float = 140, label_size: float = 34, source: str | None = None):
    """Ett stort nøkkeltall med forklaring. Tallet er blåsvart tekst (grafikkfarger brukes ikke
    til tekst); fargen ligger i flaten bak."""
    x, y, w, h = box
    # krymp tallet så det alltid står på én linje innenfor boksen
    number_size = min(number_size, (w - 1.1) * 72 / (max(len(str(number)), 1) * 0.6))
    if fill:
        add_box(slide, box, None, fill=fill)
    add_box(slide, (x + 0.5, y + 0.4, w - 1.0, h * 0.5), {"text": number, "bold": True}, fill=None,
            shape="text", anchor="bottom", size=number_size)
    add_box(slide, (x + 0.5, y + 0.5 + h * 0.5, w - 1.0, h * 0.5 - (1.3 if source else 0.9)), label,
            fill=None, shape="text",
            size=label_size)
    if source:
        add_box(slide, (x + 0.5, y + h - 0.7, w - 1.0, 0.45), source, fill=None, shape="text", size=20,
                text_color="gra")


def add_tag(slide, text: str, x: float, y: float, status: str = "info", size: float = 22,
            width: float | None = None):
    """Merkelapp med statusprikk, f.eks. «I rute» (suksess), «Forsinket» (advarsel), «Stoppet» (feil).
    status: suksess | advarsel | feil | info | noytral. Returnerer bredden i tommer."""
    st = STATUS[status]
    h = size / 72 * 1.9
    w = width or (0.55 + len(text) * size / 72 * 0.55 + 0.35)
    pill = add_box(slide, (x, y, w, h), None, fill=st["flate"], shape="rounded")
    pill.adjustments[0] = 0.5
    d = h * 0.38
    dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.2), Inches(y + (h - d) / 2), Inches(d), Inches(d))
    dot.shadow.inherit = False
    dot.fill.solid(); dot.fill.fore_color.rgb = _rgb(st["base"]); dot.line.fill.background()
    add_box(slide, (x + 0.2 + d + 0.12, y, w - d - 0.4, h), text, fill=None, shape="text", anchor="middle",
            size=size, text_color=st["tekst"])
    return w


def add_callout(slide, text, box=(1.2, 7.2, 15.4, 1.3), status: str = "info", label: str | None = None,
                size: float = 26):
    """Varselboks for «Merk», «Viktig» eller «Tips». status: info | advarsel | feil | suksess | noytral.
    label settes foran teksten i fet skrift (standard: Merk for info, Viktig for advarsel og feil)."""
    st = STATUS[status]
    label = label if label is not None else {"info": "Merk", "advarsel": "Viktig", "feil": "Viktig",
                                             "suksess": "Bra", "noytral": "Merk"}[status]
    x, y, w, h = box
    add_box(slide, box, None, fill=st["flate"], shape="rounded")
    d = 0.55
    add_box(slide, (x + 0.3, y + (h - d) / 2, d, d), {"text": "!" if status in ("advarsel", "feil") else "i",
                                                     "bold": True},
            fill=st["base"], shape="ellipse", align="center", anchor="middle", text_color="hvit", size=20, margin=0)
    content = f"**{label}:** {text}" if label else text
    add_box(slide, (x + 0.3 + d + 0.3, y, w - d - 0.9, h), content, fill=None, shape="text", anchor="middle",
            size=size, text_color=st["tekst"])



VISUALS = {
    "process": add_process, "timeline": add_timeline, "cards": add_cards, "layers": add_layers,
    "matrix": add_matrix, "hub": add_hub, "keynumber": add_keynumber, "tag": add_tag,
    "callout": add_callout, "icon": add_icon, "illustration": add_illustration,
    "design_element": add_design_element, "arrow": add_arrow, "box": add_box, "badge": add_badge,
}


# --------------------------------------------------------------------------- lagring

def save(prs, path: str | Path, title: str | None = None):
    if title:
        prs.core_properties.title = title
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(path))
    return path


def build_from_spec(spec: dict, out_path: str | Path):
    """spec = {"title": "...", "slides": [{"layout": "...", "title": ..., "body": ...,
    "placeholders": {...}, "images": {...}, "notes": "...",
    "table": {"rows": [[...]], "in_placeholder": 1} | {"rows": ..., "box": [x,y,w,h]},
    "chart": {"kind": "column", "categories": [...], "series": {...}, "in_placeholder": 1},
    "boxes": [{"box": [x, y, w, h], "content": [...], "fill": "lysbla", "shape": "rounded"}],
    "visuals": [{"type": "process", "steps": [...], "highlight": 1}, {"type": "illustration", "nr": 12, "box": [...]}]}]}
    Typer i visuals: se VISUALS; argumentene er de samme som funksjonenes nøkkelord."""
    prs = new_deck(spec.get("template", TEMPLATE))
    for s in spec["slides"]:
        has_extra = "table" in s or "chart" in s
        slide = add_slide(prs, s["layout"], title=s.get("title"), body=s.get("body"),
                          placeholders=s.get("placeholders"), images=s.get("images"),
                          notes=s.get("notes"), keep_empty=has_extra)
        if "table" in s:
            t = dict(s["table"])
            add_table(slide, t.pop("rows"), box=t.pop("box", None), **t)
        if "chart" in s:
            c = dict(s["chart"])
            add_chart(slide, c.pop("kind"), c.pop("categories"), c.pop("series"),
                      box=c.pop("box", None), **c)
        for v in s.get("visuals", []):
            v = dict(v)
            fn = VISUALS[v.pop("type")]
            if "box" in v:
                v["box"] = tuple(v["box"])
            fn(slide, **v)
        for b in s.get("boxes", []):
            b = dict(b)
            add_box(slide, b.pop("box"), b.pop("content", None), **b)
        if has_extra:
            remove_empty_placeholders(slide)
    return save(prs, out_path, spec.get("title"))


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--layouts":
        print(list_layouts())
    elif len(sys.argv) == 3:
        spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        print(build_from_spec(spec, sys.argv[2]))
    else:
        print(__doc__)
        sys.exit(1)
