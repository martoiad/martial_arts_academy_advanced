from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase

from martial_arts.models import MartialArt
from training.models import TrainingSession


class TrainingSessionModelTests(TestCase):

    def setUp(self):
        self.martial_art = MartialArt.objects.create(
            name='Karate',
            description='Japanese martial art',
        )

        UserModel = get_user_model()

        self.instructor = UserModel.objects.create_user(
            username='instructor',
        )

        self.student_one = UserModel.objects.create_user(
            username='student_one',
        )

        self.student_two = UserModel.objects.create_user(
            username='student_two',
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

    def test_str_returns_session_title(self):
        # Arrange
        training_session = TrainingSession(
            title='Karate Training'
        )

        # Act
        result = str(training_session)

        # Assert
        self.assertEqual('Karate Training', result)

    def test_places_left_returns_available_places(self):
        # Arrange
        self.training_session.attendees.add(
            self.student_one,
            self.student_two,
        )

        # Act
        result = self.training_session.places_left

        # Assert
        self.assertEqual(3, result)

    def test_is_full_returns_true_when_capacity_reached(self):
        # Arrange
        self.training_session.capacity = 2
        self.training_session.attendees.add(
            self.student_one,
            self.student_two,
        )

        # Act
        result = self.training_session.is_full

        # Assert
        self.assertTrue(result)
