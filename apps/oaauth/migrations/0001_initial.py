# Generated migration file to prevent Django from looking for missing migrations
# User model is in department app, not in oaauth app

from django.db import migrations


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('department', '0001_initial'),
    ]

    operations = [
        # Empty migration to satisfy Django's migration system
        # Actual user model is in department app
    ]