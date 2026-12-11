from datetime import date, time, timedelta

from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.test import TestCase, Client as DjangoTestClient
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone

from . import views
from .creneaux import creneaux_disponibles
from .form import (
    CreationRendezVousForm,
    ModifierRendezVousForm,
    RepondreRendezVousForm,
)
from .models import (
    Client,
    HoraireOuverture,
    Indisponibilite,
    Institution,
    RendezVous,
)


class ClientModelTest(TestCase):
    def setUp(self):
        self.client = Client.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            telephone='+222 XX XX XX XX'
        )

    def test_client_creation(self):
        self.assertEqual(self.client.username, 'testuser')
        self.assertEqual(self.client.get_full_name(), 'Test User')

    def test_client_str(self):
        self.assertEqual(str(self.client), 'testuser')


class InstitutionModelTest(TestCase):
    def setUp(self):
        self.institution = Institution.objects.create(
            nom='Hôpital Central',
            adresse='Rue principale 123',
            email='hopital@example.com',
            telephone='+222 XX XX XX XX',
            type_institution='SANTE',
            ville='Nouakchott'
        )

    def test_institution_creation(self):
        self.assertEqual(self.institution.nom, 'Hôpital Central')
        self.assertEqual(self.institution.type_institution, 'SANTE')

    def test_institution_str(self):
        self.assertEqual(str(self.institution), 'Hôpital Central')


class RendezVousModelTest(TestCase):
    def setUp(self):
        self.client = Client.objects.create_user(
            username='client1',
            email='client@example.com',
            password='testpass123',
            first_name='Jean',
            last_name='Dupont',
            telephone='+222 XX XX XX XX'
        )
        self.institution = Institution.objects.create(
            nom='Clinique',
            adresse='Boulevard 456',
            email='clinique@example.com',
            telephone='+222 XX XX XX XX',
            type_institution='SANTE'
        )
        self.rdv = RendezVous.objects.create(
            client=self.client,
            institution=self.institution,
            date=date(2026, 6, 15),
            heure=time(14, 30),
            motif='Consultation générale'
        )

    def test_rendez_vous_creation(self):
        self.assertEqual(self.rdv.statut, 'EN_ATTENTE')
        self.assertEqual(self.rdv.motif, 'Consultation générale')

    def test_rendez_vous_str(self):
        self.assertIn('Jean Dupont', str(self.rdv))
        self.assertIn('Clinique', str(self.rdv))


class HomeClientViewTest(TestCase):
    def setUp(self):
        self.client = DjangoTestClient()
        self.user = Client.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            telephone='+222 XX XX XX XX'
        )

    def test_home_client_requires_login(self):
        response = self.client.get(reverse('direction:home_client'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_home_client_logged_in(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('direction:home_client'))
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.context['form_creation'], CreationRendezVousForm)


class CreationRendezVousFormTest(TestCase):
    def setUp(self):
        self.institution = Institution.objects.create(
            nom='Test Inst',
            adresse='Adresse',
            email='test@inst.com',
            telephone='+222 XX XX XX XX',
            type_institution='SANTE'
        )
        self.date = timezone.localdate() + timedelta(days=7)
        HoraireOuverture.objects.create(
            institution=self.institution,
            jour_semaine=self.date.weekday(),
            heure_debut=time(9, 0),
            heure_fin=time(12, 0),
            duree_creneau=30,
        )

    def test_form_valid(self):
        form_data = {
            'institution': self.institution.id,
            'motif': 'Test motif',
            'date': self.date.isoformat(),
            'heure': '09:30'
        }
        form = CreationRendezVousForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)


class RendezVousAccessTest(TestCase):
    """Un client ne doit pouvoir modifier/supprimer que ses propres RDV."""

    def setUp(self):
        self.owner = Client.objects.create_user(
            username='owner', email='owner@example.com', password='testpass123',
            first_name='Owner', last_name='User', telephone='+222 00 00 00 01'
        )
        self.other = Client.objects.create_user(
            username='other', email='other@example.com', password='testpass123',
            first_name='Other', last_name='User', telephone='+222 00 00 00 02'
        )
        self.institution = Institution.objects.create(
            nom='Hôpital', adresse='Rue 1', email='hopital@example.com',
            telephone='+222 00 00 00 03', type_institution='SANTE'
        )
        self.rdv = RendezVous.objects.create(
            client=self.owner, institution=self.institution,
            date=date(2026, 6, 15), heure=time(10, 0), motif='Consultation'
        )
        self.http = DjangoTestClient()

    def test_update_own_rdv_allowed(self):
        self.http.force_login(self.owner)
        response = self.http.get(reverse('direction:update_rendezvous', args=[self.rdv.pk]))
        self.assertEqual(response.status_code, 200)

    def test_update_other_rdv_forbidden(self):
        self.http.force_login(self.other)
        response = self.http.get(reverse('direction:update_rendezvous', args=[self.rdv.pk]))
        self.assertEqual(response.status_code, 403)

    def test_delete_other_rdv_forbidden(self):
        self.http.force_login(self.other)
        response = self.http.post(reverse('direction:delete_rendezvous', args=[self.rdv.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(RendezVous.objects.filter(pk=self.rdv.pk).exists())

    def test_delete_own_rdv_allowed(self):
        self.http.force_login(self.owner)
        response = self.http.post(reverse('direction:delete_rendezvous', args=[self.rdv.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(RendezVous.objects.filter(pk=self.rdv.pk).exists())

    def test_delete_get_is_rejected(self):
        self.http.force_login(self.owner)
        response = self.http.get(reverse('direction:delete_rendezvous', args=[self.rdv.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(RendezVous.objects.filter(pk=self.rdv.pk).exists())


class InstitutionAccessTest(TestCase):
    """Un administrateur d'institution ne doit accéder qu'à sa propre institution."""

    def setUp(self):
        self.institution_admin = Client.objects.create_user(
            username='inst_admin', email='inst_admin@example.com', password='testpass123',
            first_name='Inst', last_name='Admin', telephone='+222 00 00 00 04'
        )
        self.other = Client.objects.create_user(
            username='other_client', email='other_client@example.com', password='testpass123',
            first_name='Other', last_name='Client', telephone='+222 00 00 00 05'
        )
        self.institution = Institution.objects.create(
            nom='Clinique', adresse='Rue 2', email='clinique@example.com',
            telephone='+222 00 00 00 06', type_institution='SANTE',
            admin=self.institution_admin
        )
        self.rdv = RendezVous.objects.create(
            client=self.other, institution=self.institution,
            date=date(2026, 6, 16), heure=time(11, 0), motif='Suivi'
        )
        self.http = DjangoTestClient()

    def test_dashboard_owner_allowed(self):
        self.http.force_login(self.institution_admin)
        response = self.http.get(reverse('institution:home_institution', args=[self.institution.pk]))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_other_user_forbidden(self):
        self.http.force_login(self.other)
        response = self.http.get(reverse('institution:home_institution', args=[self.institution.pk]))
        self.assertEqual(response.status_code, 403)

    def test_update_rdv_other_user_forbidden(self):
        self.http.force_login(self.other)
        response = self.http.post(
            reverse('institution:institution_update_rendezvous', args=[self.rdv.pk]),
            {'statut': 'CONFIRME'}
        )
        self.assertEqual(response.status_code, 403)
        self.rdv.refresh_from_db()
        self.assertEqual(self.rdv.statut, 'EN_ATTENTE')

    def test_update_rdv_owner_allowed(self):
        self.http.force_login(self.institution_admin)
        response = self.http.post(
            reverse('institution:institution_update_rendezvous', args=[self.rdv.pk]),
            {'statut': 'CONFIRME'}
        )
        self.assertEqual(response.status_code, 302)
        self.rdv.refresh_from_db()
        self.assertEqual(self.rdv.statut, 'CONFIRME')


class AdminDashboardAccessTest(TestCase):
    """Le tableau de bord global est réservé aux comptes staff."""

    def _request_for(self, user):
        request = RequestFactory().get('/institution/admin/')
        request.user = user
        return request

    def test_non_staff_user_is_forbidden(self):
        user = Client.objects.create_user(
            username='simple', email='simple@example.com', password='testpass123',
            telephone='+222 00 00 00 20'
        )

        with self.assertRaises(PermissionDenied):
            views.home_admin(self._request_for(user))

    def test_staff_user_can_access(self):
        staff = Client.objects.create_user(
            username='staff', email='staff@example.com', password='testpass123',
            telephone='+222 00 00 00 21', is_staff=True
        )

        response = views.home_admin(self._request_for(staff))

        self.assertEqual(response.status_code, 200)


class ClientAdminTest(TestCase):
    """L'admin des clients doit utiliser UserAdmin (mot de passe haché)."""

    def setUp(self):
        self.superuser = Client.objects.create_superuser(
            username='root', email='root@example.com', password='testpass123',
            telephone='+222 00 00 00 30'
        )
        self.client_user = Client.objects.create_user(
            username='member', email='member@example.com', password='testpass123',
            telephone='+222 00 00 00 31'
        )
        self.http = DjangoTestClient()
        self.http.force_login(self.superuser)

    def test_add_client_page_renders(self):
        response = self.http.get(reverse('admin:direction_client_add'))
        self.assertEqual(response.status_code, 200)

    def test_change_client_page_renders(self):
        response = self.http.get(
            reverse('admin:direction_client_change', args=[self.client_user.pk])
        )
        self.assertEqual(response.status_code, 200)


class CreneauxDisponiblesTest(TestCase):
    """Calcul des créneaux : horaires, occupations et fermetures."""

    def setUp(self):
        self.institution = Institution.objects.create(
            nom='Clinique Créneaux', adresse='Rue 5', email='creneaux@example.com',
            telephone='+222 00 00 00 40', type_institution='SANTE'
        )
        self.client_user = Client.objects.create_user(
            username='client_creneaux', email='client_creneaux@example.com',
            password='testpass123', telephone='+222 00 00 00 41'
        )
        self.date = timezone.localdate() + timedelta(days=7)
        self.horaire = HoraireOuverture.objects.create(
            institution=self.institution,
            jour_semaine=self.date.weekday(),
            heure_debut=time(9, 0),
            heure_fin=time(12, 0),
            duree_creneau=30,
        )

    def _creer_rdv(self, heure, statut='EN_ATTENTE', institution=None, client=None):
        return RendezVous.objects.create(
            client=client or self.client_user,
            institution=institution or self.institution,
            date=self.date,
            heure=heure,
            motif='Test',
            statut=statut,
        )

    def test_generation_des_creneaux(self):
        self.assertEqual(
            creneaux_disponibles(self.institution, self.date),
            [time(9, 0), time(9, 30), time(10, 0), time(10, 30), time(11, 0), time(11, 30)],
        )

    def test_sans_horaire_aucun_creneau(self):
        autre = Institution.objects.create(
            nom='Sans horaire', adresse='Rue 6', email='sanshoraire@example.com',
            telephone='+222 00 00 00 42', type_institution='AUTRE'
        )
        self.assertEqual(creneaux_disponibles(autre, self.date), [])

    def test_creneau_occupe_est_exclu(self):
        self._creer_rdv(time(9, 30))
        self.assertNotIn(time(9, 30), creneaux_disponibles(self.institution, self.date))

    def test_rdv_annule_libere_le_creneau(self):
        self._creer_rdv(time(9, 30), statut='ANNULE')
        self.assertIn(time(9, 30), creneaux_disponibles(self.institution, self.date))

    def test_jour_ferme(self):
        HoraireOuverture.objects.filter(pk=self.horaire.pk).update(actif=False)
        self.assertEqual(creneaux_disponibles(self.institution, self.date), [])

    def test_fermeture_de_la_journee(self):
        Indisponibilite.objects.create(
            institution=self.institution, date=self.date, motif='Jour férié'
        )
        self.assertEqual(creneaux_disponibles(self.institution, self.date), [])

    def test_fermeture_d_un_seul_creneau(self):
        Indisponibilite.objects.create(
            institution=self.institution, date=self.date, heure=time(10, 0)
        )
        slots = creneaux_disponibles(self.institution, self.date)
        self.assertNotIn(time(10, 0), slots)
        self.assertIn(time(10, 30), slots)

    def test_date_passee_sans_creneau(self):
        hier = timezone.localdate() - timedelta(days=1)
        self.assertEqual(creneaux_disponibles(self.institution, hier), [])

    def test_exclure_le_rdv_en_cours_de_modification(self):
        rdv = self._creer_rdv(time(9, 0))
        self.assertNotIn(time(9, 0), creneaux_disponibles(self.institution, self.date))
        self.assertIn(
            time(9, 0),
            creneaux_disponibles(self.institution, self.date, exclure_rdv=rdv.pk),
        )

    def test_contrainte_anti_doublon_en_base(self):
        self._creer_rdv(time(9, 0))
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self._creer_rdv(time(9, 0))

    def test_deux_rdv_annules_peuvent_partager_un_creneau(self):
        self._creer_rdv(time(9, 0), statut='ANNULE')
        self._creer_rdv(time(9, 0), statut='ANNULE')
        self.assertEqual(
            RendezVous.objects.filter(date=self.date, heure=time(9, 0)).count(), 2
        )

    def test_reactivation_d_un_rdv_annule_sur_creneau_occupe_est_refusee(self):
        self._creer_rdv(time(9, 0))
        rdv_annule = self._creer_rdv(time(9, 0), statut='ANNULE')

        form = RepondreRendezVousForm(
            data={'statut': 'CONFIRME'}, instance=rdv_annule
        )

        self.assertFalse(form.is_valid())


class CreneauxFormTest(TestCase):
    """Validation des formulaires de réservation."""

    def setUp(self):
        self.institution = Institution.objects.create(
            nom='Form Inst', adresse='Rue 7', email='forminst@example.com',
            telephone='+222 00 00 00 43', type_institution='SANTE'
        )
        self.client_user = Client.objects.create_user(
            username='formclient', email='formclient@example.com',
            password='testpass123', telephone='+222 00 00 00 44'
        )
        self.date = timezone.localdate() + timedelta(days=7)
        HoraireOuverture.objects.create(
            institution=self.institution,
            jour_semaine=self.date.weekday(),
            heure_debut=time(9, 0),
            heure_fin=time(12, 0),
            duree_creneau=30,
        )

    def _data(self, heure='09:00', rdv_date=None):
        return {
            'institution': self.institution.pk,
            'motif': 'Consultation',
            'date': (rdv_date or self.date).isoformat(),
            'heure': heure,
        }

    def test_creneau_libre_est_accepté(self):
        form = CreationRendezVousForm(data=self._data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_creneau_occupé_est_refusé(self):
        RendezVous.objects.create(
            client=self.client_user, institution=self.institution,
            date=self.date, heure=time(9, 0), motif='Déjà pris'
        )
        form = CreationRendezVousForm(data=self._data('09:00'))
        self.assertFalse(form.is_valid())

    def test_heure_hors_horaires_est_refusée(self):
        form = CreationRendezVousForm(data=self._data('13:00'))
        self.assertFalse(form.is_valid())

    def test_date_passée_est_refusée(self):
        hier = timezone.localdate() - timedelta(days=1)
        form = CreationRendezVousForm(data=self._data('09:00', rdv_date=hier))
        self.assertFalse(form.is_valid())

    def test_les_choix_heure_ne_contiennent_que_les_creneaux_libres(self):
        RendezVous.objects.create(
            client=self.client_user, institution=self.institution,
            date=self.date, heure=time(9, 30), motif='Pris'
        )
        form = CreationRendezVousForm(data=self._data('09:00'))
        valeurs = [choix[0] for choix in form.fields['heure'].choices]

        self.assertIn('09:00', valeurs)
        self.assertNotIn('09:30', valeurs)


class CreneauxJsonViewTest(TestCase):
    """Endpoint AJAX utilisé par le dashboard client."""

    def setUp(self):
        self.institution = Institution.objects.create(
            nom='Json Inst', adresse='Rue 8', email='jsoninst@example.com',
            telephone='+222 00 00 00 45', type_institution='SANTE'
        )
        self.user = Client.objects.create_user(
            username='jsonclient', email='jsonclient@example.com',
            password='testpass123', telephone='+222 00 00 00 46'
        )
        self.date = timezone.localdate() + timedelta(days=7)
        HoraireOuverture.objects.create(
            institution=self.institution, jour_semaine=self.date.weekday(),
            heure_debut=time(9, 0), heure_fin=time(10, 30), duree_creneau=30,
        )
        self.url = reverse('direction:creneaux_disponibles')
        self.http = DjangoTestClient()

    def _get(self, institution=None, rdv_date=None):
        return self.http.get(self.url, {
            'institution': institution or self.institution.pk,
            'date': (rdv_date or self.date).isoformat(),
        })

    def test_connexion_requise(self):
        response = self._get()
        self.assertEqual(response.status_code, 302)

    def test_retourne_les_creneaux_libres(self):
        self.http.force_login(self.user)
        response = self._get()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [c['valeur'] for c in response.json()['creneaux']],
            ['09:00', '09:30', '10:00'],
        )

    def test_parametres_manquants(self):
        self.http.force_login(self.user)
        response = self.http.get(self.url)
        self.assertEqual(response.status_code, 400)

    def test_date_invalide(self):
        self.http.force_login(self.user)
        response = self.http.get(self.url, {
            'institution': self.institution.pk, 'date': 'pas-une-date'
        })
        self.assertEqual(response.status_code, 400)


class GererHorairesViewTest(TestCase):
    """Configuration du planning par l'institution concernée."""

    def setUp(self):
        self.admin = Client.objects.create_user(
            username='planning_admin', email='planning_admin@example.com',
            password='testpass123', telephone='+222 00 00 00 47'
        )
        self.other = Client.objects.create_user(
            username='planning_other', email='planning_other@example.com',
            password='testpass123', telephone='+222 00 00 00 48'
        )
        self.institution = Institution.objects.create(
            nom='Planning Inst', adresse='Rue 9', email='planning@example.com',
            telephone='+222 00 00 00 49', type_institution='SANTE', admin=self.admin
        )
        self.date = timezone.localdate() + timedelta(days=7)
        self.url = reverse('institution:gerer_horaires')
        self.http = DjangoTestClient()

    def test_connexion_requise(self):
        self.assertEqual(self.http.get(self.url).status_code, 302)

    def test_autre_utilisateur_refusé(self):
        self.http.force_login(self.other)
        self.assertEqual(self.http.get(self.url).status_code, 403)

    def test_page_du_proprietaire(self):
        self.http.force_login(self.admin)
        response = self.http.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Planning hebdomadaire')

    def test_enregistrement_d_un_horaire(self):
        self.http.force_login(self.admin)
        response = self.http.post(self.url, {
            'action': 'horaire',
            'jour_semaine': self.date.weekday(),
            'heure_debut': '08:00',
            'heure_fin': '13:00',
            'duree_creneau': '30',
            'actif': 'on',
        })

        self.assertEqual(response.status_code, 302)
        horaire = HoraireOuverture.objects.get(institution=self.institution)
        self.assertEqual(horaire.heure_debut, time(8, 0))
        self.assertEqual(horaire.heure_fin, time(13, 0))

    def test_mise_a_jour_sans_duplicata(self):
        HoraireOuverture.objects.create(
            institution=self.institution, jour_semaine=self.date.weekday(),
            heure_debut=time(9, 0), heure_fin=time(12, 0), duree_creneau=30,
        )
        self.http.force_login(self.admin)

        self.http.post(self.url, {
            'action': 'horaire',
            'jour_semaine': self.date.weekday(),
            'heure_debut': '10:00',
            'heure_fin': '15:00',
            'duree_creneau': '45',
            'actif': 'on',
        })

        horaires = HoraireOuverture.objects.filter(institution=self.institution)
        self.assertEqual(horaires.count(), 1)
        self.assertEqual(horaires.first().duree_creneau, 45)

    def test_horaire_invalide_refusé(self):
        self.http.force_login(self.admin)
        response = self.http.post(self.url, {
            'action': 'horaire',
            'jour_semaine': self.date.weekday(),
            'heure_debut': '14:00',
            'heure_fin': '09:00',
            'duree_creneau': '30',
            'actif': 'on',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(HoraireOuverture.objects.filter(institution=self.institution).exists())

    def test_ajout_d_une_fermeture_de_journee(self):
        self.http.force_login(self.admin)
        response = self.http.post(self.url, {
            'action': 'indisponibilite',
            'date': self.date.isoformat(),
            'heure': '',
            'motif': 'Jour férié',
        })

        self.assertEqual(response.status_code, 302)
        indispo = Indisponibilite.objects.get(institution=self.institution)
        self.assertIsNone(indispo.heure)

    def test_suppression_fermeture_limitee_a_la_propre_institution(self):
        autre_institution = Institution.objects.create(
            nom='Autre Inst', adresse='Rue 10', email='autreplanning@example.com',
            telephone='+222 00 00 00 50', type_institution='AUTRE', admin=self.other
        )
        mienne = Indisponibilite.objects.create(
            institution=self.institution, date=self.date, motif='Ma fermeture'
        )
        etrangere = Indisponibilite.objects.create(
            institution=autre_institution, date=self.date, motif='Fermeture externe'
        )
        self.http.force_login(self.admin)

        self.http.post(self.url, {
            'action': 'supprimer_indisponibilite', 'pk': etrangere.pk,
        })
        self.assertTrue(Indisponibilite.objects.filter(pk=etrangere.pk).exists())

        self.http.post(self.url, {
            'action': 'supprimer_indisponibilite', 'pk': mienne.pk,
        })
        self.assertFalse(Indisponibilite.objects.filter(pk=mienne.pk).exists())


class CreationRendezVousViewTest(TestCase):
    """Réservation depuis le dashboard client."""

    def setUp(self):
        self.institution = Institution.objects.create(
            nom='Resa Inst', adresse='Rue 11', email='resa@example.com',
            telephone='+222 00 00 00 51', type_institution='SANTE'
        )
        self.user = Client.objects.create_user(
            username='resaclient', email='resaclient@example.com',
            password='testpass123', telephone='+222 00 00 00 52'
        )
        self.other = Client.objects.create_user(
            username='resaother', email='resaother@example.com',
            password='testpass123', telephone='+222 00 00 00 53'
        )
        self.date = timezone.localdate() + timedelta(days=7)
        HoraireOuverture.objects.create(
            institution=self.institution, jour_semaine=self.date.weekday(),
            heure_debut=time(9, 0), heure_fin=time(12, 0), duree_creneau=30,
        )
        self.url = reverse('direction:home_client')
        self.http = DjangoTestClient()

    def _post(self, heure='09:00'):
        return self.http.post(self.url, {
            'institution': self.institution.pk,
            'date': self.date.isoformat(),
            'heure': heure,
            'motif': 'Consultation',
        })

    def test_creation_sur_creneau_libre(self):
        self.http.force_login(self.user)

        response = self._post()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(RendezVous.objects.filter(
            client=self.user, institution=self.institution, heure=time(9, 0)
        ).exists())

    def test_creation_sur_creneau_occupe_est_refusée(self):
        RendezVous.objects.create(
            client=self.other, institution=self.institution,
            date=self.date, heure=time(9, 0), motif='Déjà réservé'
        )
        self.http.force_login(self.user)

        response = self._post('09:00')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(RendezVous.objects.count(), 1)
