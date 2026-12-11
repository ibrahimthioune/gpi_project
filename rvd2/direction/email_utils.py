from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings


def send_rdv_confirmation_email(rendez_vous):
    """Envoie un email de confirmation de rendez-vous."""
    subject = f"Confirmation: Rendez-vous du {rendez_vous.date} à {rendez_vous.heure}"
    
    context = {
        'client': rendez_vous.client,
        'institution': rendez_vous.institution,
        'date': rendez_vous.date,
        'heure': rendez_vous.heure,
        'motif': rendez_vous.motif,
        'statut': rendez_vous.get_statut_display(),
    }
    
    html_message = render_to_string('emails/rdv_confirmation.html', context)
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [rendez_vous.client.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_rdv_reminder_email(rendez_vous):
    """Envoie un rappel 24h avant le rendez-vous."""
    subject = f"Rappel: Votre rendez-vous de demain à {rendez_vous.heure}"
    
    context = {
        'client': rendez_vous.client,
        'institution': rendez_vous.institution,
        'date': rendez_vous.date,
        'heure': rendez_vous.heure,
    }
    
    html_message = render_to_string('emails/rdv_reminder.html', context)
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [rendez_vous.client.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_rdv_cancellation_email(rendez_vous):
    """Envoie une notification d'annulation."""
    subject = f"Annulation: Rendez-vous du {rendez_vous.date} à {rendez_vous.heure}"
    
    context = {
        'client': rendez_vous.client,
        'institution': rendez_vous.institution,
        'date': rendez_vous.date,
        'heure': rendez_vous.heure,
    }
    
    html_message = render_to_string('emails/rdv_cancellation.html', context)
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [rendez_vous.client.email],
        html_message=html_message,
        fail_silently=True,
    )
