from django.shortcuts import render
import logging
from django.http import JsonResponse
import json
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.db.models import F
from django.db import transaction
from django.db import IntegrityError
from home.models import *

logging.basicConfig(level=logging.DEBUG)

def get_bc_matrix_data():
    bcCode_qs = BCcode.objects.all()
    bc_data_list = []

    for bc in bcCode_qs:
        # Standardize codes to lists
        iaf_codes = bc.iafCode if isinstance(bc.iafCode, list) else [bc.iafCode]
        nace_codes = bc.naceCode if isinstance(bc.naceCode, list) else [bc.naceCode]
        # Get the mapping dictionary
        nace2_map = bc.nace2Sectors if isinstance(bc.nace2Sectors, dict) else {}

        iaf_entries = CodeMatrix.objects.filter(iafCode__in=iaf_codes).values('iafCode', 'iafDesc').distinct()

        iaf_list = []
        for iaf in iaf_entries:
            nace_entries = CodeMatrix.objects.filter(
                iafCode=iaf["iafCode"], 
                naceCode__in=nace_codes
            ).values('naceCode', 'naceDesc').distinct()

            iaf_list.append({
                "code": iaf["iafCode"],
                "description": iaf["iafDesc"],
                "nace": [
                    {
                        "code": n["naceCode"], 
                        "description": n["naceDesc"],
                        # Link the specific sector for this NACE code from the map
                        "nace2Sector": nace2_map.get(n["naceCode"], n["naceDesc"]) 
                    }
                    for n in nace_entries
                ]
            })

        bc_data_list.append({
            "id": bc.id,
            "description": bc.desc or "No Description",
            "code": bc.code or "No Code",
            "iaf": iaf_list,
            "nace2Sectors": nace2_map, # Pass raw map for the edit screen
            "ems": bc.ems or "-",
            "ohsms": bc.ohsms or "-",
            "bcCode": bc.bcCode or "-",
            "commonOhsHazards": bc.commonOhsHazards or "-",
            "commonEnvAspects": bc.commonEnvAspects or "-",
            "knowledgeSkills": getattr(bc, 'knowledgeSkills', ''),
        })
    return bc_data_list

def get_single_bccode_entry(request):
    try:
        entry_id = request.GET.get('id')
        bc = BCcode.objects.get(id=entry_id)
        data = {
            'id': bc.id,
            'code': bc.code or "",
            'desc': bc.desc or "",
            'iafCode': bc.iafCode or [],
            'naceCode': bc.naceCode or [],
            'nace2Sectors': bc.nace2Sectors or {}, # Important for Edit hydration
            'ems': bc.ems or "",
            'ohsms': bc.ohsms or "",
            'bcComplexity': bc.bcCode or "",
            'commonOhsHazards': bc.commonOhsHazards or "",
            'commonEnvAspects': bc.commonEnvAspects or "",
            'knowledgeSkills': bc.knowledgeSkills or "",
        }
        return JsonResponse({'success': True, 'data': data})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


def codeMatrixView(request):
    # Use helper to get data
    data = get_bc_matrix_data()
    context = {'bcCode': json.dumps(data)}
    return render(request, 'pages/auditorQualification/CodeMatrix/codeMatrix.html', context)

def iaf(request):
    context = {
        'standards': Standards.objects.all(),
        'accreditations': Accreditation.objects.filter(active=1),
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/IAF.html', context)


def technical(request):
    """
    Handles both adding a new technical matrix and editing an existing one.
    - If 'standard' and 'main_ta' are in GET params, it's EDIT mode.
    - Otherwise, it's ADD mode.
    """
    context = {
        'standards': Standards.objects.all(),
        'edit_data_json': 'null',  # Default for ADD mode
        'edit_standard': 'null',
        'edit_main_ta_name': 'null',
    }

    # Check for EDIT mode
    standard_name = request.GET.get('standard')
    main_ta_name = request.GET.get('main_ta')

    if standard_name and main_ta_name:
        try:
            # Fetch the entire technical object for the standard
            technical_obj = Technical.objects.get(standard__icontains=standard_name)
            
            # Find the specific Main TA data within the matrix
            edit_data = None
            for ta in technical_obj.matrix:
                if ta.get('category') == main_ta_name:
                    edit_data = ta
                    break
            
            if edit_data:
                context['edit_data_json'] = json.dumps(edit_data)
                context['edit_standard'] = json.dumps(technical_obj.standard) # Pass the list of standards
                context['edit_main_ta_name'] = json.dumps(main_ta_name)

        except Technical.DoesNotExist:
            # Handle case where the standard doesn't exist (optional)
            pass 

    return render(request, 'pages/auditorQualification/CodeMatrix/technical.html', context)


def itSchemes(request):
    context = {
        'standards': Standards.objects.all(),
        'iaf': CodeMatrix.objects.values('iafCode', 'iafDesc').distinct().order_by('iafCode'),
        'accreditations': Accreditation.objects.filter(active=1).order_by('name'),
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/itSchemes.html', context)

def cluster(request):
    """
    Renders the Food Cluster management page.
    Handles both ADD and EDIT mode by checking GET parameters.
    """
    accre_list = Accreditation.objects.filter(active=1).order_by('name')
    context = {
        'standards': Standards.objects.all(),
        'iaf': CodeMatrix.objects.values('iafCode', 'iafDesc').distinct().order_by('iafCode'),
        'accreditations': accre_list,
        'edit_data_json': 'null', # Default for ADD mode
        'edit_cluster_name': 'null',
    }
    
    cluster_name = request.GET.get('cluster_name')
    if cluster_name:
        try:
            # Fetch all FoodCluster entries for this name
            cluster_entries = FoodCluster.objects.filter(cluster=cluster_name)
            
            if cluster_entries.exists():
                # Reconstruct the complex nested structure for the template
                reconstructed_data = {
                    'cluster': cluster_name,
                    'categories': []
                }
                for entry in cluster_entries:
                    # In your model, category and subMatrix are JSONFields. 
                    # We will assume they contain the data needed for a single Category.
                    reconstructed_data['categories'].append({
                        'category': entry.category,
                        'subMatrix': entry.subMatrix,
                        'weightage': entry.weightage,
                        'id': entry.id # Crucial for cleanup/update logic
                    })

                context['edit_data_json'] = json.dumps(reconstructed_data)
                context['edit_cluster_name'] = json.dumps(cluster_name)

        except Exception as e:
            logging.error(f"Error preparing cluster for edit: {e}")
            pass # Fallback to ADD mode if data fetching fails

    return render(request, 'pages/auditorQualification/CodeMatrix/cluster.html', context)



def qms(request):
    # Fetch all active accreditation names from the DB
    accre_list = Accreditation.objects.filter(active=1).order_by('name')
    
    context = {
        'standards': Standards.objects.all(),
        'iaf': CodeMatrix.objects.values('iafCode', 'iafDesc').distinct().order_by('iafCode'),
        'nace': CodeMatrix.objects.values('naceCode', 'naceDesc').distinct().order_by('naceCode'),
        
        # 🛠️ ADD THIS LINE: This passes the DB data to your {% for %} loop
        'accreditations': accre_list, 
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/qms.html', context)

def bcCode(request):
    context = {
        'standards': Standards.objects.all(),
        'iaf': CodeMatrix.objects.values('iafCode', 'iafDesc').distinct().order_by('iafCode'),
        'nace': CodeMatrix.objects.values('naceCode', 'naceDesc').distinct().order_by('naceCode'),
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/bcCode.html', context)

def viewIaf(request):
    context = {
        'standards': Standards.objects.all(),
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/viewIaf.html', context)

def viewIt(request):
    context = {
        'standards': Standards.objects.all(),
        'itScheme': ITScheme.objects.all(),
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/viewIt.html', context)

def viewTechnical(request):
    # Get all standards lists from Technical objects
    all_standards = Technical.objects.values_list('standard', flat=True)
    unique_standards = set()
    for std_list in all_standards:
        if isinstance(std_list, list):
            unique_standards.update(std_list)
        elif std_list:  # In case it's a single string
            unique_standards.add(std_list)
    context = {
        'standards': Standards.objects.all(),
        'technical': [{'standard': s} for s in sorted(unique_standards)],
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/viewTechnical.html', context)


def viewBCcode(request):
    data = get_bc_matrix_data()
    context = {
        'bcCode': json.dumps(data)
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/viewBCcode.html', context)

def viewCluster(request):
    context = {
        'standards': Standards.objects.all(),
        'itScheme': ITScheme.objects.all(),
    }
    return render(request, 'pages/auditorQualification/CodeMatrix/viewCluster.html', context)

def get_nace_data(request):
    try:
        iaf_codes = request.GET.get('iafCode', '')  # e.g. "A01,B02,C03"
        iaf_list = [c.strip() for c in iaf_codes.split(',') if c.strip()]  # handle multiple

        nace_data = []

        if iaf_list:
            nace_entries = (
                CodeMatrix.objects
                .filter(iafCode__in=iaf_list)
                .values('iafCode', 'iafDesc', 'naceCode', 'naceDesc')
                .distinct()
                .order_by('naceCode')
            )

            for nace in nace_entries:
                nace_data.append({
                    'iafCode': nace['iafCode'],
                    'iafDesc': nace['iafDesc'],
                    'code': nace['naceCode'],
                    'desc': nace['naceDesc']
                })

        return JsonResponse({'success': True, 'data': nace_data}, status=200)

    except Exception as e:
        logging.error(f"Error fetching NACE data: {e}")
        return JsonResponse({'success': False, 'message': "Error fetching NACE data."}, status=500)


def get_technical_data(request):
    try:
        standard = request.GET.get('standard')

        # Get distinct matrices for the given standard
        technical_entries = Technical.objects.get(standard__icontains=standard)

        technical_data = technical_entries.matrix

        return JsonResponse({'success': True, 'data': technical_data}, status=200)

    except Exception as e:
        import logging
        logging.error(f"Error fetching technical data: {e}")
        return JsonResponse({'success': False, 'message': 'Error fetching technical data.'}, status=500)



def get_cluster_data(request):
    try:
        cluster_entries = FoodCluster.objects.all()
        cluster_data = []

        for entry in cluster_entries:
            # 🛠️ Modification: Include the ID for editing/deletion
            cluster_data.append({
                "id": entry.id,  # ADDED: ID is crucial for actions
                "code": entry.cluster,
                "categories": [
                    {
                        "code": entry.category.get('code', ''),
                        "description": entry.category.get('desc', ''),
                        # Assuming subMatrix stores the desired subcategories structure
                        "subcategories": entry.subMatrix  
                    }
                ]
            })

        return JsonResponse({'success': True, 'data': cluster_data}, status=200)

    except Exception as e:
        import logging
        logging.error(f"Error fetching cluster data: {e}")
        return JsonResponse({'success': False, 'message': 'Error fetching cluster data.'}, status=500)


def get_iaf_data(request):
    try:
        iaf_data = []

        # Get distinct iafCode + iafDesc combinations
        clusters = CodeMatrix.objects.values('iafCode', 'iafDesc').distinct().order_by('iafCode')

        for cluster in clusters:
            iaf_code = cluster['iafCode']
            iaf_desc = cluster['iafDesc']

            # Get all NACE codes linked to this iafCode (including empty naceCodes if needed)
            nace_codes = CodeMatrix.objects.filter(iafCode=iaf_code)

            iaf_data.append({
                'iafCode': iaf_code,
                'iafDescription': iaf_desc,
                'naceCodes': [
                    {'id': nace.id, 'code': nace.naceCode, 'desc': nace.naceDesc, 'qms': nace.qms} 
                    for nace in nace_codes
                ]
            })

        return JsonResponse({'success': True, 'data': iaf_data}, status=200)

    except Exception as e:
        logging.error(f"Error fetching IAF data: {e}")
        return JsonResponse({'success': False, 'message': "Error fetching IAF data."}, status=500)
    
def get_qms_data(request):
    try:
        qms_data = []

        # Get distinct iafCode + iafDesc combinations
        clusters = CodeMatrix.objects.filter(
                        ~Q(qms={}),        # exclude empty dict
                        qms__isnull=False  # exclude NULL
                    )


        for cluster in clusters:
            iaf_code = cluster.iafCode
            iaf_desc = cluster.iafDesc
            qms_data.append({
                'iafCode': iaf_code,
                'iafDescription': iaf_desc,
                'naceCode': cluster.naceCode,
                'naceDesc': cluster.naceDesc,
                'qms': cluster.qms,
                'qualification': cluster.qualification
            })

        return JsonResponse({'success': True, 'data': qms_data}, status=200)

    except Exception as e:
        logging.error(f"Error fetching IAF data: {e}")
        return JsonResponse({'success': False, 'message': "Error fetching IAF data."}, status=500)
    


def get_single_qms_entry(request):
    """Fetches data for a single CodeMatrix entry by ID for editing."""
    if request.method != 'GET':
        return JsonResponse({'success': False, 'message': 'Invalid method'}, status=400)
    
    try:
        entry_id = request.GET.get('id')
        if not entry_id:
            return JsonResponse({'success': False, 'message': 'ID required'}, status=400)

        entry = CodeMatrix.objects.get(id=entry_id)
        
        data = {
            'id': entry.id,
            'iafCode': entry.iafCode,
            'iafDesc': entry.iafDesc,
            'naceCode': entry.naceCode,
            'naceDesc': entry.naceDesc,
            'qms': entry.qms,
            'qualification': entry.qualification,
        }
        return JsonResponse({'success': True, 'data': data}, status=200)

    except CodeMatrix.DoesNotExist:
        logging.error(f"CodeMatrix entry with ID {entry_id} not found.")
        return JsonResponse({'success': False, 'message': 'Entry not found'}, status=404)
    except Exception as e:
        logging.error(f"Error fetching single QMS entry: {e}")
        return JsonResponse({'success': False, 'message': str(e)}, status=500)
    
def save_iaf(request):
    if request.method == 'POST':
        try:
            getJson = json.loads(request.body)
            getData = getJson['iafData']
            
            # 🛠️ REMOVED: The logic that deletes existing records 
            # (CodeMatrix.objects.exclude(query).delete() is gone)

            # Upsert new data
            for item in getData:
                iaf_code = item['iafCode']
                iaf_desc = item['iafDescription']

                # If no NACE codes were added for this IAF, save a blank entry
                if not item['naceCodes']:
                    CodeMatrix.objects.update_or_create(
                        iafCode=iaf_code,
                        naceCode='',
                        defaults={
                            'iafDesc': iaf_desc,
                            'naceDesc': '',
                            'enteredBy': request.user
                        }
                    )
                else:
                    # Save each NACE code associated with this IAF
                    for nace in item['naceCodes']:
                        CodeMatrix.objects.update_or_create(
                            iafCode=iaf_code,
                            naceCode=nace['code'],
                            defaults={
                                'iafDesc': iaf_desc,
                                'naceDesc': nace['desc'],
                                'enteredBy': request.user
                            }
                        )
            return JsonResponse({'success': True, "message": "Data updated successfully!"}, status=200)
        except Exception as e:
            return JsonResponse({'success': False, "message": str(e)}, status=500)



def save_qms(request):
    if request.method == 'POST':
        try:
            getData = json.loads(request.body)
            for entry in getData['data']:
                
                entry_id = entry.get('id')
                nace_code = entry['naceCode']
                
                # Determine the filter criteria: use ID if present, otherwise use naceCode
                if entry_id:
                    filter_criteria = {'id': entry_id}
                else:
                    filter_criteria = {'naceCode': nace_code}
                    
                # The data to update
                update_data = {
                    'qms': {
                        "complex": entry['qms'],
                        "accre": entry['accreditation'],
                        "skills": entry['skills'], 
                    },
                    'qualification': entry['qualification'],
                    'enteredBy': request.user
                }

                # Perform the update
                CodeMatrix.objects.filter(**filter_criteria).update(**update_data)

            return JsonResponse({'success': True,"message": f"QMS saved successfully!","data": getData}, status=200)
        except Exception as e:
            print(f"Error saving QMS: {e}")
            logging.error(f"Error saving QMS: {e}")
            return JsonResponse({'success': False,"message": "Error saving QMS."}, status=500)
    else:
        return JsonResponse({'success': False,"message": "Invalid request method."}, status=400)

def save_bcCode(request):
    if request.method == 'POST':
        try:
            data_payload = json.loads(request.body)
            entries = data_payload.get('data', [])

            with transaction.atomic():
                for entry in entries:
                    entry_id = entry.get('id')
                    defaults = {
                        'code': entry.get('code'),
                        'desc': entry.get('desc'),
                        'iafCode': entry.get('iafCode'),
                        'naceCode': entry.get('naceCode'),
                        'nace2Sectors': entry.get('nace2Sectors'), # Ensure this is included
                        'ems': entry.get('ems'),
                        'ohsms': entry.get('ohsms'),
                        'bcCode': entry.get('bcCode'),
                        'commonOhsHazards': entry.get('commonOhsHazards'),
                        'commonEnvAspects': entry.get('commonEnvAspects'),
                        'knowledgeSkills': entry.get('knowledgeSkills'),
                        'enteredBy': request.user if request.user.is_authenticated else None,
                    }
                    
                    if entry_id:
                        BCcode.objects.update_or_create(id=entry_id, defaults=defaults)
                    else:
                        BCcode.objects.create(**defaults)

            return JsonResponse({'success': True, "message": "Saved successfully!"})
        except Exception as e:
            return JsonResponse({'success': False, "message": str(e)}, status=500)


def save_ITScheme(request):
    if request.method == 'POST':
        try:
            # 1. Parse Data
            raw_data = request.body.decode('utf-8')
            getData = json.loads(raw_data)
            
            # 2. Extract and Validate required fields
            standard_name = getData.get('standard')
            if not standard_name:
                return JsonResponse({'success': False, "message": "Please select a Standard."}, status=400)

            # 3. Handle User Session (Safety check)
            user = request.user if request.user.is_authenticated else None

            # 4. Perform the Save
            # We use the 'standard' field as the unique lookup
            obj, created = ITScheme.objects.update_or_create(
                standard=standard_name,
                defaults={
                    'accreditation': getData.get('accreditation', []),
                    'weightage': getData.get('qualificationData', []),
                    'knowledgeCode': getData.get('knowledgeCode', []),
                    'enteredBy': user,
                    'active': 1
                }
            )

            msg = "Scheme created successfully!" if created else "Scheme updated successfully!"
            return JsonResponse({'success': True, "message": msg}, status=200)

        except Exception as e:
            # Logging the error to your terminal so you can see the exact line failure
            print(f"--- DATABASE ERROR ---")
            print(f"Error: {str(e)}")
            import traceback
            traceback.print_exc() 
            return JsonResponse({'success': False, "message": f"Server Error: {str(e)}"}, status=500)
    else:
        return JsonResponse({'success': False, "message": "Invalid request method."}, status=400)
    
    
def save_technical(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            standards = data.get('standards', [])
            technical_data = data.get('technicalData', [])[0] # We now save one main TA at a time
            original_main_ta_name = data.get('original_main_ta_name') # Key for editing

            if not standards or not technical_data:
                return JsonResponse({'success': False, "message": "Missing standard or technical data."}, status=400)

            # Since standards are shared, we loop through them
            for std_name in standards:
                # Use get_or_create to handle new standards gracefully
                tech_obj, created = Technical.objects.get_or_create(
                    standard__contains=std_name,
                    defaults={'standard': standards, 'matrix': []}
                )

                matrix = tech_obj.matrix
                
                if original_main_ta_name: # This is an EDIT operation
                    # Find and update the existing entry
                    found = False
                    for i, item in enumerate(matrix):
                        if item.get('category') == original_main_ta_name:
                            matrix[i] = technical_data
                            found = True
                            break
                    if not found: # If name was changed and old not found, just add
                         matrix.append(technical_data)
                else: # This is an ADD operation
                    matrix.append(technical_data)
                
                tech_obj.matrix = matrix
                tech_obj.save()

            return JsonResponse({'success': True, "message": "Technical Matrix saved successfully!"}, status=200)
        except Exception as e:
            logging.error(f"Error saving Technical Matrix: {e}")
            return JsonResponse({'success': False, "message": "Error saving Technical Matrix."}, status=500)
    return JsonResponse({'success': False, "message": "Invalid request method."}, status=400)


# --- ADD THIS NEW VIEW at the end of the file ---
# @login_required # Recommended
def delete_technical_main_ta(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            standard_name = data.get('standard')
            main_ta_name = data.get('main_ta')

            if not standard_name or not main_ta_name:
                return JsonResponse({'success': False, 'message': 'Standard and Main TA name required.'}, status=400)

            tech_obj = get_object_or_404(Technical, standard__icontains=standard_name)

            # Filter out the main TA to be deleted
            original_matrix = tech_obj.matrix
            new_matrix = [item for item in original_matrix if item.get('category') != main_ta_name]
            
            # If the matrix is now empty, we could delete the object, or just save the empty list
            if not new_matrix:
                 tech_obj.delete() # Or tech_obj.matrix = [] tech_obj.save()
            else:
                tech_obj.matrix = new_matrix
                tech_obj.save()

            return JsonResponse({'success': True, 'message': f'"{main_ta_name}" deleted successfully.'})
        
        except Technical.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Technical entry not found.'}, status=404)
        except Exception as e:
            logging.error(f"Error deleting Main TA: {e}")
            return JsonResponse({'success': False, 'message': 'An error occurred.'}, status=500)
            
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=400)


def save_clusters(request):
    if request.method == 'POST':
        try:
            # 1. Parse Data
            getData = json.loads(request.body)
            
            # 2. Safe User Handling
            # If user is anonymous, set to None to avoid DB errors
            user = request.user if request.user.is_authenticated else None

            # 3. Process Loops
            for entry in getData.get('clusters', []):
                cluster_name = entry.get("code")
                
                if not cluster_name:
                    continue # Skip empty clusters

                for category in entry.get("categories", []):
                    # Prepare Data
                    category_code = category.get("code")
                    category_data = {
                        "code": category_code, 
                        "desc": category.get("description")
                    }
                    sub_matrix = category.get("subcategories", [])

                    # 4. FIX: Unique Lookup Logic
                    # We must verify existence based on Cluster Name AND Category Code.
                    # This assumes 'category' is a JSONField in your model.
                    
                    # Note: Django JSON lookup syntax is field__key
                    FoodCluster.objects.update_or_create(
                        cluster=cluster_name,
                        category__code=category_code,  # <--- CRITICAL FIX: Lookup by specific category code
                        defaults={
                            "category": category_data,
                            "subMatrix": sub_matrix,
                            "enteredBy": user,
                            "active": 1 # Ensure it marks as active
                        }
                    )

            # 5. FIX: Return statement MOVED OUTSIDE the loops
            return JsonResponse({
                'success': True, 
                "message": "Food Cluster saved successfully!", 
                "data": getData
            }, status=200)

        except Exception as e:
            return JsonResponse({
                'success': False, 
                "message": f"Error saving Food Cluster: {str(e)}"
            }, status=500)
    else:
        return JsonResponse({'success': False, "message": "Invalid request method."}, status=400)
    

def save_accreditation_name(request):
    """Handles both creating a new accreditation and renaming an existing one."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            acc_id = data.get('id') # Will exist for edits
            name = data.get('name', '').strip()
            
            if not name:
                return JsonResponse({'success': False, 'message': 'Name is required'}, status=400)

            if acc_id:
                # EDIT MODE: Update the specific record by ID
                acc = get_object_or_404(Accreditation, id=acc_id)
                acc.name = name
                acc.save()
                return JsonResponse({'success': True, 'message': 'Accreditation updated!'})
            else:
                # ADD MODE: Create new or reactivate existing
                Accreditation.objects.update_or_create(
                    name=name,
                    defaults={'active': 1}
                )
                return JsonResponse({'success': True, 'message': 'Accreditation added!'})

        except IntegrityError:
            return JsonResponse({'success': False, 'message': 'An accreditation with this name already exists.'}, status=400)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)


def delete_accreditation_entry(request):
    """Deletes an accreditation entry."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            acc_id = data.get('id')
            
            if not acc_id:
                return JsonResponse({'success': False, 'message': 'ID is required for deletion.'}, status=400)
            
            # Perform deletion
            Accreditation.objects.filter(id=acc_id).delete()
            
            return JsonResponse({'success': True, 'message': 'Accreditation deleted successfully!'})
        except Exception as e:
            logging.error(f"Error deleting accreditation: {e}")
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)

def get_itscheme_data(request):
    try:
        it_id = request.GET.get('itScheme')
        
        # 1. Check if ID was actually provided
        if not it_id:
            return JsonResponse({'success': False, 'message': "No ID provided"}, status=400)

        # 2. Get the IT Scheme or return 404 (safe way)
        try:
            it_data_obj = ITScheme.objects.get(id=it_id)
        except ITScheme.DoesNotExist:
            return JsonResponse({'success': False, 'message': "Scheme not found"}, status=404)

        # 3. Optimization: Process the Knowledge Codes
        processed_knowledge_code = []
        
        # Ensure knowledgeCode is a list before looping
        knowledge_codes = it_data_obj.knowledgeCode if isinstance(it_data_obj.knowledgeCode, list) else []

        for kc in knowledge_codes:
            # Handle potential non-dict items in JSON
            if not isinstance(kc, dict): continue 
            
            iaf_codes_list = kc.get('iafCode', []) # Frontend saves as ['01', '02']
            
            # 🛠️ Fix: Fetch descriptions for these specific codes
            # values() gives us a dictionary, distinct() ensures no duplicates
            iaf_info = list(
                CodeMatrix.objects.filter(iafCode__in=iaf_codes_list)
                .values('iafCode', 'iafDesc')
                .distinct()
            )

            processed_knowledge_code.append({
                'itKnowledgeAndSkills': kc.get('itKnowledgeAndSkills', ''),
                'iafCode': iaf_info  # Now the frontend gets objects with descriptions
            })

        # 4. Construct Final Data Object
        data = {
            'standard': it_data_obj.standard,
            'accreditation': it_data_obj.accreditation or [],
            'qualificationData': it_data_obj.weightage or [],
            'knowledgeCode': processed_knowledge_code,
        }

        return JsonResponse({'success': True, 'data': data}, status=200)

    except Exception as e:
        logging.error(f"Error in get_itscheme_data: {str(e)}")
        # Helpful for debugging: print the error to terminal
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'message': str(e)}, status=500)
    




def delete_bccode_entry(request):
    """Deletes a BCcode entry by ID."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            entry_id = data.get('id')
            
            if not entry_id:
                return JsonResponse({'success': False, 'message': 'ID required for deletion'}, status=400)
            
            BCcode.objects.filter(id=entry_id).delete()
            return JsonResponse({'success': True, 'message': 'BC Code deleted successfully!'}, status=200)

        except Exception as e:
            logging.error(f"Error deleting BC Code: {e}")
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)


def delete_itscheme_entry(request):
    """Deletes an ITScheme entry by ID."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            entry_id = data.get('id')
            
            if not entry_id:
                return JsonResponse({'success': False, 'message': 'ID required for deletion'}, status=400)
            
            # Since ITScheme uses standard IDs, this works fine
            ITScheme.objects.filter(id=entry_id).delete()
            return JsonResponse({'success': True, 'message': 'IT Scheme deleted successfully!'}, status=200)

        except Exception as e:
            logging.error(f"Error deleting IT Scheme: {e}")
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)


def get_single_technical_entry(request):
    """Fetches a single Technical entry by Standard Name for editing."""
    if request.method != 'GET':
        return JsonResponse({'success': False, 'message': 'Invalid method'}, status=400)
    
    try:
        standard_name = request.GET.get('standard')
        if not standard_name:
            return JsonResponse({'success': False, 'message': 'Standard name required'}, status=400)

        entry = Technical.objects.get(standard__icontains=standard_name)
        
        data = {
            'standard': entry.standard, # This is likely a list of strings
            'matrix': entry.matrix,     # The complex structure
        }
        return JsonResponse({'success': True, 'data': data}, status=200)

    except Technical.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Entry not found'}, status=404)
    except Exception as e:
        logging.error(f"Error fetching single Technical entry: {e}")
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

def delete_technical_entry(request):
    """Deletes a Technical entry by Standard Name."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            standard_name = data.get('standard')
            
            if not standard_name:
                return JsonResponse({'success': False, 'message': 'Standard Name required for deletion'}, status=400)
            
            Technical.objects.filter(standard__icontains=standard_name).delete()
            return JsonResponse({'success': True, 'message': 'Technical Matrix deleted successfully!'}, status=200)

        except Exception as e:
            logging.error(f"Error deleting Technical Matrix: {e}")
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)




def get_single_foodcluster_entry_by_id(request):
    """Fetches data for a single FoodCluster entry by ID for editing."""
    if request.method != 'GET':
        return JsonResponse({'success': False, 'message': 'Invalid method'}, status=400)
    
    try:
        entry_id = request.GET.get('id')
        if not entry_id:
            return JsonResponse({'success': False, 'message': 'ID required'}, status=400)

        entry = FoodCluster.objects.get(id=entry_id)
        
        data = {
            'id': entry.id,
            'code': entry.cluster,
            'category': entry.category or {},
            'subcategories': entry.subMatrix or [],
            'weightage': entry.weightage or [],
        }
        return JsonResponse({'success': True, 'data': data}, status=200)

    except FoodCluster.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Entry not found'}, status=404)
    except Exception as e:
        logging.error(f"Error fetching single FoodCluster entry: {e}")
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


def delete_foodcluster_entry_by_id(request):
    """Deletes a FoodCluster entry by ID."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            entry_id = data.get('id')
            
            if not entry_id:
                return JsonResponse({'success': False, 'message': 'ID required for deletion'}, status=400)
            
            FoodCluster.objects.filter(id=entry_id).delete()
            return JsonResponse({'success': True, 'message': 'Food Cluster deleted successfully!'}, status=200)

        except Exception as e:
            logging.error(f"Error deleting Food Cluster: {e}")
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)