from .models import RoomStatusHistory


def change_room_status(room, new_status, user=None, note=""):
    """Change a room's status and record it in the history."""
    valid = [value for value, label in room.STATUS_CHOICES]
    if new_status not in valid:
        raise ValueError(f"Invalid status: {new_status}")
    old_status = room.status
    if old_status == new_status:
        return room
    room.status = new_status
    room.save()
    RoomStatusHistory.objects.create(room=room, old_status=old_status,
                                     new_status=new_status, changed_by=user,
                                     note=note)
    return room