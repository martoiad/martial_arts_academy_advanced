from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase

from martial_arts.models import MartialArt
from training.forms import TrainingSessionForm


class TrainingSessionFormTests(TestCase):

    def setUp(self):
        self.martial_art = MartialArt.objects.create(
            name='Karate',
            description='Japanese martial art',
        )

        UserModel = get_user_model()

        self.instructor = UserModel.objects.create_user(
            username='instructor',
        )

        instructors_group = Group.objects.create(
            name='Instructors',
        )

        self.instructor.groups.add(instructors_group)

        self.valid_data = {
            'title': 'Karate Training',
            'martial_art': self.martial_art.pk,
            'instructor': self.instructor.pk,
            'date': '2026-12-05',
            'start_time': '10:00',
            'end_time': '11:00',
            'capacity': 5,
            'description': 'Test training session',
        }

    def test_form_is_valid_when_end_time_is_later(self):
        # Arrange
        form = TrainingSessionForm(data=self.valid_data)

        # Act
        result = form.is_valid()

        # Assert
        self.assertTrue(result)

    def test_form_is_invalid_when_end_time_is_earlier(self):
        # Arrange
        self.valid_data['end_time'] = '09:00'
        form = TrainingSessionForm(data=self.valid_data)

        # Act
        result = form.is_valid()

        # Assert
        self.assertFalse(result)

    def test_form_is_invalid_when_times_are_equal(self):
        # Arrange
        self.valid_data['end_time'] = '10:00'
        form = TrainingSessionForm(data=self.valid_data)

        # Act
        result = form.is_valid()

        # Assert
        self.assertFalse(result)