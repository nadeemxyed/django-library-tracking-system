from celery import shared_task
from .models import Loan
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
import logging

logger = logging.getLogger(name='tasks')


@shared_task
def send_loan_notification(loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        member_email = loan.member.user.email
        book_title = loan.book.title
        send_mail(
            subject='Book Loaned Successfully',
            message=f'Hello {loan.member.user.username},\n\nYou have successfully loaned "{book_title}".\nPlease return it by the due date.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member_email],
            fail_silently=False,
        )
    except Loan.DoesNotExist:
        pass


@shared_task
def check_overdue_loans():
    email_sent = 0
    try:
        today = timezone.now().date()
        loans = Loan.objects.filter(is_returned=False, due_date__lt=today).select_related('book', 'member__user')
        logger.info(f"get total {loans.count()} loans")
        for loan in loans:
            user = loan.member.user
            subject = "Loan reminder"
            message = f"""
            HI {user.username}
            Loan due date is ner 
            please return loan as soon as possible for book {loan.book.title} 
            """
            member_email = user.email
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[member_email],
                fail_silently=False,
            )
            email_sent += 1
    except Exception as e:
        logger.exception(f"Ex in sending email. Ex {e}")

    return f"Sent {email_sent} successfully"
