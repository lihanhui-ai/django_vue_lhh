from django.core.management.base import BaseCommand
from apps.department.models import OADepartment

class Command(BaseCommand):
    def handle(self, *args, **options):
        # 初始化部门结构，支持层级关系
        # 检查是否已存在董事会部门，避免重复创建
        board_dept, created = OADepartment.objects.get_or_create(
            name='董事会', 
            defaults={
                'intro': '董事会', 
                'code': 'BOARD'
            }
        )
        
        if created:
            # 创建各个子部门
            hr_dept, _ = OADepartment.objects.get_or_create(
                name='HR部', 
                defaults={
                    'intro': '人力资源部', 
                    'code': 'HR',
                    'parent': board_dept
                }
            )
            
            finance_dept, _ = OADepartment.objects.get_or_create(
                name='财务部', 
                defaults={
                    'intro': '财务管理部', 
                    'code': 'FINANCE',
                    'parent': board_dept
                }
            )
            
            # 创建技术部门
            tech_dept, _ = OADepartment.objects.get_or_create(
                name='技术部', 
                defaults={
                    'intro': '技术开发与维护', 
                    'code': 'TECH',
                    'parent': board_dept
                }
            )
            
            dev_dept, _ = OADepartment.objects.get_or_create(
                name='开发部', 
                defaults={
                    'intro': '软件开发', 
                    'code': 'DEV',
                    'parent': tech_dept
                }
            )
            
            ops_dept, _ = OADepartment.objects.get_or_create(
                name='运维部', 
                defaults={
                    'intro': '系统运维', 
                    'code': 'OPS',
                    'parent': tech_dept
                }
            )
            
            # 创建业务部门
            sales_dept, _ = OADepartment.objects.get_or_create(
                name='销售部', 
                defaults={
                    'intro': '产品销售', 
                    'code': 'SALES',
                    'parent': board_dept
                }
            )
            
            market_dept, _ = OADepartment.objects.get_or_create(
                name='市场部', 
                defaults={
                    'intro': '市场推广', 
                    'code': 'MARKET',
                    'parent': board_dept
                }
            )
            
            self.stdout.write('初始化部门结构成功')
        else:
            self.stdout.write('部门结构已存在，无需初始化')