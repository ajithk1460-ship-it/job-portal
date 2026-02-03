import os
import django
import sys

# Add the project directory to the sys.path
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from jobs.models import Job
from applications.models import Application
from accounts.models import Profile

User = get_user_model()

def run():
    print("Starting demo data population...")
    
    # 1. Create Employer
    employer, created = User.objects.get_or_create(username='emp_demo', email='emp@demo.com')
    if created:
        employer.set_password('demo1234')
        employer.is_employer = True
        employer.save()
        print("Created Employer: emp_demo / demo1234")
    else:
        print("Employer emp_demo already exists")

    # 2. Create Candidate
    candidate, created = User.objects.get_or_create(username='cand_demo', email='cand@demo.com')
    if created:
        candidate.set_password('demo1234')
        candidate.is_candidate = True
        candidate.save()
        # Create Profile
        Profile.objects.get_or_create(user=candidate, bio="Experienced Python Developer looking for exciting opportunities.")
        print("Created Candidate: cand_demo / demo1234")
    else:
        print("Candidate cand_demo already exists")

    # 3. Post a Job
    job, created = Job.objects.get_or_create(
        title="Senior Python Developer",
        employer=employer,
        defaults={
            'company_name': "Antigravity Tech",
            'location': "Remote",
            'description': "We are looking for a skilled Django developer to build amazing AI-powered applications. Join our team to work on cutting-edge modules.",
            'salary': "$120,000 - $150,000"
        }
    )
    if created:
        print(f"Posted Job: {job.title}")
    else:
        print(f"Job {job.title} already exists")

    # 4. Apply for Job
    if not Application.objects.filter(job=job, candidate=candidate).exists():
        Application.objects.create(job=job, candidate=candidate)
        print("Candidate applied for the job.")
    else:
        print("Candidate already applied.")

    print("\nDemo data populated successfully!")
    print("\nYou can now login with:")
    print("Employer: emp_demo / demo1234")
    print("Candidate: cand_demo / demo1234")

if __name__ == '__main__':
    run()
