from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_alter_user_role_organisationprofile")]
    operations = [
        migrations.AlterField(
            model_name="organisationprofile", name="organisation_type",
            field=models.CharField(choices=[("university", "University"), ("industry", "Industry"), ("government", "Government department"), ("local_body", "Panchayat / Urban Local Body")], max_length=20),
        ),
        migrations.AddField(
            model_name="organisationprofile", name="partner_kind",
            field=models.CharField(choices=[("industry", "Industry"), ("startup", "Startup"), ("msme", "MSME"), ("csr", "CSR organisation")], default="industry", max_length=20),
        ),
    ]
