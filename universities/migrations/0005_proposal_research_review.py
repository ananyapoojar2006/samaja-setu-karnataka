from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("universities", "0004_proposal_gov_note_proposal_gov_status_roommessage")]
    operations = [
        migrations.AddField(
            model_name="proposal",
            name="research_status",
            field=models.CharField(choices=[("existing", "Existing solution identified"), ("adaptation", "Existing solution needs adaptation"), ("new", "No suitable existing solution — develop a new one")], default="new", max_length=16),
        ),
        migrations.AddField(
            model_name="proposal",
            name="existing_solution_notes",
            field=models.TextField(blank=True, help_text="Mention prior research, products, patents or solutions reviewed and what gaps remain."),
        ),
    ]
