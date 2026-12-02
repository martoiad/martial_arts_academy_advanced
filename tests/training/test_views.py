from datetime import date, time

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase, Client
from django.urls import reverse

from martial_arts.models import MartialArt
from training.models import TrainingSession


class TrainingSessionViewTests(TestCase):

    def setUp(self):
        self.test_client = Client()

        Group.objects.create(name='Students')

        UserModel = get_user_model()

        self.instructor = UserModel.objects.create_user(
            username='instructor',
        )

        self.student = UserModel.objects.create_user(
            username='student',
            password='TestPassword123!',
        )

        self.martial_art = MartialArt.objects.create(
            name='Karate',
            description='Japanese martial art',
        )

        self.training_session = TrainingSession.objects.create(
            title='Karate Training',
            martial_art=self.martial_art,
            instructor=self.instructor,
            date=date(2026, 12, 5),
            start_time=time(10, 0),
            end_time=time(11, 0),
            capacity=5,
        )

    def test_training_list_renders_correct_template(self):
        # Arrange
        url = reverse('training-list')

        # Act
        response = self.test_client.get(url)

        # Assert
        self.assertTemplateUsed(
            response,
            'training/trainingsession_list.html'
        )

    def test_student_can_join_training_session(self):
        # Arrange
        self.test_client.login(
            username='student',
            password='TestPassword123!',
        )

        url = reverse(
            'training-join',
            kwargs={'pk': self.training_session.pk}
        )

        # Act
        self.test_client.post(url)

        # Assert
        self.assertTrue(
            self.training_session.attendees.filter(
                pk=self.student.pk
            ).exists()
        )

    def test_student_cannot_join_full_training_session(self):
        # Arrange
        self.training_session.capacity = 1
        self.training_session.save()

        UserModel = get_user_model()

        existing_attendee = UserModel.objects.create_user(
            username='existing_attendee',
        )

        self.training_session.attendees.add(existing_attendee)

        self.test_client.login(
            username='student',
            password='TestPassword123!',
        )

        url = reverse(
            'training-join',
            kwargs={'pk': self.training_session.pk}
        )

        # Act
        response = self.test_client.post(url)

        # Assert
        self.assertRedirects(
            response,
            reverse(
                'training-detail',
                kwargs={'pk': self.training_session.pk}
            )
        )

        self.assertFalse(
            self.training_session.attendees.filter(
                pk=self.student.pk
            ).exists()
        )

    def test_student_can_leave_training_session(self):
        # Arrange
        self.training_session.attendees.add(self.student)

        self.test_client.login(
            username='student',
            password='TestPassword123!',
        )

        url = reverse(
            'training-leave',
            kwargs={'pk': self.training_session.pk}
        )

        # Act
        response = self.test_client.post(url)

        # Assert
        self.assertRedirects(
            response,
            reverse(
                'training-detail',
                kwargs={'pk': self.training_session.pk}
            )
        )

        self.assertFalse(
            self.training_session.attendees.filter(
                pk=self.student.pk
            ).exists()
        )
