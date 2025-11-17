import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from django.test import Client
from common_data.models import SchoolClass, UserProfile, Student, Lesson, Grade


@pytest.fixture(autouse=True)
def setup_groups():
    Group.objects.get_or_create(name="Student")
    Group.objects.get_or_create(name="Teacher")


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def school_class():
    return SchoolClass.objects.create(name="10A")


@pytest.fixture
def teacher_user():
    user = User.objects.create_user(username="teacher", password="pass123")
    user.profile.is_teacher = True
    user.profile.save()
    return user


@pytest.fixture
def student_user(school_class):
    user = User.objects.create_user(username="student", password="pass123")
    user.profile.is_student = True
    user.profile.save()
    student = Student.objects.create(user=user, school_class=school_class)
    return student


@pytest.fixture
def lesson(teacher_user, school_class):
    return Lesson.objects.create(
        title="Math Test",
        subject="Math",
        description="Quadratic equations",
        date="2025-11-17",
        teacher=teacher_user.profile,
        school_class=school_class
    )


@pytest.mark.django_db
def test_teacher_can_view_lessons_list(client, teacher_user, lesson):
    client.login(username="teacher", password="pass123")
    response = client.get(reverse("teacher:teacher_dashboard"))
    assert response.status_code == 200
    assert lesson in response.context["lessons"]
    assert b"Math Test" in response.content


@pytest.mark.django_db
def test_teacher_can_create_lesson(client, teacher_user, school_class):
    client.login(username="teacher", password="pass123")
    url = reverse("teacher:create_lesson")
    data = {
        "title": "New Physics Lesson",
        "subject": "Physics",
        "description": "Newton's laws",
        "date": "2025-12-01",
        "school_class": school_class.id,
        "homework": "Read page 100",
        "room": "205",
        "teacher": teacher_user.profile.id,
    }
    response = client.post(url, data)
    assert response.status_code == 302
    assert Lesson.objects.filter(title="New Physics Lesson").exists()


@pytest.mark.django_db
def test_teacher_can_add_grade(client, teacher_user, student_user, lesson):
    client.login(username="teacher", password="pass123")
    url = reverse("teacher:set_grade", kwargs={"lesson_id": lesson.id})
    data = {
        "student": student_user.id,
        "score": 5,
    }
    response = client.post(url, data)
    assert response.status_code == 302
    assert Grade.objects.filter(student=student_user, lesson=lesson, score=5).exists()