import os
import sys
import django
from django.template.loader import get_template, TemplateDoesNotExist

# Ensure project root is on sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()
try:
    t = get_template('Library/create_book.html')
    print('OK: template loaded ->', type(t))
except TemplateDoesNotExist as e:
    print('MISSING:', e)
