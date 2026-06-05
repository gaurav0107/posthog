from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("posthog", "1210_team_ingested_production_event"),
    ]

    # Additive, metadata-only. Nullable timestamp — no Postgres-level DEFAULT needed
    # because INSERTs that omit the column get NULL automatically, which is exactly
    # what the non-Django writers (nodejs/ Jest fixtures, rust/ services) want here.
    # Verify with `sqlmigrate` that the generated SQL is just `ADD COLUMN ... NULL`.
    operations = [
        migrations.AddField(
            model_name="team",
            name="ingested_production_event_last_checked_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
