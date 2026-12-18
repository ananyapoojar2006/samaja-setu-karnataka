def can_view(user, challenge):
    """Owner and admin always; other roles only after the challenge passed review."""
    if not user.is_authenticated:
        return challenge.status not in ("submitted", "review", "rejected") and challenge.duplicate_of_id is None
    if user.is_superuser or user.role == "admin":
        return True
    if challenge.submitted_by_id == user.id:
        return True
    if user.role in ("citizen", "university", "industry", "government", "local_body"):
        return challenge.status not in ("submitted", "review", "rejected")
    return False