from django.contrib import admin
from .models import Profile, Subject, Question, Answer, TeacherSlot

# Register your models here.

admin.site.register(Profile)
admin.site.register(Subject)
admin.site.register(Question)
admin.site.register(Answer)
admin.site.register(TeacherSlot)
