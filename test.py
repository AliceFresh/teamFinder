import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "team_finder.settings")
django.setup()

from users.models import User, Skill
from projects.models import Project


skills = ['Python', 'Django', 'PostgreSQL', 'Docker', 'JavaScript', 'React']
for skill_name in skills:
    skill, created = Skill.objects.get_or_create(name=skill_name)
    print(f'{"Создан" if created else "Существует"}: {skill_name}')

# Создаём тестовых пользователей
users_data = [
    {'email': 'ivan@test.ru', 'name': 'Иван', 'surname': 'Петров', 'password': 'test123'},
    {'email': 'maria@test.ru', 'name': 'Мария', 'surname': 'Сидорова', 'password': 'test123'},
    {'email': 'alex@test.ru', 'name': 'Алексей', 'surname': 'Кузнецов', 'password': 'test123'},
]

created_users = []
for data in users_data:
    user, created = User.objects.get_or_create(
        email=data['email'],
        defaults={'name': data['name'], 'surname': data['surname']}
    )
    if created:
        user.set_password(data['password'])
        user.save()
        print(f'Создан пользователь: {data["email"]}')
    else:
        print(f'Пользователь уже существует: {data["email"]}')
    created_users.append(user)

python_skill = Skill.objects.get(name='Python')
django_skill = Skill.objects.get(name='Django')
docker_skill = Skill.objects.get(name='Docker')
postgres_skill = Skill.objects.get(name='PostgreSQL')

created_users[0].skills.add(python_skill, django_skill, postgres_skill)
created_users[1].skills.add(python_skill, docker_skill)
created_users[2].skills.add(docker_skill, postgres_skill)
print('Навыки добавлены пользователям')

projects_data = [
    {'name': 'Веб-приложение на Django', 'owner': created_users[0], 'description': 'Разрабатываем веб-приложение на Django с использованием PostgreSQL'},
    {'name': 'API на FastAPI', 'owner': created_users[1], 'description': 'Создаём высокопроизводительное API на FastAPI'},
    {'name': 'Деплой в Docker', 'owner': created_users[2], 'description': 'Настраиваем деплой приложений в Docker контейнерах'},
]

for p in projects_data:
    project = Project.objects.create(
        name=p['name'],
        description=p['description'],
        owner=p['owner'],
        status='open'
    )
    project.participants.add(p['owner'])
    print(f'Создан проект: {p["name"]}')

print(f'Всего пользователей: {User.objects.count()}')
print(f'Всего проектов: {Project.objects.count()}')
print(f'Всего навыков: {Skill.objects.count()}')

print('\nПользователи и их навыки:')
for user in User.objects.all():
    skills_list = ", ".join([s.name for s in user.skills.all()])
    print(f'{user.email}: {skills_list if skills_list else "нет навыков"}')
