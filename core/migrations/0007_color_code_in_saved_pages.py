"""Render the saved posts and projects again, now that code is colored.

Their HTML is made when they're saved, so what was written before Pygments was
installed would stay uncolored until somebody happened to edit it. Only the
rendered HTML changes, and only where it comes out different; the Markdown and
updated_at are left alone.
"""

import markdown
from django.db import migrations

PROJECT_SECTIONS = [
    "overview", "motivation", "expected_outcome", "how_its_built", "challenges", "lessons_learned",
]


def render(text):
    # A copy of core.models.render_markdown as it was for this migration.
    return markdown.markdown(
        text,
        extensions=["fenced_code", "codehilite", "tables", "toc"],
        extension_configs={"codehilite": {"guess_lang": False}},
    )


def render_again(model, fields):
    for row in model.objects.all():
        changed = {}
        for field in fields:
            html = render(getattr(row, field))
            if html != getattr(row, f"{field}_html"):
                changed[f"{field}_html"] = html
        if changed:
            # update(), not save(): it leaves updated_at as it was.
            model.objects.filter(pk=row.pk).update(**changed)


def forwards(apps, schema_editor):
    render_again(apps.get_model("core", "Post"), ["content"])
    render_again(apps.get_model("core", "Project"), PROJECT_SECTIONS)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0006_unnecessary_obstacles_page_and_draft_post"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
