from django.db import models
from apps.department.models import OAUser,OADepartment

# Create your models here.

class Inform(models.Model):
    title = models.CharField(max_length=150)
    content = models.TextField()
    author = models.ForeignKey(OAUser,on_delete=models.CASCADE,related_name='informs',related_query_name='informs')
    departments = models.ManyToManyField(OADepartment,related_name='informs',related_query_name='informs')
    create_time = models.DateTimeField(auto_now_add=True)
    public = models.BooleanField(default=False)

    class Meta:
        ordering = ('-create_time',)

    def __str__(self):
        return self.title

class InformReads(models.Model):
    inform = models.ForeignKey(Inform,on_delete=models.CASCADE,related_name='reads',related_query_name='reads')
    user = models.ForeignKey(OAUser,on_delete=models.CASCADE,related_name='reads',related_query_name='reads')
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-create_time',)
        unique_together = ('inform', 'user')

    def __str__(self):
        return f"{self.inform.title} - {self.user.realname}"