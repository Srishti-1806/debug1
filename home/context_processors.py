from django.conf import settings

def base_url(request):
    return {
        'BASE_URL': settings.BASE_URL
    }

def global_standards_context(request):
    """Make GLOBAL_STANDARDS available in all templates"""
    return {
        'GLOBAL_STANDARDS': getattr(settings, 'GLOBAL_STANDARDS', [])
    }


def get_standard_code_from_name(standard_name):
    """
    Given a standard name (like 'ISO 14001:2015'), return its code ('EMS')
    """
    global_standards = getattr(settings, 'GLOBAL_STANDARDS', [])
    standard_name_upper = standard_name.strip().upper()

    for std in global_standards:
        if std["name"].upper() in standard_name_upper or standard_name_upper in std["name"].upper():
            return std["code"]

    return None  # No match found