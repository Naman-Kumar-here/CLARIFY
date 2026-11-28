from django import forms        # custom fields/forms banane ke liye
from django.contrib.auth.models import User    # Django ke User model ke saath kaam karne ke liye
from django.contrib.auth.forms import UserCreationForm  # password + confirm password validation already deta hai
from .models import Profile,Question,Answer,TeacherSlot    # contact number validate/save karne ke liye
from django.utils import timezone

# FORM FOR REGISTRATION  :-
class StudentRegistrationForm(UserCreationForm):
    name = forms.CharField(max_length=20)       # It is Decleared Manually By Ourself
    email = forms.EmailField()                   # It is Decleared Manually By Ourself
    contact_no = forms.CharField(max_length=10)  # It is Decleared Manually By Ourself

    class Meta:     # Meta.fields mein model se generate hone wale fields specify karte hain.
        model = User       # these will be given to us in User module (built-in by djnago)
        fields=(
            'username',       # Parent UserCreationForm se milta hai.
            'password1',       # Parent UserCreationForm se milte hain.
            'password2',       # Parent UserCreationForm se milte hain.
        )

    # CLEANING [PUTTING CONDITIONS] ON EMAIL
    def clean_email(self):
        email = self.cleaned_data.get('email')   # Cleaned_data naam ke container mein jao, email naam ki key dhundo aur uski value nikaal kar email variable mein rakh do
        
        if User.objects.filter(email=email).exists():   # it will filter in User ,if that email already exist or not
            raise forms.ValidationError(                # if it existed before
                "This email is already registered."     # it will throw error with this text
            )
        return email    # if that email is unique then it will return email

    # CLEANING [PUTTING CONDITONS] ON CONTACT NUMBER
    def clean_contact_no(self):
        contact_no = self.cleaned_data.get('contact_no')  # Cleaned_data naam ke container mein jao, contact_no naam ki key dhundo aur uski value nikaal kar contact_no variable mein rakh do

        # Check if contact number contains only digits
        if not contact_no.isdigit():
            raise forms.ValidationError(
                "Contact number must contain only digits."
            )

        #check if contact_no has exactly 10 digits 
        if len(contact_no) != 10:
            raise forms.ValidationError(
                "Contact number must contain exactly 10 digits."
            )

        # Check if contact number is already registered
        if Profile.objects.filter(contact_no=contact_no).exists():
            raise forms.ValidationError(
                "This contact number is already registered."
            )
        return contact_no

    # IT WILL BE FINAL THAT WILL BE SAVED
    def save(self,commit=True):
        user = super().save(commit=False)  # super() parent class (UserCreationForm) ka save method call karega, Parent form se user banao, abhi database mein save nahi hoga
        # THESE TWO ARE PRESENT IN USER MODEL (PYTHON BUILT-IN MODEL)
        user.first_name = self.cleaned_data['name']   # Form se name lekar User model ke first_name mein store kar rahe hain
        user.email = self.cleaned_data['email']     # Form se email lekar User model ke email field mein store kar rahe hain

        if commit:      # Agar commit=True hai, tab User aur Profile database mein save honge.
            user.save()     # User ko pehle database mein save karna zaroori hai

            # CONTACT IS A FIELD OF PROFILE MODEL NOT USER MODEL SO IT WOULD BE ADDED SEPRATELY
            Profile.objects.create(user=user,contact_no = self.cleaned_data['contact_no'])
        return user     # Finally created user object return kar rahe hain


# FORM FOR CREATING QUESTION :-   [WE WILL TAKE THE DATA FROM USER (THESE FIELD ARE CREATED IN DATABASE)] 

class QuestionForm(forms.ModelForm):        # FORM NAME WILL BE QuestionForm 
    class Meta:
        model = Question        # IT WILL BE FROM 'Question' MODEL
        fields = (
            'subject',          # take the 'subject' field from 'Question' model
            'topic',            # take the 'topic' field from 'Question' model
            'title',            # take the 'title' field from 'Question' model
            'desc',             # take the 'desc' field from 'Question' model
            'img',              # take the 'img' field from 'Question' model
        )

# FORM FOR CREATING ANSWER :-  [WE WILL TAKE THE DATA FROM USER (THESE FIELD ARE CREATED IN DATABASE)] 

class AnswerForm(forms.ModelForm):      # FORM NAME WILL BE AnswerForm 
    class Meta:
        model = Answer      # IT WILL BE FROM 'Answer' MODEL
        fields = (
            'ans_text',     # take the 'ans_text' field from 'Answer' model
            'img',           # take the 'img' field from 'Answer' model
        )

# PROFILE EDIT FORM  :-

class ProfileUpdateForm(forms.ModelForm):
    
    name = forms.CharField(max_length=20)       # It Is Decleared Manually by Ourself

    class Meta:
        model = Profile         # IT WILL BE FROM 'Profile' MODEL
        fields = ('contact_no',)       # take the 'conatact_no' field from 'Profile' model

    # CLEANING [PUTTING CONDITIONS] ON NUMBER
    def clean_contact_no(self):    # Django automatically calls this method during form validation for the contact_no field.

        contact_no = self.cleaned_data.get('contact_no')    # Cleaned_data naam ke container mein jao, contact_no naam ki key dhundo aur uski value nikaal kar contact_no variable mein rakh do

        # Check If The Enterred Value Is Numeric Value 
        if not contact_no.isdigit():
            raise forms.ValidationError(
                "Contact number must contain only digits."
            )

        # check the length of the number 
        if len(contact_no) != 10:
            raise forms.ValidationError(
                "Contact number must contain exactly 10 digits."
            )

        # check if the entered number already exist in the database and Exclude the current profile owner so their existing number is not treated as a duplicate.
        if Profile.objects.filter(contact_no=contact_no).exclude(user=self.instance.user).exists():
            raise forms.ValidationError(
                "This contact number is already registered."
            )
        
        return contact_no      # If everthing is allright then it will return the contact_no

# FORM FOR TEACHER SLOT  :-        

class TeacherSlotForm(forms.ModelForm):     # CREATE A MODEL FORM NAMED TEACHERSLOTFORM
    class Meta:                     # CONFIGURE THE MODEL AND FIELDS OF THIS FORM
        model = TeacherSlot          # CONNECT THIS FORM WITH THE TEACHERSLOT MODEL
        fields = (
            'date',                  # INCLUDE THE DATE FIELD IN THE FORM
            'start_time',           # INCLUDE THE START TIME FIELD IN THE FORM
            'end_time',             # INCLUDE THE END TIME FIELD IN THE FORM
            'cabin'                 # INCLUDE THE CABIN FIELD IN THE FORM
        )
        widgets = {         # SPECIFY HOW THESE FORM FIELDS SHOULD BE DISPLAYED IN HTML
            'date': forms.DateInput(attrs={'type':'date'}),    # DISPLAY A DATE PICKER USING THE HTML DATE INPUT TYPE
            'start_time':forms.TimeInput(attrs={'type':'time'}),  # DISPLAY A TIME PICKER FOR START TIME
            'end_time':forms.TimeInput(attrs={'type':'time'}),    # DISPLAY A TIME PICKER FOR END TIME
        }

    def clean(self):       # OVERRIDE THE PARENT CLASS CLEAN METHOD TO ADD CUSTOM VALIDATION
        cleaned_data = super().clean()    # RUN THE PARENT CLASS CLEANING PROCESS AND GET THE VALIDATED FORM DATA

        date = cleaned_data.get('date')                 # FETCH THE DATE FROM THE CLEANED DATA DICTIONARY
        start_time = cleaned_data.get('start_time')     # FETCH THE START TIME FROM THE CLEANED DATA DICTIONARY
        end_time = cleaned_data.get('end_time')         # FETCH THE END TIME FROM THE CLEANED DATA DICTIONARY

        # TIME CHECK 
        if start_time and end_time and end_time <= start_time:   # CHECK THAT BOTH TIMES EXIST AND END TIME IS LATER THAN START TIME
            raise forms.ValidationError("End time must be later than start time.")    # RAISE A VALIDATION ERROR IF THE TIME SLOT IS INVALID

        # DATE CHECK 
        if date and date < timezone.localdate():
            raise forms.ValidationError("You cannot select a past date.")
        
        return cleaned_data     # RETURN THE CLEANED DATA IF NO VALIDATION ERROR OCCURS


