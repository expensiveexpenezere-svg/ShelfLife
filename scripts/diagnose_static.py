import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE','core.settings')
import django
django.setup()

from django.test import Client
from django.contrib.staticfiles.finders import find

c = Client()
resp = c.get('/Books/')
print('STATUS', resp.status_code)
html = resp.content.decode('utf-8', errors='replace')
print('\n--- HTML HEAD (first 600 chars) ---')
print(html[:600])
print('\n--- Contains hero image path? ---')
print('library_pic.webp' in html)
print('\n--- Static finder result ---')
print(find('images/library_pic.webp'))
