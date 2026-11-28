from django.db import models
from django.contrib.auth.models import User
# DJANGO USER MODEL ALREADY GIVE US :- FIRST_NAME,LAST_NAME,EMAIL,PASSWORD,USERNAME
# Create your models here.

# THIS WILL BE PROFILE MODEL :-

class Profile(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE)   # Connects this Profile with one Django built-in User; each User will have one Profile
    contact_no = models.CharField(max_length=10 ,unique=True)   # this will store the contact which will be unique
    current_streak = models.PositiveIntegerField(default=0)    # Stores the user's current streak; it cannot be negative
    longest_streak = models.PositiveIntegerField(default=0)    # Stores the user's highest/longest streak; it cannot be negative
    last_activity_date = models.DateField(null=True,blank=True)  # Stores the user's last activity date; it can initially be empty

    def __str__(self):          
        return self.user.username       # Displays the connected User's username when the Profile is shown in Django admin


# THIS WILL BE SUBJECT MODEL :-
class Subject(models.Model):
    sub_name = models.CharField(max_length= 100)     
    sub_code = models.CharField(max_length=20,unique=True)   

    def __str__(self):
        return f"{self.sub_code} : {self.sub_name}"     # in admin we can see it as ,ex:- INT108 : Introduction to Computing,etc


# THIS WILL BE QUESTION MODEL :-
# 'related_name' tab especially useful hota hai jab same model (User) 
# ko multiple ForeignKeys reference kar rahe hon, 
# taaki reverse relationships clearly identify ho saken.

class Question(models.Model):
    author = models.ForeignKey(User ,on_delete = models.CASCADE ,related_name='questions')   # Each Question is created by one User; a User can create multiple Questions
    subject = models.ForeignKey(Subject,on_delete=models.CASCADE)       # Each Question is connected to one Subject; a Subject can have multiple Questions
    topic = models.CharField(max_length=50)     
    title = models.CharField(max_length=100)
    desc = models.TextField(max_length=500)
    img = models.ImageField(upload_to='questions/', null=True,blank=True)    # The image is optional and uploaded images will be stored in media/questions/
    is_solved = models.BooleanField(default=False)        # By default, a newly created question is not solved
    solved_by = models.ForeignKey(User ,on_delete=models.SET_NULL ,null=True,blank=True ,related_name= 'solved_questions')   # Stores the User who solved the question; initially it can be empty
    solved_at = models.DateTimeField(null=True,blank=True)  # Stores the date and time when the question was marked as solved
    created_at = models.DateTimeField(auto_now_add=True)    # Automatically stores the date and time when the question is created
    updated_at = models.DateTimeField(auto_now=True)    # Automatically updates the date and time whenever the question is modified

    def __str__(self):
        return self.title   # in admin panel question field will be shown by its title

    
# THIS WILL BE ANSWER MODEL 
class Answer(models.Model):
    question = models.ForeignKey(Question ,on_delete=models.CASCADE ,related_name='answers')    # Each Answer belongs to one Question; a Question can have multiple answers
    author = models.ForeignKey(User ,on_delete=models.CASCADE ,related_name='answers')   # Each Answer is written by one User; a User can write multiple answers
    ans_text = models.TextField(max_length=500)
    img = models.ImageField(upload_to='answers/', null=True,blank=True)     # Uploaded images will be stored inside media/answers/ and the image is optional
    is_accepted = models.BooleanField(default=False)        # Stores whether this answer has been accepted as the correct answer
    created_time = models.DateTimeField(auto_now_add=True)     # Automatically stores the date and time when the answer is created
    updated_time = models.DateTimeField(auto_now=True)      # Automatically updates the date and time whenever the answer is modified

    def __str__(self):
        return f"Answer by {self.author.username}"      # in admin panel answers field will be shown by author name 

# THIS WILL BE TEACHER SLOT MODEL :-

class TeacherSlot(models.Model):
    teacher = models.ForeignKey(User,on_delete=models.CASCADE ,related_name='teacher_slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    cabin = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.teacher.username} - {self.date} ({self.start_time} to {self.end_time})"

