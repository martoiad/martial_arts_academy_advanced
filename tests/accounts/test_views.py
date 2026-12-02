from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse


class AccountsViewTests(TestCase):

    def setUp(self):
        self.test_client = Client()

    def test_registration_creates_user(self):
        # Arrange
        url = reverse('register')

        valid_data = {
            'username': 'new_student',
            'email': 'student@example.com',
            'password1': 'TestPassword123!',
            'password2': 'TestPassword123!',
        }

        # Act
        self.test_client.post(url, valid_data)

        # Assert
        UserModel = get_user_model()

        self.assertTrue(
            UserModel.objects.filter(
                username='new_student'
            ).exists()
        )

    def test_anonymous_user_is_redirected_to_login(self):
        # Arrange
        url = reverse('member-dashboard')
        login_url = reverse('login')

        # Act
        response = self.test_client.get(url)

        # Assert
        self.assertRedirects(
            response,
            f'{login_url}?next={url}'
        )
