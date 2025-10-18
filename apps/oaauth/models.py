from apps.department.models import OAUser, OADepartment, UserStatusChoices

# 为避免导入错误，从 department 应用导入用户模型
# 因为 settings.py 中 AUTH_USER_MODEL = 'department.OAUser'