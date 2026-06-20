import os
import sys

# Ensure project root is in PATH
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
import django
django.setup()

from home.models.auditor_models.onboarding_models import AuditorApplication
from home.utils import get_onboarded_auditor_ids, get_onboarded_auditors
from home.models import CustomUser

print('=== AuditorApplication ONBOARDED records ===')
onboarded_apps = list(AuditorApplication.objects.filter(status='ONBOARDED').values('id', 'full_name', 'auditor_user_account_id', 'submission_date'))
print(len(onboarded_apps))
for a in onboarded_apps:
    print(a)

print('\n=== Raw onboarded auditor_user_account_ids (with duplicates) ===')
raw_ids = list(AuditorApplication.objects.filter(status='ONBOARDED').values_list('auditor_user_account_id', flat=True))
print(raw_ids)

print('\n=== Distinct onboarded auditor IDs via helper ===')
ids = get_onboarded_auditor_ids()
print(ids)

print('\n=== get_onboarded_auditors() result ===')
users = list(get_onboarded_auditors().values('id','first_name','last_name','email'))
print(users)

print('\n=== For IDs present, lookup CustomUser records ===')
for uid in ids:
    try:
        u = CustomUser.objects.filter(id=uid).values('id','first_name','last_name','email').first()
        print(u)
    except Exception as e:
        print('Error fetching user', uid, e)

print('\n=== Done ===')
