# home/views/auditor_views/application_view.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

# Import the main model
from home.models import *

# Import the forms and formsets
from home.forms.auditor_competence_forms import (
    AuditorCompetenceForm
)


@login_required
def manage_competence(request):
    """
    View for auditors to list and add their competence records.
    """
    competences = AuditorCompetence.objects.filter(auditor=request.user)

    if request.method == 'POST':
        form = AuditorCompetenceForm(request.POST)
        if form.is_valid():
            competence = form.save(commit=False)
            competence.auditor = request.user
            competence.save()
            messages.success(request, 'Competence record added successfully.')
            return redirect('manage_competence')
    else:
        form = AuditorCompetenceForm()

    context = {
        'competences': competences,
        'form': form
    }
    return render(request, 'pages/auditor/competence/manage_competence.html', context)


@login_required
def update_competence(request, pk):
    """
    View for an auditor to edit a specific competence record.
    """
    # Ensure the user can only edit their own records
    competence = get_object_or_404(AuditorCompetence, pk=pk, auditor=request.user)
    
    if request.method == 'POST':
        form = AuditorCompetenceForm(request.POST, instance=competence)
        if form.is_valid():
            form.save()
            messages.success(request, 'Competence record updated successfully.')
            return redirect('manage_competence')
    else:
        form = AuditorCompetenceForm(instance=competence)

    context = {
        'form': form,
        'competence': competence
    }
    return render(request, 'pages/auditor/competence/update_competence.html', context)


@login_required
def delete_competence(request, pk):
    """
    View for an auditor to delete a specific competence record.
    """
    # Ensure the user can only delete their own records
    competence = get_object_or_404(AuditorCompetence, pk=pk, auditor=request.user)
    
    if request.method == 'POST':
        competence.delete()
        messages.success(request, 'Competence record deleted successfully.')
        return redirect('manage_competence')

    return render(request, 'pages/auditor/competence/delete_competence_confirm.html', {'competence': competence})
    