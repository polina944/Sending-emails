from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from NewsPortal import settings
from news.models import Post
from news.views import subscribe


def send_notification(title, preview, pk, subscribers_emails):
    html_content = render_to_string(
        'email/post_created_email.html',
        {
            'link': f'{settings.SITE_URL}/news/{pk}/',
            'preview': preview,
            'title': title,
            'pk': pk}
    )

    message = EmailMultiAlternatives(
        subject=title,
        body="",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=subscribers_emails,
    )

    message.attach_alternative(html_content, "text/html")
    message.send()


@receiver(m2m_changed, sender=Post.categories.through)
def send_new_post(sender, instance, action, **kwargs):
    if not action == 'post_add':
        return
    post = Post.objects.get(pk=instance.pk)
    categories = post.categories.all()
    subscribers_emails = []

    for category in categories:
        subscribers = category.subscribers.all()
        subscribers_emails += [sub.email for sub in subscribers]

    subscribers_emails = list(set(subscribers_emails))
    send_notification(post.title, post.preview(), post.id, subscribers_emails)
