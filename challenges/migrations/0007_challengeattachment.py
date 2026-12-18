import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("challenges", "0006_karnataka_locality_categories"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="ChallengeAttachment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("file", models.FileField(upload_to="challenge_attachments/%Y/%m/")),
                ("file_type", models.CharField(choices=[("image", "Image"), ("video", "Video"), ("document", "Document")], default="document", max_length=12)),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                ("challenge", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="attachments", to="challenges.challenge")),
                ("uploaded_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="challenge_attachments", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["uploaded_at"]},
        ),
    ]
