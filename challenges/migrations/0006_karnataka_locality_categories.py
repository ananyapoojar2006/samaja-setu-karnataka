from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("challenges", "0005_feedbackreply")]
    operations = [
        migrations.AddField(
            model_name="challenge", name="locality",
            field=models.CharField(blank=True, help_text="Village, ward, taluk, hobli or locality", max_length=120),
        ),
        migrations.AlterField(
            model_name="challenge", name="category",
            field=models.CharField(blank=True, choices=[
                ("education", "Education"), ("water", "Water resources"),
                ("sanitation", "Sanitation and waste management"), ("energy", "Energy"),
                ("health", "Healthcare"), ("agriculture", "Agriculture"),
                ("environment", "Environment"), ("urban_development", "Urban infrastructure"),
                ("accessibility", "Accessibility and inclusion"),
                ("public_administration", "Public service delivery"),
                ("livelihood", "Rural livelihoods"), ("other", "Other")
            ], max_length=30),
        ),
    ]
