from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from shortuuidfield import ShortUUIDField

# Create your models here.

class UserStatusChoices(models.IntegerChoices):
    ACTIVE = 1
    LOCKEO = 3
    UNACTIVE = 2

class OAUserManager(models.Manager):
    def create_user(self, email, realname, password, department=None):
        user = self.model(
            email=email,
            realname=realname,
            department=department
        )
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, realname, password, department=None):
        user = self.create_user(email, realname, password, department)
        user.status = UserStatusChoices.ACTIVE
        user.is_superuser = True
        user.is_staff = True
        user.save()
        return user

class OAUser(AbstractBaseUser, PermissionsMixin):
    uid = ShortUUIDField(primary_key=True)
    realname = models.CharField(max_length=150)
    email = models.EmailField(unique=True, blank=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=False)
    status = models.IntegerField(choices=UserStatusChoices.choices, default=UserStatusChoices.UNACTIVE)
    date_joined = models.DateTimeField(auto_now= True)
    department = models.ForeignKey('OADepartment',on_delete=models.SET_NULL,null= True,related_name='staffs',related_query_name='staffs')

    objects = OAUserManager()

    EMAIL_FIELD = "email"
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["realname","password"]

    def clean(self):
        super().clean()
        self.email = self.__class__.objects.normalize_email(self.email)

    def get_full_name(self):
        return self.realname

    def get_short_name(self):
        """Return the short name for the user."""
        return self.realname

    class Meta:
        ordering = ['uid']  # 添加默认排序规则

class OADepartment(models.Model):
    name = models.CharField(max_length=150)
    intro = models.CharField(max_length=150)
    # 添加父级部门支持层级结构
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    # 部门编码
    code = models.CharField(max_length=50, unique=True, help_text="部门编码")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    #部门管理者
    leader = models.OneToOneField(OAUser,on_delete=models.SET_NULL,null= True,related_name='leader_department',related_query_name='leader_department')
    #manager
    manager = models.ForeignKey(OAUser,on_delete=models.SET_NULL,null= True,related_name='manager_department',related_query_name='manager_department')
    
    class Meta:
        ordering = ['id']  # 添加默认排序规则

class CarouselImage(models.Model):
    """轮播图图片模型"""
    title = models.CharField(max_length=200, verbose_name="标题")
    image = models.ImageField(upload_to='carousel/', verbose_name="轮播图片")
    order = models.IntegerField(default=0, verbose_name="排序")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    
    class Meta:
        verbose_name = "轮播图"
        verbose_name_plural = "轮播图"
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return self.title