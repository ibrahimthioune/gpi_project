from django.test import TestCase, Client as DjangoTestClient
from django.urls import reverse

from direction.models import Client, Institution


class InstitutionRegistrationSecurityTest(TestCase):
    """L'inscription d'une institution doit être liée au compte connecté."""

    def setUp(self):
        self.user = Client.objects.create_user(
            username='instadmin', email='instadmin@example.com', password='testpass123',
            first_name='Inst', last_name='Admin', telephone='+222 00 00 00 10'
        )
        self.other = Client.objects.create_user(
            username='otheruser', email='otheruser@example.com', password='testpass123',
            first_name='Other', last_name='User', telephone='+222 00 00 00 11'
        )
        self.http = DjangoTestClient()

    def test_registration_requires_login(self):
        response = self.http.get(reverse('Compte:registration_institution'))
        self.assertEqual(response.status_code, 302)

    def test_admin_field_cannot_be_chosen_by_the_user(self):
        self.http.force_login(self.user)

        response = self.http.post(reverse('Compte:registration_institution'), {
            'nom': 'Clinique Test',
            'adresse': 'Rue 1',
            'type_institution': 'SANTE',
            'email': 'clinique.test@example.com',
            'telephone': '+222 00 00 00 12',
            # Tentative de contournement : ce champ ne doit pas être pris en compte.
            'admin': self.other.pk,
        })

        self.assertEqual(response.status_code, 302)
        institution = Institution.objects.get(email='clinique.test@example.com')
        self.assertEqual(institution.admin, self.user)

    def test_user_with_existing_institution_is_redirected(self):
        institution = Institution.objects.create(
            nom='Déjà là', adresse='Rue 3', email='dejala@example.com',
            telephone='+222 00 00 00 13', type_institution='SANTE',
            admin=self.user
        )
        self.http.force_login(self.user)

        response = self.http.get(reverse('Compte:registration_institution'))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            reverse('institution:home_institution', args=[institution.pk])
        )

    def test_registration_page_renders_without_admin_field(self):
        self.http.force_login(self.user)

        response = self.http.get(reverse('Compte:registration_institution'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Créer une institution')
        self.assertNotContains(response, 'name="admin"')


class InstitutionLoginSecurityTest(TestCase):
    """La connexion institution doit refuser un compte sans institution."""

    def setUp(self):
        self.user = Client.objects.create_user(
            username='simpleclient', email='simpleclient@example.com',
            password='testpass123', first_name='Simple', last_name='Client',
            telephone='+222 00 00 00 14'
        )
        self.http = DjangoTestClient()

    def test_non_institution_account_is_rejected(self):
        response = self.http.post(reverse('Compte:login_institution'), {
            'username': 'simpleclient',
            'password': 'testpass123',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'pas associé')
        self.assertNotIn('_auth_user_id', self.http.session)
