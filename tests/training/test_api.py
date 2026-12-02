from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase, Client
from django.urls import reverse

from martial_arts.models import MartialArt
from training.models import TrainingSession


class TrainingSessionAPITests(TestCase):

    def setUp(self):
        self.test_client = Client()

        Group.objects.create(name='Students')

        UserModel = get_user_model()

        self.student = UserModel.objects.create_user(
            username='student',
            password='TestPassword123!',
        )

        self.martial_art = MartialArt.objects.create(
            name='Karate',
            description='Japanese martial art',
        )

        self.valid_data = {
            'title': 'Karate Training',
            'martial_art': self.martial_art.pk,
            'date': '2026-12-05',
            'start_time': '10:00',
            'end_time': '11:00',
            'capacity': 5,
            'description': 'Test training session',
        }

    def test_authenticated_student_can_read_training_sessions(self):
        # Arrange
        self.test_client.login(
            username='student',
            password='TestPassword123!',
        )

        url = reverse('api-training-list-create')

        # Act
        response = self.test_client.get(url)

        # Assert
        self.assertEqual(200, response.status_code)

    def test_student_cannot_create_training_session(self):
        # Arrange
        logged_in = self.test_client.login(
            username='student',
            password='TestPassword123!',
        )

        self.assertTrue(logged_in)

        url = reverse('api-training-list-create')

        # Act
        response = self.test_client.post(
            url,
            self.valid_data
        )

        # Assert
        self.assertEqual(403, response.status_code)

    def test_instructor_can_create_training_session(self):
        # Arrange
        instructors_group = Group.objects.create(
            name='Instructors'
        )

        UserModel = get_user_model()

        instructor = UserModel.objects.create_user(
            username='instructor',
            password='TestPassword123!',
        )

        instructor.groups.add(instructors_group)

        instructor.groups.remove(
            Group.objects.get(name='Students')
        )

        self.test_client.login(
            username='instructor',
            password='TestPassword123!',
        )

        url = reverse('api-training-list-create')

        # Act
        response = self.test_client.post(
            url,
            self.valid_data
        )

        # Assert
        self.assertEqual(201, response.status_code)

        training_session = TrainingSession.objects.get(
            title='Karate Training'
        )

        self.assertEqual(
            instructor,
            training_session.instructor
        )