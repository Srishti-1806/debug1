# audits/templatetags/audit_extras.py
from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Allows accessing dictionary keys with a variable in templates."""
    return dictionary.get(key)