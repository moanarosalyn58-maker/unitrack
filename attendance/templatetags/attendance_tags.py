from django import template
register=template.Library()
@register.filter
def get_item(dictionary,key): return dictionary.get(key)
@register.filter
def get_status(dictionary,key):
    obj=dictionary.get(key)
    return obj.status if obj else ""
@register.filter
def get_remarks(dictionary,key):
    obj=dictionary.get(key)
    return obj.remarks if obj else ""
