from celery import shared_task

from celery.utils.log import get_task_logger
import time
logger = get_task_logger(__name__)


@shared_task(bind=True, max_retries=3)
def send_deactivation_email(self, subject, to, content):
    try:
        time.sleep(150)
        logger.info(
            f'Email subject: {subject} | Content: {content} | Recipient: {to}',
            subject,
            content,
            to
        )


        return True
    except Exception as e:
        raise self.retry(
            exec=exec,
            countdown=60
        )