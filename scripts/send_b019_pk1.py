import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from home.models import B019Form
from home.views.market_views.b019_view import generate_b019_pdf
from home.services.b019_mail_service import send_b019_mail_smtp

pk = 1
inst = B019Form.objects.filter(pk=pk).first()
if not inst:
    print('NO_INSTANCE')
    sys.exit(1)

pdf_result = generate_b019_pdf(inst)
pdf_bytes = None
debug = None
if isinstance(pdf_result, tuple):
    pdf_bytes, debug = pdf_result
else:
    pdf_bytes = pdf_result

print('PDF_CREATED', bool(pdf_bytes), 'DEBUG_PATH', debug)

res = send_b019_mail_smtp(
    inst.client_email or '',
    inst.subject or f'B019 - {inst.client_company_name or inst.client_name or inst.pk}',
    (inst.note or ''),
    cc_email=None,
    pdf_bytes=pdf_bytes,
    pdf_filename=f'B019_{inst.ref_no or inst.pk}.pdf'
)
print('SEND_RESULT', res)
if debug:
    print('DEBUG_HTML:', debug)
