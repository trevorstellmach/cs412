import django.core.validators
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("project", "0008_alter_concert_rating"),
    ]

    operations = [
        migrations.AlterField(
            model_name="concert",
            name="rating",
            field=models.DecimalField(
                blank=True,
                decimal_places=1,
                max_digits=3,
                null=True,
                validators=[
                    django.core.validators.MinValueValidator(Decimal("0")),
                    django.core.validators.MaxValueValidator(Decimal("10")),
                    django.core.validators.StepValueValidator(Decimal("0.5")),
                ],
            ),
        ),
    ]
