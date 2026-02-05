from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = 'Load formula data from fixtures'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing formulas before loading',
        )

    def handle(self, *args, **options):
        from calculator.models import Formula

        if options['clear']:
            count = Formula.objects.count()
            Formula.objects.all().delete()
            self.stdout.write(
                self.style.WARNING(f'Deleted {count} existing formulas')
            )

        call_command('loaddata', 'formulas.json', verbosity=0)

        count = Formula.objects.count()
        self.stdout.write(
            self.style.SUCCESS(f'Successfully loaded {count} formulas')
        )
