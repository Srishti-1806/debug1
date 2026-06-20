from django.contrib import messages
from django.http import  JsonResponse
from django.shortcuts import render, redirect
from home.models import CustomUser,Leads,ServiceProvider,TrainingQuotation,TrainingQuotationItems
import json
import logging
from home.utils  import mailSend,get_financial_year,generate_unique_filename
from django.conf import settings
import os
import base64

logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)


FINANCIAL_YEAR = get_financial_year()

def addPaymentRecord(request):
    id = request.GET.get('id')
    encrypted_id_bytes = base64.b64decode(id)
    decrypted_id = encrypted_id_bytes.decode()
    newlead = Leads.objects.filter(ip=decrypted_id, payment=0,unpaidAmount=None)
    partiallead = Leads.objects.filter(ip=decrypted_id, payment=0,unpaidAmount__gt=0)
    ipDetails = ServiceProvider.objects.get(id=decrypted_id)
    context = { 
        "ip":ipDetails,
        "lead": newlead,
        "partial":partiallead
    }
    if '9' in ipDetails.serviceType:
        quotation = TrainingQuotation.objects.filter(corporate_id=decrypted_id,active=1,quotationType='new') 
        context = { 
            "referenceNo":quotation,
        }
        return render(request, 'pages/marketing/ServiceProvider/corporatePayment.html',context)
    elif any(item in ipDetails.serviceType for item in ['2', '3', '4']):
        context = { 
            "ip":ipDetails,
            "lead": newlead,
            "partial":partiallead
        }
        return render(request, 'pages/marketing/ServiceProvider/payment.html',context)


def checkPaymentRecord(request):
    arg_values = request.POST.getlist('data[]')  # Assuming 'data' contains a list of IDs
    data = []
    for arg_value in arg_values:
        try:
            user = Leads.objects.get(id=arg_value)
            if user.payment_record == None:
                record=None
            else:
                record = json.loads(user.payment_record)
            data.append({
                'edit_id': user.id,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'currency': user.currency,
                'record': record,
                'totalAmount': user.totalAmount,
                'paidAmount': user.paidAmount,
                'unpaidAmount': user.unpaidAmount
            })
        except Leads.DoesNotExist:
            pass  # If the Lead does not exist, skip it
    return JsonResponse({'success': True, 'data': data})


def addRecord(request):
    if request.method == 'POST':
        try:
            # Get data from the request
            recordUser = CustomUser.objects.get(id=request.user.id)
            recordMail = recordUser.email
            fullRecord = json.loads(request.POST.get('fullRecord'))
            partialRecord = json.loads(request.POST.get('partialRecord'))
            currency = request.POST.get('currency')
            entryDate = request.POST.get('entryDate')
            screenshot = request.FILES.get('screenshot')
            cc_mails = ['sonali@bsc-icc.com', 'training3@bsc-icc.com','marketing1@bsc-icc.com','digital.marketing@bsc-icc.com','training1@bsc-icc.com','finance@bsc-icc.com','anurag.gupta@bsc-icc.com',recordMail]
            cc_emails_str = ', '.join(cc_mails)
            unique_filename = ''
            if screenshot:
                unique_filename = generate_unique_filename(screenshot,"others")
                destination_path = os.path.join(settings.MEDIA_ROOT, "paymentRecord", unique_filename)

                with open(destination_path, 'wb') as destination_file:
                    for chunk in screenshot.chunks():
                        destination_file.write(chunk)
            # print(file_path)
                
            # Process full record data
            for record in fullRecord:
                lead = Leads.objects.get(id=record)
                new_record = [{
                    'date': entryDate,
                    'screenshot': unique_filename,
                    'amount': lead.totalAmount
                }]
                lead.payment_record = json.dumps(new_record)
                lead.paidAmount = lead.totalAmount
                lead.unpaidAmount = 0
                lead.currency = currency
                lead.payment = 1
                lead.save()
                # mail send to team
                subject = "Payment Recevied"
                acceptance = """
                    <html>
                    <head></head>
                    <body>
                      <p>Dear Team,</p>
                      <p>Kindly be informed that we have received the complete payment from {leadName} , {leadPhone} , {leadEmail}. 
                        Payment receipt attached in the software for general records.</p>
                      <p>Best Regards,</p>
                      <p>BSCIC</p>
                    </body>
                    </html>
                    """.format(leadName=lead.first_name,leadPhone=lead.phone,leadEmail=lead.email)
                mailSend(request.user.id,"laptop@bsc-icc.com",subject,acceptance,None,cc_emails_str)

            # Process partial record data
            for record in partialRecord:
                lead = Leads.objects.get(id=record['id'])
                if lead.payment_record:
                    existing_record = json.loads(lead.payment_record)
                    new_record = {
                        'date': entryDate,
                        'screenshot': unique_filename,
                        'amount': record['amount']
                    }
                    existing_record.append(new_record)
                    paid_amount = 0
                    for item in existing_record:
                        paid_amount += int(item['amount'])
                        
                    lead.paidAmount = paid_amount
                    lead.unpaidAmount = int(lead.totalAmount) - paid_amount
                    lead.payment_record = json.dumps(existing_record)
                    lead.payment = 1 if lead.totalAmount == paid_amount else 0
                    lead.currency = currency
                    lead.save()
                else:
                    new_record = [{
                        'date': entryDate,
                        'screenshot': unique_filename,
                        'amount': record['amount']
                    }]
                    lead.payment_record = json.dumps(new_record)
                    lead.paidAmount = record['amount']
                    lead.unpaidAmount = int(lead.totalAmount) - int(record['amount'])
                    lead.payment = 1 if lead.totalAmount == record['amount'] else 0
                    lead.currency = currency
                    lead.save()
                payStatment = f"Balance of {lead.currency} {lead.unpaidAmount}(amount) will be made in due course of time." if lead.unpaidAmount != 0 else ''
                subject = "Payment Recevied"
                acceptance = """
                    <html>
                    <head></head>
                    <body>
                      <p>Dear Team,</p>
                      <p>Kindly be informed that we have received a payment from {leadName} , {leadPhone} , {leadEmail}. 
                        Payment receipt attached in the software for general records. {payStatment}</p>
                      <p>Best Regards,</p>
                      <p>BSCIC</p>
                    </body>
                    </html>
                    """.format(leadName=lead.first_name,leadPhone=lead.phone,leadEmail=lead.email,currency=lead.currency,unpaid= lead.unpaidAmount,payStatment=payStatment)
                mailSend(request.user.id,"laptop@bsc-icc.com",subject,acceptance,None,cc_emails_str)

            messages.success(request, "Record Uploaded Successfully!")
            return redirect('getRA')
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return redirect('getRA')
    else:
        messages.error(request, "Request Error")
        return redirect('getRA')


def addCorporateRecord(request):
    referring_url = request.META.get('HTTP_REFERER')
    if request.method == 'POST':
        try:
            # Get data from the request
            recordUser = CustomUser.objects.get(id=request.user.id)
            recordMail = recordUser.email
            amount = json.loads(request.POST.get('amount'))
            entryDate = request.POST.get('entryDate')
            screenshot = request.FILES.get('screenshot')
            cc_mails = ['sonali@bsc-icc.com', 'training3@bsc-icc.com','marketing1@bsc-icc.com','digital.marketing@bsc-icc.com','training1@bsc-icc.com','anurag.gupta@bsc-icc.com','finance@bsc-icc.com',recordMail]
            cc_emails_str = ', '.join(cc_mails)
            unique_filename = ''
            if screenshot:
                unique_filename = generate_unique_filename(screenshot,"others")
                destination_path = os.path.join(settings.MEDIA_ROOT, "paymentRecord", unique_filename)

                with open(destination_path, 'wb') as destination_file:
                    for chunk in screenshot.chunks():
                        destination_file.write(chunk)
            # print(file_path)

            # Process payment record data
            msg=''
            for record in amount:
                lead = TrainingQuotationItems.objects.get(id=record['id'])
                if lead.unpaidAmount > record['amount']:
                    print(record)
                    if lead.payment_record:
                        existing_record = json.loads(lead.payment_record)
                        new_record = {
                            'date': entryDate,
                            'screenshot': unique_filename,
                            'amount': record['amount']
                        }
                        existing_record.append(new_record)
                        paid_amount = 0
                        for item in existing_record:
                            paid_amount += int(item['amount'])

                        lead.paidAmount = paid_amount
                        lead.unpaidAmount = int(lead.cost) - paid_amount
                        lead.payment_record = json.dumps(existing_record)
                        lead.save()
                    else:
                        new_record = [{
                            'date': entryDate,
                            'screenshot': unique_filename,
                            'amount': record['amount']
                        }]
                        lead.payment_record = json.dumps(new_record)
                        lead.paidAmount = record['amount']
                        lead.unpaidAmount = int(lead.cost) - int(record['amount'])
                        lead.save()
                    payStatment = f"Balance of {lead.unpaidAmount}(amount) will be made in due course of time." if lead.unpaidAmount != 0 else ''
                    subject = "Payment Recevied"
                    acceptance = """
                        <html>
                        <head></head>
                        <body>
                          <p>Dear Team,</p>
                          <p>Kindly be informed that we have received a payment. 
                            Payment receipt attached in the software for general records. {payStatment}</p>
                          <p>Best Regards,</p>
                          <p>BSCIC</p>
                        </body>
                        </html>
                        """.format(payStatment= payStatment)
                    mailSend(request.user.id,"laptop@bsc-icc.com",subject,acceptance,None,cc_emails_str)
                else:
                    msg="Fail to upload some records due to amount issues"

            if msg == '':
                messages.success(request, "Record Uploaded Successfully!")
            else:
                messages.error(request, f"{str(msg)}")
            return redirect(referring_url)
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return redirect(referring_url)
    else:
        messages.error(request, "Request Error")
        return redirect(referring_url)
