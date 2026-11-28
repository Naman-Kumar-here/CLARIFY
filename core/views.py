from django.shortcuts import render,redirect
from django.contrib.auth import login ,authenticate ,logout
from django.contrib.auth.models import Group
from .forms import StudentRegistrationForm,QuestionForm,AnswerForm,ProfileUpdateForm,TeacherSlotForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Question,Answer,Subject,Profile,TeacherSlot
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

# Create your views here.

def home(request):
    if request.user.is_authenticated:     # IT IS CHECKING IF THE CURRENT USER IS LOGGED IN HAI YA NI [TRUE/FALSE]
        if request.user.groups.filter(name="Teacher").exists():  # IF TRUE THEN, IF THE GROUP OF THE USER IS TEACHER 
            return redirect('teacher_dashboard')  # THEN REDIRECT HIM BACK TO TEACHER DASHBOARD
        return redirect('student_dashboard')   # IF THE USER IS NOT TEACHER THEN HE MUST BE STUDENT SO, REDIRECT HIM BACK TO STUDENT DASHBOARD
    return redirect('login')     # IF 'is.authenticated' IS FALSE THEN USER WILL BE REDIRECTED BACK TO LOGIN PAGE

# REGISTRATION PAGE LOGIC :-
def register_view(request):
    if request.method == "POST":         # User form submit karta hai → request method POST hota hai.
        form = StudentRegistrationForm(request.POST)      # Submitted data form mein pass kiya

        if form.is_valid():     # check if the form is valid 
            user = form.save()      # if the form is valid then User aur Profile save honge

            # Student group lo, agar nahi hai to create karo
            student_group,created = Group.objects.get_or_create(name="Student")     
            user.groups.add(student_group)      # User ko Student group mein add karo
            
            login(request,user)     # User automatically login ho jayega after succesfull registrartion
            return redirect("student_dashboard")       # if the registration was sussesfull then it will redirect to student_dashboard
        else:
            messages.error(request, "Error, Either Number Or Email Already Registed Or Password Is Too Weak")   # mesg will be displayed at error
    else:
        form = StudentRegistrationForm()      # User sirf page open karta hai to empty form dikhega and it will create "GET" request

    return render(request, "register.html" , {"form":form})     # GET request ya invalid form hone par register page render hoga


# LOGIN PAGE LOGIC :- 

def login_view(request):
    if request.method == "POST":      # User submit karta hai → request method POST hota hai.
        username = request.POST.get('username')    # USERNAME FETCH KRTA 
        password = request.POST.get('password')     # PASSWORD FETCH KRTA HAI 

        user = authenticate(request,username=username,password=password)    # CHECK IF THE USERNAME AND PASS IS CORRECT
        
        # IF VALID USER IS FOUND
        if user is not None:        
            # SINCE THE USER WAS VALID NOW WE WILL CHECK USER GROUP
            if user.groups.filter(name="Teacher").exists():    # IF USER DATA IS STORED IN TEACHER GROUP 
                login(request,user)     # IT WILL LET THE USER LOGIN AS AN TEACHER
                return redirect('teacher_dashboard')        # USER WILL BE DISPLAYED TEACHER DASHBOARD

            login(request,user)     # IT WILL LET THE USER LOGIN AS AN STUDENT
            return redirect('student_dashboard')    # IF USER IS NOT IN THE TEACHER GROUP, REDIRECT TO THE STUDENT DASHBOARD
        else:
            messages.error(request,"Invalid Student ID/Teacher ID or password.")
            return render(request,"login.html")     # IF USER ENTERED INVALID USERNAME OR PASS
    return render(request,"login.html")          # TO HANDLE GET REQUEST 


# LOGOUT LOGIC :- 

def logout_view(request):
    logout(request)       # Current user ko logout karega
    return redirect ('login')      # Logout ke baad login page par bhejega

# STUDENT DASHBOARD :- 

@login_required         # IT CAN ONLY BE ACCESSED AFTER LOGIN 
def student_dash(request):
    check_streak_status(request.user)       # CHECK KARO KI USER KI STREAK ABHI VALID HAI YA BREAK HO CHUKI HAI
    questions = Question.objects.all()          # Fetch all questions from the Question database model
    subjects = Subject.objects.all()           # Fetch all subject from the Subject database model
    profile = request.user.profile          # FETCH LOGGED-IN USER'S PROFILE [FOR STREAK]

    # TEACHER SLOT DISPLAY :-
    available_slot = TeacherSlot.objects.filter(
        date__gte=timezone.localdate()     # FETCH SLOTS WHOSE DATE IS TODAY OR IN THE FUTURE
        ).select_related('teacher').order_by('date','start_time')   # FETCH RELATED TEACHER DETAILS USING SQL JOIN AND SORT SLOTS BY DATE AND START TIME

    # STUDENT INSIGHT  :- 
    my_questions = Question.objects.filter(author=request.user)   # FETCH THE DATABASE TO GET ONLY THOSE QUESTIONS WHICH WHERE POSTED BY CURRENT USER
    questions_posted = my_questions.count()     # COUNT THE QUESTIONS POSTED BY THE USER IN NUMBER 
    solved_questions = my_questions.filter(is_solved=True).count()    # IT WILL COUNT THE QUESTIONS POSTED BY THE USER WHICH ARE ALREDY SOLVED 
    unsolved_questions = my_questions.filter(is_solved=False).count()    # IT WILL COUNT THE QUESTIONS POSTED BY THE USER WHICH ARE STILL UNSOLVED
    my_answers = Answer.objects.filter(author=request.user)  # FETCH THE DATABASE TO GET ALL THE ANSWER POSTED BY THE CURRENT USER
    answers_posted = my_answers.count()        # COUNT THE ANSWER POSTED BY THE USER IN NUMBER 
    answers_accepted = my_answers.filter(is_accepted=True).count()    # IT WILL COUNT THE ANSWER WHICH WERE ACCEPTED BY THE AUTHOR OF THE QUESTION

    # SEARCH LOGIC 
    search_query = request.GET.get('search')   # GET THE VALUE ENTERED BY THE USER IN THE SEARCH FIELD
    if search_query:    # ONLY RUN THE SEARCH IF THE USER HAS ENTERED SOMETHING
        questions = questions.filter(Q(title__icontains=search_query)|Q(topic__icontains=search_query))    # Search for questions where the title or topic contains the search query, ignoring uppercase/lowercase differences

    # SUBJECT FILTER LOGIC 
    selected_subject = request.GET.get('subject')     # GET THE VALUE ENTERED BY THE USER IN THE FILTER FIELD 
    if selected_subject:        # ONLY RUN THE FILTER IF THE USER HAS SELECTED SOME VALUE
        questions = questions.filter(subject__id=selected_subject)   # FILTER THE CURRENT QUESTIONS AND KEEP ONLY THOSE THAT BELONG TO THE SELECTED SUBJECT

    # SOLVED AND UNSOLVED FILTER 
    selected_status = request.GET.get('status')         # GET THE VALUE ENTERED BY THE USER IN THE FILTER FIELD 
    if selected_status == 'solved':         # APPLY THE FILTER ONLY IF THE USER SELECTED "SOLVED"
        questions = questions.filter(is_solved=True)        # FILTER THE CURRENT QUESTIONS AND KEEP ONLY THOSE MARKED AS SOLVED
    elif selected_status == 'unsolved':         # APPLY THE FILTER ONLY IF THE USER SELECTED "UNSOLVED"
        questions = questions.filter(is_solved =False)    # FILTER THE CURRENT QUESTIONS AND KEEP ONLY THOSE MARKED AS UNSOLVED

    # SORTING LOGIC :-
    selected_sort = request.GET.get('sort','newest')       # GET THE VALUE ENTERED BY THE USER IN THE FILTER FIELD 
    if selected_sort == "newest":       # APPLY THE FILTER ONLY IF THE USER SELECTED "NEWEST"
        questions = questions.order_by('-created_at')      # THE ORDER OF THE QUESTION WILL BE NEWEST TO OLDEST
    elif selected_sort == "oldest":      # APPLY THE FILTER ONLY IF THE USER SELECTED "OLDEST"
        questions = questions.order_by('created_at')         # THE ORDER OF THE QUESTION WILL BE OLDEST TO NEWEST

    # RETURN TO STUDENT DASHBOARD
    if request.user.groups.filter(name="Student").exists():     # IT IS CHECKING IF THE REQUEST IS FROM STUDENT GROUP 
        return render(request,'student_dash.html',{
            'questions':questions ,
            'subjects':subjects ,
            'questions_posted':questions_posted ,
            'solved_questions':solved_questions ,
            'unsolved_questions':unsolved_questions ,
            'answers_posted':answers_posted ,
            'answers_accepted':answers_accepted,
            'current_streak':profile.current_streak,
            'longest_streak':profile.longest_streak,
            'available_slot':available_slot,
            })   # NOW IT WILL RETURN TO STUDENT_DASHBOARD PAGE WITH ALL QUESTION AND ALL THE DATA WE WANT IN THE PAGE 
    else:
        return render(request,'error.html')     # IF IT IS NOT FROM STUDENT GROUP, IT WILL GIVE AN ERROR PAGE

# TEACHER DASHBOARD :- 
@login_required        # IT CAN ONLY BE ACCESSED AFTER LOGIN
def teacher_dash(request):

    check_streak_status(request.user)       # CHECK KARO KI USER KI STREAK ABHI VALID HAI YA BREAK HO CHUKI HAI
    questions = Question.objects.all()      # Fetch all questions from the database
    subjects = Subject.objects.all()        # Fetch all subject from the Subject database model
    profile = request.user.profile          # FETCH LOGGED-IN USER'S PROFILE [FOR STREAK]

    # TEACHER INSIGHT LOGIC  :-
    my_answers = Answer.objects.filter(author=request.user)  # FETCH THE DATABASE TO GET ALL THE ANSWER POSTED BY THE CURRENT USER
    answers_posted = my_answers.count()     # COUNT THE ANSWER POSTED BY THE USER IN NUMBER
    my_questions = Question.objects.filter(author=request.user)  # FETCH THE DATABASE TO GET ONLY THOSE QUESTIONS WHICH WHERE POSTED BY CURRENT USER
    questions_posted = my_questions.count()   # COUNT THE QUESTION POSTED BY THE USERIN NUMBER
    questions_left = Question.objects.filter(is_solved=False).count()

    # SEARCH LOGIC 
    search_query = request.GET.get('search')   # GET THE VALUE ENTERED BY THE USER IN THE SEARCH FIELD
    if search_query:    # ONLY RUN THE SEARCH IF THE USER HAS ENTERED SOMETHING
        questions = questions.filter(Q(title__icontains=search_query)|Q(topic__icontains=search_query))    # Search for questions where the title or topic contains the search query, ignoring uppercase/lowercase differences

    # SUBJECT FILTER LOGIC 
    selected_subject = request.GET.get('subject')     # GET THE VALUE ENTERED BY THE USER IN THE FILTER FIELD 
    if selected_subject:        # ONLY RUN THE FILTER IF THE USER HAS SELECTED SOME VALUE
        questions = questions.filter(subject__id=selected_subject)   # FILTER THE CURRENT QUESTIONS AND KEEP ONLY THOSE THAT BELONG TO THE SELECTED SUBJECT

    # SOLVED AND UNSOLVED FILTER 
    selected_status = request.GET.get('status')         # GET THE VALUE ENTERED BY THE USER IN THE FILTER FIELD 
    if selected_status == 'solved':         # APPLY THE FILTER ONLY IF THE USER SELECTED "SOLVED"
        questions = questions.filter(is_solved=True)        # FILTER THE CURRENT QUESTIONS AND KEEP ONLY THOSE MARKED AS SOLVED
    elif selected_status == 'unsolved':         # APPLY THE FILTER ONLY IF THE USER SELECTED "UNSOLVED"
        questions = questions.filter(is_solved =False)    # FILTER THE CURRENT QUESTIONS AND KEEP ONLY THOSE MARKED AS UNSOLVED

    # SORTING LOGIC :-
    selected_sort = request.GET.get('sort','newest')       # GET THE VALUE ENTERED BY THE USER IN THE FILTER FIELD 
    if selected_sort == "newest":       # APPLY THE FILTER ONLY IF THE USER SELECTED "NEWEST"
        questions = questions.order_by('-created_at')      # THE ORDER OF THE QUESTION WILL BE NEWEST TO OLDEST
    elif selected_sort == "oldest":      # APPLY THE FILTER ONLY IF THE USER SELECTED "OLDEST"
        questions = questions.order_by('created_at')         # THE ORDER OF THE QUESTION WILL BE OLDEST TO NEWEST

    # RETURN TEACHER DASHBOARD 
    if request.user.groups.filter(name="Teacher").exists():      # IT IS CHECKING IF THE REQUEST IS FROM TEACHER GROUP
        return render(request,'teacher_dash.html',{
            'questions':questions , 
            'subjects':subjects,
            'answers_posted':answers_posted,
            'questions_posted':questions_posted,
            'questions_left':questions_left,
            'current_streak':profile.current_streak,
            'longest_streak':profile.longest_streak,

            })    # NOW IT WILL RETURN TO TEACHER_DASHBOARD PAGE WITH ALL QUESTION AND ALL THE DATA WE WANT IN THE PAGE 
    else:
        return render(request,'error.html')   # IF IT IS NOT FROM TEACHER GROUP, IT WILL GIVE AN ERROR PAGE


# CREATE QUESTION LOGIC :-

@login_required
def create_question(request):
    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    # CREATE QUESTION FORM 
    if request.method == 'POST':        # CHECK WEATHER THE USER HAS SUBMITTED THE FORM
        form = QuestionForm(request.POST,request.FILES)    # Create a form instance using submitted text data and uploaded files

        if form.is_valid():      # Validate the submitted form data

            question = form.save(commit=False)    # Create a Question object but don't save it to the database yet

            question.author = request.user    # Set the currently logged-in user as the author

            question.save()     # Now save the complete Question object to the database

            update_streak(request.user)     # IT WILL UPDATE THE STREAK WHEN A QUESTION IS CREATED BY THE USER

            if request.user.groups.filter(name="Teacher").exists():  # IF THE USER GROUP WAS TEACHER
                return redirect('teacher_dashboard')       # REDIRECT HIM BACK TO TEACHER DASHBOARD
            
            return redirect('student_dashboard')    # IF THE USER GROUP WAS NOT TEACHER,REDIRECT HIM BACK TO STUDENT DASHBOARD
    else:
        form = QuestionForm()    # User only opened the page, so create an empty form

    return render(request,'create_question.html',{'form': form ,'dashboard_url':dashboard_url})    # RENDER THE CREATE QUESTION PAGE WITH THE FORM IF THE USER OPENS THE PAGE OR SUBMITS INVALID DATA AND ALSO USE 'dashboard_url' FOR ARROW FUNCTION


# MY QUESTIONS [TOTAL QUESTIONS OF THE USER] :-
@login_required
def my_questions(request):
    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    # IT WILL GIVE THE ALL THE QUESTIONS POSTED BY THE CURRENT LOGIN USER
    total_questions = Question.objects.filter(author=request.user).order_by('-created_at')

    return render(request,'total_question.html',{'total_questions':total_questions,'dashboard_url':dashboard_url})


# MY ANSWER [TOTAL ANSWER OF THE USER]  :-
@login_required
def my_answers(request):
    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    # IT WILL GIVE ALL THE ANSWER POSTED BY THE CURRENT LOGIN USER
    total_answers = Answer.objects.filter(author=request.user).order_by('-created_time')

    return render(request,'total_answer.html',{'total_answers':total_answers,'dashboard_url':dashboard_url})



# QUESTION_DETAIL & WRITE ANSWER [OF EACH QUESTION] :-
# GET request → Display the question and empty answer form
# POST request → Save the user's answer

@login_required         # can't open without being login
def question_detail(request,question_id):       # question_id gets the unique ID of the question from the URL
    
    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    # question detail page logic 
    question = Question.objects.get(id=question_id)     # URL se har question ki unique ID aayegi.
        
    is_teacher = request.user.groups.filter(name='Teacher').exists()    # Check whether the currently logged-in user belongs to the Teacher group
        
    if request.method == "POST":            # if user submit the form 
        form = AnswerForm(request.POST,request.FILES)   # Submitted answer can be data + files

        if form.is_valid():     # if the content in the form is correct 

            answer = form.save(commit=False)     # Don't save yet because some fields are set manually

            answer.author = request.user       # Set the logged-in user as the answer author
            answer.question = question         # Connect this answer to the current question

            answer.save()       # now save it to database

            if is_teacher:
                question.is_solved = True
                question.save()
            
            update_streak(request.user)      # IT WILL UPDATE THE STREAK WHEN USER POST A ANSWER

            return redirect('question_detail',question_id=question.id)   # after saving redirect kar do user ko question_detal ke woo particular question pe
    else:
        form = AnswerForm()     # Empty form when user only opens the question page['GET']
    return render(request,'question_detail.html',{
        'question':question,
        'form':form,
        'is_teacher':is_teacher,
        'dashboard_url':dashboard_url})  # Render the question detail page and send the question, form, and teacher status to the template


# ACCEPT ANSWER LOGIC :-

@login_required    # can't open without being login 
def accept_answer (request,answer_id):          # answer_id gets the unique ID of the answer from the URL
    answer = Answer.objects.get(id=answer_id)   # URL se har answer ki unique ID aayegi.

    if request.user.groups.filter(name="Teacher").exists():     # Check if the currently logged-in user belongs to the Teacher group
        answer.is_accepted = True       # answer will get accepted
        answer.question.is_solved =True     # Jis Question ka ye Answer hai, usko solved mark kar do
        
        answer.save()       # accepted answer will get saved in database
        answer.question.save()      # question got marked solved in database

    elif answer.question.author == request.user:      # Check if the currently logged-in user is the author of the question
        answer.is_accepted = True           # answer will get accepted
        answer.question.is_solved = True    # Jis Question ka ye Answer hai, usko solved mark kar do

        answer.save()       # accepted answer will get saved in database
        answer.question.save()      # question got marked solved in database

    return redirect('question_detail',question_id = answer.question.id)     # Redirect back to the question detail page using the ID of the question related to this answer


# DELETE A QUESTION LOGIC :-

@login_required     # can't open without being login 
def delete_question(request,question_id):   # question_id will come from the url 
    question = Question.objects.get(id=question_id)     # it will find question by its id in databse

    if question.author == request.user:     # if the current user is the author of the question
        question.delete()       # delete the question from the databse

        if request.user.groups.filter(name="Teacher").exists():  # if the user is in teacher group 
            return redirect('teacher_dashboard')     # redirect back to teacher_dashboard
    
        return redirect('student_dashboard')    # otherwise redirect to student_dashboard 
    else:
        return render(request,'error.html')   # Show error page if user tries to delete someone else's question 


# DELETE A ANSWER LOGIC  :-

@login_required     # can't open without being login 
def delete_answer(request,answer_id):    # answer_id will come from the url
    answer = Answer.objects.get(id=answer_id)    # it will find answer by its id in databse

    if answer.author == request.user:   # Check if the current logged-in user is the answer author
        answer.delete()     # Delete the answer

        if request.user.groups.filter(name="Teacher").exists():    # Check if the user belongs to the Teacher 
            return redirect('teacher_dashboard')   # Redirect to the teacher dashboard
        return redirect('student_dashboard')   # Otherwise redirect to the student dashboard
    else:
        return render(request,'error.html')   # Show an error if the user is not the answer author


# EDIT QUESTION :-

@login_required         # can't open without being login 
def edit_question(request,question_id):    # question_id will come from URL
    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    question = Question.objects.get(id=question_id)   # it will find question by its id in databse 
   
    if question.author != request.user:     # if the current user is not the author of the question
        return render(request,'error.html')    # render the error.html
        
    if request.method == 'POST':   # If the user submits the edited data [POST will be created when user submit the edited data]
        form = QuestionForm(request.POST,request.FILES,instance=question)   # Connect the form to the existing question so it gets updated and with the help of instance ,no new id will be created but the old id data will get modified

        if form.is_valid():   # If the submitted form data is valid
            form.save()    # Update the existing question in the database
            return redirect('question_detail',question_id=question.id)    # After editing, redirect the user back to that particular question's detail page
   
    else:
        form = QuestionForm(instance=question)    # Show the form with the old question data [if user just opended the page 'GET']

    return render(request,'edit_question.html',{'form':form ,'question':question,'dashboard_url':dashboard_url})    # Render the edit question page and send the 'form' and 'question' data to the template


# EDIT ANSWER :-

@login_required         # can't open without being login 
def edit_answer(request,answer_id):     # answer_id will come from URL
    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    answer = Answer.objects.get(id=answer_id)   # it will find answer by its id in databse 

    if answer.author != request.user:      # if the current user is not the author of the answer
        return render(request,'error.html')    # render the error.html

    if request.method == 'POST':     # If the user submits the edited data [POST will be created when user submit the edited data]
        form = AnswerForm(request.POST,request.FILES,instance=answer)    # Connect the form to the existing answer so it gets updated and with the help of instance ,no new id will be created but the old id data will get modified

        if form.is_valid():      # If the submitted form data is valid
            form.save()     # Update the existing question in the database
            return redirect('question_detail',question_id = answer.question.id)    # After editing, redirect the user back to that particular question's detail page
    else:
        form=AnswerForm(instance=answer)     # Show the form with the old answer data [if user just opended the page 'GET']
    
    return render(request,'edit_answer.html',{'answer':answer,'form':form, 'dashboard_url':dashboard_url})    # Render the edit answer page and send the 'form' and 'answer' data to the template


# STREAK LOGIC [ON ACTION] :-      [QUESTION POST HONE PAR STREAK INCREASE/RESET KRTA HAI]

def update_streak(user):      
    profile = user.profile          # USER KE REALTED PROFILE KO ACCESS KARO [reverse relation of django]

    today = timezone.localdate()   # GET TODAY'S DATE ACCORDING TO CURRENT TIMEZONE
    yesterday = today - timedelta(days=1)    # GET YESTERDAY'S DATE

    if profile.last_activity_date == today:     # IF USER WAS ALREADY ACTIVE TODAY
        return      # STOP THE FUNCTION WITHOUT INCREASING THE STREAK AGAIN
    elif profile.last_activity_date == yesterday:    # IF USER WAS ACTIVE YESTERDAY AND HE POST A QUESTION/ANSWER TODAY
        profile.current_streak += 1         #  THEN UPDATE THE STREAK BY +1
    else:
        profile.current_streak = 1    # IF EITHER THE USER WAS NOT ACTIVE YESTERDAY OR HE IS A NEW USER THEN STREAK WILL RESEST TO 1 

    if profile.current_streak > profile.longest_streak:      # IF THE CURRENT_STREAK BECAME BIGGER THEN LONGEST STREAK
        profile.longest_streak = profile.current_streak     # UPDATE THE LONGEST STREAK AND MAKE IT EQUAL TO THE CURRENT STREAK

    profile.last_activity_date = today    # ALSO AFTER EVRY ITERATION UPDATE THE LAST ACTIVITY DATE TO TODAY 
    profile.save()       # SAVE THE CHANGES TO DATABASE


# STREAK LOGIC [ON OPENING] :-      [CHECK KARTA HAI KI EXISTING STREAK EXPIRE HUE HAI YA NI]

def check_streak_status(user):    # IT WILL TAKE USER AS PARAMETER
    profile = user.profile       # ACCESS THE USER'S RELATED PROFILE USING DJANGO REVERSE RELATIONSHIP

    today = timezone.localdate()    # GET THE CURRENT DATE
    yesterday = today - timedelta(days=1)     # GET YESTERDAY'S DATE

    if profile.last_activity_date is not None:     # CHECK IF THE USER IS NOT NEW
        if profile.last_activity_date < yesterday:   # CHECK IF THE LAST ACTIVITY WAS MORE THAN ONE DAY AGO
            profile.current_streak = 0      # RESET THE CURRENT STREAK TO 0
            profile.save()     # SAVE THE UPDATED STREAK TO THE DATABASE


# PROFILE VIEW LOGIC  :-
@login_required
def profile_views(request,username):
    
    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    # REST OF THE PROFILE LOGIC 
    profile_user = get_object_or_404(User,username=username)   # User model mein check karo ki given username exist karta hai ya nahi, Agar nahi karta, toh 404 error return hoga.
    check_streak_status(profile_user)    # CHECK KARO KI USER KI STREAK ABHI VALID HAI YA BREAK HO CHUKI HAI
    profile = profile_user.profile      # Ye Django ka reverse OneToOne relationship hai. User model se us user ka related Profile object access karo.
    user_questions = Question.objects.filter(author=profile_user).order_by('-created_at')   # Question table se sirf wahi questions fetch karo jinka author profile_user hai. Newest questions sabse pehle show honge.
    total_answer = Answer.objects.filter(author=profile_user).count()     # THIS WILL COUNT ALL THE ANSWER GIVEN BY THE USER
    total_accepted_answer = Answer.objects.filter(author=profile_user,is_accepted=True).count()   # THIS WILL COUNT ANSWER WHICH ARE ACCEPTED
    
    return render(request,'profile.html',{      # USE THE PROFILE.HTML AS TEMPLATE 
        'profile_user':profile_user,        # User ki information template ko bhejo.
        'profile':profile,                  # User ki Profile information bhejo.
        'user_questions':user_questions,     # User ke questions bhejo.
        'total_answer':total_answer,         # user ke total answer count bhejo
        'total_accepted_answer':total_accepted_answer,  # user ke answer jo accept ho gye unke count bhejo
        'dashboard_url':dashboard_url,        # it will help us give the user its group according to his group
    })

# EDIT PROFILE LOGIC  :-
@login_required
def edit_profile(request):     # request mein browser se aayi HTTP request ki information hoti hai.

    profile = request.user.profile     # logged-in user ka apne profile object 

    if request.method == 'POST':      # check if the user submitted the form 
        form = ProfileUpdateForm(request.POST,instance=profile)    # it will be our form, 
        # request.POST contains submitted data.
        # instance=profile means existing Profile object ko update karna hai.

        if form.is_valid():    # Check if all submitted form fields pass validation.
            form.save()        # Save updated contact_no in Profile model.

            # Name is manually declared and is not a field of Profile model.
            # So, save it separately in the User model.
            request.user.first_name = form.cleaned_data['name']     # the current user first_name will be changed by the name entered by the user in the form
            request.user.save()      # Save updated first_name in User model.


            messages.success(request,"Profile updated successfully!")      # if everthing is right then show this success message
            return redirect('profile',username=request.user.username)     # Redirect user to their own profile page.
    # If user only opens the form without submitting it (GET request).
    else:       
        form = ProfileUpdateForm(instance=profile,initial={'name':request.user.first_name})   # Load existing contact_no and current first_name into the form.
    return render(request,'edit_profile.html',{'form':form})     # if either user opened this page[GET] or user did a mistake in the form then this will render the edit_page.html with form data in it 


# TEACHER SLOT LOGIC  :-
@login_required                     # Check karta hai ki user logged in hai ya nahi.
def create_teacher_slot(request):

    # LOGIC FOR THE ARROW BACK 
    if request.user.groups.filter(name="Teacher").exists():     # IF THE USER WHO WILL CLCIK THE ARROW THE TEACHER
        dashboard_url = 'teacher_dashboard'         # THEN HE WILL BE BACK TO TEACHER DASHBOARD
    else:       # IF HE IS NOT TEACHER THEN HE MUST BE STUDENT
        dashboard_url = 'student_dashboard'     # THEN HE WILL BACK TO STUDENT DASHBOARD

    # Rest Of the CREATE SLOT LOGIC:
    if not request.user.groups.filter(name="Teacher").exists():      # CHECK IF THE LOGGED-IN USER BELONGS TO THE TEACHER GROUP
        messages.error(request,"Only teachers can create availability slots.")     # DISPLAY AN ERROR MESSAGE IF THE USER IS NOT A TEACHER
        return redirect('student_dashboard')      # REDIRECT THE NON-TEACHER USER TO THE STUDENT DASHBOARD

    if request.method == 'POST':       # CHECK IF THE USER HAS SUBMITTED THE FORM
        form = TeacherSlotForm(request.POST)     # CREATE A FORM INSTANCE[VARIABLE] USING THE DATA SUBMITTED BY THE USER

        if form.is_valid():      # CHECK IF THE SUBMITTED FORM DATA PASSES ALL VALIDATION RULES
            slot = form.save(commit=False)     # CREATE A SLOT OBJECT WITHOUT SAVING IT TO THE DATABASE YET

            slot.teacher = request.user      # ASSIGN THE CURRENTLY LOGGED-IN USER AS THE TEACHER OF THIS SLOT

            slot.save()       # SAVE THE COMPLETE SLOT OBJECT TO THE DATABASE

            messages.success(request,"Availability slot created successfully!")    # DISPLAY A SUCCESS MESSAGE AFTER THE SLOT IS SAVED
            return redirect('teacher_dashboard')       # REDIRECT THE TEACHER TO THE TEACHER DASHBOARD
    else:       # EXECUTE THIS BLOCK WHEN THE USER OPENS THE PAGE USING A GET REQUEST
        form = TeacherSlotForm()     # CREATE AN EMPTY TEACHERSLOTFORM INSTANCE
    return render(request,'create_teacherSlot.html',{'form':form,'dashboard_url':dashboard_url})      # if either user just opened or filled incomplete form then render the teacher_slot.html PAGE AS template with form [TeacherSlotForm] in it 


# TEACHER VIEW THEIR CREATED SLOT  :-

@login_required
def my_teacher_slots(request):


    if not request.user.groups.filter(name="Teacher").exists():     # CHECK IF THE LOGGED-IN USER BELONGS TO THE TEACHER GROUP
        messages.error(request,"Only teachers can access this page.")   # DISPLAY AN ERROR MESSAGE IF THE USER IS NOT A TEACHER
        return redirect('student_dashboard')        # REDIRECT THE NON-TEACHER USER TO THE STUDENT DASHBOARD

    slots = TeacherSlot.objects.filter(teacher=request.user).order_by('date','start_time')   # FETCH ONLY THE LOGGED-IN TEACHER'S SLOTS AND SORT THEM BY DATE AND START TIME

    return render(request,'my_teacher_slots.html',{'slots':slots})   # RENDER THE TEMPLATE AND PASS THE FETCHED SLOTS TO IT

# EDIT SLOT LOGIC  :- 
@login_required
def edit_slots(request,slot_id):     # here request → Current HTTP request object. and slot_id → URL se aane wali slot ki ID
    if not request.user.groups.filter(name="Teacher").exists():    # IF THE CURRENT LOGGED-IN USER IS NOT TEACHER
        messages.error(request,"Only teachers can edit their slots.")    # DISPLAY THE ERROR MESSGAE 
        return redirect('student_dashboard')      # REDIRECT TO STUDENT DASHBOARD 
    
# get_object_or_404() Django ka shortcut hai jo database mein object find karta hai.
    slot = get_object_or_404(TeacherSlot,id=slot_id,teacher=request.user)    # FETCH THE SLOT ONLY IF IT BELONGS TO THE LOGGED-IN TEACHER, OTHERWISE RETURN 404 

    if request.method == "POST":     # CHECK IF THE USER HAS SUBMITTED THE EDIT FORM
        form = TeacherSlotForm(request.POST,instance=slot)     # CREATE A FORM WITH SUBMITTED DATA AND THE EXISTING SLOT DATA AND IT WILL DO CHANGES IN THE OLD SLOT RATHER THEN MAKING A NEW SLOT

        if form.is_valid():    # CHECK IF THE SUBMITTED FORM DATA PASSES ALL VALIDATION RULES
            form.save()       # SAVE THE UPDATED SLOT DETAILS TO THE DATABASE

            messages.success(request,"Slot updated successfully!")    # DISPLAY A SUCCESS MESSAGE AFTER UPDATING THE SLOT
            return redirect('my_teacher_slots')     # REDIRECT THE TEACHER TO THE PAGE SHOWING THEIR CREATED SLOTS
    
    else:       # EXECUTE THIS BLOCK WHEN THE USER OPENS THE EDIT PAGE USING A GET REQUEST
        form = TeacherSlotForm(instance=slot)       # CREATE A FORM PRE-FILLED WITH THE EXISTING SLOT DETAILS
    return render(request,'edit_slots.html',{'form':form})      # RENDER THE EDIT PAGE WITH THE FORM AND DISPLAY VALIDATION ERRORS IF ANY


# DELETE A SLOT  :-
@login_required
def delete_slots(request,slot_id):
    if not request.user.groups.filter(name="Teacher").exists():     # IF THE CURRENT LOGGED-IN USER IS NOT TEACHER
        messages.error(request,"Only teachers can delete their slots.")    # DISPLAY THE ERROR MESSGAE 
        return redirect("student_dashboard")        # REDIRECT TO STUDENT DASHBOARD 

    if request.method == "POST":     # CHECK IF THE USER HAS SUBMITTED THE DELETE REQUEST
        slot = get_object_or_404(TeacherSlot,id=slot_id,teacher=request.user)    # FETCH THE SLOT ONLY IF IT BELONGS TO THE LOGGED-IN TEACHER, OTHERWISE RETURN 404 

        slot.delete()    # DELETE THE SELECTED SLOT FROM THE DATABASE

        messages.success(request,"Slot deleted successfully!")     # DISPLAY A SUCCESS MESSAGE AFTER DELETING THE SLOT
        return redirect('my_teacher_slots')       # REDIRECT THE TEACHER TO THE PAGE SHOWING THEIR CREATED SLOTS


