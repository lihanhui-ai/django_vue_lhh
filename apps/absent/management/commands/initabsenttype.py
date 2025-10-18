from django.core.management.base import BaseCommand
from apps.absent.models import AbsentType


class Command(BaseCommand):
    help = '初始化考勤类型'

    def handle(self, *args, **options):
        absent_types = [
            {'name': '事假'},
            {'name': '病假'},
            {'name': '年假'},
            {'name': '婚假'},
            {'name': '产假'},
            {'name': '丧假'},
            {'name': '探亲假'},
            {'name': '其他假'},
        ]
        absents = []
        for absent_type in absent_types:
            absents.append(AbsentType(**absent_type))
        AbsentType.objects.bulk_create(absents)
        self.stdout.write(self.style.SUCCESS('初始化考勤类型成功'))