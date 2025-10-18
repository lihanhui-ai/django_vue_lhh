from django.core.management.base import BaseCommand
from apps.department.models import OADepartment,OAUser
class Command(BaseCommand):

    def handle(self, *args, **options):
        # 初始化用户
        boarder = OADepartment.objects.get(name='董事会')
        developer = OADepartment.objects.get(name='开发部')
        operator = OADepartment.objects.get(name='运维部')
        saler = OADepartment.objects.get(name='销售部')
        hr = OADepartment.objects.get(name='HR部')
        finance = OADepartment.objects.get(name='财务部')

        # 创建用户，如果不存在才创建
        if not OAUser.objects.filter(email='3260853859@qq.com').exists():
            lihanhui = OAUser.objects.create_superuser(email='3260853859@qq.com',realname='李韩辉',password='3260853859')
            lihanhui.department = boarder
            lihanhui.save()
        
        if not OAUser.objects.filter(email='3066311424@qq.com').exists():
            lijinghui = OAUser.objects.create_superuser(email='3066311424@qq.com',realname='李经辉',password='3260853859')
            lijinghui.department = boarder
            lijinghui.save()
        
        if not OAUser.objects.filter(email='zhangshan@qq.com').exists():
            zhangshan = OAUser.objects.create_user(email='zhangshan@qq.com',realname='张三',password='3260853859')
            zhangshan.department = developer
            zhangshan.save()
        
        if not OAUser.objects.filter(email='lisi@qq.com').exists():
            lisi = OAUser.objects.create_user(email='lisi@qq.com',realname='李四',password='3260853859')
            lisi.department = operator
            lisi.save()
        
        if not OAUser.objects.filter(email='wangwu@qq.com').exists():
            wangwu = OAUser.objects.create_user(email='wangwu@qq.com',realname='王五',password='3260853859')
            wangwu.department = saler
            wangwu.save()
        
        if not OAUser.objects.filter(email='zhaoliu@qq.com').exists():
            zhaoliu = OAUser.objects.create_user(email='zhaoliu@qq.com',realname='赵六',password='3260853859')
            zhaoliu.department = hr
            zhaoliu.save()
        
        if not OAUser.objects.filter(email='sunqi@qq.com').exists():
            sunqi = OAUser.objects.create_user(email='sunqi@qq.com',realname='孙七',password='3260853859')
            sunqi.department = finance
            sunqi.save()
        
        self.stdout.write('初始化用户成功')