# transfer activity to user on register or login
from activities.models import Activity


def transfer_activity(guest_id, user):
    activity = Activity.objects.filter(guest_id=guest_id).first()
    if not activity:
        return

    activity.guest_id = None
    activity.user = user

    activity.save()
