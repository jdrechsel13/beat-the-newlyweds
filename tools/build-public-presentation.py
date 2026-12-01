#!/usr/bin/env python3
"""Build the clean, OBS-safe 'Schlag das Brautpaar' PowerPoint template from scratch.

Generates presentation/Schlag-das-Vorlage.pptx with:
- Custom Slide Master + 7 named broadcast Slide Layouts
- Dead-centered iconic emblem & Small-Caps 'SCHLAG DAS BrautPaar' typography (no clutter pills)
- Smooth rotating sunburst wheel + synchronized logo turn (Swivel) on Title, Game Intros & Pause
- 100% OBS-Safe Center Stage (433 px .. 1487 px @ 1080p) on all in-game slides so OBS team
  portraits and score counters frame the slides with zero overlap
- Clean, focused 5-game 'Schlag das Brautpaar' template (Team Brautpaar vs. Team Publikum)
- Practical German Speaker Notes for moderation, customization, and OBS cues
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "presentation" / "Beat-the-Newlyweds-Template.pptx"
IMAGES_DIR = ROOT / "assets" / "images"
AUDIO_DIR = ROOT / "assets" / "audio"

# 16:9 Widescreen slide size in EMU (13.333 in x 7.5 in, 1 px @ 1080p = 6350 EMU)
SLIDE_W = 12192000
SLIDE_H = 6858000

# Dead-centered emblem & rotatable sunburst wheel geometry (center = 6096000, 3429000)
EMBLEM_CX, EMBLEM_CY = 10000000, 6250000
EMBLEM_X = (SLIDE_W - EMBLEM_CX) // 2
EMBLEM_Y = (SLIDE_H - EMBLEM_CY) // 2
BADGE_CX, BADGE_CY = 5700000, 2280000
BADGE_X = (SLIDE_W - BADGE_CX) // 2
BADGE_Y = (SLIDE_H - BADGE_CY) // 2
WHEEL_SIZE = 15200000
WHEEL_X = (SLIDE_W - WHEEL_SIZE) // 2
WHEEL_Y = (SLIDE_H - WHEEL_SIZE) // 2

# OBS-Safe Center Stage for all in-game slides (Rules, Question, Quiz, Photo Quiz)
# Leaves clean clearance for the tall bottom-corner OBS team+score widgets on 1920x1080:
#   Left: 24..304 px, Right: 1616..1896 px (top corners 100% free!)
SAFE_X = 2082800      # 328 px
SAFE_CX = 8026400     # 1264 px (right edge = 10,109,200 EMU = 1592 px)

# Standard OOXML namespaces
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
NS_REL = "http://schemas.openxmlformats.org/package/2006/relationships"

RT_SLIDE_MASTER = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster"
RT_SLIDE_LAYOUT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout"
RT_SLIDE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"
RT_THEME = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme"
RT_IMAGE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
RT_AUDIO = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/audio"
RT_MEDIA = "http://schemas.microsoft.com/office/2007/relationships/media"
RT_NOTES_SLIDE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide"
RT_NOTES_MASTER = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster"
RT_PRES_PROPS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/presProps"
RT_VIEW_PROPS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/viewProps"
RT_TABLE_STYLES = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/tableStyles"
RT_OFFICE_DOC = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
RT_CORE_PROPS = "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties"
RT_EXT_PROPS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties"


def _xml_header(body: str) -> bytes:
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + body).encode("utf-8")


def _rels_xml(rels: list[tuple[str, str, str]]) -> bytes:
    items = "".join(
        f'<Relationship Id="{rid}" Type="{rtype}" Target="{escape(target)}"/>'
        for rid, rtype, target in rels
    )
    return _xml_header(f'<Relationships xmlns="{NS_REL}">{items}</Relationships>')


@dataclass
class RunSpec:
    text: str
    size_pt: float = 36.0
    bold: bool = False
    color: str = "FFFFFF"
    font: str = "Segoe UI"
    spacing_pct: int | None = None


@dataclass
class ParaSpec:
    runs: list[RunSpec]
    align: str = "ctr"
    line_spacing_pct: int = 108000
    space_before_pt: float = 0.0
    space_after_pt: float = 0.0
    bullet: str | None = None
    bullet_color: str = "FFC400"


def _brautpaar_logo_paras() -> list[ParaSpec]:
    """Authentic TV game-show small-caps emblem: Beat / THE / NewlyWeds."""
    return [
        ParaSpec(_small_caps_runs("Beat", 56, 44), line_spacing_pct=94000),
        ParaSpec([RunSpec("THE", 28, True, "141820", "Impact", spacing_pct=130)], line_spacing_pct=90000),
        ParaSpec(_small_caps_runs("NewlyWeds", 56, 44), line_spacing_pct=96000),
    ]


def _small_caps_runs(text: str, big_pt: float, small_pt: float, color: str = "111111", font: str = "Impact") -> list[RunSpec]:
    """Render Title-Case words with slightly taller initial capitals (Small-Caps broadcast style)."""
    runs: list[RunSpec] = []
    words = text.split(" ")
    for idx, word in enumerate(words):
        if idx > 0:
            runs.append(RunSpec(" ", small_pt, False, color, font))
        if not word:
            continue
        # Handle hyphenated words like Bilder-Quiz
        parts = word.split("-")
        for p_idx, part in enumerate(parts):
            if p_idx > 0:
                runs.append(RunSpec("-", small_pt, False, color, font))
            if len(part) >= 1 and part[0].isalpha():
                runs.append(RunSpec(part[0].upper(), big_pt, False, color, font))
                if len(part) > 1:
                    runs.append(RunSpec(part[1:].upper(), small_pt, False, color, font))
            else:
                runs.append(RunSpec(part.upper(), small_pt, False, color, font))
    return runs


def _paragraphs_xml(paras: list[ParaSpec]) -> str:
    out = []
    for p in paras:
        ppr_attrs = f' algn="{p.align}"'
        if p.bullet:
            ppr_attrs += ' marL="420000" indent="-280000"'
        ppr_children = [f'<a:lnSpc><a:spcPct val="{p.line_spacing_pct}"/></a:lnSpc>']
        if p.space_before_pt > 0:
            ppr_children.append(f'<a:spcBef><a:spcPts val="{int(p.space_before_pt * 100)}"/></a:spcBef>')
        if p.space_after_pt > 0:
            ppr_children.append(f'<a:spcAft><a:spcPts val="{int(p.space_after_pt * 100)}"/></a:spcAft>')
        if p.bullet:
            ppr_children.append(f'<a:buClr><a:srgbClr val="{p.bullet_color}"/></a:buClr>')
            ppr_children.append(f'<a:buChar char="{escape(p.bullet)}"/>')
        else:
            ppr_children.append("<a:buNone/>")

        runs_xml = []
        for r in p.runs:
            sz = int(r.size_pt * 100)
            b = "1" if r.bold else "0"
            spc = f' spc="{r.spacing_pct}"' if r.spacing_pct is not None else ""
            runs_xml.append(
                f'<a:r>'
                f'<a:rPr lang="en-US" sz="{sz}" b="{b}"{spc} dirty="0">'
                f'<a:solidFill><a:srgbClr val="{r.color}"/></a:solidFill>'
                f'<a:latin typeface="{escape(r.font)}"/>'
                f'<a:cs typeface="{escape(r.font)}"/>'
                f'</a:rPr>'
                f'<a:t>{escape(r.text)}</a:t>'
                f'</a:r>'
            )
        out.append(f'<a:p><a:pPr{ppr_attrs}>{"".join(ppr_children)}</a:pPr>{"".join(runs_xml)}</a:p>')
    return "".join(out)


def _shape_xml(
    spid: int,
    name: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    *,
    geom: str = "rect",
    round_adj: int | None = None,
    fill_rgb: str | None = None,
    fill_alpha: int | None = None,
    line_rgb: str | None = None,
    line_pt: float = 1.5,
    shadow: bool = False,
    paras: list[ParaSpec] | None = None,
    v_anchor: str = "ctr",
    margins: tuple[int, int, int, int] = (120000, 120000, 70000, 70000),
    ph_type: str | None = None,
    ph_idx: int | None = None,
    word_wrap: bool = True,
) -> str:
    nv_pr = ""
    if ph_type is not None or ph_idx is not None:
        attrs = []
        if ph_type is not None:
            attrs.append(f'type="{ph_type}"')
        if ph_idx is not None:
            attrs.append(f'idx="{ph_idx}"')
        nv_pr = f'<p:ph {" ".join(attrs)}/>'

    av_lst = (
        f'<a:avLst><a:gd name="adj" fmla="val {round_adj}"/></a:avLst>'
        if round_adj is not None
        else "<a:avLst/>"
    )

    if fill_rgb:
        alpha_xml = f'<a:alpha val="{fill_alpha}"/>' if fill_alpha is not None else ""
        fill_xml = f'<a:solidFill><a:srgbClr val="{fill_rgb}">{alpha_xml}</a:srgbClr></a:solidFill>'
    else:
        fill_xml = "<a:noFill/>"

    if line_rgb:
        w_emu = int(line_pt * 12700)
        line_xml = f'<a:ln w="{w_emu}"><a:solidFill><a:srgbClr val="{line_rgb}"/></a:solidFill></a:ln>'
    else:
        line_xml = "<a:ln><a:noFill/></a:ln>"

    effect_xml = (
        '<a:effectLst><a:outerShdw blurRad="152400" dist="50800" dir="5400000" algn="ctr">'
        '<a:srgbClr val="000000"><a:alpha val="48000"/></a:srgbClr>'
        "</a:outerShdw></a:effectLst>"
        if shadow
        else ""
    )

    tx_body = ""
    if paras is not None:
        l_ins, r_ins, t_ins, b_ins = margins
        wrap = "square" if word_wrap else "none"
        tx_body = (
            f'<p:txBody>'
            f'<a:bodyPr wrap="{wrap}" lIns="{l_ins}" rIns="{r_ins}" tIns="{t_ins}" bIns="{b_ins}" anchor="{v_anchor}"/>'
            f'<a:lstStyle/>'
            f'{_paragraphs_xml(paras)}'
            f'</p:txBody>'
        )

    return (
        f'<p:sp>'
        f'<p:nvSpPr>'
        f'<p:cNvPr id="{spid}" name="{escape(name)}"/>'
        f'<p:cNvSpPr{" txBox=\"1\"" if paras is not None and not nv_pr else ""}/>'
        f'<p:nvPr>{nv_pr}</p:nvPr>'
        f'</p:nvSpPr>'
        f'<p:spPr>'
        f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="{geom}">{av_lst}</a:prstGeom>'
        f'{fill_xml}{line_xml}{effect_xml}'
        f'</p:spPr>'
        f'{tx_body}'
        f'</p:sp>'
    )


def _pic_xml(
    spid: int,
    name: str,
    rid: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    *,
    lock_pos: bool = False,
) -> str:
    locks = ' noChangeAspect="1" noMove="1" noResize="1"' if lock_pos else ' noChangeAspect="1"'
    return (
        f'<p:pic>'
        f'<p:nvPicPr>'
        f'<p:cNvPr id="{spid}" name="{escape(name)}"/>'
        f'<p:cNvPicPr><a:picLocks{locks}/></p:cNvPicPr>'
        f'<p:nvPr/>'
        f'</p:nvPicPr>'
        f'<p:blipFill>'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</p:blipFill>'
        f'<p:spPr>'
        f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'</p:spPr>'
        f'</p:pic>'
    )


def _audio_pic_xml(
    spid: int,
    name: str,
    rid_audio: str,
    rid_media: str,
    rid_icon: str,
) -> str:
    return (
        f'<p:pic>'
        f'<p:nvPicPr>'
        f'<p:cNvPr id="{spid}" name="{escape(name)}">'
        f'<a:hlinkClick r:id="" action="ppaction://media"/>'
        f'</p:cNvPr>'
        f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>'
        f'<p:nvPr>'
        f'<a:audioFile r:link="{rid_audio}"/>'
        f'<p:extLst>'
        f'<p:ext uri="{{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}}">'
        f'<p14:media xmlns:p14="{NS_P14}" r:embed="{rid_media}"/>'
        f'</p:ext>'
        f'</p:extLst>'
        f'</p:nvPr>'
        f'</p:nvPicPr>'
        f'<p:blipFill>'
        f'<a:blip r:embed="{rid_icon}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</p:blipFill>'
        f'<p:spPr>'
        f'<a:xfrm><a:off x="-1100000" y="250000"/><a:ext cx="685800" cy="685800"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'</p:spPr>'
        f'</p:pic>'
    )


def _bg_pic_xml(rid: str) -> str:
    return (
        f'<p:bg><p:bgPr>'
        f'<a:blipFill dpi="0" rotWithShape="1">'
        f'<a:blip r:embed="{rid}"/>'
        f'<a:stretch><a:fillRect/></a:stretch>'
        f'</a:blipFill>'
        f'<a:effectLst/>'
        f'</p:bgPr></p:bg>'
    )


# ---------------------------------------------------------------------------
# Broadcast Animations (<p:timing>)
# ---------------------------------------------------------------------------


@dataclass
class AnimStep:
    spid: int
    kind: str  # "zoom_fade" | "fade" | "audio" | "spin" | "swivel"
    trigger: str  # "withEffect" | "clickEffect"
    delay_ms: int = 0
    dur_ms: int = 420
    scale_from: int = 74000
    rot_by: int = 21600000
    accel: int = 0
    decel: int = 0
    repeat_indefinite: bool = False


def _timing_xml(steps: list[AnimStep], audio_spid: int | None = None) -> str:
    if not steps and audio_spid is None:
        return ""

    next_id = 3

    def alloc() -> int:
        nonlocal next_id
        val = next_id
        next_id += 1
        return val

    groups: list[tuple[bool, list[AnimStep]]] = []
    for st in steps:
        if st.trigger == "clickEffect" or not groups:
            groups.append((st.trigger == "clickEffect", [st]))
        else:
            groups[-1][1].append(st)

    click_pars = []
    for is_click, group_steps in groups:
        g_outer = alloc()
        g_inner = alloc()
        if is_click:
            st_cond = '<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
        else:
            st_cond = '<p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst>'

        effect_nodes = []
        for idx, st in enumerate(group_steps):
            node_type = "clickEffect" if (is_click and idx == 0) else "withEffect"
            eid = alloc()
            if st.kind == "audio":
                cid = alloc()
                effect_nodes.append(
                    f'<p:par><p:cTn id="{eid}" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="{node_type}">'
                    f'<p:stCondLst><p:cond delay="{st.delay_ms}"/></p:stCondLst>'
                    f'<p:childTnLst>'
                    f'<p:cmd type="call" cmd="playFrom(0.0)">'
                    f'<p:cBhvr><p:cTn id="{cid}" dur="1" fill="hold"/><p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:cmd>'
                    f'</p:childTnLst></p:cTn></p:par>'
                )
            elif st.kind == "zoom_fade":
                sid = alloc()
                fid = alloc()
                scid = alloc()
                effect_nodes.append(
                    f'<p:par><p:cTn id="{eid}" presetID="53" presetClass="entr" presetSubtype="16" decel="85000" fill="hold" nodeType="{node_type}">'
                    f'<p:stCondLst><p:cond delay="{st.delay_ms}"/></p:stCondLst>'
                    f'<p:childTnLst>'
                    f'<p:set><p:cBhvr><p:cTn id="{sid}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:to><p:strVal val="visible"/></p:to></p:set>'
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{fid}" dur="{max(180, int(st.dur_ms * 0.78))}"/>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
                    f'<p:animScale><p:cBhvr><p:cTn id="{scid}" dur="{st.dur_ms}" decel="85000" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl></p:cBhvr>'
                    f'<p:from x="{st.scale_from}" y="{st.scale_from}"/><p:to x="100000" y="100000"/></p:animScale>'
                    f'</p:childTnLst></p:cTn></p:par>'
                )
            elif st.kind == "fade":
                sid = alloc()
                fid = alloc()
                effect_nodes.append(
                    f'<p:par><p:cTn id="{eid}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{node_type}">'
                    f'<p:stCondLst><p:cond delay="{st.delay_ms}"/></p:stCondLst>'
                    f'<p:childTnLst>'
                    f'<p:set><p:cBhvr><p:cTn id="{sid}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:to><p:strVal val="visible"/></p:to></p:set>'
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{fid}" dur="{st.dur_ms}"/>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
                    f'</p:childTnLst></p:cTn></p:par>'
                )
            elif st.kind == "swivel":
                sid = alloc()
                fid = alloc()
                wid = alloc()
                hid = alloc()
                effect_nodes.append(
                    f'<p:par><p:cTn id="{eid}" presetID="45" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{node_type}">'
                    f'<p:stCondLst><p:cond delay="{st.delay_ms}"/></p:stCondLst>'
                    f'<p:childTnLst>'
                    f'<p:set><p:cBhvr><p:cTn id="{sid}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:to><p:strVal val="visible"/></p:to></p:set>'
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{fid}" dur="200"/>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
                    f'<p:anim calcmode="lin" valueType="num">'
                    f'<p:cBhvr><p:cTn id="{wid}" dur="{st.dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>ppt_w</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:tavLst><p:tav tm="0" fmla="#ppt_w*sin(2.5*pi*$)"><p:val><p:fltVal val="0"/></p:val></p:tav>'
                    f'<p:tav tm="100000"><p:val><p:fltVal val="1"/></p:val></p:tav></p:tavLst></p:anim>'
                    f'<p:anim calcmode="lin" valueType="num">'
                    f'<p:cBhvr><p:cTn id="{hid}" dur="{st.dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>ppt_h</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_h"/></p:val></p:tav>'
                    f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_h"/></p:val></p:tav></p:tavLst></p:anim>'
                    f'</p:childTnLst></p:cTn></p:par>'
                )
            elif st.kind == "spin":
                rid = alloc()
                extra_outer = ""
                if st.accel:
                    extra_outer += f' accel="{st.accel}"'
                if st.decel:
                    extra_outer += f' decel="{st.decel}"'
                if st.repeat_indefinite:
                    extra_outer += ' repeatCount="indefinite"'
                effect_nodes.append(
                    f'<p:par><p:cTn id="{eid}" presetID="8" presetClass="emph" presetSubtype="0"{extra_outer} fill="hold" nodeType="{node_type}">'
                    f'<p:stCondLst><p:cond delay="{st.delay_ms}"/></p:stCondLst>'
                    f'<p:childTnLst>'
                    f'<p:animRot by="{st.rot_by}">'
                    f'<p:cBhvr><p:cTn id="{rid}" dur="{st.dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{st.spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'</p:animRot>'
                    f'</p:childTnLst></p:cTn></p:par>'
                )

        click_pars.append(
            f'<p:par><p:cTn id="{g_outer}" fill="hold">{st_cond}'
            f'<p:childTnLst><p:par><p:cTn id="{g_inner}" fill="hold">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst>{"".join(effect_nodes)}</p:childTnLst>'
            f'</p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
        )

    audio_node = ""
    if audio_spid is not None:
        aid = alloc()
        audio_node = (
            f'<p:audio><p:cMediaNode>'
            f'<p:cTn id="{aid}" fill="hold" display="0">'
            f'<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
            f'<p:endCondLst><p:cond evt="onStopAudio" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:endCondLst>'
            f'</p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{audio_spid}"/></p:tgtEl>'
            f'</p:cMediaNode></p:audio>'
        )

    return (
        f'<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
        f'<p:childTnLst>'
        f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq">'
        f'<p:childTnLst>{"".join(click_pars)}</p:childTnLst></p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq>'
        f'{audio_node}'
        f'</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'
    )


# ---------------------------------------------------------------------------
# Theme, Master, and 7 Custom Slide Layouts (OBS-Safe!)
# ---------------------------------------------------------------------------


def _theme_xml() -> bytes:
    return _xml_header(
        f'<a:theme xmlns:a="{NS_A}" name="Beat the Newlyweds">'
        f'<a:themeElements>'
        f'<a:clrScheme name="Beat the Newlyweds">'
        f'<a:dk1><a:srgbClr val="141820"/></a:dk1>'
        f'<a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
        f'<a:dk2><a:srgbClr val="232936"/></a:dk2>'
        f'<a:lt2><a:srgbClr val="E5E9F0"/></a:lt2>'
        f'<a:accent1><a:srgbClr val="FFC400"/></a:accent1>'
        f'<a:accent2><a:srgbClr val="FF9500"/></a:accent2>'
        f'<a:accent3><a:srgbClr val="22C55E"/></a:accent3>'
        f'<a:accent4><a:srgbClr val="3B82F6"/></a:accent4>'
        f'<a:accent5><a:srgbClr val="EF4444"/></a:accent5>'
        f'<a:accent6><a:srgbClr val="94A3B8"/></a:accent6>'
        f'<a:hlink><a:srgbClr val="FFC400"/></a:hlink>'
        f'<a:folHlink><a:srgbClr val="FF9500"/></a:folHlink>'
        f'</a:clrScheme>'
        f'<a:fontScheme name="Broadcast">'
        f'<a:majorFont><a:latin typeface="Impact"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
        f'<a:minorFont><a:latin typeface="Segoe UI"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>'
        f'</a:fontScheme>'
        f'<a:fmtScheme name="Broadcast">'
        f'<a:fillStyleLst>'
        f'<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        f'<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        f'<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        f'</a:fillStyleLst>'
        f'<a:lnStyleLst>'
        f'<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
        f'<a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
        f'<a:ln w="28575"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
        f'</a:lnStyleLst>'
        f'<a:effectStyleLst>'
        f'<a:effectStyle><a:effectLst/></a:effectStyle>'
        f'<a:effectStyle><a:effectLst/></a:effectStyle>'
        f'<a:effectStyle><a:effectLst/></a:effectStyle>'
        f'</a:effectStyleLst>'
        f'<a:bgFillStyleLst>'
        f'<a:solidFill><a:schemeClr val="dk1"/></a:solidFill>'
        f'<a:solidFill><a:schemeClr val="dk2"/></a:solidFill>'
        f'<a:solidFill><a:schemeClr val="dk1"/></a:solidFill>'
        f'</a:bgFillStyleLst>'
        f'</a:fmtScheme>'
        f'</a:themeElements>'
        f'</a:theme>'
    )


def _slide_master_xml(layout_count: int) -> bytes:
    layout_ids = "".join(
        f'<p:sldLayoutId id="{2147483649 + i}" r:id="rId{i + 2}"/>' for i in range(layout_count)
    )
    return _xml_header(
        f'<p:sldMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}">'
        f'<p:cSld>'
        f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="141820"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
        f'<p:spTree>'
        f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f'</p:spTree>'
        f'</p:cSld>'
        f'<p:clrMap bg1="dk1" tx1="lt1" bg2="dk2" tx2="lt2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        f'<p:sldLayoutIdLst>{layout_ids}</p:sldLayoutIdLst>'
        f'<p:txStyles>'
        f'<p:titleStyle><a:lvl1pPr algn="ctr"><a:defRPr sz="4400" b="1"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:latin typeface="Segoe UI"/></a:defRPr></a:lvl1pPr></p:titleStyle>'
        f'<p:bodyStyle><a:lvl1pPr algn="l"><a:defRPr sz="2400"><a:solidFill><a:srgbClr val="F1F5F9"/></a:solidFill><a:latin typeface="Segoe UI"/></a:defRPr></a:lvl1pPr></p:bodyStyle>'
        f'<p:otherStyle><a:lvl1pPr algn="ctr"><a:defRPr sz="2200"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:latin typeface="Segoe UI"/></a:defRPr></a:lvl1pPr></p:otherStyle>'
        f'</p:txStyles>'
        f'</p:sldMaster>'
    )


def _make_layout(
    name: str,
    bg_media: str,
    shapes_xml: str,
    extra_media: list[tuple[str, str]] | None = None,
) -> tuple[bytes, bytes]:
    rels = [
        ("rId1", RT_SLIDE_MASTER, "../slideMasters/slideMaster1.xml"),
        ("rId2", RT_IMAGE, f"../media/{bg_media}"),
    ]
    if extra_media:
        for rid, fname in extra_media:
            rels.append((rid, RT_IMAGE, f"../media/{fname}"))

    xml = _xml_header(
        f'<p:sldLayout xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" type="cust" preserve="1">'
        f'<p:cSld name="{escape(name)}">'
        f'{_bg_pic_xml("rId2")}'
        f'<p:spTree>'
        f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f'{shapes_xml}'
        f'</p:spTree>'
        f'</p:cSld>'
        f'<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        f'</p:sldLayout>'
    )
    return xml, _rels_xml(rels)


def _build_layouts() -> list[tuple[str, bytes, bytes]]:
    layouts = []

    # 1: Titelfolie / Show-Logo (pur, ohne Bauchbinde!)
    l1_shapes = (
        _pic_xml(2, "Emblem Hintergrund", "rId3", EMBLEM_X, EMBLEM_Y, EMBLEM_CX, EMBLEM_CY)
        + _shape_xml(
            3, "Show-Logo", BADGE_X, BADGE_Y, BADGE_CX, BADGE_CY,
            ph_type="ctrTitle",
            paras=_brautpaar_logo_paras(),
        )
    )
    layouts.append(("01 Show Logo (Intro & Closing)", *_make_layout("01 Show Logo (Intro & Closing)", "bg-sunburst.png", l1_shapes, [("rId3", "emblem.png")])))

    # 2: Spiel-Intro (pur, ohne Bauchbinde!)
    l2_shapes = (
        _pic_xml(2, "Emblem Hintergrund", "rId3", EMBLEM_X, EMBLEM_Y, EMBLEM_CX, EMBLEM_CY)
        + _shape_xml(
            3, "Spiel-Titel", BADGE_X, BADGE_Y, BADGE_CX, BADGE_CY,
            ph_type="ctrTitle",
            paras=[
                ParaSpec(_small_caps_runs("GAME 1", 40, 32), line_spacing_pct=96000),
                ParaSpec(_small_caps_runs("Game Title", 54, 42), line_spacing_pct=100000, space_before_pt=8),
            ],
        )
    )
    layouts.append(("02 Game Intro", *_make_layout("02 Game Intro", "bg-sunburst.png", l2_shapes, [("rId3", "emblem.png")])))

    # 3: Spielregeln (100% OBS-Safe Center Stage!)
    l3_shapes = (
        _shape_xml(2, "Regel-Karte", SAFE_X, 2040000, SAFE_CX, 4220000, geom="roundRect", round_adj=3800, fill_rgb="121620", fill_alpha=86000, line_rgb="334155", line_pt=1.5, shadow=True)
        + _shape_xml(3, "Akzent-Balken", SAFE_X, 2040000, 95000, 4220000, geom="rect", fill_rgb="FFC400")
        + _shape_xml(
            4, "Kategorie-Badge", SAFE_X, 460000, 2400000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="FFC400",
            ph_type="body", ph_idx=10,
            paras=[ParaSpec([RunSpec("GAME RULES", 14, True, "141820", "Segoe UI", spacing_pct=120)])],
        )
        + _shape_xml(
            5, "Publikum-Badge", SAFE_X + 2580000, 460000, SAFE_CX - 2580000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="232A38", fill_alpha=92000, line_rgb="FFC400", line_pt=1.5,
            ph_type="body", ph_idx=11,
            paras=[ParaSpec([RunSpec("AUDIENCE: 2 GUESTS", 14, True, "FFC400", "Segoe UI", spacing_pct=110)])],
        )
        + _shape_xml(
            6, "Spieltitel", SAFE_X, 1100000, SAFE_CX, 760000,
            ph_type="title",
            paras=[ParaSpec([RunSpec("Game Title", 36, True, "FFFFFF", "Segoe UI")], align="l")],
        )
        + _shape_xml(
            7, "Regeltext", SAFE_X + 260000, 2240000, SAFE_CX - 420000, 3840000,
            ph_type="body", ph_idx=1, v_anchor="t",
            paras=[
                ParaSpec([RunSpec("Write rule 1 clearly and concisely", 22, False, "F1F5F9", "Segoe UI")], align="l", space_after_pt=16, bullet="▸"),
                ParaSpec([RunSpec("Rule 2: How do teams score?", 22, False, "F1F5F9", "Segoe UI")], align="l", space_after_pt=16, bullet="▸"),
                ParaSpec([RunSpec("Rule 3: How is the winner decided?", 22, False, "F1F5F9", "Segoe UI")], align="l", bullet="▸"),
            ],
        )
    )
    layouts.append(("03 Game Rules (OBS-safe)", *_make_layout("03 Game Rules (OBS-safe)", "bg-stage.png", l3_shapes)))

    # 4: Frage / Aussage (100% OBS-Safe Center Stage!)
    l4_shapes = (
        _shape_xml(2, "Frage-Karte", SAFE_X, 1280000, SAFE_CX, 4920000, geom="roundRect", round_adj=4200, fill_rgb="121620", fill_alpha=86000, line_rgb="FFC400", line_pt=2.25, shadow=True)
        + _shape_xml(
            3, "Kategorie-Header", SAFE_X, 460000, 5600000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="232A38", fill_alpha=92000, line_rgb="475569", line_pt=1.0,
            ph_type="body", ph_idx=10,
            paras=[ParaSpec([RunSpec("GAME X · CATEGORY", 14, True, "E2E8F0", "Segoe UI", spacing_pct=110)], align="l")],
            margins=(180000, 140000, 40000, 40000),
        )
        + _shape_xml(
            4, "Runden-Zähler", SAFE_X + 5800000, 460000, SAFE_CX - 5800000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="FFC400",
            ph_type="body", ph_idx=11,
            paras=[ParaSpec([RunSpec("ROUND 1", 15, True, "141820", "Segoe UI", spacing_pct=110)])],
        )
        + _shape_xml(
            5, "Frage oder Aussage", SAFE_X + 300000, 1520000, SAFE_CX - 600000, 4440000,
            ph_type="title",
            paras=[ParaSpec([RunSpec("Enter your prompt or statement here", 42, True, "FFFFFF", "Segoe UI")], line_spacing_pct=116000)],
        )
    )
    layouts.append(("04 Prompt / Statement (OBS-safe)", *_make_layout("04 Prompt / Statement (OBS-safe)", "bg-stage.png", l4_shapes)))

    # 5: Quiz mit Klick-Auflösung (100% OBS-Safe Center Stage!)
    l5_shapes = (
        _shape_xml(2, "Quiz-Frage-Karte", SAFE_X, 1220000, SAFE_CX, 3440000, geom="roundRect", round_adj=4200, fill_rgb="121620", fill_alpha=86000, line_rgb="FFC400", line_pt=2.0, shadow=True)
        + _shape_xml(
            3, "Kategorie-Header", SAFE_X, 460000, 5600000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="232A38", fill_alpha=92000, line_rgb="475569", line_pt=1.0,
            ph_type="body", ph_idx=10,
            paras=[ParaSpec([RunSpec("TRIVIA / ESTIMATION QUIZ", 14, True, "E2E8F0", "Segoe UI", spacing_pct=110)], align="l")],
            margins=(180000, 140000, 40000, 40000),
        )
        + _shape_xml(
            4, "Runden-Zähler", SAFE_X + 5800000, 460000, SAFE_CX - 5800000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="FFC400",
            ph_type="body", ph_idx=11,
            paras=[ParaSpec([RunSpec("QUESTION 1", 15, True, "141820", "Segoe UI", spacing_pct=110)])],
        )
        + _shape_xml(
            5, "Quiz-Frage", SAFE_X + 280000, 1420000, SAFE_CX - 560000, 3040000,
            ph_type="title",
            paras=[ParaSpec([RunSpec("Enter your quiz question here", 36, True, "FFFFFF", "Segoe UI")], line_spacing_pct=115000)],
        )
        + _shape_xml(
            6, "Auflösung (Klick)", SAFE_X, 4940000, SAFE_CX, 1280000,
            geom="roundRect", round_adj=14000, fill_rgb="15803D", fill_alpha=96000, line_rgb="4ADE80", line_pt=2.25, shadow=True,
            ph_type="body", ph_idx=1,
            paras=[ParaSpec([RunSpec("Answer: [Enter solution]", 26, True, "FFFFFF", "Segoe UI")])],
        )
    )
    layouts.append(("05 Quiz with Reveal (OBS-safe)", *_make_layout("05 Quiz with Reveal (OBS-safe)", "bg-stage.png", l5_shapes)))

    # 6: Bilder-Quiz / Foto-Collage (100% OBS-Safe Center Stage + nativer Bild-Platzhalter!)
    l6_shapes = (
        _shape_xml(2, "Foto-Rahmen", SAFE_X, 1140000, SAFE_CX, 4080000, geom="roundRect", round_adj=2800, fill_rgb="0F131C", fill_alpha=90000, line_rgb="FFC400", line_pt=2.25, shadow=True)
        + _shape_xml(
            3, "Kategorie-Header", SAFE_X, 440000, 5600000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="232A38", fill_alpha=92000, line_rgb="475569", line_pt=1.0,
            ph_type="body", ph_idx=10,
            paras=[ParaSpec([RunSpec("GAME 2 · PHOTO QUIZ", 14, True, "E2E8F0", "Segoe UI", spacing_pct=110)], align="l")],
            margins=(180000, 140000, 40000, 40000),
        )
        + _shape_xml(
            4, "Foto-Zähler", SAFE_X + 5800000, 440000, SAFE_CX - 5800000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="FFC400",
            ph_type="body", ph_idx=11,
            paras=[ParaSpec([RunSpec("PHOTO 1", 15, True, "141820", "Segoe UI", spacing_pct=110)])],
        )
        + _shape_xml(
            5, "Bild-Platzhalter", SAFE_X + 120000, 1260000, SAFE_CX - 240000, 3840000,
            fill_rgb="1E2534", line_rgb="475569", line_pt=1.0,
            ph_type="pic", ph_idx=2,
            paras=[ParaSpec([RunSpec("Insert a photo or collage here via Insert -> Pictures", 20, False, "94A3B8", "Segoe UI")])],
        )
        + _shape_xml(
            6, "Foto-Auflösung (Klick)", SAFE_X, 5440000, SAFE_CX, 860000,
            geom="roundRect", round_adj=18000, fill_rgb="15803D", fill_alpha=96000, line_rgb="4ADE80", line_pt=2.0, shadow=True,
            ph_type="body", ph_idx=1,
            paras=[ParaSpec([RunSpec("Answer: [Year / Location]", 24, True, "FFFFFF", "Segoe UI")])],
        )
    )
    layouts.append(("06 Photo Quiz (OBS-safe)", *_make_layout("06 Photo Quiz (OBS-safe)", "bg-stage.png", l6_shapes)))

    # 7: Pause (pur, ohne Bauchbinde!)
    l7_shapes = (
        _pic_xml(2, "Emblem Hintergrund", "rId3", EMBLEM_X, EMBLEM_Y, EMBLEM_CX, EMBLEM_CY)
        + _shape_xml(
            3, "Pause-Titel", BADGE_X, BADGE_Y, BADGE_CX, BADGE_CY,
            ph_type="ctrTitle",
            paras=[ParaSpec(_small_caps_runs("Break", 82, 66), line_spacing_pct=96000)],
        )
    )
    layouts.append(("07 Intermission", *_make_layout("07 Intermission", "bg-sunburst.png", l7_shapes, [("rId3", "emblem.png")])))

    return layouts


# ---------------------------------------------------------------------------
# Slide Builders
# ---------------------------------------------------------------------------


@dataclass
class SlidePackage:
    layout_idx: int
    shapes_xml: str
    show_master_sp: bool = True
    audio_file: str | None = None
    audio_spid: int | None = None
    images: list[tuple[str, str]] = field(default_factory=list)
    animations: list[AnimStep] = field(default_factory=list)
    notes: str = ""
    transition_spd: str = "fast"


def _render_slide(slide_num: int, pkg: SlidePackage) -> tuple[bytes, bytes, bytes, bytes]:
    rels = [
        ("rId1", RT_SLIDE_LAYOUT, f"../slideLayouts/slideLayout{pkg.layout_idx}.xml"),
        ("rId2", RT_NOTES_SLIDE, f"../notesSlides/notesSlide{slide_num}.xml"),
    ]
    for rid, fname in pkg.images:
        rels.append((rid, RT_IMAGE, f"../media/{fname}"))

    extra_shapes = ""
    if pkg.audio_file and pkg.audio_spid is not None:
        rels.append(("rIdAudio", RT_AUDIO, f"../media/{pkg.audio_file}"))
        rels.append(("rIdMedia", RT_MEDIA, f"../media/{pkg.audio_file}"))
        rels.append(("rIdSpeaker", RT_IMAGE, "../media/speaker.png"))
        extra_shapes = _audio_pic_xml(
            pkg.audio_spid,
            f"Audio ({pkg.audio_file})",
            "rIdAudio",
            "rIdMedia",
            "rIdSpeaker",
        )

    master_attr = "" if pkg.show_master_sp else ' showMasterSp="0"'
    transition_xml = f'<p:transition spd="{pkg.transition_spd}"><p:fade/></p:transition>'
    timing_xml = _timing_xml(pkg.animations, audio_spid=pkg.audio_spid if pkg.audio_file else None)

    slide_xml = _xml_header(
        f'<p:sld xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"{master_attr}>'
        f'<p:cSld>'
        f'<p:spTree>'
        f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f'{pkg.shapes_xml}{extra_shapes}'
        f'</p:spTree>'
        f'</p:cSld>'
        f'<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        f'{transition_xml}'
        f'{timing_xml}'
        f'</p:sld>'
    )

    notes_paras = [
        ParaSpec([RunSpec(line, 12, False, "111111", "Segoe UI")], align="l")
        for line in (pkg.notes.splitlines() if pkg.notes else [""])
    ]
    notes_xml = _xml_header(
        f'<p:notes xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}">'
        f'<p:cSld><p:spTree>'
        f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Folienbild"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="685800" y="457200"/><a:ext cx="5486400" cy="3086100"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:sp>'
        f'{_shape_xml(3, "Notizen", 685800, 3886200, 5486400, 4572000, ph_type="body", ph_idx=1, v_anchor="t", paras=notes_paras)}'
        f'</p:spTree></p:cSld>'
        f'<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        f'</p:notes>'
    )
    notes_rels = _rels_xml([
        ("rId1", RT_NOTES_MASTER, "../notesMasters/notesMaster1.xml"),
        ("rId2", RT_SLIDE, f"../slides/slide{slide_num}.xml"),
    ])

    return slide_xml, _rels_xml(rels), notes_xml, notes_rels


def _show_logo_slide(*, with_intro_audio: bool, notes: str) -> SlidePackage:
    shapes = (
        _pic_xml(9, "Fächer-Rad (Animation)", "rIdWheel", WHEEL_X, WHEEL_Y, WHEEL_SIZE, WHEEL_SIZE, lock_pos=True)
        + _pic_xml(10, "Emblem", "rIdImg1", EMBLEM_X, EMBLEM_Y, EMBLEM_CX, EMBLEM_CY)
        + _shape_xml(
            11, "Show-Logo", BADGE_X, BADGE_Y, BADGE_CX, BADGE_CY,
            ph_type="ctrTitle",
            paras=_brautpaar_logo_paras(),
        )
    )
    if with_intro_audio:
        anims = [
            AnimStep(spid=20, kind="audio", trigger="withEffect", delay_ms=0),
            AnimStep(spid=9, kind="spin", trigger="withEffect", delay_ms=0, dur_ms=6200, rot_by=18000000, accel=10000, decel=45000),
            AnimStep(spid=10, kind="swivel", trigger="withEffect", delay_ms=350, dur_ms=4800),
            AnimStep(spid=11, kind="swivel", trigger="withEffect", delay_ms=350, dur_ms=4800),
        ]
        return SlidePackage(
            layout_idx=1,
            shapes_xml=shapes,
            show_master_sp=False,
            audio_file="title-intro.mp3",
            audio_spid=20,
            images=[("rIdWheel", "sunburst-wheel.png"), ("rIdImg1", "emblem.png")],
            animations=anims,
            notes=notes,
        )
    # Closing / Standby Show Logo: gentle ambient spin + smooth logo entrance (no extra fanfare clutter)
    anims = [
        AnimStep(spid=9, kind="spin", trigger="withEffect", delay_ms=0, dur_ms=16000, rot_by=21600000, repeat_indefinite=True),
        AnimStep(spid=10, kind="swivel", trigger="withEffect", delay_ms=150, dur_ms=2800),
        AnimStep(spid=11, kind="swivel", trigger="withEffect", delay_ms=150, dur_ms=2800),
    ]
    return SlidePackage(
        layout_idx=1,
        shapes_xml=shapes,
        show_master_sp=False,
        images=[("rIdWheel", "sunburst-wheel.png"), ("rIdImg1", "emblem.png")],
        animations=anims,
        notes=notes,
    )


def _game_intro_slide(game_num: int, title: str, notes: str) -> SlidePackage:
    big_pt = 54 if len(title) <= 16 else 46
    small_pt = 42 if len(title) <= 16 else 36
    shapes = (
        _pic_xml(9, "Fächer-Rad (Animation)", "rIdWheel", WHEEL_X, WHEEL_Y, WHEEL_SIZE, WHEEL_SIZE, lock_pos=True)
        + _pic_xml(10, "Emblem", "rIdImg1", EMBLEM_X, EMBLEM_Y, EMBLEM_CX, EMBLEM_CY)
        + _shape_xml(
            11, f"Titel Spiel {game_num}", BADGE_X, BADGE_Y, BADGE_CX, BADGE_CY,
            ph_type="ctrTitle",
            paras=[
                ParaSpec(_small_caps_runs(f"Game {game_num}", 42, 34), line_spacing_pct=96000),
                ParaSpec(_small_caps_runs(title, big_pt, small_pt), line_spacing_pct=100000, space_before_pt=8),
            ],
        )
    )
    anims = [
        AnimStep(spid=20, kind="audio", trigger="withEffect", delay_ms=0),
        AnimStep(spid=9, kind="spin", trigger="withEffect", delay_ms=0, dur_ms=5800, rot_by=18000000, accel=10000, decel=45000),
        AnimStep(spid=10, kind="swivel", trigger="withEffect", delay_ms=250, dur_ms=4600),
        AnimStep(spid=11, kind="swivel", trigger="withEffect", delay_ms=250, dur_ms=4600),
    ]
    return SlidePackage(
        layout_idx=2,
        shapes_xml=shapes,
        show_master_sp=False,
        audio_file="game-bumper.mp3",
        audio_spid=20,
        images=[("rIdWheel", "sunburst-wheel.png"), ("rIdImg1", "emblem.png")],
        animations=anims,
        notes=notes,
    )


def _rules_slide(badge: str, audience_badge: str, title: str, bullets: list[str], notes: str = "") -> SlidePackage:
    shapes = (
        _shape_xml(
            10, "Kategorie-Badge", SAFE_X, 460000, 2400000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="FFC400",
            ph_type="body", ph_idx=10,
            paras=[ParaSpec([RunSpec(badge.upper(), 14, True, "141820", "Segoe UI", spacing_pct=120)])],
        )
        + _shape_xml(
            11, "Publikum-Badge", SAFE_X + 2580000, 460000, SAFE_CX - 2580000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="232A38", fill_alpha=92000, line_rgb="FFC400", line_pt=1.5,
            ph_type="body", ph_idx=11,
            paras=[ParaSpec([RunSpec(audience_badge.upper(), 14, True, "FFC400", "Segoe UI", spacing_pct=100)])],
        )
        + _shape_xml(
            12, "Überschrift", SAFE_X, 1100000, SAFE_CX, 760000,
            ph_type="title",
            paras=[ParaSpec([RunSpec(title, 36, True, "FFFFFF", "Segoe UI")], align="l")],
        )
        + _shape_xml(
            13, "Regeln", SAFE_X + 260000, 2240000, SAFE_CX - 420000, 3840000,
            ph_type="body", ph_idx=1, v_anchor="t",
            paras=[
                ParaSpec([RunSpec(b, 22, False, "F1F5F9", "Segoe UI")], align="l", line_spacing_pct=122000, space_after_pt=18, bullet="▸")
                for b in bullets
            ],
        )
    )
    return SlidePackage(layout_idx=3, shapes_xml=shapes, notes=notes)


def _question_slide(category: str, counter: str, question: str, notes: str = "") -> SlidePackage:
    font_size = 44 if len(question) <= 34 else (38 if len(question) <= 56 else 32)
    shapes = (
        _shape_xml(
            10, "Kategorie", SAFE_X, 460000, 5600000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="232A38", fill_alpha=92000, line_rgb="475569", line_pt=1.0,
            ph_type="body", ph_idx=10,
            paras=[ParaSpec([RunSpec(category.upper(), 14, True, "E2E8F0", "Segoe UI", spacing_pct=110)], align="l")],
            margins=(180000, 140000, 40000, 40000),
        )
        + _shape_xml(
            11, "Zähler", SAFE_X + 5800000, 460000, SAFE_CX - 5800000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="FFC400",
            ph_type="body", ph_idx=11,
            paras=[ParaSpec([RunSpec(counter.upper(), 15, True, "141820", "Segoe UI", spacing_pct=110)])],
        )
        + _shape_xml(
            12, "Frage", SAFE_X + 300000, 1520000, SAFE_CX - 600000, 4440000,
            ph_type="title",
            paras=[ParaSpec([RunSpec(question, font_size, True, "FFFFFF", "Segoe UI")], line_spacing_pct=118000)],
        )
    )
    return SlidePackage(layout_idx=4, shapes_xml=shapes, notes=notes)


def _photo_quiz_slide(category: str, counter: str, prompt_hint: str, answer: str, notes: str = "") -> SlidePackage:
    shapes = (
        _shape_xml(
            10, "Kategorie", SAFE_X, 440000, 5600000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="232A38", fill_alpha=92000, line_rgb="475569", line_pt=1.0,
            ph_type="body", ph_idx=10,
            paras=[ParaSpec([RunSpec(category.upper(), 14, True, "E2E8F0", "Segoe UI", spacing_pct=110)], align="l")],
            margins=(180000, 140000, 40000, 40000),
        )
        + _shape_xml(
            11, "Foto-Zähler", SAFE_X + 5800000, 440000, SAFE_CX - 5800000, 460000,
            geom="roundRect", round_adj=45000, fill_rgb="FFC400",
            ph_type="body", ph_idx=11,
            paras=[ParaSpec([RunSpec(counter.upper(), 15, True, "141820", "Segoe UI", spacing_pct=110)])],
        )
        + _shape_xml(
            12, "Foto-Platzhalter", SAFE_X + 120000, 1260000, SAFE_CX - 240000, 3840000,
            fill_rgb="1E2534", line_rgb="475569", line_pt=1.0,
            ph_type="pic", ph_idx=2,
            paras=[
                ParaSpec([RunSpec("Insert Photo / Collage Here", 24, True, "FFC400", "Segoe UI")], space_after_pt=8),
                ParaSpec([RunSpec(prompt_hint, 17, False, "CBD5E1", "Segoe UI")]),
            ],
        )
        + _shape_xml(
            13, "Foto-Auflösung", SAFE_X, 5440000, SAFE_CX, 860000,
            geom="roundRect", round_adj=18000, fill_rgb="15803D", fill_alpha=96000, line_rgb="4ADE80", line_pt=2.0, shadow=True,
            ph_type="body", ph_idx=1,
            paras=[ParaSpec([RunSpec(answer, 24, True, "FFFFFF", "Segoe UI")])],
        )
    )
    anims = [AnimStep(spid=13, kind="zoom_fade", trigger="clickEffect", delay_ms=0, dur_ms=340, scale_from=88000)]
    return SlidePackage(layout_idx=6, shapes_xml=shapes, animations=anims, notes=notes)


def _pause_slide(notes: str = "") -> SlidePackage:
    shapes = (
        _pic_xml(9, "Fächer-Rad (Endlos-Animation)", "rIdWheel", WHEEL_X, WHEEL_Y, WHEEL_SIZE, WHEEL_SIZE, lock_pos=True)
        + _pic_xml(10, "Emblem", "rIdImg1", EMBLEM_X, EMBLEM_Y, EMBLEM_CX, EMBLEM_CY)
        + _shape_xml(
            11, "Pause-Titel", BADGE_X, BADGE_Y, BADGE_CX, BADGE_CY,
            ph_type="ctrTitle",
            paras=[ParaSpec(_small_caps_runs("Break", 82, 66), line_spacing_pct=96000)],
        )
    )
    anims = [
        AnimStep(spid=9, kind="spin", trigger="withEffect", delay_ms=0, dur_ms=16000, rot_by=21600000, repeat_indefinite=True),
        AnimStep(spid=10, kind="swivel", trigger="withEffect", delay_ms=150, dur_ms=2600),
        AnimStep(spid=11, kind="swivel", trigger="withEffect", delay_ms=150, dur_ms=2600),
    ]
    return SlidePackage(
        layout_idx=7,
        shapes_xml=shapes,
        show_master_sp=False,
        images=[("rIdWheel", "sunburst-wheel.png"), ("rIdImg1", "emblem.png")],
        animations=anims,
        notes=notes,
    )


def _build_deck_slides() -> list[SlidePackage]:
    slides: list[SlidePackage] = []

    # 1. Show Intro
    slides.append(
        _show_logo_slide(
            with_intro_audio=True,
            notes=(
                "SHOW INTRO:\n"
                "• The sunburst background and 'BEAT THE NewlyWeds' logo animate automatically with the intro music.\n"
                "• All in-game slides keep the lower left and right corners clear for OBS team cards & scoreboards.\n"
                "• Use 'Home -> New Slide' to add extra slides from 7 matching master layouts."
            ),
        )
    )

    # 2. Show Overview / Rules
    slides.append(
        _rules_slide(
            "SHOW RULES",
            "NEWLYWEDS VS. AUDIENCE",
            "How the Show Works",
            [
                "The Newlyweds face off against the Audience across 5 games – fresh volunteers from the guests step up for every new game.",
                "Points increase with every game: Game 1 is worth 1 point, Game 2 is worth 2 points … all the way up to 5 points in the finale.",
                "Whoever collects the most points overall wins 'Beat the Newlyweds'!",
            ],
            notes="Short welcome from the host. Keep OBS on full-screen 'Monitor / PPT' here.",
        )
    )

    # ---------------- GAME 1: Spot the Group (1 Point) ----------------
    slides.append(
        _game_intro_slide(
            1,
            "Spot the Group",
            notes="OBS tip: Switch to the 'Quiz' scene after the bumper and optionally play 'Music Focus' softly.",
        )
    )
    slides.append(
        _rules_slide(
            "GAME 1 · 1 POINT",
            "AUDIENCE: 2–5 GUESTS + ALL",
            "Spot the Group",
            [
                "Every guest in the room who matches the description on the screen stands up silently.",
                "The Newlyweds and 2–5 guests from the audience stand with their backs to the screen and guess what the standing guests have in common.",
                "The first team to name the exact group wins the round!",
            ],
            notes="Make sure the guessing teams cannot see the screen or reflections. You can hide rules slides if the host prefers to explain freely.",
        )
    )
    s1_cards = [
        "Everyone who traveled from [CITY]",
        "Everyone under the age of 30",
        "All bridal party members & best friends",
        "Everyone who traveled more than 100 miles to be here",
    ]
    for i, card in enumerate(s1_cards, 1):
        slides.append(
            _question_slide(
                "Game 1 · Spot the Group",
                f"Round {i}",
                card,
                notes="Press Ctrl+D to duplicate this slide and add as many custom rounds for your wedding crowd as you like.",
            )
        )

    # ---------------- GAME 2: Photo Quiz (2 Points) ----------------
    slides.append(
        _game_intro_slide(
            2,
            "Photo Quiz",
            notes="OBS tip: Keep the 'Quiz' scene active – the photo card leaves both bottom corners clear for team scores.",
        )
    )
    slides.append(
        _rules_slide(
            "GAME 2 · 2 POINTS",
            "AUDIENCE: 2–5 GUESTS",
            "Photo Quiz",
            [
                "A photo or collage from the couple's shared memories appears on screen.",
                "Team Newlyweds and Team Audience take turns (or buzz in) to guess which year the photo was taken.",
                "The first team to call the right year wins the round!",
            ],
            notes="Stick to one consistent rule (always guess the year, or always guess the location). Use only approved photos!",
        )
    )
    photo_cards = [
        ("Place your photo / collage via 'Insert -> Pictures' (then delete this placeholder box)", "Answer: [Target Year]"),
        ("Place your photo / collage via 'Insert -> Pictures' (then delete this placeholder box)", "Answer: [Target Year]"),
    ]
    for i, (hint, ans) in enumerate(photo_cards, 1):
        slides.append(
            _photo_quiz_slide(
                "Game 2 · Photo Quiz",
                f"Photo {i}",
                hint,
                ans,
                notes="EDITING: Insert your photo via Insert -> Pictures, delete the dashed placeholder, and type the answer below. LIVE: The photo shows immediately; the next click reveals the green answer banner.",
            )
        )

    # ---------------- GAME 3: Gummy Bear Catch (3 Points) ----------------
    slides.append(
        _game_intro_slide(
            3,
            "Gummy Bear Catch",
            notes="Example skill & action game (find many more in docs/GAMES-AND-IDEAS.md). OBS tip: Play 'Music Action'!",
        )
    )
    slides.append(
        _rules_slide(
            "GAME 3 · 3 POINTS",
            "AUDIENCE: 2 GUESTS",
            "Gummy Bear Catch",
            [
                "Teammates face each other behind two tape lines on the floor.",
                "One partner tosses gummy bears while the other tries to catch them in their mouth.",
                "Played over multiple rounds: the team with the most catches takes the 3 points!",
            ],
            notes="Line spacing (approx. 3–6 ft / 1–2 m) and round structure are documented in docs/GAMES-AND-IDEAS.md. Swap freely with any custom hobby or party game!",
        )
    )

    # ---------------- INTERMISSION ----------------
    slides.append(
        _pause_slide(
            notes="OBS tip: Switch to 'Scoreboard' during the break or play 'Music Show & Break' softly."
        )
    )

    # ---------------- GAME 4: Crowd Sense (4 Points) ----------------
    slides.append(
        _game_intro_slide(
            4,
            "Crowd Sense",
            notes="OBS tip: Switch to 'Quiz' scene.",
        )
    )
    slides.append(
        _rules_slide(
            "GAME 4 · 4 POINTS",
            "AUDIENCE: 10 GUESTS + GUESSING TEAM (3–5)",
            "Crowd Sense",
            [
                "10 guests from the audience step up front, and a statement appears on screen.",
                "Team Newlyweds and the guessing team (3–5 guests) secretly lock in how many of the 10 guests match the statement.",
                "All matching guests raise their hands or step forward – guesses are revealed only afterward. Closest guess scores!",
            ],
            notes="Use playing cards (0–10) or mini whiteboards for hidden guesses and reveal ONLY after the 10 guests respond so nobody can sway the count.",
        )
    )
    s4_statements = [
        "I sat on the left side during the ceremony",
        "I play (or used to play) a musical instrument",
        "I have already attended another wedding this year",
        "I have or have had a pet",
    ]
    for i, stmt in enumerate(s4_statements, 1):
        slides.append(
            _question_slide(
                "Game 4 · Crowd Sense",
                f"Statement {i}",
                stmt,
                notes="Lock in both secret guesses first, count the matching guests up front, then reveal the guesses!",
            )
        )

    # ---------------- GAME 5: Couple Trivia (5 Points) ----------------
    slides.append(
        _game_intro_slide(
            5,
            "Couple Trivia",
            notes="Final game worth 5 points – this one often decides the entire show!",
        )
    )
    slides.append(
        _rules_slide(
            "GAME 5 · 5 POINTS",
            "AUDIENCE: 1 COUPLE",
            "Couple Trivia",
            [
                "The Newlyweds compete against another real couple from the audience (ideally married for many years).",
                "All four sit back-to-back with two colored cards each (e.g., Blue = Him, Red = Her).",
                "On '3 – 2 – 1', everyone raises one card: each couple scores a point whenever both partners match!",
            ],
            notes="For same-sex couples, simply use two neutral colors (one per partner), 'Left / Right', or name cards. OBS tip: Trigger Correct/Wrong sounds after each reveal.",
        )
    )
    s5_questions = [
        "Who prefers sleeping in on weekends?",
        "Who cooks more often?",
        "Who is the bigger sore loser?",
        "Who catches the spider and takes it outside?",
    ]
    for i, q in enumerate(s5_questions, 1):
        slides.append(
            _question_slide(
                "Game 5 · Couple Trivia",
                f"Question {i}",
                q,
                notes="Read aloud, count 3-2-1, both couples raise cards simultaneously, then award points in OBS.",
            )
        )

    # ---------------- CLOSING SLIDE: Standard Show Logo ----------------
    slides.append(
        _show_logo_slide(
            with_intro_audio=False,
            notes="CLOSING LOGO: Clean finish after the final game. Switch OBS to 'Scoreboard' for the grand final score!",
        )
    )

    return slides


# ---------------------------------------------------------------------------
# Package Boilerplate (NotesMaster, Presentation, ContentTypes, Props)
# ---------------------------------------------------------------------------


def _notes_master_xml() -> bytes:
    return _xml_header(
        f'<p:notesMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}">'
        f'<p:cSld>'
        f'<p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
        f'<p:spTree>'
        f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Folienbildplatzhalter"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="685800" y="1143000"/><a:ext cx="5486400" cy="3086100"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'
        f'<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notizenplatzhalter"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="685800" y="4400550"/><a:ext cx="5486400" cy="3600450"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'
        f'</p:spTree>'
        f'</p:cSld>'
        f'<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        f'<p:notesStyle>'
        f'<a:lvl1pPr marL="0" algn="l"><a:defRPr sz="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/></a:defRPr></a:lvl1pPr>'
        f'</p:notesStyle>'
        f'</p:notesMaster>'
    )


def _presentation_xml(slide_count: int) -> bytes:
    sld_ids = "".join(
        f'<p:sldId id="{256 + i}" r:id="rId{i + 6}"/>' for i in range(slide_count)
    )
    return _xml_header(
        f'<p:presentation xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" saveSubsetFonts="1">'
        f'<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        f'<p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst>'
        f'<p:sldIdLst>{sld_ids}</p:sldIdLst>'
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>'
        f'<p:notesSz cx="6858000" cy="9144000"/>'
        f'</p:presentation>'
    )


def _content_types_xml(layout_count: int, slide_count: int) -> bytes:
    overrides = [
        ("/ppt/presentation.xml", "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"),
        ("/ppt/slideMasters/slideMaster1.xml", "application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"),
        ("/ppt/notesMasters/notesMaster1.xml", "application/vnd.openxmlformats-officedocument.presentationml.notesMaster+xml"),
        ("/ppt/theme/theme1.xml", "application/vnd.openxmlformats-officedocument.theme+xml"),
        ("/ppt/theme/theme2.xml", "application/vnd.openxmlformats-officedocument.theme+xml"),
        ("/ppt/presProps.xml", "application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"),
        ("/ppt/viewProps.xml", "application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"),
        ("/ppt/tableStyles.xml", "application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"),
        ("/docProps/core.xml", "application/vnd.openxmlformats-package.core-properties+xml"),
        ("/docProps/app.xml", "application/vnd.openxmlformats-officedocument.extended-properties+xml"),
    ]
    for i in range(1, layout_count + 1):
        overrides.append((f"/ppt/slideLayouts/slideLayout{i}.xml", "application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"))
    for i in range(1, slide_count + 1):
        overrides.append((f"/ppt/slides/slide{i}.xml", "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"))
        overrides.append((f"/ppt/notesSlides/notesSlide{i}.xml", "application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"))

    ov_xml = "".join(f'<Override PartName="{p}" ContentType="{ct}"/>' for p, ct in overrides)
    return _xml_header(
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Default Extension="mp3" ContentType="audio/mpeg"/>'
        f'{ov_xml}'
        '</Types>'
    )


def main() -> None:
    layouts = _build_layouts()
    slides = _build_deck_slides()

    media_files = {
        "bg-sunburst.png": IMAGES_DIR / "bg-sunburst.png",
        "bg-stage.png": IMAGES_DIR / "bg-stage.png",
        "sunburst-wheel.png": IMAGES_DIR / "sunburst-wheel.png",
        "emblem.png": IMAGES_DIR / "emblem.png",
        "speaker.png": IMAGES_DIR / "speaker.png",
        "title-intro.mp3": AUDIO_DIR / "title-intro.mp3",
        "game-bumper.mp3": AUDIO_DIR / "game-bumper.mp3",
    }
    for name, path in media_files.items():
        if not path.exists():
            raise FileNotFoundError(f"Required media asset missing: {path}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUTPUT.with_suffix(".pptx.tmp")

    with ZipFile(tmp, "w", ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _content_types_xml(len(layouts), len(slides)))
        zf.writestr(
            "_rels/.rels",
            _rels_xml([
                ("rId1", RT_OFFICE_DOC, "ppt/presentation.xml"),
                ("rId2", RT_CORE_PROPS, "docProps/core.xml"),
                ("rId3", RT_EXT_PROPS, "docProps/app.xml"),
            ]),
        )
        zf.writestr(
            "docProps/core.xml",
            _xml_header(
                '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                'xmlns:dc="http://purl.org/dc/elements/1.1/">'
                '<dc:title>Beat the Newlyweds – Wedding Game Show Template</dc:title>'
                '<dc:creator>Beat the Newlyweds Open-Source Template</dc:creator>'
                '<dc:subject>DIY Wedding Game Show Template for PowerPoint and OBS Studio</dc:subject>'
                '</cp:coreProperties>'
            ),
        )
        zf.writestr(
            "docProps/app.xml",
            _xml_header(
                '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                '<Application>Schlag das Brautpaar Template Builder</Application>'
                f'<Slides>{len(slides)}</Slides>'
                '</Properties>'
            ),
        )

        zf.writestr("ppt/presentation.xml", _presentation_xml(len(slides)))
        pres_rels = [
            ("rId1", RT_SLIDE_MASTER, "slideMasters/slideMaster1.xml"),
            ("rId2", RT_NOTES_MASTER, "notesMasters/notesMaster1.xml"),
            ("rId3", RT_PRES_PROPS, "presProps.xml"),
            ("rId4", RT_VIEW_PROPS, "viewProps.xml"),
            ("rId5", RT_TABLE_STYLES, "tableStyles.xml"),
        ] + [(f"rId{i + 6}", RT_SLIDE, f"slides/slide{i + 1}.xml") for i in range(len(slides))]
        zf.writestr("ppt/_rels/presentation.xml.rels", _rels_xml(pres_rels))

        zf.writestr("ppt/presProps.xml", _xml_header(f'<p:presentationPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"/>'))
        zf.writestr("ppt/viewProps.xml", _xml_header(f'<p:viewPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"/>'))
        zf.writestr("ppt/tableStyles.xml", _xml_header(f'<a:tblStyleLst xmlns:a="{NS_A}" def="{{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}}"/>'))
        zf.writestr("ppt/theme/theme1.xml", _theme_xml())
        zf.writestr("ppt/theme/theme2.xml", _theme_xml())

        zf.writestr("ppt/slideMasters/slideMaster1.xml", _slide_master_xml(len(layouts)))
        master_rels = [("rId1", RT_THEME, "../theme/theme1.xml")] + [
            (f"rId{i + 2}", RT_SLIDE_LAYOUT, f"../slideLayouts/slideLayout{i + 1}.xml")
            for i in range(len(layouts))
        ]
        zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", _rels_xml(master_rels))

        zf.writestr("ppt/notesMasters/notesMaster1.xml", _notes_master_xml())
        zf.writestr("ppt/notesMasters/_rels/notesMaster1.xml.rels", _rels_xml([("rId1", RT_THEME, "../theme/theme2.xml")]))

        for idx, (_name, lxml, lrels) in enumerate(layouts, 1):
            zf.writestr(f"ppt/slideLayouts/slideLayout{idx}.xml", lxml)
            zf.writestr(f"ppt/slideLayouts/_rels/slideLayout{idx}.xml.rels", lrels)

        for idx, pkg in enumerate(slides, 1):
            sxml, srels, nxml, nrels = _render_slide(idx, pkg)
            zf.writestr(f"ppt/slides/slide{idx}.xml", sxml)
            zf.writestr(f"ppt/slides/_rels/slide{idx}.xml.rels", srels)
            zf.writestr(f"ppt/notesSlides/notesSlide{idx}.xml", nxml)
            zf.writestr(f"ppt/notesSlides/_rels/notesSlide{idx}.xml.rels", nrels)

        for name, path in media_files.items():
            zf.writestr(f"ppt/media/{name}", path.read_bytes())

    tmp.replace(OUTPUT)
    print(f"Built {OUTPUT.relative_to(ROOT)} ({len(layouts)} custom layouts, {len(slides)} slides, {OUTPUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
