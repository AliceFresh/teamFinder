import json

from django.contrib.auth import login as auth_login, logout as auth_logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from users.forms import RegisterForm, LoginForm, EditProfileForm, PasswordChangeForm
from users.models import User, Skill

USERS_PER_PAGE = 12
SKILL_AUTOCOMPLETE_LIMIT = 10


@require_http_methods(["GET", "POST"])
def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        auth_login(request, user)
        return redirect("projects:list")
    return render(request, "users/register.html", {"form": form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        email = form.cleaned_data["email"]
        password = form.cleaned_data["password"]
        try:
            user = User.objects.get(email=email)
            if user.check_password(password):
                auth_login(request, user)
                return redirect("projects:list")
            form.add_error(None, "Неверный email или пароль")
        except User.DoesNotExist:
            form.add_error(None, "Неверный email или пароль")
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    auth_logout(request)
    return redirect("projects:list")


def user_detail(request, pk):
    user = get_object_or_404(User.objects.prefetch_related('skills', 'owned_projects', 'participated_projects'), pk=pk)
    return render(request, "users/user-details.html", {"user": user})


@require_http_methods(["GET"])
def user_list(request):
    users_list = User.objects.all().prefetch_related('skills')
    all_skills = Skill.objects.all()
    active_skill = request.GET.get('skill', '')

    if active_skill:
        users_list = users_list.filter(skills__name=active_skill)

    paginator = Paginator(users_list, USERS_PER_PAGE)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'all_skills': all_skills,
        'active_skill': active_skill,
        'query_prefix': f'skill={active_skill}&' if active_skill else '',
    }
    return render(request, "users/participants.html", context)


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    form = EditProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect("users:detail", pk=request.user.pk)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect("users:detail", pk=request.user.pk)
    return render(request, "users/change_password.html", {"form": form})


@require_http_methods(['GET'])
def skill_autocomplete(request):
    search_query = request.GET.get('q', '').strip()
    if not search_query:
        return JsonResponse([], safe=False)
    skills = Skill.objects.filter(name__istartswith=search_query).order_by('name')[:SKILL_AUTOCOMPLETE_LIMIT]
    data = [{'id': skill.id, 'name': skill.name} for skill in skills]
    return JsonResponse(data, safe=False)


@login_required
@require_http_methods(['POST'])
@csrf_exempt
def add_skill_to_user(request, pk):
    if request.user.pk != pk:
        return JsonResponse({'error': 'Denied'}, status=403)

    user = get_object_or_404(User, pk=pk)

    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    skill_id = body.get('skill_id')
    name = body.get('name')
    created = False
    added = False

    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif name:
        skill, created = Skill.objects.get_or_create(name=name.strip())
    else:
        return JsonResponse({'error': 'Pass skill_id or name'}, status=400)

    if not user.skills.filter(pk=skill.pk).exists():
        user.skills.add(skill)
        added = True

    return JsonResponse({
        'skill_id': skill.pk,
        'name': skill.name,
        'created': created,
        'added': added
    })


@login_required
@require_http_methods(['POST'])
@csrf_exempt
def remove_skill_from_user(request, pk, skill_id):
    if request.user.pk != pk:
        return JsonResponse({'error': 'Denied'}, status=403)

    user = get_object_or_404(User, pk=pk)
    skill = get_object_or_404(Skill, pk=skill_id)

    if user.skills.filter(pk=skill.pk).exists():
        user.skills.remove(skill)
        return JsonResponse({'status': 'ok', 'removed': True})

    return JsonResponse({'status': 'ok', 'removed': False})