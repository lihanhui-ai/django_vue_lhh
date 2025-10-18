from django.db import models
from django.contrib.auth import get_user_model

OAUser = get_user_model()

# Create your models here.
class Staff(models.Model):
    """
    员工扩展信息模型
    """
    user = models.OneToOneField(OAUser, on_delete=models.CASCADE, related_name='staff_profile')
    position = models.CharField(max_length=100, verbose_name='职位', blank=True)
    hire_date = models.DateField(verbose_name='入职日期', null=True, blank=True)
    phone = models.CharField(max_length=20, verbose_name='电话', blank=True)
    address = models.CharField(max_length=200, verbose_name='地址', blank=True)
    
    class Meta:
        verbose_name = '员工信息'
        verbose_name_plural = '员工信息'
        
    def __str__(self):
        return f"{self.user.realname}的扩展信息"