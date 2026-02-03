import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from django.urls import get_resolver

def show_urls(urllist, depth=0):
    for entry in urllist:
        print("  " * depth, entry)
        if hasattr(entry, 'url_patterns'):
            show_urls(entry.url_patterns, depth + 1)

print("Printing URL patterns:")
show_urls(get_resolver().url_patterns)

from django.urls import reverse
try:
    print(f"\nReverse 'login': {reverse('login')}")
except Exception as e:
    print(f"\nReverse 'login' FAILED: {e}")
