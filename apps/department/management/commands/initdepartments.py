from django.core.management.base import BaseCommand
from apps.department.models import OADepartment

class Command(BaseCommand):
    def handle(self, *args, **options):
        # 初始化部门结构，支持层级关系
        
        # 首先创建顶级部门
        board_dept = OADepartment.objects.create(
            name='董事会', 
            intro='董事会', 
            code='BOARD'
        )
        
        # 创建各个子部门
        hr_dept = OADepartment.objects.create(
            name='HR部', 
            intro='人力资源部', 
            code='HR',
            parent=board_dept
        )
        
        finance_dept = OADepartment.objects.create(
            name='财务部', 
            intro='财务管理部', 
            code='FINANCE',
            parent=board_dept
        )
        
        # 创建技术部门
        tech_dept = OADepartment.objects.create(
            name='技术部', 
            intro='技术开发与维护', 
            code='TECH',
            parent=board_dept
        )
        
        dev_dept = OADepartment.objects.create(
            name='开发部', 
            intro='软件开发', 
            code='DEV',
            parent=tech_dept
        )
        
        ops_dept = OADepartment.objects.create(
            name='运维部', 
            intro='系统运维', 
            code='OPS',
            parent=tech_dept
        )
        
        # 创建业务部门
        sales_dept = OADepartment.objects.create(
            name='销售部', 
            intro='产品销售', 
            code='SALES',
            parent=board_dept
        )
        
        market_dept = OADepartment.objects.create(
            name='市场部', 
            intro='市场推广', 
            code='MARKET',
            parent=board_dept
        )
        
        self.stdout.write('初始化部门结构成功')