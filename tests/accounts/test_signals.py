from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase


class AccountsSignalTests(TestCase):

    def test_new_user_is_added_to_students_group(self):
        # Arrange
        Group.objects.create(name='Students')

        UserModel = get_user_model()

        # Act
        user = UserModel.objects.create_user(
            username='new_student',
        )

        # Assert
        self.assertTrue(
            user.groups.filter(name='Students').exists()
        )