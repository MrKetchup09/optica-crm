import io
import os
import qrcode
from decimal import Decimal
from django.utils import timezone
from django.core.files.base import ContentFile
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from .models import Invoice


def generate_invoice_number(branch):
    today = timezone.now()
    prefix = f'FAC-{branch.code}-{today.strftime("%Y%m")}-'
    last = Invoice.objects.filter(invoice_number__startswith=prefix).order_by('-invoice_number').first()
    seq = int(last.invoice_number.split('-')[-1]) + 1 if last else 1
    return f'{prefix}{seq:06d}'


def generate_qr(invoice_number):
    qr = qrcode.QRCode(version=1, box_size=5, border=2)
    qr.add_data(f'FACTURA:{invoice_number}')
    qr.make(fit=True)
    img = qr.make_image(fill_color='black', back_color='white')
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return ContentFile(buf.getvalue(), name=f'qr_{invoice_number}.png')


def build_invoice_pdf(invoice, site_settings=None):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    # Header
    company_name = site_settings.company_name if site_settings else 'Óptica'
    ruc = site_settings.ruc if site_settings else ''
    company_address = site_settings.address if site_settings else ''
    company_phone = site_settings.phone if site_settings else ''

    header_data = [
        [Paragraph(f'<b>{company_name}</b>', styles['Title']),
         Paragraph(f'<b>FACTURA</b><br/>{invoice.invoice_number}', ParagraphStyle('right', alignment=TA_RIGHT, fontSize=14, spaceAfter=4))],
        [Paragraph(f'RUC: {ruc}<br/>{company_address}<br/>Tel: {company_phone}', styles['Normal']),
         Paragraph(f'Fecha: {invoice.created_at.strftime("%d/%m/%Y")}<br/>Sucursal: {invoice.branch.name}', styles['Normal'])],
    ]
    header_table = Table(header_data, colWidths=[10*cm, 7*cm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LINEBELOW', (0,1), (-1,1), 1, colors.black),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.4*cm))

    # Customer
    story.append(Paragraph(f'<b>CLIENTE:</b> {invoice.customer.get_full_name()} | Doc: {invoice.customer.doc_number} | Tel: {invoice.customer.phone}', styles['Normal']))
    story.append(Spacer(1, 0.4*cm))

    # Items table
    items_data = [['Cód', 'Descripción', 'Cant', 'P.Unit', 'Desc%', 'IVA%', 'Total']]
    for item in invoice.sale.items.select_related('product'):
        items_data.append([
            item.product.code, item.product.name,
            str(item.quantity), f'${item.unit_price:.2f}',
            f'{item.discount_pct}%', f'{item.tax_rate}%',
            f'${item.total_with_tax:.2f}'
        ])
    items_table = Table(items_data, colWidths=[2*cm, 5.5*cm, 1.5*cm, 2*cm, 1.5*cm, 1.5*cm, 2*cm])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8f9fa')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 0.4*cm))

    # Totals
    totals_data = [
        ['Subtotal:', f'${invoice.subtotal:.2f}'],
        ['Descuento:', f'-${invoice.discount:.2f}'],
        ['IVA:', f'${invoice.tax:.2f}'],
        ['TOTAL:', f'${invoice.total:.2f}'],
    ]
    totals_table = Table(totals_data, colWidths=[13*cm, 4*cm], hAlign='RIGHT')
    totals_table.setStyle(TableStyle([
        ('ALIGN', (1,0), (1,-1), 'RIGHT'),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('LINEABOVE', (0,-1), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#e8f4fd')),
    ]))
    story.append(totals_table)

    # QR code
    if invoice.qr_code:
        story.append(Spacer(1, 0.5*cm))
        try:
            qr_img = RLImage(invoice.qr_code.path, width=2*cm, height=2*cm)
            story.append(qr_img)
        except Exception:
            pass

    doc.build(story)
    return ContentFile(buf.getvalue(), name=f'factura_{invoice.invoice_number}.pdf')


def create_invoice(sale):
    from settings_app.models import SiteSettings
    site_settings = SiteSettings.get_settings()

    invoice = Invoice.objects.create(
        invoice_number=generate_invoice_number(sale.branch),
        sale=sale, customer=sale.customer,
        branch=sale.branch, issued_by=sale.seller,
        subtotal=sale.subtotal, discount=sale.discount,
        tax=sale.tax, total=sale.total,
    )
    # Generate QR
    qr_file = generate_qr(invoice.invoice_number)
    invoice.qr_code.save(qr_file.name, qr_file, save=True)

    # Generate PDF
    pdf_file = build_invoice_pdf(invoice, site_settings)
    invoice.pdf_file.save(pdf_file.name, pdf_file, save=True)

    # Link to sale
    sale.invoice = invoice
    sale.save(update_fields=['invoice'])

    return invoice
