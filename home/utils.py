from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import getaddresses
import smtplib
import logging
from concurrent.futures import ThreadPoolExecutor
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from datetime import datetime, date
import random
import os
import array
import uuid
from django.core.cache import cache
from django.core.files.storage import default_storage
import time
import zipfile
import shutil
import re
import requests
import json
import socket
import pathlib
from docx import Document
from docx.table import Table  # Table import
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.template.loader import render_to_string
from home.models import CustomUser, ExamResult, BatchDoc, Leads, Standards, TrainingLeads, CertificationQuotationForm, \
    ServiceProvider, TenderDetails
# import gspread
# from google.oauth2.service_account import Credentials
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor
from io import BytesIO
from PIL import Image
from docx.shared import Inches
import subprocess
from docx2pdf import convert
from docx.oxml.ns import qn
import subprocess
from PyPDF2 import PdfMerger
import requests
import re
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table as RLTable, TableStyle, Paragraph, Spacer, PageBreak, \
    Image as RLImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from html2text import html2text
from io import StringIO
from django.db import connection, close_old_connections
from home.services.auditor_qualification_mail_service import send_auditor_qualification_mail_smtp

try:
    from xhtml2pdf import pisa
except Exception:
    pisa = None

PRODUCTION = settings.PRODUCTION
logger = logging.getLogger(__name__)
try:
    MAIL_BACKGROUND_WORKERS = max(1, int(os.environ.get("MAIL_BACKGROUND_WORKERS", "3")))
except ValueError:
    MAIL_BACKGROUND_WORKERS = 3
MAIL_BACKGROUND_EXECUTOR = ThreadPoolExecutor(
    max_workers=MAIL_BACKGROUND_WORKERS,
    thread_name_prefix="mail-send",
)


# SCOPE = [
#     'https://spreadsheets.google.com/feeds',
#     'https://www.googleapis.com/auth/spreadsheets',
#     'https://www.googleapis.com/auth/drive.file',
#     'https://www.googleapis.com/auth/drive'
# ]
# # Load credentials
# creds = Credentials.from_service_account_file('credentials.json', scopes=SCOPE)
# client = gspread.authorize(creds)


def get_service_providers_by_type(service_type, active=1):
    """Return service providers matching a service type.

    On MySQL, use JSONField contains lookups. On SQLite, fall back to Python
    filtering because SQLite does not support JSON contains lookup in Django.
    """
    service_type = str(service_type)
    if connection.vendor == "mysql":
        return ServiceProvider.objects.filter(serviceType__contains=[service_type], active=active)

    providers = []
    for provider in ServiceProvider.objects.filter(active=active):
        service_types = provider.serviceType or []
        if not isinstance(service_types, list):
            service_types = [service_types]
        if service_type in [str(item) for item in service_types]:
            providers.append(provider)
    return providers


def docxToPdf(requestFile, outputFile):
    try:
        if PRODUCTION:
            output_dir = os.path.dirname(outputFile)
            subprocess.run([
                'libreoffice',
                '--headless',
                '--convert-to',
                'pdf',
                requestFile,
                '--outdir',
                output_dir
            ], check=True)
        else:
            convert(requestFile, outputFile)

        if os.path.exists(requestFile):
            os.remove(requestFile)
        return True
    except:
        return False


def _resolve_soffice_executable():
    candidates = [
        os.environ.get("SOFFICE_PATH"),
        os.environ.get("LIBREOFFICE_PATH"),
        shutil.which("soffice"),
        shutil.which("libreoffice"),
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ]
    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate
    return None


def _convert_docx_to_pdf_with_word(requestFile, outputFile):
    word = None
    document = None
    com_initialized = False
    try:
        import pythoncom
        import win32com.client

        pythoncom.CoInitialize()
        com_initialized = True

        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0

        document = word.Documents.Open(os.path.abspath(requestFile))
        document.SaveAs(os.path.abspath(outputFile), FileFormat=17)
        return os.path.exists(outputFile)
    except Exception as exc:
        print("[ERROR] Microsoft Word PDF conversion exception:", exc)
        return False
    finally:
        if document is not None:
            try:
                document.Close(False)
            except Exception:
                pass
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass
        if com_initialized:
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass


def docxToPdf1(requestFile, outputFile):
    try:
        if not os.path.exists(requestFile):
            print(f"[ERROR] DOCX file not found for PDF conversion: {requestFile}")
            return False

        output_dir = os.path.dirname(outputFile)
        os.makedirs(output_dir, exist_ok=True)
        soffice_path = _resolve_soffice_executable()

        if not soffice_path:
            print("[WARNING] LibreOffice soffice executable not found. Trying Microsoft Word fallback.")
            if _convert_docx_to_pdf_with_word(requestFile, outputFile):
                return True

            print("[WARNING] Microsoft Word fallback failed. Trying docx2pdf fallback.")
            com_initialized = False
            try:
                try:
                    import pythoncom
                    pythoncom.CoInitialize()
                    com_initialized = True
                except Exception as com_error:
                    print("[WARNING] Could not initialize Windows COM before docx2pdf:", com_error)
                convert(requestFile, outputFile)
                return os.path.exists(outputFile)
            except Exception as fallback_error:
                print("[ERROR] DOCX -> PDF conversion failed. Install LibreOffice or set SOFFICE_PATH to soffice.exe.")
                print("[ERROR] docx2pdf fallback exception:", fallback_error)
                return False
            finally:
                if com_initialized:
                    try:
                        pythoncom.CoUninitialize()
                    except Exception:
                        pass

        result = subprocess.run([
            soffice_path,
            "--headless",
            "--convert-to", "pdf",
            requestFile,
            "--outdir", output_dir
        ], capture_output=True, text=True)

        print("LibreOffice Output:", result.stdout)
        print("LibreOffice Error:", result.stderr)

        if result.returncode != 0:
            print(f"[ERROR] LibreOffice conversion failed with code {result.returncode}")
            return False

        # LibreOffice names PDF from the DOCX basename inside --outdir.
        actual_pdf = os.path.join(
            output_dir,
            os.path.splitext(os.path.basename(requestFile))[0] + ".pdf"
        )

        if not os.path.exists(actual_pdf):
            print("❌ PDF not found after conversion")
            return False

        # If outputFile is different from actual, rename
        if os.path.abspath(actual_pdf) != os.path.abspath(outputFile):
            if os.path.exists(outputFile):
                os.remove(outputFile)
            os.replace(actual_pdf, outputFile)

        return True

    except Exception as e:
        print("❌ DOCX → PDF conversion exception:", e)
        return False


def create_file_objects(file_paths):
    file_objects = []
    for file_path in file_paths:
        file_name = os.path.basename(file_path)
        with open(file_path, 'rb') as f:
            file_content = f.read()
            file_objects.append((file_name, file_content, 'application/octet-stream'))  # Adjust content type as needed
        # print(file_objects)
    return file_objects


def insert_para_after(doc, paragraph, text=""):
    new_p = OxmlElement("w:p")
    new_r = OxmlElement("w:r")
    new_t = OxmlElement("w:t")
    new_t.text = text
    new_r.append(new_t)
    new_p.append(new_r)

    paragraph._p.addnext(new_p)

    # convert oxml → python-docx Paragraph
    for i, p in enumerate(doc.paragraphs):
        if p._p is paragraph._p:
            return doc.paragraphs[i + 1]
    return doc.paragraphs[-1]


def merge_pdfs(pdf_list, output_path):
    merger = PdfMerger()
    for p in pdf_list:
        merger.append(p)
    merger.write(output_path)
    merger.close()
    return output_path


def add_borders_to_cell(cell):
    """Manually add borders to a cell."""

    # Create the <w:tcBorders> element with the required namespaces
    tc_borders = OxmlElement('w:tcBorders')

    # Define borders for all four sides (top, left, bottom, right)
    top_border = OxmlElement('w:top')
    top_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'single')
    top_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sz', '4')  # 4 pt thickness
    top_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}space', '0')

    left_border = OxmlElement('w:left')
    left_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'single')
    left_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sz', '4')
    left_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}space', '0')

    bottom_border = OxmlElement('w:bottom')
    bottom_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'single')
    bottom_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sz', '4')
    bottom_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}space', '0')

    right_border = OxmlElement('w:right')
    right_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'single')
    right_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sz', '4')
    right_border.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}space', '0')

    # Append the individual borders to the <w:tcBorders> element
    tc_borders.append(top_border)
    tc_borders.append(left_border)
    tc_borders.append(bottom_border)
    tc_borders.append(right_border)

    # Now, we append this <w:tcBorders> element to the cell's XML element
    cell._element.get_or_add_tcPr().append(tc_borders)


def add_padding_to_cell(cell, left=200, top=200, right=200, bottom=200):
    """Add padding to a cell."""
    # Create <w:tcMar> element for padding/margin
    tc_mar = OxmlElement('w:tcMar')

    # Set the padding for each side (values are in twips, 1 twip = 1/1440 inch)
    left_padding = OxmlElement('w:left')
    left_padding.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}w', str(left))  # Left padding

    top_padding = OxmlElement('w:top')
    top_padding.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}w', str(top))  # Top padding

    right_padding = OxmlElement('w:right')
    right_padding.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}w', str(right))  # Right padding

    bottom_padding = OxmlElement('w:bottom')
    bottom_padding.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}w', str(bottom))  # Bottom padding

    # Append the padding elements to the <w:tcMar> element
    tc_mar.append(left_padding)
    tc_mar.append(top_padding)
    tc_mar.append(right_padding)
    tc_mar.append(bottom_padding)

    # Append the <w:tcMar> element to the cell's XML element
    cell._element.get_or_add_tcPr().append(tc_mar)


def _normalize_email_addresses(value):
    if not value:
        return []
    if isinstance(value, (list, tuple, set)):
        raw_items = []
        for item in value:
            if item:
                raw_items.extend(re.split(r"[,;\n]+", str(item)))
    else:
        raw_items = re.split(r"[,;\n]+", str(value))

    emails = []
    seen = set()
    for _, address in getaddresses(raw_items):
        address = address.strip()
        if not address or "@" not in address:
            continue
        normalized = address.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        emails.append(address)
    return emails


def _mail_api_success_response(response_text):
    text = str(response_text or "").strip()
    if not text:
        return False, "Mail API returned an empty response."

    try:
        payload = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        payload = None

    if isinstance(payload, dict):
        status_value = str(
            payload.get("status")
            or payload.get("success")
            or payload.get("result")
            or payload.get("message")
            or ""
        ).strip().lower()
        message = str(payload.get("message") or payload.get("error") or text)
        if status_value in ("success", "sent", "true", "1", "ok"):
            return True, message
        if status_value in ("error", "failed", "fail", "false", "0"):
            return False, message

    lowered = text.lower()
    error_markers = ("error", "failed", "failure", "invalid", "not sent", "not send", "exception", "unauthorized",
                     "denied")
    if any(marker in lowered for marker in error_markers):
        return False, text

    success_markers = ("success", "sent", "mail send", "mail sent", "email send", "email sent", "ok")
    if any(marker in lowered for marker in success_markers):
        return True, text

    return False, f"Mail API response was not recognized as success: {text}"


def _serialize_smtp_refusals(refused_recipients):
    serialized = {}
    for email_address, details in (refused_recipients or {}).items():
        if isinstance(details, (list, tuple)) and len(details) >= 2:
            code, message = details[0], details[1]
        else:
            code, message = details, ""
        if isinstance(message, bytes):
            message = message.decode("utf-8", errors="replace")
        serialized[email_address] = {
            "code": code,
            "message": str(message),
        }
    return serialized


def mailSend(UserID, email, subject, html_content, attachments=None, cc=None):
    user = CustomUser.objects.get(id=UserID)
    to_emails = _normalize_email_addresses(email)

    if not to_emails:
        return json.dumps({"status": "error", "message": "No valid recipient email address found."})

    user_type = user.type
    user_type_no = user.user_type

    if cc is not None and str(cc).strip():
        cc_emails = _normalize_email_addresses(cc)
    elif PRODUCTION and user_type in ("Team", "Team Leader"):
        cc_users = CustomUser.objects.filter(user_type=user_type_no, type="Top Management")
        cc_emails = _normalize_email_addresses([member.email for member in cc_users])
    else:
        cc_emails = []

    test_recipient = os.environ.get("MAIL_TEST_RECIPIENT")
    if test_recipient:
        to_emails = _normalize_email_addresses(test_recipient)
        if not to_emails:
            return json.dumps({
                "status": "error",
                "message": "MAIL_TEST_RECIPIENT does not contain a valid email address."
            })

    attachment_payloads = []
    file_objects = create_file_objects(attachments) if attachments else []

    for file_name, file_content, content_type in file_objects:
        attachment_payloads.append({
            "filename": file_name,
            "data": file_content,
            "mimetype": content_type,
        })

    try:
        text_fallback = html2text(html_content or "").strip() if html_content else ""

        result = send_auditor_qualification_mail_smtp(
            recipient_email=to_emails,
            subject=subject,
            html_content=html_content or "",
            attachments=attachment_payloads,
            cc_email=cc_emails,
            text_fallback=text_fallback,
        )

        return json.dumps(result)

    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"An error occurred while sending the email: {e}"
        })


def enqueue_mail_send(UserID, email, subject, html_content, attachments=None, cc=None):
    def _send_mail():
        close_old_connections()
        try:
            result = mailSend(UserID, email, subject, html_content, attachments, cc)
            logger.info("Background mail completed for %s: %s", email, result)
            return result
        except Exception:
            logger.exception("Background mail failed for %s", email)
            return None
        finally:
            close_old_connections()

    try:
        return MAIL_BACKGROUND_EXECUTOR.submit(_send_mail)
    except Exception:
        logger.exception("Unable to queue background mail for %s", email)
        return None

def autoGenerate():
    unique_id = f"{uuid.uuid4()}_{random.randint(1000, 9999)}"
    max_length = 30
    truncated_id = unique_id[:max_length]
    return truncated_id


def generate_unique_filename(uploaded_file, field_name):
    file, ext = os.path.splitext(uploaded_file.name)
    if field_name == "cv":
        filename = f'CV-{datetime.now().year}{ext}'
    elif field_name == "auditor_certi":
        filename = f'Auditor Certificate-{datetime.now().year}{ext}'
    elif field_name == "auditLog":
        filename = f'Audit Logs-{datetime.now().year}{ext}'
    elif field_name == "trainingLog":
        filename = f'Training Logs-{datetime.now().year}{ext}'
    elif field_name == "idProof":
        filename = f'ID Proof-{datetime.now().year}{ext}'
    elif field_name == "qualificationCerti":
        filename = f'Qualification Certificate-{datetime.now().year}{ext}'
    elif field_name == "expCerti":
        filename = f'Experience Certificate-{datetime.now().year}{ext}'
    elif field_name == "cpdLog":
        filename = f'CPD Logs-{datetime.now().year}{ext}'
    elif field_name == "eSign":
        filename = f'eSign-{datetime.now().year}{ext}'
    else:
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        file, ext = os.path.splitext(uploaded_file.name)
        filename = f'{timestamp}-{datetime.now().year}{ext}'

    return filename


def download_folder(path, zipName):
    folder_path = os.path.join(settings.MEDIA_ROOT, path)  # Get the folder path from the query parameters
    if not os.path.exists(folder_path):
        return False
    else:
        if not os.listdir(folder_path):
            return False

        zip_file_path = os.path.join(settings.MEDIA_ROOT, f'{zipName}.zip')
        with zipfile.ZipFile(zip_file_path, 'w') as zipf:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    zipf.write(file_path, os.path.relpath(file_path, folder_path))

        # Serve the zip file for download
        response = HttpResponse(content_type='application/zip')
        response['Content-Disposition'] = f'attachment; filename="{zipName}.zip"'
        with open(zip_file_path, 'rb') as f:
            response.write(f.read())

        return zip_file_path


def result_with_loadedSheets(student_id, standard, course_id, examType, start_date, end_date, deligate_name, result,
                             uid, action, trainerName, examsheets=None):
    try:
        folder_name = "record" + str(student_id.id)
        online = "Virtual" if examType == "Virtual" else student_id.country
        fileName = 'Result Format-Pass.docx' if result == 'PASS' else 'Result Format-Fail.docx'
        result_template = os.path.join("static/attachments", fileName)
        result_saved = os.path.join(settings.MEDIA_ROOT, "ExamSheets", folder_name, f"result-{course_id}.docx")
        directory = os.path.dirname(result_saved)
        if not os.path.exists(directory):
            # Create the directory
            os.makedirs(directory)
        # Copy the template document
        shutil.copyfile(result_template, result_saved)
        # Load the copied document
        result_doc = Document(result_saved)
        # Dictionary to store formatting attributes of each paragraph
        paragraph_formatting = {}
        # Store the formatting attributes of each paragraph
        for i, paragraph in enumerate(result_doc.paragraphs):
            paragraph_formatting[i] = {
                'text': paragraph.text,
                'style': paragraph.style,
                'font': [
                    (run.text, run.bold, run.italic, run.underline, run.font.name, run.font.color.rgb, run.font.size)
                    for run in paragraph.runs],
                'images': [run._element for run in paragraph.runs if
                           run._element.tag.endswith('drawing') or run._element.tag.endswith('inline')]
            }
        # Replace placeholders in the copied document
        examTypeRes = online
        for i, paragraph in enumerate(result_doc.paragraphs):
            # Replace placeholders in the text of each paragraph
            paragraph.text = paragraph.text.replace('<standard>', standard)
            paragraph.text = paragraph.text.replace('<examType>', examTypeRes)
            # Reapply formatting attributes
            paragraph.style = paragraph_formatting[i]['style']
            for run, (text, bold, italic, underline, font_name, color, size) in zip(paragraph.runs,
                                                                                    paragraph_formatting[i]['font']):
                # run.text = text
                run.bold = bold
                run.italic = italic
                run.underline = underline
                run.font.name = font_name
                run.font.color.rgb = color
                run.font.size = size
            # Restore images associated with the paragraph
            for run, image_element in zip(paragraph.runs, paragraph_formatting[i]['images']):
                run._element.clear()
                run._element.append(image_element)

        replacements = {
            '<startDate>': str(start_date),
            '<endDate>': str(end_date),
            '<studentName>': deligate_name,
            '<uid>': str(uid),
            '<result>': result,
            '<action>': action,
        }
        for table in result_doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            for old_text, new_text in replacements.items():
                                if old_text in run.text:
                                    run.text = run.text.replace(old_text, new_text)
        # Save the modified document
        result_doc.save(result_saved)
        output_path = result_saved.replace('.docx', '.pdf')
        fileRes = docxToPdf(result_saved, output_path)
        if fileRes:
            resutLoc = f"ExamSheets/{folder_name}/result-{course_id}.pdf"
        else:
            resutLoc = ''
        try:
            existing_student = ExamResult.objects.get(student_id=student_id, standard=standard, active=1)
            existing_student.examType = examType
            existing_student.status = '1' if result == 'PASS' else '0'
            existing_student.action = action
            existing_student.start_date = start_date
            existing_student.deligateName = deligate_name
            existing_student.end_date = end_date
            existing_student.trainerName = trainerName
            existing_student.resultLoc = resutLoc
            existing_student.examSheet = examsheets
            existing_student.save()
        except ExamResult.DoesNotExist:
            exam = ExamResult.objects.create(
                student=student_id,
                standard=standard,
                uid=uid,
                examType=examType,
                deligateName=deligate_name,
                status='1' if result == 'PASS' else '0',
                action=action,
                start_date=start_date,
                end_date=end_date,
                trainerName=trainerName,
                active=1,
                examSheet=examsheets,
                resultLoc=resutLoc
            )
            exam.save()
            TrainingLeads.objects.get(student=student_id).update(result=1)
        return True
    except:
        return False


# def xlsData(data,enteryType):
#     SHEET_ID = '1Eg7yEgSiLEFJMAyy68pGYFbrdr_RFZ1G7-NM3MTXqFw'
#     # data = json.loads(data.body)
#     row_data = list(data.values())
#     try:
#         sheet = client.open_by_key(SHEET_ID).worksheet(enteryType)  # Access the first sheet
#         sheet.append_row(row_data, value_input_option='USER_ENTERED')
#         return JsonResponse({'message': 'Data added successfully'}, status=201)
#     except Exception as e:
#         return str(e)


def insert_points_list(paragraph, points):
    for point in points:
        new_paragraph = paragraph.insert_paragraph_before(f"○ {point}")
        new_paragraph_format = new_paragraph.paragraph_format
        new_paragraph_format.left_indent = Pt(45)


def quotationForm(corporateInstance, template, quotationNo, currency, address, proposalVal, tandcVal, alldata):
    # new_paragraph.style = style_name
    try:

        folder_name = "corporate" + str(corporateInstance.id)
        if template == 'India':
            fileName = 'Quotation India.docx'
        elif template == 'UK':
            fileName = 'Quotation UK.docx'
        elif template == 'UAE':
            fileName = 'Quotation UAE.docx'
        quot = quotationNo.split('/')
        result_template = os.path.join("static/attachments", fileName)
        folder_path = os.path.join(settings.MEDIA_ROOT, "quotation", folder_name)
        os.makedirs(folder_path, exist_ok=True)
        result_saved = os.path.join(folder_path, f"{quot[-2]}-{quot[-1]}.docx")
        # result_saved = os.path.join(settings.MEDIA_ROOT, "quotation", folder_name, f"{str(quotationNo)}.doc")
        # directory = os.path.dirname(result_saved)
        # if not os.path.exists(directory):
        #     os.makedirs(directory)
        shutil.copyfile(result_template, result_saved)
        result_doc = Document(result_saved)
        # for style in result_doc.styles:
        #     print(style.name)
        paragraph_formatting = {}
        for i, paragraph in enumerate(result_doc.paragraphs):
            paragraph_formatting[i] = {
                'text': paragraph.text,
                'style': paragraph.style,
                'font': [
                    (run.text, run.bold, run.italic, run.underline, run.font.name, run.font.color.rgb, run.font.size)
                    for run in paragraph.runs],
                'images': [run._element for run in paragraph.runs if
                           any(tag in run._element.xml for tag in ('<w:drawing>', '<wp:inline>'))]
            }

        # Replace placeholders in the copied document
        allStandards = ''
        unique_standards = set()

        for entry in alldata:
            if entry['standard'] not in unique_standards:
                unique_standards.add(entry['standard'])
                allStandards += entry['standard'] + " , "

        # Remove the trailing comma and space, if present
        if allStandards.endswith(" , "):
            allStandards = allStandards[:-3]

        for i, paragraph in enumerate(result_doc.paragraphs):

            for run in paragraph.runs:
                # Skip runs containing images
                if any(tag in run._element.xml for tag in ('<w:drawing>', '<wp:inline>')):
                    continue
                # Replace text within the run without altering its formatting
                run.text = run.text.replace('corporate', corporateInstance.name)
                run.text = run.text.replace('companyName', corporateInstance.company)
                run.text = run.text.replace('companyAddress', address)
                run.text = run.text.replace('quotationNo', quotationNo)
                run.text = run.text.replace('date', date.today().strftime('%d/%m/%y'))
                run.text = run.text.replace('standard', str(allStandards))
                if 'proposal' in run.text:
                    # Replace <proposal> with the first point and add the rest as a list
                    run.text = run.text.replace('proposal', "")
                    # Insert the remaining points as a bulleted list below the paragraph
                    insert_points_list(paragraph, proposalVal)
                if 'tandc' in run.text:
                    # Replace <proposal> with the first point and add the rest as a list
                    run.text = run.text.replace('tandc', "")
                    # Insert the remaining points as a bulleted list below the paragraph
                    insert_points_list(paragraph, tandcVal)

            # Reapply formatting attributes
            paragraph.style = paragraph_formatting[i]['style']
            for run, (text, bold, italic, underline, font_name, color, size) in zip(paragraph.runs,
                                                                                    paragraph_formatting[i]['font']):
                # run.text = text
                run.bold = bold
                run.italic = italic
                run.underline = underline
                run.font.name = font_name
                run.font.color.rgb = color
                run.font.size = size
            # Restore images associated with the paragraph
            for image_element in paragraph_formatting[i]['images']:
                new_run = paragraph.add_run()
                new_run._element.clear()
                new_run._element.append(image_element)

        replacements = {
            'currency': currency,
            'corporate': corporateInstance.name,
            'companyName': corporateInstance.company,
            'companyAddress': address,
            'quotationNo': quotationNo,
            'date': date.today().strftime('%d/%m/%y')
        }

        # Iterate through the table and replace text in existing rows
        for table in result_doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        combined_text = "".join(run.text for run in paragraph.runs)
                        # for run in paragraph.runs:
                        for old_text, new_text in replacements.items():
                            if old_text in combined_text:
                                combined_text = combined_text.replace(old_text, new_text)
                        for run in paragraph.runs:
                            run.text = ""

                        # Add the updated text as a single new run
                        if combined_text.strip():  # Check if there's any text to add
                            paragraph.add_run(combined_text)
        heading_row = table.rows[0]

        # Apply formatting to the first row (heading row)
        for cell in heading_row.cells:
            add_borders_to_cell(cell)  # Add borders to the heading cell
            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER  # Center text alignment
                for run in para.runs:
                    run.bold = True
                    run.font.size = Pt(11)

        for entry in alldata:
            new_row = table.add_row()  # Adds a new row to the table

            for i, cell in enumerate(new_row.cells):
                # print(reference_row.cells[i])
                add_borders_to_cell(cell)
                for para in cell.paragraphs:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_padding_to_cell(cell, left=200, top=200, right=200, bottom=200)
                # Populate the new row with data
                new_row.cells[0].text = entry['standard'] + '\n' + entry['trainingType']
                new_row.cells[1].text = entry['accrediation']
                new_row.cells[2].text = str(entry['days'])
                new_row.cells[3].text = str(entry['deligate'])
                new_row.cells[4].text = str(entry['cost']) + ' + ' + '18% GST' if currency == 'INR' else str(
                    entry['cost']) + ' + ' + 'taxes as applicable'
                # for para in cell.paragraphs:
                #     for run in para.runs:
                #         run.bold = True
        # Save the modified document
        result_doc.save(result_saved)
        output_path = result_saved.replace('.docx', '.pdf')
        fileRes = docxToPdf(result_saved, output_path)
        return True
    except Exception as e:
        print(f"Error occurred: {e}")
        return False


def paragraph_has_image(p):
    """Return True if paragraph contains an image/drawing."""
    xml = p._p.xml
    return ("<w:drawing" in xml) or ("<w:pict" in xml) or ("<wp:inline" in xml)


def remove_trailing_blank_paragraphs(document):
    """Remove blank trailing paragraphs but do NOT remove image paragraphs."""
    while document.paragraphs:
        last_p = document.paragraphs[-1]

        # DO NOT remove if paragraph has picture/drawing
        if paragraph_has_image(last_p):
            break

        if last_p.text.strip() == "":
            parent = last_p._element.getparent()
            if parent is not None:
                parent.remove(last_p._element)
        else:
            break


def cleanup_document(document):
    """Safely remove only real empty or page-break-only paragraphs."""

    # 1️⃣ Remove blank trailing paragraphs (safe)
    remove_trailing_blank_paragraphs(document)

    # 2️⃣ Remove internal empty paragraphs (NO IMAGE)
    to_remove = []

    for p in document.paragraphs:

        # Skip if image is inside
        if paragraph_has_image(p):
            continue

        # Skip if paragraph has visible text
        if p.text.strip():
            continue

        # Remove paragraph containing only a page break
        if len(p.runs) == 1:
            run = p.runs[0]
            if run.text == "":
                xml = run._element.xml
                if "w:br" in xml and 'type="page"' in xml:
                    to_remove.append(p)
                    continue

        # Remove truly empty paragraphs
        if not p.text.strip():
            to_remove.append(p)

    for p in to_remove:
        try:
            p._element.getparent().remove(p._element)
        except:
            pass


def set_table_borders(table):
    """
    Add black single-line borders to a python-docx table.
    Compatible with all python-docx versions (does NOT use private _new_* helpers).
    """
    tbl = table._element

    # 1) find or create <w:tblPr>
    tblPr_elems = tbl.xpath("./w:tblPr")
    if tblPr_elems:
        tblPr = tblPr_elems[0]
    else:
        tblPr = OxmlElement("w:tblPr")
        # insert tblPr as the first child of the table element
        tbl.insert(0, tblPr)

    # 2) remove existing <w:tblBorders> if present
    for child in list(tblPr):
        if child.tag == qn("w:tblBorders"):
            tblPr.remove(child)

    # 3) create new <w:tblBorders>
    borders = OxmlElement("w:tblBorders")

    def _make_border_element(name):
        el = OxmlElement(f"w:{name}")
        el.set(qn("w:val"), "single")  # single line
        el.set(qn("w:sz"), "6")  # thickness (6 = 3pt approx; tune as needed)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        return el

    for pname in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_make_border_element(pname))

    tblPr.append(borders)


def generate_b012_doc(b012, form_json, version=None):
    try:
        # --- ISO Template Setup ---
        template_name = "B012 Contract Review.docx"
        template_path = os.path.join("static/attachments", template_name)
        folder_name = f"B012_{b012.lead.id}"
        # output_dir = os.path.join("static/attachments", "B012 Contract Review", folder_name)
        # os.makedirs(output_dir, exist_ok=True)
        output_dir = os.path.join(
            settings.MEDIA_ROOT,
            "B012 Contract Review",
            b012.temp_number,
            "word"
        )
        os.makedirs(output_dir, exist_ok=True)
        # Unique file name for ISO
        output_path = os.path.join(
            output_dir,
            f"B012_Contract_Review_ISO_{b012.lead.id}_{version or datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        )

        # output_path = os.path.join(output_dir, f"B012_Contract_Review_ISO_{b012.lead.id}.docx")
        shutil.copyfile(template_path, output_path)

        doc = Document(output_path)

        # --- Header replacements (unchanged) ---
        for para in doc.paragraphs:
            text = para.text.strip()
            if re.search(r"(?i)\bClient Temporary Number\b", text):
                para.text = f"Client Temporary Number (CTN): {getattr(b012, 'temp_number', '')}"
            elif re.search(r"(?i)\bApproximate Date PRA\b", text):
                para.text = f"Approximate Date PRA: {form_json.get('pra', '')}"
            elif re.search(r"(?i)\bApproximate Date RA\b", text):
                para.text = f"Approximate Date RA: {form_json.get('ra', '')}"
            elif re.search(r"(?i)\bAdditional Info about Scope if any\b", text):
                para.text = f"Additional Info about Scope if any: {form_json.get('additional_info', '')}"
            else:
                replacements = {
                    "Company Name": form_json.get("company_name", ""),
                    "Location": ", ".join(form_json.get("location", []))
                    if isinstance(form_json.get("location", []), list)
                    else form_json.get("location", ""),
                    "Management Standard": form_json.get("management_standard", ""),
                    "Scope": form_json.get("scope", "")
                }
                for key, val in replacements.items():
                    pattern = rf"(?i)\b{re.escape(key)}\b:?"
                    if re.search(pattern, text):
                        para.text = re.sub(pattern, f"{key}: {val}", text)
                        break

        # --- Main Table ---
        tables = doc.tables
        if not tables:
            print("[ERROR] No table found in document.")
            return None

        review_table = tables[0]

        # NOTE: iso_rows contains all non-accreditation data sequentially
        iso_rows = [r for r in form_json.get("iso_table", []) if "Stage / Description" in r]
        acc_rows = [r for r in form_json.get("iso_table", []) if "Accreditation" in r]

        max_iso_data_points = 16
        while len(iso_rows) < max_iso_data_points:
            iso_rows.append({})

            # --- Helper function to set text and maintain formatting ---

        def set_cell_data(cell, value, is_sno_col=False):
            if is_sno_col or value.strip():
                cell.text = value

            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in p.runs:
                    run.font.size = Pt(10)

        # --- Fill S.No. 1 to 11 (Table Row Index 1 to 11) ---
        row_index = 1
        for idx in range(1, 12):
            entry = iso_rows[idx - 1]
            row = review_table.rows[row_index]
            cells = row.cells

            if len(cells) > 0: set_cell_data(cells[0], str(idx), is_sno_col=True)
            if len(cells) > 1: set_cell_data(cells[1], entry.get("Stage / Description", ""))
            if len(cells) > 2: set_cell_data(cells[2], entry.get("Contract", ""))

            row_index += 1

        # --- S.No. 12 (Table Row Index 12) - Inner Table for Accreditation (New position) ---
        row_index_inner_table = 12
        merged_row = review_table.rows[row_index_inner_table]

        merged_cell = merged_row.cells[0]
        merged_cell.merge(merged_row.cells[-1])
        merged_cell.text = ""

        inner_table = merged_cell.add_table(rows=1, cols=6)
        hdr_cells = inner_table.rows[0].cells
        hdr_cells[0].text = "Accreditation"
        hdr_cells[1].text = "Standard"
        hdr_cells[2].text = "Expected Mandays"
        hdr_cells[3].text = "Stage 1"
        hdr_cells[4].text = "Stage 2"
        hdr_cells[5].text = "Surveillance"

        for c in hdr_cells:
            for p in c.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.bold = True
                    run.font.size = Pt(11)

        for entry in acc_rows:
            row = inner_table.add_row()
            row.cells[0].text = entry.get("Accreditation", "")
            row.cells[1].text = entry.get("Standard", "")
            row.cells[2].text = str(entry.get("Expected Mandays", ""))
            row.cells[3].text = str(entry.get("Stage 1", ""))
            row.cells[4].text = str(entry.get("Stage 2", ""))
            row.cells[5].text = str(entry.get("Surveillance", ""))
            # --- ADD TOTAL ROW ONLY ONCE AT END ---
        total_row_data = form_json.get("iso_table", [])
        total_row = next((r for r in total_row_data if r.get("Total")), None)

        if total_row:
            trow = inner_table.add_row()

            merged = trow.cells[0].merge(trow.cells[1])
            merged = merged.merge(trow.cells[2])
            merged.text = "TOTAL"

            trow.cells[3].text = total_row.get("Total Stage 1", "0.00")
            trow.cells[4].text = total_row.get("Total Stage 2", "0.00")
            trow.cells[5].text = total_row.get("Total Surveillance", "0.00")

            for c in trow.cells:
                for p in c.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in p.runs:
                        run.font.bold = True
                        run.font.size = Pt(11)

        # --- S.No. 13 (Table Row Index 13) - Auditor Availability (New position) ---
        idx_13 = 13
        row_index_13 = 13
        entry_13 = iso_rows[11]  # Data index remains 11

        row_13 = review_table.rows[row_index_13]
        cells_13 = row_13.cells

        if len(cells_13) > 0: set_cell_data(cells_13[0], str(idx_13), is_sno_col=True)
        if len(cells_13) > 1: set_cell_data(cells_13[1], entry_13.get("Stage / Description", ""))
        if len(cells_13) > 2: set_cell_data(cells_13[2], entry_13.get("Contract", ""))

        # --- S.No. 14 (Table Row Index 14, 15, 16) - Accepted / Declined ---
        idx_14 = 14
        entry_14_main = iso_rows[12]
        entry_14_reason = iso_rows[13]
        entry_14_comm = iso_rows[14]

        # Row 14: S.No. 14 + Accepted / Declined
        row_14 = review_table.rows[14]
        if len(row_14.cells) > 0: set_cell_data(row_14.cells[0], str(idx_14), is_sno_col=True)
        if len(row_14.cells) > 1: set_cell_data(row_14.cells[1], entry_14_main.get("Stage / Description", ""))
        if len(row_14.cells) > 2: set_cell_data(row_14.cells[2], entry_14_main.get("Contract", ""))

        # Row 15: Reason for declining
        row_15 = review_table.rows[15]
        if len(row_15.cells) > 2: set_cell_data(row_15.cells[2], entry_14_reason.get("Contract", ""))

        # Row 16: Reason communicated to client
        row_16 = review_table.rows[16]
        if len(row_16.cells) > 2: set_cell_data(row_16.cells[2], entry_14_comm.get("Contract", ""))

        # --- S.No. 15 (Table Row Index 17) - Result(s) of any prior audits ---
        idx_15 = 15
        entry_15 = iso_rows[15]
        row_17 = review_table.rows[17]

        if len(row_17.cells) > 0: set_cell_data(row_17.cells[0], str(idx_15), is_sno_col=True)
        if len(row_17.cells) > 1: set_cell_data(row_17.cells[1], entry_15.get("Stage / Description", ""))
        if len(row_17.cells) > 2: set_cell_data(row_17.cells[2], entry_15.get("Contract", ""))

        # --- S.No. 16 (Table Row Index 18, 19) - No. of Effective Personnel ---
        idx_16 = 16
        # iso_rows is theoretically exhausted here, so we use an empty dictionary
        entry_16_main = {}

        # Row 18: S.No. 16 + No. of Effective Personnel
        row_18 = review_table.rows[18]
        if len(row_18.cells) > 0: set_cell_data(row_18.cells[0], str(idx_16), is_sno_col=True)
        if len(row_18.cells) > 1: set_cell_data(row_18.cells[1], entry_16_main.get("Stage / Description", ""))
        if len(row_18.cells) > 2: set_cell_data(row_18.cells[2], entry_16_main.get("Contract", ""))

        doc.save(output_path)
        print(f"✅ Generated successfully: {output_path}")
        return output_path

    except Exception as e:
        print(f"[ERROR] Exception in generate_b012_doc: {e}")
        return None


def generate_b012_mdr_doc(b012, form_json, version=None):
    try:
        # --- MDR Template Setup ---
        template_name = "B012 Contract Review (CDSCO).docx"
        template_path = os.path.join("static/attachments", template_name)

        output_dir = os.path.join(
            settings.MEDIA_ROOT,
            "B012 Contract Review",
            b012.temp_number,
            "word"
        )
        os.makedirs(output_dir, exist_ok=True)

        output_path = os.path.join(
            output_dir,
            f"B012_Contract_Review_MDR_{b012.lead.id}_{version or datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        )

        shutil.copyfile(template_path, output_path)
        doc = Document(output_path)

        # Helper function
        def set_table_cell_data(cell, value, alignment=WD_ALIGN_PARAGRAPH.LEFT, font_size=Pt(10), bold=False):
            text_value = value if value not in [None, " "] else ""
            cell.text = text_value
            for p in cell.paragraphs:
                p.alignment = alignment
                for run in p.runs:
                    run.font.size = font_size
                    run.font.bold = bold

        # --- Data extraction ---
        mdr_data = form_json.get("mdr_table", {})
        basic_info = mdr_data.get("BasicInformation", {})
        legal_review = mdr_data.get("ContractReview", [])
        technical_review = mdr_data.get("TechnicalReview", [])
        audit_resource_list = mdr_data.get("AuditResourceReview", [])
        final_review_list = mdr_data.get("FinalReviewAuthorization", [])
        attachments = mdr_data.get("Attachments", {})
        appendix_devices = mdr_data.get("AppendixDevices", [])

        tables = doc.tables

        # -------------------------------------------------------------
        # 1. BASIC INFORMATION
        # -------------------------------------------------------------
        if len(tables) > 0:
            basic_info_table = tables[0]
            for row in basic_info_table.rows:
                if len(row.cells) >= 2:
                    field = row.cells[0].text.strip().replace(":", "")
                    mapping = {
                        "Client Name": basic_info.get("client_name", ""),
                        "Legal Entity Name (as per CDSCO Portal)": basic_info.get("legal_entity_name", ""),
                        "Registered Office Address": basic_info.get("registered_office_address", ""),
                        "Manufacturing Site Address": basic_info.get("manufacturing_site_address", ""),
                        "CDSCO License No. / File No. (if applicable)": basic_info.get("cdsco_license_no", ""),
                        "Manufacturing Licence Category": basic_info.get("manufacturing_license_category", ""),
                        "Audit Type": basic_info.get("audit_type", ""),
                        "Audit Scope": basic_info.get("audit_scope", ""),
                        "Audit Reference No.": basic_info.get("audit_ref_no", ""),
                        "Quotation / Proposal Ref. No.": basic_info.get("quotation_ref_no", ""),
                        "Date of Proposal": basic_info.get("date_of_proposal", ""),
                    }
                    if field in mapping:
                        set_table_cell_data(row.cells[1], mapping[field])

        # -------------------------------------------------------------
        # 2. CONTRACT (LEGAL) REVIEW
        # -------------------------------------------------------------
        if len(tables) > 1:
            table = tables[1]
            for i, entry in enumerate(legal_review):
                r = i + 1
                if r < len(table.rows):
                    set_table_cell_data(table.rows[r].cells[2], entry.get("Answer", ""), WD_ALIGN_PARAGRAPH.CENTER)
                    set_table_cell_data(table.rows[r].cells[3], entry.get("Remarks", ""))

        # -------------------------------------------------------------
        # 3. TECHNICAL REVIEW
        # -------------------------------------------------------------
        if len(tables) > 2:
            table = tables[2]
            for i, entry in enumerate(technical_review):
                r = i + 1
                if r < len(table.rows):
                    set_table_cell_data(table.rows[r].cells[2], entry.get("Answer", ""), WD_ALIGN_PARAGRAPH.CENTER)
                    set_table_cell_data(table.rows[r].cells[3], entry.get("Remarks", ""))

        # -------------------------------------------------------------
        # 4. AUDIT RESOURCE REVIEW (includes formatted man-days)
        # -------------------------------------------------------------
        if len(tables) > 3:
            table = tables[3]
            for i, entry in enumerate(audit_resource_list):
                r = i + 1
                if r < len(table.rows):

                    set_table_cell_data(table.rows[r].cells[2], entry.get("Answer", ""), WD_ALIGN_PARAGRAPH.CENTER)

                    # Handle normal remarks OR structured man-day fields
                    remarks = entry.get("Remarks", "")

                    if isinstance(remarks, dict):
                        formatted_text = (
                            f"Schedule Fourth Desktop Review: {remarks.get('sch_fourth_desktop', '')}\n"
                            f"Schedule Fourth Onsite: {remarks.get('sch_fourth_onsite', '')}\n"
                            f"Schedule Fourth Total M/d: {remarks.get('sch_fourth_total', '')}\n"
                            f"Schedule Fifth: {remarks.get('sch_fifth', '')}\n"
                            f"Report Writing: {remarks.get('report_writing', '')}\n"
                            f"Total M/d: {remarks.get('total_md', '')}"
                        )
                    else:
                        formatted_text = remarks

                    set_table_cell_data(
                        table.rows[r].cells[3],
                        formatted_text,
                        alignment=WD_ALIGN_PARAGRAPH.LEFT
                    )

        # -------------------------------------------------------------
        # 5. FINAL REVIEW & AUTHORIZATION (column formatting fixed)
        # -------------------------------------------------------------
        if len(tables) > 4:
            table = tables[4]
            for i, entry in enumerate(final_review_list):
                r = i + 1
                if r < len(table.rows):
                    name = entry.get("Name", "") or ""
                    designation = entry.get("Reviewer", "") or ""
                    signature = entry.get("Signature", "") or ""
                    date = entry.get("Date", "") or ""

                    # Correct column order:
                    set_table_cell_data(table.rows[r].cells[1], designation, WD_ALIGN_PARAGRAPH.CENTER)
                    set_table_cell_data(table.rows[r].cells[0], name, WD_ALIGN_PARAGRAPH.CENTER)
                    set_table_cell_data(table.rows[r].cells[2], signature, WD_ALIGN_PARAGRAPH.CENTER)
                    set_table_cell_data(table.rows[r].cells[3], date, WD_ALIGN_PARAGRAPH.CENTER)

        # -------------------------------------------------------------
        # 6. ATTACHMENT STATUS TABLE
        # -------------------------------------------------------------
        if len(tables) > 5:
            t = tables[5]
            if len(t.rows) > 1:
                set_table_cell_data(t.rows[1].cells[2], attachments.get("app_form", ""), WD_ALIGN_PARAGRAPH.CENTER)
            if len(t.rows) > 2:
                set_table_cell_data(t.rows[2].cells[2], attachments.get("legal_form", ""), WD_ALIGN_PARAGRAPH.CENTER)
            if len(t.rows) > 3:
                set_table_cell_data(t.rows[3].cells[2], attachments.get("iso_cert", ""), WD_ALIGN_PARAGRAPH.CENTER)

        # -------------------------------------------------------------
        # 7. APPENDIX DEVICE TABLE
        # -------------------------------------------------------------
        if appendix_devices:
            doc.add_page_break()
            p = doc.add_heading("Appendix C: List of Medical Devices for Audit", level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

            table = doc.add_table(rows=1, cols=11)
            table.style = "Table Grid"

            headers = ["Sno", "Generic Name", "Brand Name", "Grouping Category",
                       "Grouping Description", "Notified Category", "Class",
                       "Sterilization", "Shelf Life", "Intended Use", "Device Master File"]

            for idx, h in enumerate(headers):
                set_table_cell_data(table.rows[0].cells[idx], h, WD_ALIGN_PARAGRAPH.CENTER, Pt(9), True)

            for i, item in enumerate(appendix_devices):
                row = table.add_row().cells
                set_table_cell_data(row[0], str(i + 1), WD_ALIGN_PARAGRAPH.CENTER)
                set_table_cell_data(row[1], item.get("Generic Name", ""))
                set_table_cell_data(row[2], item.get("Brand Name", ""))
                set_table_cell_data(row[3], item.get("Grouping Category", ""))
                set_table_cell_data(row[4], item.get("Grouping Description", ""))
                set_table_cell_data(row[5], item.get("Notified Category", ""))
                set_table_cell_data(row[6], item.get("Class", ""), WD_ALIGN_PARAGRAPH.CENTER)
                set_table_cell_data(row[7], item.get("Sterilization", ""))
                set_table_cell_data(row[8], item.get("Shelf Life", ""))
                set_table_cell_data(row[9], item.get("Intended Use", ""))
                set_table_cell_data(row[10], item.get("Device Master File", ""))

        # -------------------------------------------------------------
        # 8. IMAGE ATTACHMENTS
        # -------------------------------------------------------------
        image_names = form_json.get("attachments", {}).get("images", [])

        if image_names:
            doc.add_page_break()
            doc.add_heading("Attachments (Images)", level=1)

            base_path = os.path.join(
                settings.MEDIA_ROOT,
                "B012 Contract Review",
                b012.temp_number,
                "attachments"
            )

            for i, name in enumerate(image_names):
                try:
                    full_path = os.path.join(base_path, name)
                    doc.add_paragraph(f"Image: {name}")
                    doc.add_picture(full_path, width=Inches(5.5))
                    if i != len(image_names) - 1:
                        doc.add_page_break()
                except Exception as e:
                    print("[ERROR] Unable to insert image:", name, e)

        cleanup_document(doc)
        doc.save(output_path)

        # -------------------------------------------------------------
        # DOCX → PDF
        # -------------------------------------------------------------
        pdf_output = output_path.replace(".docx", ".pdf")
        if not docxToPdf1(output_path, pdf_output):
            return None

        # -------------------------------------------------------------
        # MERGE WITH UPLOADED PDFs IF ANY
        # -------------------------------------------------------------
        uploaded_pdf_names = form_json.get("attachments", {}).get("pdfs", [])

        if uploaded_pdf_names:
            base_path = os.path.join(
                settings.MEDIA_ROOT,
                "B012 Contract Review",
                b012.temp_number,
                "attachments"
            )

            full_pdf_paths = [pdf_output] + [
                os.path.join(base_path, p) for p in uploaded_pdf_names
            ]

            final_pdf = pdf_output.replace(".pdf", "_FINAL.pdf")
            merge_pdfs(full_pdf_paths, final_pdf)
            return final_pdf

        return pdf_output

    except Exception as e:
        print("[ERROR] generate_b012_mdr_doc:", e)
        return None


def TAFForm(userID, batchInstance, deligateCount, deliveryMethod, courseID, courseCode, trainingDate, leadAuditor,
            supportAuditor, observerAuditor, witnessAuditor, timings):
    try:
        userData = CustomUser.objects.get(id=userID)
        try:
            doc = BatchDoc.objects.get(batch=batchInstance)
        except BatchDoc.DoesNotExist:
            doc = BatchDoc.objects.create(batch=batchInstance)

        if hasattr(doc, "taf") and getattr(doc, "taf"):
            files_dict = json.loads(getattr(doc, "taf"))
        else:
            files_dict = []
        last_index = 0
        if files_dict:
            last_index = len(files_dict) - 1
        folder_name = str(batchInstance.batchNo)
        result_template = os.path.join("static/attachments", "TAF.docx")
        folder_path = os.path.join(settings.MEDIA_ROOT, "batches", folder_name)
        os.makedirs(folder_path, exist_ok=True)
        unique_filename = f'taf-{last_index + 1}.docx'
        result_saved = os.path.join(folder_path, unique_filename)

        shutil.copyfile(result_template, result_saved)
        result_doc = Document(result_saved)

        paragraph_formatting = {}
        for i, paragraph in enumerate(result_doc.paragraphs):
            paragraph_formatting[i] = {
                'text': paragraph.text,
                'style': paragraph.style,
                'font': [
                    (run.text, run.bold, run.italic, run.underline, run.font.name, run.font.color.rgb, run.font.size)
                    for run in paragraph.runs],
                'images': [run._element for run in paragraph.runs if
                           any(tag in run._element.xml for tag in ('<w:drawing>', '<wp:inline>'))]
            }

        for i, paragraph in enumerate(result_doc.paragraphs):

            for run in paragraph.runs:
                # Skip runs containing images
                if any(tag in run._element.xml for tag in ('<w:drawing>', '<wp:inline>')):
                    continue
                # Replace text within the run without altering its formatting
                run.text = run.text.replace('<leadAuditor>', leadAuditor)
                run.text = run.text.replace('<date>', date.today().strftime('%d/%m/%y'))
                if '<signature>' in run.text:
                    run.text = run.text.replace('<signature>', '')  # Remove placeholder

                    # Add the signature image
                    if userData.signature:  # Ensure the user has a signature uploaded
                        signature_path = os.path.join(settings.MEDIA_ROOT, userData.signature)
                        if os.path.isfile(signature_path):
                            # Convert the image to BytesIO for adding to the document
                            with open(signature_path, 'rb') as img_file:
                                image_stream = BytesIO(img_file.read())

                            # Add the image as a new run in the paragraph
                            new_run = paragraph.add_run()
                            new_run.add_picture(image_stream, width=Inches(1))

                            # Reapply formatting attributes
            paragraph.style = paragraph_formatting[i]['style']
            for run, (text, bold, italic, underline, font_name, color, size) in zip(paragraph.runs,
                                                                                    paragraph_formatting[i]['font']):
                # run.text = text
                run.bold = bold
                run.italic = italic
                run.underline = underline
                run.font.name = font_name
                run.font.color.rgb = color
                run.font.size = size
            # Restore images associated with the paragraph
            for image_element in paragraph_formatting[i]['images']:
                new_run = paragraph.add_run()
                new_run._element.clear()
                new_run._element.append(image_element)

        replacements = {
            '<deligateCount>': deligateCount,
            '<deliveryMethod>': deliveryMethod,
            '<courseID>': courseID,
            '<courseCode>': courseCode,
            '<trainingDate>': trainingDate,
            '<leadAuditor>': leadAuditor,
            '<supportAuditor>': supportAuditor,
            '<observerAuditor>': "\n ".join(observerAuditor),
            '<witnessAuditor>': witnessAuditor,
            '<timings>': "\n ".join(timings)
        }

        # Iterate through the table and replace text in existing rows
        for table in result_doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        combined_text = "".join(run.text for run in paragraph.runs)
                        # for run in paragraph.runs:
                        for old_text, new_text in replacements.items():
                            if old_text in combined_text:
                                combined_text = combined_text.replace(old_text, new_text)
                        for run in paragraph.runs:
                            run.text = ""

                        # Add the updated text as a single new run
                        if combined_text.strip():  # Check if there's any text to add
                            paragraph.add_run(combined_text)

                            # Save the modified document
        result_doc.save(result_saved)
        output_path = result_saved.replace('.docx', '.pdf')
        fileRes = docxToPdf(result_saved, output_path)
        if fileRes:
            files_dict.append(f"batches/{batchInstance.batchNo}/taf-{last_index + 1}.pdf")
            setattr(doc, "taf", json.dumps(files_dict))
            doc.save()
        return True
    except Exception as e:
        print(f"Error occurred: {e}")
        return False


def IIFForm(userID, batchInstance, deligateCount, deliveryMethod, standard, trainingDate, student):
    try:
        userData = CustomUser.objects.get(id=userID)
        try:
            doc = BatchDoc.objects.get(batch=batchInstance)
        except BatchDoc.DoesNotExist:
            doc = BatchDoc.objects.create(batch=batchInstance)

        if hasattr(doc, "iif") and getattr(doc, "iif"):
            files_dict = json.loads(getattr(doc, "iif"))
        else:
            files_dict = []
        last_index = 0
        if files_dict:
            last_index = len(files_dict) - 1
        folder_name = str(batchInstance.batchNo)
        result_template = os.path.join("static/attachments", "IIF.docx")
        folder_path = os.path.join(settings.MEDIA_ROOT, "batches", folder_name)
        os.makedirs(folder_path, exist_ok=True)
        unique_filename = f'iif-{last_index + 1}.docx'
        result_saved = os.path.join(folder_path, unique_filename)

        shutil.copyfile(result_template, result_saved)
        result_doc = Document(result_saved)

        paragraph_formatting = {}
        for i, paragraph in enumerate(result_doc.paragraphs):
            paragraph_formatting[i] = {
                'text': paragraph.text,
                'style': paragraph.style,
                'font': [
                    (run.text, run.bold, run.italic, run.underline, run.font.name, run.font.color.rgb, run.font.size)
                    for run in paragraph.runs],
                'images': [run._element for run in paragraph.runs if
                           any(tag in run._element.xml for tag in ('<w:drawing>', '<wp:inline>'))]
            }

        for i, paragraph in enumerate(result_doc.paragraphs):

            for run in paragraph.runs:
                # Skip runs containing images
                if any(tag in run._element.xml for tag in ('<w:drawing>', '<wp:inline>')):
                    continue
                # Replace text within the run without altering its formatting
                run.text = run.text.replace('<courseDate>', trainingDate)
                run.text = run.text.replace('<deligateCount>', deligateCount)
                run.text = run.text.replace('<venue>', deliveryMethod)
                run.text = run.text.replace('<name>', userData.first_name)
                run.text = run.text.replace('<date>', date.today().strftime('%d/%m/%y'))
                if '<trainingType>' in run.text:
                    standards = Standards.objects.filter(standardName__in=standard).values_list('courseId',
                                                                                                'standardName')
                    # Combine the selected standard codes and names into a comma-separated string
                    standard_text = ", ".join([f"{courseId} {standardName}" for courseId, standardName in standards])
                    # new_paragraph = paragraph.insert_paragraph_before(standard_text)
                    run.text = run.text.replace('<trainingType>', f"{standard_text}")
                    # new_paragraph_format = new_paragraph.paragraph_format
                # Check and replace <signature> with the user's signature image
                if '<signature>' in run.text:
                    run.text = run.text.replace('<signature>', '')  # Remove placeholder

                    # Add the signature image
                    if userData.signature:  # Ensure the user has a signature uploaded
                        signature_path = os.path.join(settings.MEDIA_ROOT, userData.signature)
                        if os.path.isfile(signature_path):
                            # Convert the image to BytesIO for adding to the document
                            with open(signature_path, 'rb') as img_file:
                                image_stream = BytesIO(img_file.read())

                            # Add the image as a new run in the paragraph
                            new_run = paragraph.add_run()
                            new_run.add_picture(image_stream, width=Inches(1))

                            # Reapply formatting attributes
            paragraph.style = paragraph_formatting[i]['style']
            for run, (text, bold, italic, underline, font_name, color, size) in zip(paragraph.runs,
                                                                                    paragraph_formatting[i]['font']):
                # run.text = text
                run.bold = bold
                run.italic = italic
                run.underline = underline
                run.font.name = font_name
                run.font.color.rgb = color
                run.font.size = size
            # Restore images associated with the paragraph
            for image_element in paragraph_formatting[i]['images']:
                new_run = paragraph.add_run()
                new_run._element.clear()
                new_run._element.append(image_element)

        # Iterate through the table and replace text in existing rows
        for table in result_doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        combined_text = "".join(run.text for run in paragraph.runs)
                        for run in paragraph.runs:
                            run.text = ""

                        # Add the updated text as a single new run
                        if combined_text.strip():  # Check if there's any text to add
                            paragraph.add_run(combined_text)
        heading_row = table.rows[0]

        # Apply formatting to the first row (heading row)
        for cell in heading_row.cells:
            add_borders_to_cell(cell)  # Add borders to the heading cell
            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER  # Center text alignment
                for run in para.runs:
                    run.bold = True
                    run.font.size = Pt(11)
                    run.font.name = "Calibri"

        for entry in student:
            leadData = Leads.objects.get(id=entry)
            new_row = table.add_row()  # Adds a new row to the table

            for i, cell in enumerate(new_row.cells):
                # print(reference_row.cells[i])
                add_borders_to_cell(cell)
                for para in cell.paragraphs:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in para.runs:
                        run.font.size = Pt(11)
                        run.font.name = "Calibri"  # Set font style to Calibri
                add_padding_to_cell(cell, left=100, top=100, right=100, bottom=100)
                # Populate the new row with data
                new_row.cells[0].text = leadData.first_name + ' ' + leadData.last_name
                new_row.cells[1].text = leadData.email
                new_row.cells[2].text = leadData.phone

        # Save the modified document
        result_doc.save(result_saved)
        output_path = result_saved.replace('.docx', '.pdf')
        fileRes = docxToPdf(result_saved, output_path)
        if fileRes:
            files_dict.append(f"batches/{batchInstance.batchNo}/iif-{last_index + 1}.pdf")
            setattr(doc, "iif", json.dumps(files_dict))
            doc.save()
        return True
    except Exception as e:
        print(f"Error occurred: {e}")
        return False


def get_financial_year():
    current_date = datetime.now()

    if current_date.month < 4:
        start_year = current_date.year - 1
    else:
        start_year = current_date.year

    end_year = start_year + 1

    return f"{start_year}-{end_year}"


def build_reference_company_initials(company_name):
    words = re.findall(r'[A-Za-z0-9]+', company_name or '')
    initials = ''.join(word[0].upper() for word in words[:3] if word)
    return initials or 'NA'


def generate_reference_no(lead_id, tender_id, standard):
    standard = (standard or "").upper()
    if standard == "TENDER" and not tender_id:
        tender_id = lead_id
        lead_id = None

    if tender_id:
        source_obj = TenderDetails.objects.filter(id=tender_id).first()
        company_name = getattr(source_obj, "organization_name", "")
    else:
        source_obj = Leads.objects.filter(id=lead_id).first()
        company_name = getattr(source_obj, "company_name", "")

    company_initials = build_reference_company_initials(company_name)

    # ---------- EXISTING QUOTES COUNT ----------
    if tender_id:
        existing_count = CertificationQuotationForm.objects.filter(
            tender_id=tender_id,
            quotation_type__iexact=standard
        ).count()
    else:
        existing_count = CertificationQuotationForm.objects.filter(
            lead_id=lead_id,
            quotation_type__iexact=standard
        ).count()

    # ---------- SERIAL NUMBER ----------
    serial = str(existing_count + 1).zfill(3)

    # ---------- FINAL REFERENCE ----------
    return f"BSCIC/{company_initials}/{serial}"


# --- CORRECTED HELPER FUNCTION: Table Insertion ---
def insert_table_after_paragraph(paragraph, num_cols):
    """Inserts a new table element immediately after the given paragraph element with basic XML structure."""
    p_element = paragraph._element
    p_parent = p_element.getparent()
    p_idx = p_parent.index(p_element)

    # Create the XML element for the table (<w:tbl>)
    new_tbl = OxmlElement("w:tbl")

    # 1. Add Table Properties (<w:tblPr>)
    tblPr = OxmlElement('w:tblPr')
    # Use qn() for namespaced attributes w:w and w:type to avoid Invalid attribute name error
    tblPr.append(OxmlElement('w:tblW', {qn('w:w'): '8600', qn('w:type'): 'dxa'}))  # Full page width (approx)
    new_tbl.append(tblPr)

    # 2. Add Table Grid (<w:tblGrid>) - Essential for add_row()
    tblGrid = OxmlElement('w:tblGrid')
    col_width = str(int(8600 / num_cols))  # Divide total width among columns
    for _ in range(num_cols):
        gridCol = OxmlElement('w:gridCol')
        gridCol.set(qn('w:w'), col_width)
        tblGrid.append(gridCol)

    new_tbl.append(tblGrid)

    # Insert the table element right after the paragraph's position
    p_parent.insert(p_idx + 1, new_tbl)

    # Wrap the XML element in the high-level python-docx Table object
    return Table(new_tbl, paragraph.part)


def generate_quotation_doc(quotation_obj, form_json, convert_pdf=True):
    try:
        # --- 1. File & Path Setup ---
        TEMPLATE_MAP = {
            "ISO": "ISO_Quotation.docx",
            "FSSAI": "FSSAI_Quotation.docx",
            "CDSCO": "CDSCO_Quotation.docx",
            "MDR": "CDSCO_Quotation.docx",
            "TENDER": "Tender_Quotation.docx",
            "CERTIN": "CERTIN_Quotation.docx",
            "CEMARKING": "CEMARKING_Quotation.docx",
        }
        quotation_type = quotation_obj.quotation_type.upper()
        template_name = TEMPLATE_MAP.get(quotation_type, "ISO_Quotation.docx")
        template_path = os.path.join(settings.BASE_DIR, "static/attachments", template_name)

        folder_name = str(quotation_obj.lead_id) if quotation_obj.lead_id else f"Tender_{quotation_obj.tender_id}"
        output_dir = os.path.join(settings.MEDIA_ROOT, "Quotations", folder_name, "word")
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        ref_safe = str(form_json.get('reference_no', 'REF')).replace('/', '_')
        output_path = os.path.join(output_dir, f"Quotation_{quotation_type}_{ref_safe}_{timestamp}.docx")

        if not os.path.exists(template_path):
            print(f"[ERROR] Template not found at: {template_path}")
            return None

        shutil.copyfile(template_path, output_path)
        doc = Document(output_path)

        # --- 2. Call Type-Specific Generator ---
        if quotation_type == "ISO":
            generate_iso_part(doc, form_json)
        elif quotation_type == "FSSAI":
            generate_fssai_part(doc, form_json)
        elif quotation_type == "CEMARKING":
            generate_cemarking_part(doc, form_json)
        elif quotation_type == "MDR" or quotation_type == "CDSCO":
            generate_cdsco_part(doc, form_json)
        elif quotation_type == "CERTIN" or quotation_type == "CERTIN":
            generate_certin_part(doc, form_json)
        elif quotation_type == "TENDER" or quotation_type == "TENDER":
            generate_tender_part(doc, form_json)
        # Add more types here as needed

        # --- 3. Save DOCX & Convert to PDF ---
        doc.save(output_path)
        print(f"✅ Generated DOCX successfully: {output_path}")

        pdf_output = output_path.replace(".docx", ".pdf")
        if convert_pdf and not docxToPdf1(output_path, pdf_output):
            print("[ERROR] PDF Generation failed")
            return None

        return output_path, pdf_output

    except Exception as e:
        print(f"[ERROR] Exception in generate_quotation_doc: {e}")
        import traceback
        traceback.print_exc()
        return None


def generate_iso_part(doc, q):
    # Your existing ISO logic can go here
    fields = q.get("content", {}).get("fields", {})
    ref_safe = str(q.get('reference_no', 'REF')).replace('/', '_')

    # --- 2. Data Preparation (Nesting Fixes & New ref_line) ---
    content = q.get("content", {})
    fields = content.get("fields", {})
    tables_data = content.get("tables", {})

    acc_list = tables_data.get("accreditation", [])
    if not acc_list and "accreditation" in q:
        acc_list = q.get("accreditation", [])

    surv_2026_val = fields.get("surveillance_2026", q.get("surveillance_2026", ""))
    surv_2027_val = fields.get("surveillance_2027", q.get("surveillance_2027", ""))
    # 🎯 FIX: Extract ref_line (Checking both root and content level)
    ref_line_val = q.get("ref_line", "")
    if not ref_line_val:
        ref_line_val = fields.get("ref_line", "")

    # --- DEBUG: Print all collected data to console ---
    print("\n--- DEBUG QUOTATION DATA START ---")
    print(f"Ref Line (collected): {ref_line_val or 'MISSING'}")
    print(f"Scope (from fields): {fields.get('scope', 'MISSING')}")
    print(f"Accreditation List Count: {len(acc_list)}")
    print("--- DEBUG QUOTATION DATA END ---\n")
    # --- END DEBUG ---
    # --- 3. Paragraph Replacements ---
    replacements = {
        "Reference No": q.get("reference_no", ""),
        "Client Name": q.get("client_name", ""),
        "Company name": q.get("company_name", ""),
        "Date": q.get("date", ""),
        "Address": q.get("address", ""),
        "Dear Mr.": q.get("client_name", ""),
        # 🎯 FIX: Add Ref replacement for the line "Ref: [placeholder]"
        "Ref": ref_line_val,
        "No. of Locations": fields.get("locations", ""),
    }
    accreditation_para = None
    scope_para = None
    intro_para = None  # New variable to find the introductory paragraph

    intro_search_phrase = "We thank you for your confidence"
    for para in doc.paragraphs:
        # Identify key paragraphs before normal replacement
        if "Accreditation" in para.text:
            accreditation_para = para
            continue
        if "Scope:" in para.text:
            scope_para = para
            continue
        # 🎯 FIX: Identify the introductory paragraph
        if intro_search_phrase in para.text:
            intro_para = para
            # Do NOT continue, allow normal replacement (Ref: ...) to run if it is in the same loop
            # but Ref is usually a separate paragraph.
        # Normal text replacements
        for key, val in replacements.items():
            if val:
                pattern = re.compile(rf"(?i)(\b{re.escape(key)}\b[:\s\u00a0]*)(.*)", re.IGNORECASE | re.DOTALL)
                if pattern.search(para.text):
                    # Check if key is 'Ref' and value starts with 'Ref:' to avoid double Ref:Ref:
                    if key == "Ref" and val.lower().startswith("ref:"):
                        para.text = pattern.sub(r"\1 " + val.split(':', 1)[-1].strip(),
                                                para.text)  # Insert only the value after 'Ref:'
                    else:
                        para.text = pattern.sub(r"\1 " + val, para.text)
                    break
        # ---- Extract ALL standards ----
    all_standards = ""
    if ref_line_val:
        all_standards = (
            ref_line_val.replace("Ref:", "")
            .replace("ref:", "")
            .strip()
        )
    # ---- Replace inside INTRO paragraph (Run Safe Replacement) ----
    # -------------------------------
    # 🔥 FINAL — Replace Standard(s) inside Intro Paragraph
    # -------------------------------
    # ---------------------------------------------------------
    # 100% FIX → REMOVE OLD STANDARD LINE + WRITE NEW ONE
    # ---------------------------------------------------------
    if intro_para:
        # Split into lines
        lines = intro_para.text.split("\n")
        # Keep only lines that are NOT part of old intro/standards
        cleaned = [line for line in lines if not (line.startswith("We thank you") or "On the basis" in line)]
        # Create new intro
        std_text = ref_line_val.replace("Ref:", "").strip()
        new_intro = (
            "We thank you for your confidence shown in BSCIC.\n"
            "On the basis of the information received in our company profile Questionnaire, "
            f"we are pleased to offer you our best quote for your {std_text} Registration to BSCIC."
        )
        # Combine cleaned lines (if any) + new intro
        final_text = "\n".join(cleaned + [new_intro])
        # Rewrite paragraph safely
        for run in intro_para.runs:
            run.text = ""
        intro_para.runs[0].text = final_text

    # 4.1. Handle Scope
    if scope_para:
        key = "Scope"
        val = fields.get("scope", "")
        if val:
            pattern = re.compile(rf"(?i)(\b{re.escape(key)}\b[:\s\u00a0]*)(.*)", re.IGNORECASE | re.DOTALL)
            if pattern.search(scope_para.text):
                scope_para.text = pattern.sub(r"\1 " + val, scope_para.text)

    # 4.3. Insert Accreditation Table
    # 4.3. Insert Accreditation Table (Correct Position)
    # ---- 4.3. Insert Accreditation Table (Correct Position) ----
    if acc_list:

        # 1️⃣ Find Scope paragraph
        scope_para = None
        for para in doc.paragraphs:
            if "Scope:" in para.text:
                scope_para = para
                break
        if scope_para:
            NUM_COLS = 2
            # -------------------------------
            # 3️⃣ Remove Old Accreditation Label
            # -------------------------------
            old_label_para = None
            for para in doc.paragraphs:
                if "Accreditation" in para.text and "Scope" not in para.text:
                    old_label_para = para
                    break
            if old_label_para:
                old_label_para.text = ""
            # -------------------------------
            # 4️⃣ Insert NEW HEADING just below Scope
            # -------------------------------
            heading_para = insert_para_after(doc, scope_para, "Accreditation and Standards:")
            for run in heading_para.runs:
                run.font.bold = True
                run.font.size = Pt(12)
            # -------------------------------
            # 5️⃣ INSERT TABLE BELOW NEW HEADING
            # -------------------------------
            accreditation_table = insert_table_after_paragraph(heading_para, NUM_COLS)
            # Header
            hdr = accreditation_table.add_row().cells
            hdr[0].text = "Standard"
            hdr[1].text = "Accreditation Body"
            for c in hdr:
                for p in c.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in p.runs:
                        run.font.bold = True
                        run.font.size = Pt(11)
            # Rows
            for entry in acc_list:
                row_cells = accreditation_table.add_row().cells
                row_cells[0].text = entry.get('standard', '')
                row_cells[1].text = entry.get('accreditation', '')
                for c in row_cells:
                    for p in c.paragraphs:
                        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                        for run in p.runs:
                            run.font.size = Pt(10)

    # --- 5. Table Replacements (Fee Schedules - No change) ---

    # Helper function definition (Fill amount) remains the same and uses the correct 'fields' dict
    def fill_amount(table, process_name, amount_key):
        for row in table.rows:
            if len(row.cells) >= 2:
                if process_name.lower() in row.cells[1].text.lower():
                    target_cell = row.cells[-1]
                    target_cell.text = str(fields.get(amount_key, ""))
                    for p in target_cell.paragraphs:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        for run in p.runs:
                            run.font.size = Pt(10)

    if doc.tables:
        # Find and fill Main Fee Table
        for table in doc.tables:
            all_text = "".join([c.text for row in table.rows for c in row.cells]).lower()

            if "application fee" in all_text or "stage 1 fee" in all_text:
                main_table = table
                fill_amount(main_table, "application fee", "application_fee")
                fill_amount(main_table, "stage 1 fee", "stage1_fee")
                fill_amount(main_table, "stage 2 fee", "stage2_fee")
                fill_amount(main_table, "certification fee", "certification_fee")
                fill_amount(main_table, "total amount", "total_certification")
                break  # Stop after finding the main fee table
        # Find and fill Surveillance Fees
        surveillance_tables = []
        for table in doc.tables:
            all_text = "".join([c.text for row in table.rows for c in row.cells]).lower()
            # Assuming surveillance tables contain "First Annual Surveillance" in one of the cells
            if "first annual surveillance" in all_text:
                surveillance_tables.append(table)

        if len(surveillance_tables) >= 1:
            surv_1_table = surveillance_tables[0]
            if len(surv_1_table.rows) > 1:
                surv_1_table.rows[1].cells[-1].text = str(surv_2026_val)
        if len(surveillance_tables) >= 2:
            surv_2_table = surveillance_tables[1]
            if len(surv_2_table.rows) > 1:
                surv_2_table.rows[1].cells[-1].text = str(surv_2027_val)
    # ---------- 🔥 FILL MD INTO TABLE TEXT ----------
    stage1_md = fields.get("stage1_md", "0.00")
    stage2_md = fields.get("stage2_md", "0.00")
    surv_md = fields.get("surveillance_md", "0.00")

    def replace_md_text(cell, value):
        txt = cell.text
        # replace existing (xx.xx MDs)
        txt = re.sub(r"\(\s*\d+(\.\d+)?\s*MDs?\s*\)", f"({value} MDs)", txt)

        # if MDs text missing, append
        if "MDs" not in txt:
            txt += f" ({value} MDs)"

        cell.text = txt

    # --- LOOP ALL TABLES AND UPDATE LABELS ---
    for table in doc.tables:
        for row in table.rows:
            if len(row.cells) < 2:
                continue

            text = " ".join(c.text.lower() for c in row.cells)

            # Stage 1
            if "stage 1 fee" in text:
                replace_md_text(row.cells[1], stage1_md)

            # Stage 2
            if "stage 2 fee" in text:
                replace_md_text(row.cells[1], stage2_md)

            # Surveillance (applies on both surveillance tables)
            if "surveillance" in text:
                replace_md_text(row.cells[1], surv_md)

    manday_val = fields.get("manday_justification", "").strip()
    if manday_val:
        # Search for placeholder or a paragraph that starts with "Mandays Reduction Justification"
        for para in doc.paragraphs:
            if "{{MANDAYS_JUSTIFICATION}}" in para.text or "Mandays Reduction Justification" in para.text:
                para.text = f"Mandays Reduction Justification (if any): {manday_val}"
                break
    # --- 4.4. Populate B018 Registration Application table ---
    # --- 4.4. Populate B018 Registration Application table ---
    # --- 4.4. Populate B018 Registration Application table ---
    try:
        b018 = fields.get("b018", {})
        other_sites = tables_data.get("b018_other_sites", [])
        # Find the correct table in doc
        b018_table = None
        for table in doc.tables:
            full = " ".join([c.text.lower() for r in table.rows for c in r.cells])
            if "applicant (organisation)" in full:
                b018_table = table
                break
        if b018_table:
            # ---------------- DEBUG ----------------
            print("\n---- DEBUG B018 VALUES ----")
            print("B018 =", b018)
            print("Other Sites =", other_sites)
            print("---- END DEBUG ----\n")

            def normalize_b018_label(value):
                return re.sub(r"\s+", " ", str(value or "")).strip().lower()

            def find_b018_row(*labels):
                normalized_labels = [normalize_b018_label(label) for label in labels]
                for row in b018_table.rows:
                    if not row.cells:
                        continue
                    row_label = normalize_b018_label(row.cells[0].text)
                    if any(row_label == label or label in row_label for label in normalized_labels):
                        return row
                return None

            def set_b018_row_value(labels, value):
                row = find_b018_row(*labels)
                if row and len(row.cells) > 1:
                    row.cells[1].text = str(value or "")

            def format_b018_date(value):
                text = str(value or "").strip()
                if not text:
                    return ""
                for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
                    try:
                        return datetime.strptime(text, fmt).strftime("%d-%m-%Y")
                    except ValueError:
                        pass
                return text

            # ---------------------------------------
            # --- BASIC FIELDS ---
            b018_table.rows[0].cells[1].text = b018.get("company", "")
            b018_table.rows[1].cells[1].text = b018.get("address", "")
            b018_table.rows[2].cells[1].text = b018.get("phone", "")
            b018_table.rows[3].cells[1].text = b018.get("email", "")
            b018_table.rows[4].cells[1].text = b018.get("website", "")
            b018_table.rows[5].cells[1].text = b018.get("contact", "")
            # --- Registration Applied For ---
            reg = b018.get("registration_for", "")
            if reg:
                lines = [ln.strip() for ln in reg.split("\n") if ln.strip()]
                # Remove header line if present
                if lines and ("Accreditation" in lines[0] or "Standard" in lines[0]):
                    lines = lines[1:]
                formatted_list = []
                for line in lines:
                    parts = re.split(r"\t+|\s{2,}", line)
                    if len(parts) >= 2:
                        acc = parts[0].strip()
                        std = parts[1].strip()
                        formatted_list.append(f"{acc} – {std}")
                    else:
                        formatted_list.append(line.strip())
                # Join all lines with newline
                full_text = "\n".join(formatted_list)
                # Insert into Word cell
                cell = b018_table.rows[6].cells[1]
                # Clear old runs
                for p in cell.paragraphs:
                    for run in p.runs:
                        run.text = ""
                # Set multi-line text (Word supports newline)
                cell.text = full_text
            # --- Reference No ---
            b018_table.rows[7].cells[1].text = b018.get("reference_no", "")
            # --- Date ---
            b018_table.rows[8].cells[1].text = b018.get("date", "")
            # --- Scope ---
            b018_table.rows[9].cells[1].text = fields.get("scope", "")
            # --- Invoice Address ---
            b018_table.rows[10].cells[1].text = b018.get("invoice_address", "")
            # --- Payment No ---
            b018_table.rows[11].cells[1].text = b018.get("payment_number", "")
            # --- Amount ---
            b018_table.rows[12].cells[1].text = b018.get("payment_amount", "")
            # ===========================================================
            # OTHER SITES, TARGET DATE AND SITE COUNT
            # Use row labels instead of fixed row numbers because this
            # B018 table is edited often and row indexes shift easily.
            # ===========================================================
            if other_sites:
                lines = []
                for site in other_sites:
                    addr = str(site.get("address", "")).strip()
                    if addr:
                        lines.append(addr)
                set_b018_row_value(
                    ["Address of other sites under Registration", "Address of other sites"],
                    "\n".join(lines)
                )
            else:
                set_b018_row_value(
                    ["Address of other sites under Registration", "Address of other sites"],
                    ""
                )

            set_b018_row_value(
                ["Target for Registration Assessment", "Target Date"],
                format_b018_date(b018.get("target_date", ""))
            )
            set_b018_row_value(
                ["No of Site Location", "No. of Site Locations", "No of Site Locations"],
                b018.get("site_locations", "")
            )
    except Exception as e:
        print("[ERROR] B018 TABLE:", e)

    # Add your ISO-specific table/intro/accreditation logic here


def generate_fssai_part(doc, q):
    fields = q.get("content", {}).get("fields", {})

    # --- 1. Paragraph replacements (Corrected to preserve labels) ---
    replacements = {
        "Reference No": q.get("reference_no", ""),
        "Client Name": q.get("client_name", ""),
        "Company name": q.get("company_name", ""),
        "Address": q.get("address", ""),
        "Date": q.get("date", ""),
        "Scope": fields.get("scope", ""),
    }

    # एक नया रिप्लेसमेंट मैप बनाते हैं जहाँ हम मानते हैं कि
    # वर्ड डॉक्यूमेंट में 'Reference No' या 'Client Name' जैसा लेबल मौजूद है।
    # यहां हम मानते हैं कि लेबल खुद रिप्लेसमेंट key है।

    print("--- Replacing Paragraph Placeholders (Corrected Logic) ---")
    for para in doc.paragraphs:
        for key, val in replacements.items():
            if key in para.text:
                # लेबल को बनाए रखें और उसके बाद वैल्यू जोड़ें
                # उदाहरण: "Reference No" → "Reference No: BSCIC/FSSAI/..."
                para.text = f"{key}: {val}"
                print(f"  Replaced '{key}' with '{para.text}'")

    # --- 2. Fill Fee Schedule Table ---
    # टेबल रिप्लेसमेंट सही है क्योंकि यह सेल के टेक्स्ट को सीधे वैल्यू से बदलता है।
    print("\n--- Filling Fee Schedule Table (Logic is correct for cells) ---")
    for table in doc.tables:
        table_text = " ".join([c.text.lower() for r in table.rows for c in r.cells])
        print(f"  Checking Table with text: {table_text[:50]}...")

        if "third party food safety audit fee" in table_text:
            print("  Found the Fee Schedule Table.")

            # Get mandays value from JSON
            mandays_val = str(fields.get("manday", "0"))
            print(f"  Mandays Value to Insert: {mandays_val}")

            # 🔹 Find the correct cell containing "(0.00 MDs)" dynamically
            for row in table.rows:
                for cell in row.cells:
                    if "(0.00 MDs)" in cell.text:
                        original_text = cell.text
                        cell.text = re.sub(r"\(\s*[\d\.]+\s*MDs\)", f"({mandays_val} MDs)", cell.text)
                        print(f"  Updated Mandays in cell: '{cell.text}' (was '{original_text}')")
                        # Fill last cell in the same row with audit fee
                        fee_value = str(fields.get("audit_fee", ""))
                        row.cells[-1].text = fee_value
                        print(f"  Set Audit Fee (Last Cell) to: {fee_value}")
                        break  # Stop after updating the first matching cell

            # Row 2 → GST Payable (last cell)
            if len(table.rows) > 2:
                gst_value = str(fields.get("gst_fee", ""))
                table.rows[2].cells[-1].text = gst_value
                print(f"  Set GST Fee (Row 2, Last Cell) to: {gst_value}")

            # Row 3 → Total Amount (last cell)
            if len(table.rows) > 3:
                total_value = str(fields.get("total_fee", ""))
                table.rows[3].cells[-1].text = total_value
                print(f"  Set Total Fee (Row 3, Last Cell) to: {total_value}")

            break  # Stop after filling this table


def replace_after_label(paragraph, label, value):
    text = paragraph.text
    if label in text:
        def repl(m):
            return m.group(1) + str(value)

        paragraph.text = re.sub(
            rf"({re.escape(label)}\s*)(.*)",
            repl,
            text
        )
        print(f"Updated → {paragraph.text}")


def generate_cemarking_part(doc, q):
    fields = q.get("content", {}).get("fields", {})

    contact_person = q.get("client_name", "")
    company = q.get("company_name", "")
    address = q.get("address", "")
    refno = q.get("reference_no", "")
    date = q.get("date", "")

    product_type = fields.get("product_type", "")
    directive = fields.get("directive", "")
    standard = fields.get("standard", "")
    locations = fields.get("locations", "")
    site_locations = fields.get("site_locations", "")

    print("\n--- Updating CE-Marking Letter ---")
    replacements = {
        "Reference No": q.get("reference_no", ""),
        "Contact Person": q.get("client_name", ""),
        "Address": q.get("address", ""),
        "Date": q.get("date", ""),
        "Product Type": fields.get("product_type", ""),
        "Related to Directive(s)": fields.get("directive", ""),
        "Standard": fields.get("standard", ""),
        "No. of Locations": fields.get("locations", ""),
        "No. of Site Locations": fields.get("site_locations", ""),
    }
    for para in doc.paragraphs:
        for key, val in replacements.items():
            if key in para.text:
                para.text = f"{key}: {val}"
                print(f"  Replaced '{key}' with '{para.text}'")

    # =======================
    #  TABLE — FEE SECTION
    # =======================
    amount = str(fields.get("amount", "0"))
    gst = str(fields.get("gst", "0"))
    total = str(fields.get("total", "0"))

    print("\n--- Updating Fee Table ---")

    for table in doc.tables:
        table_text = " ".join(c.text.lower() for r in table.rows for c in r.cells)

        if "ce-marking fee" in table_text and "gst" in table_text:
            print("  Found CE Fee Table")

            for row in table.rows:
                row_text = " ".join(c.text.lower() for c in row.cells)

                if "ce-marking fee" in row_text:
                    row.cells[-1].text = amount
                    print("  CE Amount →", amount)

                elif "gst" in row_text:
                    row.cells[-1].text = gst
                    print("  GST →", gst)

                elif "total" in row_text:
                    row.cells[-1].text = total
                    print("  Total →", total)

            break


def generate_cdsco_part(doc, q):
    fields = q.get("content", {}).get("fields", {})
    tables_data = q.get("content", {}).get("tables", {})  # MDR fees etc.
    devices_data = q.get("content", {}).get("tables", []).get("devices", [])  # List of devices

    # --- 1. Paragraph replacements ---
    replacements = {
        "Reference No": q.get("reference_no", ""),
        "Client Name": q.get("client_name", ""),
        "Company name": q.get("company_name", ""),
        "Address": q.get("address", ""),
        "Date": q.get("date", ""),
        "No. of Locations": fields.get("locations", "one"),
        "File No": fields.get("mdr_file_number", ""),
    }

    # Paragraph text replacements
    for para in doc.paragraphs:
        for key, val in replacements.items():
            if key in para.text:
                # Keep label + add value
                para.text = para.text.replace(key, f"{key}: {val}")

    # --- 2. Fee Schedule Table ---
    # --- 2. Fee Schedule Table ---
    # --- Fee Schedule Table: Populate Mandays and Amount ---
    for table in doc.tables:
        table_text = " ".join([c.text.lower() for r in table.rows for c in r.cells])

        if "pre-visit" in table_text:
            print("Found Fee Schedule Table.")

            # Row mapping
            fee_rows = ["pre_visit", "tech", "qms", "report"]

            for idx, fee_key in enumerate(fee_rows, start=1):
                row = table.rows[idx]

                # Fetch values from JSON
                mandays_val = str(tables_data.get("mdr_fees", {}).get(fee_key, {}).get("mandays", "0"))
                rate_val = str(tables_data.get("mdr_fees", {}).get(fee_key, {}).get("rate", "0"))
                amount_val = str(tables_data.get("mdr_fees", {}).get(fee_key, {}).get("amount", "0"))

                print(f"Row {idx} ({fee_key}): Mandays={mandays_val}, Rate={rate_val}, Amount={amount_val}")

                # Populate Columns
                row.cells[2].text = mandays_val  # Man-day column
                row.cells[3].text = rate_val  # Man-day Cost column
                row.cells[4].text = amount_val  # Amount column

                print(f" → Updated Row {idx}: [{row.cells[2].text}] [{row.cells[3].text}] [{row.cells[4].text}]")

            print("Fee Schedule Table updated successfully.\n")
            break

    # --- 3. Devices Table ---
    # --- Devices Table Populate ---
    print("\n--- DEBUG: Starting Devices Table Population ---")
    print(f"Devices JSON Received: {devices_data}\n")

    for table in doc.tables:
        table_text = " ".join([c.text.lower() for r in table.rows for c in r.cells])
        print(f"Checking Table: {table_text[:60]}...")

        if "generic name of device" in table_text:
            print("\nFound Devices Table.")

            # Clear existing rows except header
            existing_row_count = len(table.rows)
            for i in range(existing_row_count - 1, 0, -1):
                table._tbl.remove(table.rows[i]._tr)

            print(f"Cleared existing device rows. Rows before: {existing_row_count}, After: 1\n")

            # Add device rows
            if not devices_data:
                print("WARNING: devices_data is EMPTY. No device rows will be added.")
            else:
                print(f"Adding {len(devices_data)} device rows...\n")

            for idx, device in enumerate(devices_data, start=1):
                # Debug: print device object received from JSON
                print(f"Device {idx} JSON: {device}")

                row_cells = table.add_row().cells

                # Fill columns with debug prints
                row_cells[0].text = str(idx)
                print(f" → S.No: {idx}")

                row_cells[1].text = device.get("generic_name", "")
                print(f" → Generic Name: {row_cells[1].text}")

                row_cells[2].text = device.get("brand_name", "")
                print(f" → Brand Name: {row_cells[2].text}")

                row_cells[3].text = device.get("notified_category", "")
                print(f" → Notified Category: {row_cells[3].text}")

                row_cells[4].text = device.get("class_of_device", "")
                print(f" → Class of Device: {row_cells[4].text}\n")

            print(f"Devices Table populated with {len(devices_data)} rows.\n")
            break

    print("--- DEBUG: Devices Table Processing Completed ---\n")


def insert_paragraph_after(paragraph, text="", style=None):
    """
    Insert and return a new Paragraph after the given paragraph.
    Works with python-docx by manipulating the underlying XML element.
    """
    # create new <w:p> element
    new_p = OxmlElement("w:p")
    # insert after the current paragraph element
    paragraph._p.addnext(new_p)
    # build a Paragraph object around it
    new_para = Paragraph(new_p, paragraph._parent)
    if style:
        try:
            new_para.style = style
        except Exception:
            pass
    if text:
        new_para.add_run(text)
    return new_para


def insert_row_after(row):
    """Utility: Insert a full new row after the given row."""
    new_row = OxmlElement("w:tr")
    row._tr.addnext(new_row)
    return new_row


def generate_certin_part(doc, q):
    print("\n========== GENERATING CERT-IN DOCUMENT ==========\n")

    fields = q.get("content", {}).get("fields", {})
    tables_data = q.get("content", {}).get("tables", {})
    activities = tables_data.get("activities", [])

    print("JSON Activities Received:", activities)

    # ----------- 1) PARAGRAPH REPLACEMENTS -----------
    print("\n--- Replacing Paragraph Placeholders (No extra colon) ---")

    label_map = {
        "Reference No:": q.get("reference_no", ""),
        "Company name:": q.get("company_name", ""),
        "Client Name:": q.get("client_name", ""),
        "Date:": q.get("date", ""),
        "Scope:": fields.get("ref_line", ""),
        "Classification:": "Confidential",
        "Document Title:": "PROPOSAL FOR SECURITY AUDIT",
    }

    for para in doc.paragraphs:
        for label, val in label_map.items():
            if label in para.text:
                print(f"Updating '{label}' → '{val}'")
                para.text = f"{label} {val}"

        # ----------- 2) COMMERCIALS TABLE (MULTIPLE ACTIVITIES) -----------
        print("\n--- Processing COMMERCIALS Table ---")

    # total price = sum of activities
    total_price = sum(float(a.get("price", 0)) for a in activities)
    gst_amount = round(total_price * 0.18, 2)
    grand_total = round(total_price + gst_amount, 2)

    for table in doc.tables:
        table_text = " ".join([c.text.lower() for r in table.rows for c in r.cells])

        if "price in inr" in table_text:
            print("Found Commercials Table!")

            header = table.rows[0]
            first_data_row = table.rows[1]  # Security Audit row

            # STEP 1: REMOVE original rows except header
            while len(table.rows) > 1:
                table._tbl.remove(table.rows[1]._tr)

            print("Cleared existing commercial rows.")

            # STEP 2: ADD ALL ACTIVITIES
            for idx, act in enumerate(activities, start=1):
                tr = table.add_row()
                tr.cells[0].text = act.get("activity", "")
                tr.cells[1].text = str(act.get("price", "0"))
                print(f" → Added Activity Row: {act.get('activity')} = {act.get('price')}")

            # STEP 3: ADD GST ROW
            gst_row = table.add_row()
            gst_row.cells[0].text = "GST (18%)"
            gst_row.cells[1].text = str(gst_amount)
            print(" → GST Row Added")

            # STEP 4: ADD TOTAL ROW
            total_row = table.add_row()
            total_row.cells[0].text = "TOTAL"
            total_row.cells[1].text = str(grand_total)
            print(" → TOTAL Row Added")

            break

    # ----------- 3) INSERT ACTIVITIES IN SCOPE SECTION -----------
    print("\n--- Inserting Activities in Scope Section ---")


def generate_tender_part(doc, q):
    print("\n========== GENERATING TENDER DOCUMENT ==========\n")

    fields = q.get("content", {}).get("fields", {})
    tables_data = q.get("content", {}).get("tables", {})
    tender_rows = tables_data.get("tender_rows", [])
    grand_total = fields.get("grand_total", "")

    # -----------------------------------------------------------
    # 1) PARAGRAPH REPLACEMENTS
    # -----------------------------------------------------------
    replacements = {
        "Ref. Budgetary Quotation for": fields.get("ref_line", ""),
        "Ref No.": q.get("reference_no", ""),
        "Date:": q.get("date", ""),
        "To,": "",
    }

    for para in doc.paragraphs:
        for key, val in replacements.items():
            if key in para.text:
                para.text = f"{key} {val}"

    # Insert company after "To,"
    for para in doc.paragraphs:
        if "To," in para.text:
            insert_paragraph_after(para, q.get("company_name", ""))
            break
    ref_line = fields.get("ref_line", "")
    print(ref_line)

    for para in doc.paragraphs:
        if "best quote for your" in para.text.lower():
            original = para.text
            print("FOUND target paragraph:", original)

            # Replace ellipsis (…) and 3+ dots
            new_text = re.sub(r"(…|\.{3,})", ref_line, original)

            # Remove any trailing dots after ref_line
            new_text = re.sub(rf"{re.escape(ref_line)}\.*$", ref_line, new_text)

            # Clean double spaces
            new_text = re.sub(r"\s{2,}", " ", new_text)

            print(" → Cleaned Paragraph:", new_text)

            para.text = new_text
            break
    # -----------------------------------------------------------
    # 2) TENDER TABLE
    # -----------------------------------------------------------
    print("\n--- Processing Tender Table ---")

    for table in doc.tables:
        table_text = " ".join([c.text.lower() for r in table.rows for c in r.cells])

        if "name of work" in table_text and "rate" in table_text:
            print("Tender Table Found!")

            # Debug actual structure
            print("\nDEBUG STRUCTURE:")
            for i, r in enumerate(table.rows):
                print(f"Row {i}: {len(r.cells)} cells")

            # Clear existing rows except header
            while len(table.rows) > 1:
                table._tbl.remove(table.rows[1]._tr)

            # Detect real column count in data rows
            col_count = len(table.rows[0].cells)
            print("Detected Columns =", col_count)

            # FIX: If table has 7 cells, ignore last cell
            def cell(row, idx):
                if idx < len(row.cells):
                    return row.cells[idx]
                return row.cells[-1]

            # Populate rows
            for idx, item in enumerate(tender_rows, start=1):
                tr = table.add_row()

                cell(tr, 0).text = str(idx)
                cell(tr, 1).text = item.get("name", "")
                cell(tr, 2).text = "Job"
                cell(tr, 3).text = item.get("qty", "")
                cell(tr, 4).text = item.get("rate", "")
                cell(tr, 5).text = item.get("amount", "")

                print(f" → Added Row {idx}")

            # Grand Total
            tr = table.add_row()
            cell(tr, 0).merge(cell(tr, 4))
            cell(tr, 0).text = "Grand Total (including GST 18%)"
            cell(tr, 5).text = str(grand_total)

            print(" → Grand Total Added:", grand_total)
            break


def attach_signature_stamp_and_regenerate(quotation, signature=None, stamp=None):
    try:
        from django.core.files.storage import default_storage
        from docx import Document
        from docx.shared import Inches
        import os, json
        from datetime import datetime
        from django.conf import settings

        if not quotation.word_file:
            return False, "Base Word file missing."

        word_path = quotation.word_file.path
        if not os.path.exists(word_path):
            signed_fallback = os.path.join(
                os.path.dirname(word_path),
                f"signed_{os.path.basename(word_path)}"
            )
            if os.path.exists(signed_fallback):
                word_path = signed_fallback
            else:
                return False, f"Base Word file not found: {quotation.word_file.name}"

        doc = Document(word_path)

        # ---------------------------
        # Utility → Find cell & insert image + return saved path
        # ---------------------------
        def add_image_to_cell(search_text, image_file, folder_name):
            if not image_file:
                return None

            folder = os.path.join("Quotations", str(quotation.lead_id), folder_name)
            abs_folder = os.path.join(settings.MEDIA_ROOT, folder)
            os.makedirs(abs_folder, exist_ok=True)

            save_path = default_storage.save(f"{folder}/{image_file.name}", image_file)
            full_path = os.path.join(settings.MEDIA_ROOT, save_path)

            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if search_text in cell.text:
                            p = cell.paragraphs[0]

                            new_p = p.insert_paragraph_before()
                            new_p.alignment = 1  # center

                            run = new_p.add_run()
                            run.add_picture(full_path, width=Inches(1.4), height=Inches(0.7))

                            p.alignment = 1
                            return save_path

            return save_path  # even if not inserted, we return saved path

        # ---------------------------
        # PLACE IMAGES
        # ---------------------------
        sig_path = None
        stamp_path = None

        if signature:
            sig_path = add_image_to_cell("Client Signature", signature, "signature")

        if stamp:
            stamp_path = add_image_to_cell("Company Stamp", stamp, "stamp")

        # ---------------------------
        # PATHS
        # ---------------------------
        folder = str(quotation.lead_id)
        out_dir = os.path.join(settings.MEDIA_ROOT, "Quotations", folder, "word")
        os.makedirs(out_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        new_word_path = os.path.join(out_dir, f"signed_q{quotation.id}_{timestamp}.docx")
        doc.save(new_word_path)

        new_pdf_path = new_word_path.replace(".docx", ".pdf")

        # ---------------------------
        # CONVERT TO PDF
        # ---------------------------
        from home.utils import docxToPdf1
        if not docxToPdf1(new_word_path, new_pdf_path):
            return False, "Signed quotation generated, but PDF conversion failed."

        # ---------------------------
        # UPDATE MODEL
        # ---------------------------
        old_word_path = word_path
        old_pdf_path = quotation.pdf_file.path if quotation.pdf_file else None

        quotation.word_file.name = os.path.relpath(new_word_path, settings.MEDIA_ROOT).replace(os.sep, "/")
        quotation.pdf_file.name = os.path.relpath(new_pdf_path, settings.MEDIA_ROOT).replace(os.sep, "/")

        update_list = ["word_file", "pdf_file", "status"]

        if sig_path:
            quotation.signature_file.name = sig_path
            update_list.append("signature_file")

        if stamp_path:
            quotation.stamp_file.name = stamp_path
            update_list.append("stamp_file")

        quotation.status = 2
        quotation.save(update_fields=update_list)

        # ---------------------------
        # DELETE OLD FILES AFTER DB SAVE
        # ---------------------------
        for old_path in (old_word_path, old_pdf_path):
            try:
                if old_path and os.path.exists(old_path) and os.path.abspath(old_path) not in {
                    os.path.abspath(new_word_path),
                    os.path.abspath(new_pdf_path),
                }:
                    os.remove(old_path)
            except Exception as cleanup_error:
                print("Signed quotation cleanup warning:", cleanup_error)

        return True, "Signature & Stamp added successfully."

    except Exception as e:
        print("ERROR attach_signature_stamp_and_regenerate:", e)
        return False, str(e)


# ==================== Onboarded Auditor Filter Functions ====================

def get_onboarded_auditor_ids():
    """
    Get a list of UNIQUE CustomUser IDs for all onboarded auditors.
    Returns only auditors whose AuditorApplication has status='ONBOARDED'.
    Ensures each auditor ID appears only once (no duplicates).

    Returns:
        List of unique CustomUser IDs (integers)
    """
    try:
        from home.models.auditor_models.onboarding_models import AuditorApplication
        from django.db.models import Q

        valid_status_q = Q(status='ONBOARDED') | Q(status='ACCOUNT_CREATED_STEP4', operational_status='TRAINEE')

        # First collect explicitly linked auditor_user_account IDs
        linked_ids = list(
            AuditorApplication.objects.filter(valid_status_q)
            .values_list('auditor_user_account_id', flat=True)
            .exclude(auditor_user_account_id__isnull=True)
            .distinct()
        )

        # Next, for any ONBOARDED applications that do not have a linked user,
        # attempt to resolve by matching the application email to an existing CustomUser
        unresolved_emails = list(
            AuditorApplication.objects.filter(valid_status_q, auditor_user_account_id__isnull=True)
            .values_list('email', flat=True)
            .exclude(email__isnull=True)
            .distinct()
        )

        resolved_ids = []
        if unresolved_emails:
            resolved_ids = list(
                CustomUser.objects.filter(email__in=unresolved_emails, user_type__icontains='7')
                .values_list('id', flat=True)
                .distinct()
            )

        # Combine and deduplicate
        final_ids = list(dict.fromkeys(list(linked_ids) + list(resolved_ids)))
        if resolved_ids and not linked_ids:
            # Helpful log for admins: ONBOARDED applications exist but were not linked to user accounts
            print(
                "NOTICE: Some ONBOARDED AuditorApplication records were not linked to a user account; resolved by email match:",
                resolved_ids)

        return final_ids
    except Exception as e:
        print(f"ERROR in get_onboarded_auditor_ids: {str(e)}")
        return []


def get_onboarded_auditors():
    """
    QuerySet of onboarded auditors (CustomUser, user_type 7).

    Includes users linked to AuditorApplication with status ONBOARDED, or
    ACCOUNT_CREATED_STEP4 with operational_status TRAINEE (B012/B019 pickers).

    Annotates ``aq_operational_status`` from the linked application when available.
    """
    try:
        from django.db.models import CharField, OuterRef, Q, Subquery
        from home.models.auditor_models.onboarding_models import AuditorApplication

        onboarded_ids = get_onboarded_auditor_ids()
        if not onboarded_ids:
            return CustomUser.objects.filter(user_type__icontains='7').none()

        valid_app = AuditorApplication.objects.filter(
            Q(status='ONBOARDED') | Q(status='ACCOUNT_CREATED_STEP4', operational_status='TRAINEE')
        )
        operational_subquery = valid_app.filter(
            Q(auditor_user_account_id=OuterRef('pk')) | Q(email__iexact=OuterRef('email'))
        ).order_by('-updated_at').values('operational_status')[:1]

        return (
            CustomUser.objects.filter(id__in=onboarded_ids, user_type__icontains='7')
            .annotate(aq_operational_status=Subquery(operational_subquery, output_field=CharField()))
            .order_by('first_name', 'last_name', 'username')
        )
    except Exception as e:
        print(f"ERROR in get_onboarded_auditors: {str(e)}")
        return CustomUser.objects.filter(user_type__icontains='7').none()


def get_onboarded_team_leaders():
    """
    Get a QuerySet of onboarded team leaders (CustomUser objects).
    Only returns team leaders whose AuditorApplication has status='ONBOARDED'.
    Returns empty QuerySet if no onboarded team leaders exist.

    Returns:
        QuerySet of CustomUser objects (onboarded team leaders only)
    """
    try:
        from django.db.models import Q
        onboarded_ids = get_onboarded_auditor_ids()

        if onboarded_ids:
            return CustomUser.objects.filter(
                id__in=onboarded_ids,
                type='Team Leader'
            ).order_by('first_name', 'last_name', 'username')
        else:
            # No onboarded team leaders - return empty QuerySet
            return CustomUser.objects.filter(type='Team Leader').none()
    except Exception as e:
        print(f"ERROR in get_onboarded_team_leaders: {str(e)}")
        # Fallback: return empty QuerySet on error
        return CustomUser.objects.filter(type='Team Leader').none()


# ==================== B004 PDF Generation Functions ====================

def _prepare_b004_schedule_rows_for_pdf_template(b004_instance):
    rows = (b004_instance.audit_schedule or {}).get('rows', [])
    prepared_rows = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        if not any(str(row.get(field) or '').strip() for field in ('date', 'process', 'auditor', 'time')):
            continue
        prepared_rows.append(
            {
                'formatted_date': _format_b004_schedule_date(row.get('date')),
                'process': row.get('process') or '',
                'auditor': row.get('auditor') or '',
                'time': row.get('time') or '',
            }
        )
    return prepared_rows


def _b004_blank_schedule_rows_count(prepared_rows, minimum_rows=14):
    return max(minimum_rows - len(prepared_rows), 0)


def _generate_b004_pdf_from_template(b004_instance, output_path=None):
    """Render B004 PDF from HTML template so output mirrors the standard form layout.

    Prefer WeasyPrint for better CSS support (closer to browser print). Fall back
    to xhtml2pdf (pisa) if WeasyPrint is not available.
    """
    try:
        # Try WeasyPrint first
        from weasyprint import HTML, CSS
        have_weasy = True
    except Exception:
        have_weasy = False

    if not have_weasy:
        # Fall back to xhtml2pdf (pisa)
        global pisa
        if pisa is None:
            try:
                from xhtml2pdf import pisa as imported_pisa
                pisa = imported_pisa
            except Exception as exc:
                print(f"ERROR importing xhtml2pdf for B004 PDF: {exc}")
                return None

    try:
        objectives = b004_instance.audit_objectives or {}
        logo_path = os.path.join(settings.BASE_DIR, 'static', 'img', 'logo.jpg')
        schedule_rows = _prepare_b004_schedule_rows_for_pdf_template(b004_instance)
        context = {
            'form_instance': b004_instance,
            'objectives': objectives,
            'schedule_rows': schedule_rows,
            'b004_blank_schedule_rows': range(_b004_blank_schedule_rows_count(schedule_rows)),
            'b004_logo_src': logo_path,
        }

        html = render_to_string('pages/auditorQualification/B04_pdf.html', context)

        if have_weasy:
            try:
                base_url = settings.BASE_DIR
                if output_path:
                    HTML(string=html, base_url=base_url).write_pdf(target=output_path)
                    return True
                pdf_bytes = HTML(string=html, base_url=base_url).write_pdf()
                return BytesIO(pdf_bytes)
            except Exception as exc:
                print(f"WeasyPrint failed for B004 PDF: {exc}")
                # fall through to pisa fallback if available

        # Pisa fallback
        try:
            if output_path:
                with open(output_path, 'wb') as output_file:
                    pisa_status = pisa.CreatePDF(src=html, dest=output_file, encoding='utf-8')
                return False if pisa_status.err else True

            pdf_buffer = BytesIO()
            pisa_status = pisa.CreatePDF(src=html, dest=pdf_buffer, encoding='utf-8')
            if pisa_status.err:
                return None

            pdf_buffer.seek(0)
            return pdf_buffer
        except Exception as exc:
            print(f"ERROR rendering B004 template PDF with pisa: {exc}")
            return None
    except Exception as exc:
        print(f"ERROR rendering B004 template PDF: {exc}")
        return None


def generate_b004_pdf(b004_instance, output_path=None):
    """
    Generate a professional PDF for B004 Audit Plan using ReportLab

    Args:
        b004_instance: B004AuditPlan model instance
        output_path: Optional file path to save PDF. If None, returns BytesIO object

    Returns:
        BytesIO object if output_path is None, otherwise True/False
    """
    template_pdf = _generate_b004_pdf_from_template(b004_instance, output_path=output_path)
    if template_pdf:
        return template_pdf

    # B004 is a controlled company format. Do not return the legacy ReportLab
    # fallback because it uses the old shortened layout and confuses users.
    return False if output_path else None

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Table as RLTable, TableStyle, Paragraph, Spacer, PageBreak
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

        # Prepare output
        if output_path:
            pdf_file = SimpleDocTemplate(output_path, pagesize=letter, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
        else:
            pdf_buffer = BytesIO()
            pdf_file = SimpleDocTemplate(pdf_buffer, pagesize=letter, topMargin=0.5 * inch, bottomMargin=0.5 * inch)

        # Styles
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#172033'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#172033'),
            spaceAfter=10,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        )

        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#243044'),
            spaceAfter=6,
            alignment=TA_LEFT
        )

        # Build PDF content
        story = []

        # Title
        story.append(Paragraph("B004 AUDIT PLAN", title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Client Details Section
        story.append(Paragraph("CLIENT DETAILS", heading_style))

        client_data = [
            ['Field', 'Value'],
            ['Prepared On', _format_b004_date(b004_instance.prepared_on)],
            ['Company Name', b004_instance.company_name or '-'],
            ['Address', b004_instance.address or '-'],
            ['Temporary Sites', b004_instance.temporary_sites_to_visit or '-'],
            ['COID', b004_instance.coid or '-'],
            ['CPN', b004_instance.cpn or '-'],
            ['ARN', b004_instance.arn or '-'],
            ['Operating Shift(s)', b004_instance.operating_shifts or '-'],
            ['MS Standards', b004_instance.ms_standards or '-'],
            ['Client Representative', b004_instance.client_representative or '-'],
        ]

        client_table = RLTable(client_data, colWidths=[2 * inch, 4 * inch])
        client_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#172033')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#d0d5dd')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))

        story.append(client_table)
        story.append(Spacer(1, 0.2 * inch))

        # Audit Summary Section
        story.append(Paragraph("AUDIT SUMMARY", heading_style))

        summary_data = [
            ['Field', 'Value'],
            ['Opening Meeting', _format_b004_datetime(b004_instance.opening_meeting)],
            ['Closing Meeting', _format_b004_datetime(b004_instance.closing_meeting)],
            ['Audit Plan Man Day', b004_instance.audit_plan_man_day or '-'],
            ['Audit Cycle', b004_instance.audit_cycle or '-'],
            ['SPA Reason', b004_instance.spa_reason or '-'],
            ['Audit Mode', b004_instance.audit_mode or '-'],
            ['ICT Tools', b004_instance.ict_tools or '-'],
            ['Audit Scope', b004_instance.audit_scope or '-'],
        ]

        summary_table = RLTable(summary_data, colWidths=[2 * inch, 4 * inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#172033')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#d0d5dd')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))

        story.append(summary_table)
        story.append(Spacer(1, 0.2 * inch))

        # Audit Team Section
        story.append(Paragraph("AUDIT TEAM", heading_style))

        team_data = [
            ['Role', 'Name'],
            ['Team Leader', b004_instance.team_leader or '-'],
            ['Technical Expert', b004_instance.technical_expert or '-'],
            ['Co-Auditor(s)', b004_instance.co_auditors or '-'],
            ['Audit Observer', b004_instance.audit_observer or '-'],
        ]

        team_table = RLTable(team_data, colWidths=[2 * inch, 4 * inch])
        team_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#172033')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#d0d5dd')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))

        story.append(team_table)
        story.append(Spacer(1, 0.2 * inch))

        # Audit Objectives Section
        story.append(Paragraph("AUDIT OBJECTIVES", heading_style))

        objectives = b004_instance.audit_objectives or {}
        objective_items = []

        if objectives.get('stage1'):
            objective_items.append('• Stage 1 Audit')
        if objectives.get('stage2'):
            objective_items.append('• Stage 2 Audit')
        if objectives.get('surveillance'):
            objective_items.append('• Surveillance Audit')
        if objectives.get('recertification'):
            objective_items.append('• Recertification')
        if objectives.get('spa'):
            objective_items.append('• SPA Audit')

        if objective_items:
            story.append(Paragraph('<br/>'.join(objective_items), normal_style))
        else:
            story.append(Paragraph('No objectives selected', normal_style))

        story.append(Spacer(1, 0.2 * inch))

        # Audit Schedule Section
        story.append(Paragraph("AUDIT SCHEDULE", heading_style))

        schedule_rows = (b004_instance.audit_schedule or {}).get('rows', [])
        schedule_data = [['Date', 'Function/Process', 'Allocated Auditor', 'Time']]

        for row in schedule_rows:
            if isinstance(row, dict):
                schedule_data.append([
                    _format_b004_schedule_date(row.get('date')),
                    row.get('process') or '-',
                    row.get('auditor') or '-',
                    row.get('time') or '-',
                ])

        if len(schedule_data) == 1:
            schedule_data.append(['', '', '', ''])

        schedule_table = RLTable(schedule_data, colWidths=[1.2 * inch, 2 * inch, 1.5 * inch, 1.3 * inch])
        schedule_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#172033')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#d0d5dd')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))

        story.append(schedule_table)
        story.append(Spacer(1, 0.2 * inch))

        # Legal Requirements
        if b004_instance.legal_requirements:
            story.append(Paragraph("LEGAL & OTHER REQUIREMENTS", heading_style))
            story.append(Paragraph(b004_instance.legal_requirements, normal_style))
            story.append(Spacer(1, 0.2 * inch))

        # Special Notes
        if b004_instance.special_notes:
            story.append(Paragraph("SPECIAL NOTES", heading_style))
            story.append(Paragraph(b004_instance.special_notes, normal_style))

        # Build PDF
        pdf_file.build(story)

        if output_path:
            return True
        else:
            pdf_buffer.seek(0)
            return pdf_buffer

    except Exception as e:
        print(f"ERROR in generate_b004_pdf: {str(e)}")
        return False if output_path else None


def _format_b004_date(value):
    """Format date for PDF display"""
    return value.strftime("%d/%m/%Y") if value else "-"


def _format_b004_datetime(value):
    """Format datetime for PDF display"""
    return value.strftime("%d/%m/%Y %H:%M") if value else "-"


def _format_b004_schedule_date(value):
    """Normalize schedule row dates for PDF output."""
    if not value:
        return "-"

    text_value = str(value).strip()
    if not text_value:
        return "-"

    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text_value, fmt).strftime("%d/%m/%Y")
        except ValueError:
            continue

    return text_value
