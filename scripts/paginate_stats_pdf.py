"""Add printed TOC page numbers from Chromium's actual named destinations.

Uses pypdf + reportlab. Keeps bookmarks, annotations, and the document structure.
Run after render_stats_pdf.cjs, before final PDF QA and copying.
"""
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / 'academics/statistics/mathematical-statistics-notes.pdf'


def paginate():
    reader = PdfReader(PDF)
    names = reader.named_destinations
    page = reader.pages[1]  # Cover, then the single-page two-column contents.
    entries = {}
    for ref in page.get('/Annots', []):
        annotation = ref.get_object()
        name = annotation.get('/Dest')
        if not isinstance(name, str):
            continue
        target = names.get(name) or names.get(name.lstrip('/'))
        if target is None:
            raise ValueError(f'Unresolved contents destination: {name}')
        x0, y0, x1, y1 = map(float, annotation['/Rect'])
        column = 0 if x0 < 306 else 1
        # Wrapped links can have more than one annotation; use the top line.
        prior = entries.get(name)
        if prior is None or y1 > prior[1]:
            entries[name] = (column, y1, reader.get_destination_page_number(target) + 1)
    if len(entries) != 35:
        raise ValueError(f'Expected 35 contents entries; found {len(entries)}')
    overlay = BytesIO()
    canvas = Canvas(overlay, pagesize=(612, 792))
    canvas.setFont('Helvetica', 8)
    canvas.setFillColorRGB(.25, .36, .35)
    for column, y1, target_page in entries.values():
        canvas.drawRightString(296 if column == 0 else 561, y1 - 10.4, str(target_page))
    canvas.save()
    overlay.seek(0)
    writer = PdfWriter()
    writer.clone_document_from_reader(reader)
    writer.pages[1].merge_page(PdfReader(overlay).pages[0])
    writer.add_metadata({'/Title': 'Mathematical Statistics - Study Notes',
                         '/Author': 'Numbers With Dan',
                         '/Subject': 'Probability and statistical inference: topic notes, worked solutions, and textbook reading'})
    temporary = PDF.with_suffix('.numbered.pdf')
    writer.write(temporary)
    # Reader has fully materialized the pages before replacement.
    temporary.replace(PDF)
    print(f'Added {len(entries)} contents page numbers to {len(reader.pages)} pages.')


if __name__ == '__main__':
    paginate()
