from properties.services import change_room_status


def block_room(item, user):
    """Put the room under maintenance while this request is being repaired."""
    if item.room is None or item.room_status_before:
        return
    other = item.room.maintenancerequest_set.exclude(room_status_before="").first()
    item.room_status_before = other.room_status_before if other else item.room.status
    item.save()
    change_room_status(item.room, "under_maintenance", user=user, note=f"Repair {item.number}")


def release_room(item, user):
    """Give the room its old status back when no other repair is blocking it."""
    old_status = item.room_status_before
    if not old_status:
        return
    item.room_status_before = ""
    item.save()
    others = item.room.maintenancerequest_set.exclude(room_status_before="")
    if not others.exists() and item.room.status == "under_maintenance":
        change_room_status(item.room, old_status, user=user, note=f"Repair {item.number} finished")