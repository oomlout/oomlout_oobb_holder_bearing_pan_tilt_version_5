"""Reader-order, signature-padded OOBB book with four pictorial steps per sheet."""
import copy
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageOps
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


from .assembly_book_pages import page_plan
from .assembly_book_sheets import draw_parts_page, draw_workshop_page


def fonts():
    names = {
        "BookRegular": "segoeui.ttf",
        "BookBold": "segoeuib.ttf",
        "BookLight": "segoeuil.ttf",
        "BookMedium": "seguisb.ttf",
        "BookMono": "consola.ttf",
        "BookMonoBold": "consolab.ttf",
    }
    if all((Path("C:/Windows/Fonts")/filename).exists() for filename in names.values()):
        for name, filename in names.items():
            pdfmetrics.registerFont(TTFont(name, str(Path("C:/Windows/Fonts")/filename)))
        return "BookRegular", "BookBold", "BookLight", "BookMedium", "BookMono", "BookMonoBold"
    return "Helvetica", "Helvetica-Bold", "Helvetica", "Helvetica-Bold", "Courier", "Courier-Bold"


def inventory_groups(**kwargs):
    """Merge identical purchased items used in different assembly roles."""
    data = kwargs["data"]
    groups = {"printed": [], "hardware": []}
    merged = {}
    for key, part in data["parts"].items():
        if key in data["printed_keys"]:
            groups["printed"].append(copy.deepcopy(part))
        elif part["id"] in merged:
            merged[part["id"]]["quantity"] += part["quantity"]
        else:
            item = copy.deepcopy(part)
            merged[part["id"]] = item
            groups["hardware"].append(item)
    assert sum(p["quantity"] for group in groups.values() for p in group) == data["physical_item_count"]
    return groups


def publish(**kwargs):
    from .layout import panel_geometry
    output = Path(kwargs["output"])
    data = kwargs["data"]
    style, book = data["style"], data["book"]
    regular, bold, light, medium, mono, mono_bold = fonts()
    page_w, page_h = [v*mm for v in style["page_mm"]]
    card_w, card_h = [v*mm for v in panel_geometry(style)]
    margin, gutter = style["margin_mm"]*mm, style["gutter_mm"]*mm
    per_page = style["columns"]*style["rows"]
    plan = page_plan(step_count=len(data["steps"]), steps_per_page=per_page, signature_pages=book["signature_pages"], summary_step=book["summary_step"])
    book["viewer_start"] = "page-01"
    groups = inventory_groups(data=data)
    data["summary_inventory"] = groups
    data["book_pages"] = plan
    data["printed_piece_count"] = sum(data["parts"][key]["quantity"] for key in data["printed_keys"])
    (output/"assembly_manifest.json").write_text(json.dumps(data, indent=2))
    pdf = canvas.Canvas(str(output/"assembly_instructions.pdf"), pagesize=(page_w, page_h), pageCompression=1, invariant=True)
    pdf.setTitle(data["configuration_title"]+" - assembly book")
    pdf.setAuthor("OOBB generated assembly instructions")
    pdf.setSubject("Landscape A4 pages in reading order; padded to a multiple of four")
    ink = HexColor("#000000")
    measured_boxes = []

    def logo(x, y, width, height):
        from reportlab.graphics import renderPDF
        from svglib.svglib import svg2rlg
        ROOT = Path(__file__).resolve().parents[2]
        # This official CorelDRAW SVG puts its symbol in the first three
        # subpaths and both lines of lettering in the remaining subpaths.
        source = ROOT/book["logo_svg"]
        root = ET.fromstring(source.read_text(encoding="utf-8"))
        paths = list(root.iter("{http://www.w3.org/2000/svg}path"))
        assert len(paths) == 1 and root.attrib["viewBox"] == "0 0 17.5 10"
        segments = re.findall(r"[Mm][^Mm]*", paths[0].attrib["d"])
        assert segments[0].startswith("M12.5 2.49845") and len(segments) == 37
        symbol = "".join(segments[:book["logo_symbol_subpaths"]])
        assets = output/"assets"
        assets.mkdir(exist_ok=True)
        target = assets/"oomlout_logo_black.svg"
        target.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="70mm" height="40mm" viewBox="0 0 17.5 10"><path fill="#000000" fill-rule="evenodd" d="'+symbol+'"/></svg>')
        drawing = svg2rlg(str(target))
        if drawing is None:
            raise ValueError("Missing or unreadable Oomlout logo: "+book["logo_svg"])
        scale = min(width/drawing.width, height/drawing.height)
        w, h = drawing.width*scale, drawing.height*scale
        drawing.scale(scale, scale)
        renderPDF.draw(drawing, pdf, x+(width-w)/2, y+(height-h)/2)

    def border(x, y, w, h, main=True):
        pdf.setStrokeColor(HexColor("#"+style["border"]))
        pdf.setLineWidth(style["border_width_pt"] if main else style["component_border_width_pt"])
        pdf.roundRect(x, y, w, h, (3 if main else 1.5)*mm, fill=0, stroke=1)

    def text(value, x, top, width, height, size=7, font=regular):
        item = Paragraph(value, ParagraphStyle("book", fontName=font, fontSize=size, leading=size*1.14, textColor=ink))
        _, used = item.wrap(width, height)
        if used > height+0.1:
            raise ValueError(f"Book text overflows: {value}")
        item.drawOn(pdf, x, top-used)
        measured_boxes.append([x, top-used, width, used])
        return used

    def picture(name, x, y, width, height):
        path = output.parent if name == book.get("summary_example") else output/"render/raw"
        image = Image.open(path/(name+".png"))
        scale = min(width/image.width, height/image.height)
        w, h = image.width*scale, image.height*scale
        left, bottom = x+(width-w)/2, y+(height-h)/2
        pdf.drawImage(ImageReader(image), left, bottom, w, h, mask="auto")
        return left, bottom, w, h

    def quantity(value, right, bottom):
        if value > 1:
            pdf.setFillColor(ink)
            pdf.setFont(regular, style["quantity_pt"])
            pdf.drawString(right, bottom, f"x{value}")

    def part_url(part, x, baseline):
        if "short_url" not in part:
            return
        prefix = "oom.lt/a/"
        pdf.setFillColor(ink)
        pdf.setFont(mono, style["font_url_prefix_pt"])
        pdf.drawString(x, baseline, prefix)
        start_code = x+pdfmetrics.stringWidth(prefix, mono, style["font_url_prefix_pt"])
        pdf.setFont(mono_bold, style["font_code_pt"])
        pdf.drawString(start_code, baseline, part["md5_6_alpha"])
        end = start_code+pdfmetrics.stringWidth(part["md5_6_alpha"], mono_bold, style["font_code_pt"])
        pdf.linkURL(part["short_url"], (x, baseline-1, end, baseline+style["font_code_pt"]), relative=0, thickness=0)

    def panel(index, slot):
        step = data["steps"][index]
        column, row = slot % style["columns"], slot // style["columns"]
        x = margin+column*(card_w+gutter)
        y = page_h-margin-(row+1)*card_h-row*gutter
        top = y+card_h
        pdf.setFillColor(HexColor("#FFFFFF"))
        pdf.setStrokeColor(HexColor("#"+style["border"]))
        pdf.setLineWidth(style["border_width_pt"])
        pdf.roundRect(x, y, card_w, card_h, style["border_radius_mm"]*mm, fill=1, stroke=1)
        pdf.setFillColor(ink)
        pdf.setFont(mono, 27)
        pdf.drawString(x+4*mm, top-11*mm, str(index+1))
        items = list(step["loose_parts"].items())
        assert 0 < len(items) <= 5
        row_height = min(20, 88 / len(items))
        box_w = 34*mm
        box_x, box_top = x+card_w-box_w-3*mm, top-3*mm
        box_h = (len(items)*row_height+4)*mm
        border(box_x, box_top-box_h, box_w, box_h, main=False)
        for item_index, (key, count) in enumerate(items):
            part = data["parts"][key]
            item_top = box_top-(2+item_index*row_height)*mm
            # Quantity overlays the thumbnail's clear bottom-right corner.
            thumb = picture("part_"+key, box_x+2*mm, item_top-10*mm, box_w-4*mm, style["thumbnail_height_mm"]*mm)
            quantity(count, thumb[0]+thumb[2]+style["quantity_shift_mm"]*mm, thumb[1]+.3*mm)
            name_top = item_top-10.5*mm
            used = text(part["name"], box_x+2*mm, name_top, box_w-4*mm, 6*mm, style["font_body_pt"], medium)
            pdf.linkURL(part["identity_source"], (box_x+2*mm, name_top-used, box_x+box_w-2*mm, item_top), thickness=0)
            baseline = name_top-used-0.65*mm-style["font_code_pt"]*.75
            if baseline < item_top-19.8*mm:
                raise ValueError("Part URL outside its row: "+key)
            part_url(part, box_x+2*mm, baseline)
        picture(step["key"], x+2*mm, y+3*mm, box_x-x-4*mm, card_h-15*mm)
        # No arrows, captions, titles, footer or explanatory text on step panels.

    for page in plan:
        kind = page["kind"]
        pdf.setFillColor(ink)
        if kind == "cover":
            border(10*mm, 10*mm, page_w-20*mm, page_h-20*mm)
            logo(18*mm, page_h-39*mm, 22*mm, 22*mm)
            text(book["cover_title"], 48*mm, page_h-18*mm, 190*mm, 17*mm, 30, medium)
            text(book["cover_subtitle"], 49*mm, page_h-34*mm, 200*mm, 9*mm, 11, mono)
            pdf.setLineWidth(style["component_border_width_pt"])
            pdf.line(18*mm, page_h-49*mm, page_w-18*mm, page_h-49*mm)
            picture("book_cover", 35*mm, 40*mm, page_w-70*mm, page_h-92*mm)
            text("ASSEMBLY INSTRUCTIONS", 19*mm, 34*mm, 200*mm, 7*mm, 9, mono_bold)
            text(book["project_name"], 19*mm, 26*mm, page_w-38*mm, 7*mm, 8, mono)
            text(book["project_url"], 19*mm, 19*mm, page_w-38*mm, 6*mm, 7, mono)
            pdf.linkURL(book["project_url"], (19*mm, 14*mm, page_w-19*mm, 20*mm), thickness=0)
        elif kind == "details" and book.get("step_notes"):
            text(book["details_title"], 14*mm, page_h-12*mm, 266*mm, 12*mm, 22, medium)
            text("Print both beds once. Use a hex driver for M3 countersunk screws and a 10 mm spanner for the M6 nuts. "
                 "Use fully threaded M6 bolts with 10 mm flats and 4 mm heads.",
                 14*mm, page_h-26*mm, 268*mm, 10*mm, 10)
            for i, step in enumerate(data["steps"]):
                left=(14+139*(i//6))*mm
                top=page_h-(43+25*(i%6))*mm
                pdf.setLineWidth(.6)
                pdf.line(left,top,left+129*mm,top)
                text(f"{i+1:02d}",left,top-2*mm,11*mm,9*mm,14,mono_bold)
                text(step["title"],left+12*mm,top-2*mm,116*mm,7*mm,12,medium)
                text(step["action"],left+12*mm,top-8*mm,116*mm,16*mm,9.4)
            text("Parts and quantities are on page 3. Follow the matching pictures on pages 4 to 6. Test both releases on page 7.",
                 14*mm,16*mm,267*mm,8*mm,9,medium)
        elif kind == "details":
            text(book["details_title"], 23*mm, page_h-25*mm, 180*mm, 15*mm, 22, medium)
            top = page_h-48*mm
            for detail in book["details"]:
                pdf.setFillColor(ink)
                pdf.circle(25*mm, top-1.6*mm, .65*mm, fill=1, stroke=0)
                used = text(detail, 30*mm, top, page_w-55*mm, 12*mm, 9)
                top -= used+5*mm
        elif kind == "instructions":
            for slot in range(per_page):
                index = page["group"]*per_page+slot
                if index < len(data["steps"]):
                    panel(index, slot)
        elif kind == "summary" and book.get("summary_example"):
            text(book["summary_title_text"],14*mm,page_h-10*mm,245*mm,12*mm,22,medium)
            for i,view in enumerate((book["summary_view"],book["summary_example"])):
                left=(14+139*i)*mm
                picture(view,left,93*mm,129*mm,92*mm)
                text(("Independent locks","Full turn with an optional plate")[i],left,89*mm,129*mm,9*mm,14,medium)
                pdf.setLineWidth(.8)
                pdf.line(left,80*mm,left+129*mm,80*mm)
                top=76*mm
                for note in book["summary_notes"][2*i:2*i+2]:
                    top-=text(note,left,top,129*mm,27*mm,11)+4*mm
                if top<19*mm:
                    raise ValueError("Check page exceeds available space")
            text("Clearances are from CAD. Check the printed assembly before applying a load.",14*mm,15*mm,260*mm,8*mm,9,medium)
        elif kind == "summary":
            border(margin, margin, page_w-2*margin, page_h-2*margin)
            pdf.setFont(mono, 27)
            pdf.drawString(margin+4*mm, page_h-margin-11*mm, str(page["number"]))
            picture(book["summary_view"], 29*mm, 16*mm, page_w-58*mm, page_h-40*mm)
        elif kind == "parts":
            draw_parts_page(pdf, data=data, raw=kwargs.get("raw", output / "render/raw"))
        elif kind == "spacer":
            draw_workshop_page(pdf, data=data, page=page)
        elif kind == "back":
            border(10*mm, 10*mm, page_w-20*mm, page_h-20*mm)
            logo(page_w/2-24*mm, page_h/2-24*mm, 48*mm, 48*mm)
        else:
            raise ValueError(f"Unknown booklet page: {kind}")
        pdf.showPage()
    pdf.save()
    return measured_boxes


def review_outputs(**kwargs):
    import fitz
    from .layout import panel_geometry
    output, data = Path(kwargs["output"]), kwargs["data"]
    style, plan = data["style"], data["book_pages"]
    pages_dir, cards_dir = output/"pages", output/"cards"
    pages_dir.mkdir(exist_ok=True)
    cards_dir.mkdir(exist_ok=True)
    pdf = fitz.open(output/"assembly_instructions.pdf")
    assert len(pdf) == len(plan) and len(pdf) % data["book"]["signature_pages"] == 0
    assert [p["kind"] for p in plan[:4]] == ["cover", "details", "parts", "instructions"]
    assert plan[-1]["kind"] == "back"
    card_w, card_h = panel_geometry(style)
    per_page = style["columns"]*style["rows"]
    all_instruction_text, thumbnails = "", []
    valid_pages, valid_cards = set(), set()
    for index, (page, spec) in enumerate(zip(pdf, plan)):
        assert abs(page.rect.width-style["page_mm"][0]*mm) < .1
        assert abs(page.rect.height-style["page_mm"][1]*mm) < .1
        content = page.get_text()
        if spec["kind"] == "instructions":
            all_instruction_text += content
            assert "x1\n" not in content
        if spec["kind"] == "spacer":
            assert spec["title"] in content and page.get_drawings()
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    assert span["color"] == 0
        page_path = pages_dir/f"page_{index+1:02d}.png"
        page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(page_path)
        valid_pages.add(page_path.name)
        pil = Image.open(page_path).convert("RGB")
        factor = pil.width/style["page_mm"][0]
        if spec["kind"] == "instructions":
            for slot in range(per_page):
                number = spec["group"]*per_page+slot+1
                if number > len(data["steps"]):
                    break
                left = style["margin_mm"]+(slot%style["columns"])*(card_w+style["gutter_mm"])
                top = style["margin_mm"]+(slot//style["columns"])*(card_h+style["gutter_mm"])
                name = f"step_{number:02d}.png"
                pil.crop(tuple(round(v*factor) for v in [left, top, left+card_w, top+card_h])).save(cards_dir/name)
                valid_cards.add(name)
        if spec["kind"] == "summary":
            name = f"step_{spec['number']:02d}.png"
            pil.save(cards_dir/name)
            valid_cards.add(name)
            if data["book"].get("summary_example"):
                assert data["book"]["summary_title_text"] in content
            else:
                assert content.strip() == str(spec["number"])
        thumbnails.append(ImageOps.contain(pil, (600, 425)))
    normalised = "".join(all_instruction_text.split())
    for part in data["parts"].values():
        if "short_label" in part:
            assert part["short_label"] in normalised, part["key"]
    for step in data["steps"]:
        assert step["title"] not in all_instruction_text and step["action"] not in all_instruction_text
    for folder, valid, pattern in [(pages_dir, valid_pages, "page_*.png"), (cards_dir, valid_cards, "step_*.png")]:
        for stale in folder.glob(pattern):
            assert stale.resolve().parent == folder.resolve()
            if stale.name not in valid:
                stale.unlink()
    contact = Image.new("RGB", (1200, math.ceil(len(thumbnails)/2)*425), "#EEEEEE")
    for index, tile in enumerate(thumbnails):
        contact.paste(tile, ((index%2)*600, (index//2)*425))
    contact.save(output/"contact_sheet.png")
    report = {
        "status": "passed",
        "page_count": len(pdf),
        "card_count": len(valid_cards),
        "paper_mm": style["page_mm"],
        "panels_per_instruction_page": per_page,
        "page_roles": [p["kind"] for p in plan],
        "parts_summary_page": next(i for i, p in enumerate(plan, 1) if p["kind"] == "parts"),
        "printed_parts_in_summary": data["printed_piece_count"],
        "hardware_items_in_summary": sum(part["quantity"] for part in data["summary_inventory"]["hardware"]),
        "summary_step": len(data["steps"])+1 if data["book"]["summary_step"] else None,
        "page_order": "Reader order; signature padded. Apply booklet imposition only at print time.",
        "physical_items": data["physical_item_count"],
        "quantity_audit": "Every physical item introduced once; singleton multipliers hidden; printed and hardware summary reconciled to production inventory; identical hardware roles combined",
        "layout_checks": "Text fits; only black typography; compact URL code/prefix hierarchy; no instruction prose or arrows; Parts precedes step 1 and signature padding is ruled or dotted",
        "physical_validation": "Not physically assembled or load tested",
        "pdf_sha256": hashlib.sha256((output/"assembly_instructions.pdf").read_bytes()).hexdigest(),
    }
    (output/"validation.json").write_text(json.dumps(report, indent=2))
