import os
import django
from django.conf import settings

# Configure settings for test script
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

# Override Email Backend to 'locmem' to capture emails in memory
settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

from django.core import mail
from django.urls import reverse
from django.contrib.auth import get_user_model
from jobs.models import Job

try:
    print(f"Login URL: {reverse('login')}")
except Exception as e:
    print(f"Error resolving login: {e}")

from applications.models import Application
from applications.models import Application
from django.test import RequestFactory
from jobs.views import job_list
from applications.views import apply_job, update_status
from django.contrib.messages.storage.fallback import FallbackStorage

User = get_user_model()

def setup_data():
    # clear data
    User.objects.filter(username__in=['test_emp', 'test_cand']).delete()
    
    emp = User.objects.create_user(username='test_emp', email='emp@test.com', password='password', is_employer=True)
    cand = User.objects.create_user(username='test_cand', email='cand@test.com', password='password', is_candidate=True)
    job = Job.objects.create(employer=emp, title="Python Ninja", company_name="Test Corp", location="Remote", description="test")
    return emp, cand, job

def test_search():
    print("--- Testing Search Functionality ---")
    emp, cand, job = setup_data()
    
    # Test 1: Search by Title (Match)
    print("Searching for 'Ninja'...")
    factory = RequestFactory()
    request = factory.get('/', {'q': 'Ninja'})
    response = job_list(request)
    if b"Python Ninja" in response.content:
        print("[PASS] Job found by title.")
    else:
        print("[FAIL] Job NOT found by title.")

    # Test 2: Search by Location (Match)
    print("Searching for 'Remote'...")
    request = factory.get('/', {'q': 'Remote'})
    response = job_list(request)
    if b"Python Ninja" in response.content:
        print("[PASS] Job found by location.")
    else:
        print("[FAIL] Job NOT found by location.")

    # Test 3: Search (No Match)
    print("Searching for 'Java'...")
    request = factory.get('/', {'q': 'Java'})
    response = job_list(request)
    if b"Python Ninja" not in response.content:
        print("[PASS] Irrelevant job NOT found.")
    else:
        print("[FAIL] Irrelevant job found (Unexpected).")

def test_email_notifications():
    print("\n--- Testing Email Notifications ---")
    emp, cand, job = setup_data()
    
    # Mock request for messages
    factory = RequestFactory()
    
    # 1. Test Application Email (Candidate -> Employer)
    print("Applying for job...")
    request = factory.get(f'/applications/apply/{job.id}/')
    request.user = cand
    setattr(request, 'session', 'session')
    messages = FallbackStorage(request)
    setattr(request, '_messages', messages)
    
    apply_job(request, job.id)
    
    if len(mail.outbox) == 1:
        email = mail.outbox[0]
        if email.to == [emp.email] and "New Application" in email.subject:
            print(f"[PASS] Email sent to Employer: {email.subject}")
        else:
            print(f"[FAIL] Email content mismatch. To: {email.to}, Subject: {email.subject}")
    else:
        print(f"[FAIL] No email sent. Outbox size: {len(mail.outbox)}")

    # 2. Test Status Update Email (Employer -> Candidate)
    print("Updating status to 'Accepted'...")
    app = Application.objects.get(job=job, candidate=cand)
    mail.outbox = [] # Clear outbox
    
    request = factory.get(f'/applications/application/{app.id}/status/accepted/')
    request.user = emp # Status update done by employer
    
    update_status(request, app.id, 'accepted')
    
    if len(mail.outbox) == 1:
        email = mail.outbox[0]
        if email.to == [cand.email] and "Application Update" in email.subject:
            print(f"[PASS] Email sent to Candidate: {email.subject}")
        else:
            print(f"[FAIL] Email content mismatch. To: {email.to}, Subject: {email.subject}")
    else:
        print(f"[FAIL] No email sent for status update. Outbox size: {len(mail.outbox)}")

if __name__ == "__main__":
    test_search()
    test_email_notifications()
