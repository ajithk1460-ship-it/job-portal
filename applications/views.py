from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Application
from jobs.models import Job

from django.core.mail import send_mail

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    if not request.user.is_candidate:
        messages.error(request, "Only candidates can apply for jobs.")
        return redirect('job_list')
    
    # Check if already applied
    if Application.objects.filter(job=job, candidate=request.user).exists():
        messages.warning(request, "You have already applied for this job.")
        return redirect('job_list')

    Application.objects.create(job=job, candidate=request.user)
    
    # Send Email to Employer
    subject = f"New Application for {job.title}"
    message = f"Candidate {request.user.username} has applied for {job.title}."
    send_mail(subject, message, 'noreply@jobportal.com', [job.employer.email], fail_silently=True)

    messages.success(request, f"Successfully applied for {job.title}!")
    return redirect('job_list')

@login_required
def job_applicants(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    if request.user != job.employer:
        return redirect('job_list')
    
    applications = job.applications.all()
    return render(request, 'applications/applicants_list.html', {'job': job, 'applications': applications})

@login_required
def update_status(request, application_id, status):
    application = get_object_or_404(Application, pk=application_id)
    if request.user != application.job.employer:
        return redirect('job_list')
        
    if status in ['accepted', 'rejected']:
        application.status = status
        application.save()

        # Send Email to Candidate
        subject = f"Application Update: {application.job.title}"
        message = f"Your application for {application.job.title} has been {status}."
        send_mail(subject, message, 'noreply@jobportal.com', [application.candidate.email], fail_silently=True)
    
    return redirect('job_applicants', job_id=application.job.id)
