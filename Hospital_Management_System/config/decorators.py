from django.contrib.auth.decorators import user_passes_test


def group_required(*group_names):

    def check_group(user):

        # Superuser has access
        if user.is_superuser:
            return True

        # Check if user belongs to any of the groups
        return user.groups.filter(
            name__in=group_names
        ).exists()

    return user_passes_test(check_group)