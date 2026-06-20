from django.shortcuts import render , redirect
from home.models import ServiceProvider,Currency, ZED, ZEDCharges
import json
import logging
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
import datetime
from django.db.models import Q
from django.core import signing
from django.forms.models import model_to_dict
from home.utils import get_service_providers_by_type


logging.basicConfig(level=logging.DEBUG)

with open('countries-states.json', 'r' , encoding='utf-8') as file:
    COUNTRY = json.load(file)

def zedLead(request):
    return render(request, 'pages/marketing/ZED/ZEDLead.html')

def letZEDData(request):
    zedData = ZED.objects.filter(active=1)
    sort, order = request.GET.get("sort"), request.GET.get("order")
    limit, offset = request.GET.get("limit"), request.GET.get("offset")
    search = request.GET.get("search")

    # Safe type conversion
    limit = int(limit) if limit and limit.isdigit() else None
    offset = int(offset) if offset and offset.isdigit() else 0

    # Sorting
    order_by = f"-{sort}" if order == "desc" else (sort or "-created_at")
    zedData = zedData.order_by(order_by)

    # Searching
    if search:
        zedData = zedData.filter(
            Q(zedId__icontains=search) | Q(certificationType__icontains=search)
        )

    total = zedData.count()

    # Pagination
    if limit:
        zedData = zedData[offset:offset + limit]
    else:
        zedData = zedData[offset:]

    # Helper functions
    fmt_date = lambda d: d.strftime("%d-%m-%Y") if isinstance(d, (datetime.date, datetime.datetime)) else d or ""
    fk_name = lambda o: getattr(o, "name", None) if o else None
    encrypt_id = lambda pk: signing.dumps(pk)

    rows = [{
        'sno': i + 1 + offset,
        'id': z.id,
        'enc_id': encrypt_id(z.id),  # ✅ Encrypted ID added
        'zedId': z.zedId,
        'certificationType': z.certificationType,
        'unitAddress': z.unitAddress,
        'udyamNumber': z.udyamNumber,
        'enterpriseType': z.enterpriseType,
        'registrationDate': fmt_date(z.registrationDate),
        'state': z.state,
        'district': z.district,
        'desktopAssessor': fk_name(z.desktopAssessor),
        'desktopAssessorMenDays': z.desktopAssessorMenDays,
        'siteAssessor': fk_name(z.siteAssessor),
        'siteAssessorMenDays': z.siteAssessorMenDays,
        'coAssessor': fk_name(z.coAssessor),
        'coAssessorMenDays': z.coAssessorMenDays,
        'name': z.fullName,
        'email': z.email,
        'phone': z.phone,
        'gender': z.gender,
        'totalPrice': z.totalPrice,
        'payback': z.payback,
        'ip': fk_name(z.ip),
        'status': z.status,
        'created_at': fmt_date(z.created_at)
    } for i, z in enumerate(zedData)]

    return JsonResponse({'total': total, 'rows': rows})


def addZEDLead(request):
    userdetail = request.user
    country = [(country['numeric_code'], country['name']) for country in COUNTRY]
    assessor = get_service_providers_by_type("7", active=1)
    zedCharge = ZEDCharges.objects.last()
    assessorData = []
    for assessorItem in assessor:
        last_session_key = list(assessorItem.assessorZedRate.keys())[-1]  # '2025-2026'

        last_entry = assessorItem.assessorZedRate[last_session_key][-1]  # Dict containing 'name', 'changeBy', '26.05.2025'

        date_keys = [k for k in last_entry.keys() if k not in ['name', 'changeBy']]
        last_date_key = date_keys[-1]  # e.g., '26.05.2025'
        last_rates = last_entry[last_date_key]
        assessorData.append({
            'id': assessorItem.id,
            'name': assessorItem.name,
            'email': assessorItem.email,
            'phone': assessorItem.phone,
            'rate': last_rates,
        })
    ip = get_service_providers_by_type("11", active=1)
    india = next((c for c in COUNTRY if str(c.get("numeric_code")) == "356"), {})
    india_states = india.get("states", [])
    context = {
        "user": userdetail,
        "currency":Currency.objects.filter(active=1),
        "assessor":assessorData,
        "ip":ip,
        "states": india_states,
        "initial": zedCharge.initial if zedCharge else {},
        "surveillance": zedCharge.surveillance if zedCharge else {},
    }
    return render(request, 'pages/marketing/ZED/addZEDEntry.html',context)

def ZED_save(request):
    referral_url = request.META.get('HTTP_REFERER', '/')
    if request.method == "POST":
        try:
            with transaction.atomic():  # ensure atomicity
                zedId = request.POST.get('zedId')
                certificationType = request.POST.get('certificationType')
                unitAddress = request.POST.get('unitAddress')
                udyamNumber = request.POST.get('udyamNumber')
                registrationDate = request.POST.get('registrationDate')
                state = request.POST.get('state')
                district = request.POST.get('district')
                desktopAssessor = request.POST.get('desktopAssessor')
                desktopAssessorMenDays = request.POST.get('desktopAssessorMenDays')
                siteAssessor = request.POST.get('siteAssessor')
                siteAssessorMenDays = request.POST.get('siteAssessorMenDays')
                coAssessor = request.POST.get('coAssessor')
                coAssessorMenDays = request.POST.get('coAssessorMenDays')
                fullName = request.POST.get('fullName')
                phone = request.POST.get('phone')
                email = request.POST.get('email')
                gender = request.POST.get('gender')
                enterpriseType = request.POST.get('enterpriseType')
                modeOfAssessment = request.POST.get('modeOfAssessment')
                saAssessmentDate = request.POST.get('saAssessmentDate')
                certificationDate = request.POST.get('certificationDate')
                totalPrice = request.POST.get('totalPrice')
                ncCount = request.POST.get('ncCount')
                ip = request.POST.get('ip')

                # Default payback
                payback = 0

                if ip:
                    ip_details = ServiceProvider.objects.get(id=ip)
                    if ip_details and ip_details.ipZedRate:
                        try:
                            last_session_key = list(ip_details.ipZedRate.keys())[-1]  # '2025-2026'
                            last_entry = ip_details.ipZedRate[last_session_key][-1]  # Dict with rates + change info
                            date_keys = [k for k in last_entry.keys() if k not in ['name', 'changeBy']]
                            last_date_key = date_keys[-1] if date_keys else None
                            if last_date_key:
                                last_rates = last_entry[last_date_key]
                                payback = last_rates.get(certificationType.lower(), {}).get('initial', 0)
                        except Exception as inner_e:
                            print(f"[DEBUG] Failed to extract payback from ipZedRate: {inner_e}")
                            payback = 0

                # Save or update ZED entry
                ZED.objects.update_or_create(
                    zedId=zedId,
                    defaults={
                        'certificationType': certificationType,
                        'unitAddress': unitAddress,
                        'udyamNumber': udyamNumber,
                        'registrationDate': registrationDate,
                        'state': state,
                        'district': district,
                        'desktopAssessor': ServiceProvider.objects.get(id=desktopAssessor) if desktopAssessor else None,
                        'desktopAssessorMenDays': desktopAssessorMenDays,
                        'siteAssessor': ServiceProvider.objects.get(id=siteAssessor) if siteAssessor else None,
                        'siteAssessorMenDays': siteAssessorMenDays,
                        'coAssessor': ServiceProvider.objects.get(id=coAssessor) if coAssessor else None,
                        'coAssessorMenDays': coAssessorMenDays,
                        'fullName': fullName,
                        'phone': phone,
                        'email': email,
                        'gender': gender,
                        'enterpriseType': enterpriseType,
                        'modeOfAssessment': modeOfAssessment,
                        'saAssessmentDate': saAssessmentDate,
                        'certificationDate': certificationDate,
                        'ncCount': ncCount,
                        'ip': ServiceProvider.objects.get(id=ip) if ip else None,
                        'totalPrice': totalPrice,
                        'payback': payback,
                    }
                )

                messages.success(request, "ZED Lead added/updated successfully!")

        except ServiceProvider.DoesNotExist:
            messages.error(request, "Selected Service Provider not found.")
        except Exception as e:
            print(f"[ERROR] Failed to save ZED entry: {e}")
            messages.error(request, f"An unexpected error occurred: {e}")
    else:
        messages.error(request, "Invalid request method.")

    return redirect(referral_url)

def ZEStatusChange(request):
    if request.method == "POST":
        id = request.POST.get("id")
        status = request.POST.get("status")
        statusReason = request.POST.get("statusReason", "")
        statusDate = request.POST.get("statusDate", "")

        try:
            zed_entry = ZED.objects.get(id=id)
            zed_entry.status = int(status)
            zed_entry.statusTree.append({"status": status, "reason": statusReason, "date": statusDate})
            zed_entry.save()
            return JsonResponse({"success": True, "message": "Status updated successfully."})
        except ZED.DoesNotExist:
            return JsonResponse({"success": False, "message": "ZED entry not found."})
        except Exception as e:
            logging.error(f"Error updating ZED status: {e}")
            return JsonResponse({"success": False, "message": "An error occurred while updating status."})
    else:
        return JsonResponse({"success": False, "message": "Invalid request method."})
    
def editZEDLead(request):
    if request.method != "GET":
        messages.error(request, "Invalid request method.")
        return redirect("zedLead")

    try:
        zed = ZED.objects.get(id=signing.loads(request.GET.get("id")))
    except (ZED.DoesNotExist, signing.BadSignature):
        messages.error(request, "ZED entry not found.")
        return redirect("zedLead")

    zed_data = model_to_dict(zed)

    # Safely format only datetime/date objects
    for f in ["registrationDate", "saAssessmentDate", "certificationDate", "created_at"]:
        val = zed_data.get(f)
        if isinstance(val, (datetime.date, datetime.datetime)):
            zed_data[f] = val.strftime("%Y-%m-%d")
    assessor = get_service_providers_by_type("7", active=1)
    assessorData = []
    for assessorItem in assessor:
        last_session_key = list(assessorItem.assessorZedRate.keys())[-1]  # '2025-2026'

        last_entry = assessorItem.assessorZedRate[last_session_key][-1]  # Dict containing 'name', 'changeBy', '26.05.2025'

        date_keys = [k for k in last_entry.keys() if k not in ['name', 'changeBy']]
        last_date_key = date_keys[-1]  # e.g., '26.05.2025'
        last_rates = last_entry[last_date_key]
        assessorData.append({
            'id': assessorItem.id,
            'name': assessorItem.name,
            'email': assessorItem.email,
            'phone': assessorItem.phone,
            'rate': last_rates,
        })
    india = next((c for c in COUNTRY if str(c.get("numeric_code")) == "356"), {})
    india_states = india.get("states", [])
    context = {
        "user": request.user,
        "states": india_states,
        "currency": Currency.objects.filter(active=1),
        "assessor": assessorData,
        "ip": get_service_providers_by_type("11", active=1),
        "zedData": zed_data,
    }
    return render(request, "pages/marketing/ZED/editZEDEntry.html", context)

def ZED_charges(request):
    zed = ZEDCharges.objects.all().order_by("-created_at")

    context = {
        "charges": zed
    }
    return render(request, "pages/marketing/ZED/ZEDCharges.html", context)

def ZED_save_charges(request):
    if request.method != "POST":
        return redirect("ZED_charges")
    try:
        bronze_direct = request.POST.get("bronze_direct")
        bronze_ip = request.POST.get("bronze_ip")
        bronze_surveillance = request.POST.get("bronze_surv")
        silver_direct = request.POST.get("silver_direct")
        silver_ip = request.POST.get("silver_ip")
        silver_surveillance = request.POST.get("silver_surv")
        gold_direct = request.POST.get("gold_direct")
        gold_ip = request.POST.get("gold_ip")
        gold_surveillance = request.POST.get("gold_surv")
        initial = {
            "bronze": {
                "direct": float(bronze_direct) if bronze_direct else 0,
                "ip": float(bronze_ip) if bronze_ip else 0,
            },
            "silver": {
                "direct": float(silver_direct) if silver_direct else 0,
                "ip": float(silver_ip) if silver_ip else 0,
            },
            "gold": {
                "direct": float(gold_direct) if gold_direct else 0,
                "ip": float(gold_ip) if gold_ip else 0,
            }
        }
        surveillance = {
            "bronze": float(bronze_surveillance) if bronze_surveillance else 0,
            "silver": float(silver_surveillance) if silver_surveillance else 0,
            "gold": float(gold_surveillance) if gold_surveillance else 0,
        }
        zed_create = ZEDCharges.objects.create(
            initial=initial,
            surveillance=surveillance
        )
        zed_create.save()

        messages.success(request, "ZED charges saved successfully.")
    except Exception as e:
        logging.error(f"Error saving ZED charges: {e}")
        messages.error(request, "An error occurred while saving ZED charges.")
    return redirect("ZED_charges")
