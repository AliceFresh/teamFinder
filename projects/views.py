from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from projects.forms import ProjectForm
from projects.models import Project

PROJECTS_PER_PAGE = 12


def project_list(request):
    projects = Project.objects.select_related('owner').prefetch_related('participants').all()

    paginator = Paginator(projects, PROJECTS_PER_PAGE)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'projects/project_list.html', {'page_obj': page_obj})


def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related('owner').prefetch_related('participants'),
        pk=pk
    )
    return render(request, 'projects/project-details.html', {'project': project})


@login_required
@require_http_methods(['GET', 'POST'])
def create_project(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect('projects:detail', pk=project.pk)
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': False})


@login_required
@require_http_methods(['GET', 'POST'])
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        return HttpResponseForbidden('Только автор может редактировать проект.')
    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        return redirect('projects:detail', pk=project.pk)
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': True})


@login_required
@require_http_methods(['POST'])
def complete_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        return JsonResponse({'status': 'error'}, status=403)
    if project.status != 'open':
        return JsonResponse({'status': 'error'}, status=400)
    project.status = 'closed'
    project.save()
    return JsonResponse({'status': 'ok', 'project_status': project.status})


@login_required
@require_http_methods(['POST'])
def toggle_participate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        return JsonResponse({'status': 'ok', 'participant': False})
    project.participants.add(request.user)
    return JsonResponse({'status': 'ok', 'participant': True})