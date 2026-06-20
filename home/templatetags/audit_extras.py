from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Allow accessing dictionary keys with a variable in templates."""
    return dictionary.get(key)


@register.filter
def humanize_key(value):
    """Convert snake_case keys into a readable title."""
    return str(value).replace('_', ' ').title()
