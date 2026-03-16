from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login
from.models import Signup,Profile,Workout,Diets,Progress
from django.db.models import Sum
from django.db.models import Count
from django.utils.timezone import now
# Create your views here.

def index(request):
    return render(request,'index.html')

def login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = Signup.objects.filter(email=email, password=password).first()

        if user:
            request.session['loginid'] = user.id   # ✅ login session
            return redirect('/dashboard/')
        else:
            return render(request, 'login.html', {
                'error': 'Invalid Email or Password'
            })

    return render(request, 'login.html')
def signup(request):
    if request.method == "POST":
        a = request.POST.get('name')
        b = request.POST.get('email')
        p1 = request.POST.get('password1')
        p2 = request.POST.get('password2')

        if p1 == p2:
            obj = Signup(name=a, email=b, password=p1)
            obj.save()
            request.session['loginid'] = obj.id
            return render(request, 'profile-setup.html')
        else:
            return render(request, 'signup.html', {
                'error': 'Password not matched'
            })

    return render(request, 'signup.html')


def membership(request):
    return render(request,'membership.html')

def profile_setup(request):
    uid = request.session['loginid']
    user = Signup.objects.get(id=uid)

    if request.method == "POST":
        Profile.objects.create(
            signup=user,
            name=request.POST.get('name'),
            gender=request.POST.get('gender'),
            age = request.POST.get('age') or 0,
            height=request.POST.get('height'),
            goal=request.POST.get('goal'),
            weight=request.POST.get('weight'),
        )
        return redirect('dashboard')

    return render(request, 'profile-setup.html')

def dashboard(request):

    # 🔐 Login check
    uid = request.session.get('loginid')
    if not uid:
        return redirect('login')

    # 👤 User
    user = Signup.objects.get(id=uid)

    # 👤 Profile
    profile = Profile.objects.filter(signup=user).first()
    if not profile:
        return redirect('profile_setup')

    today = now().date()

    # 🍽️ TODAY DIETS
    today_diets_list = Diets.objects.filter(
        signup=user,
        date=today
    ).order_by('-id')

    today_intake = today_diets_list.aggregate(
        total=Sum('calories')
    )['total'] or 0

    # 💪 TODAY WORKOUTS
    today_workouts = Workout.objects.filter(
        signup=user,
        date=today
    ).order_by('-id')

    today_burn = today_workouts.aggregate(
        total=Sum('calories')
    )['total'] or 0

    # 🥗 RECOMMENDED DIETS (last added)
    recommended_diets = Diets.objects.filter(
        signup=user
    ).order_by('-id')[:5]

    # ⚖️ Weight
    latest_progress = Progress.objects.filter(
        signup=user
    ).order_by('-date').first()

    current_weight = latest_progress.weight if latest_progress else (profile.weight or 0)

    # 📏 BMI
    bmi = None
    bmi_status = None

    if profile.height and current_weight:
        height_m = profile.height / 100
        bmi = round(current_weight / (height_m ** 2), 1)

        if bmi < 18.5:
            bmi_status = "Underweight"
        elif bmi < 25:
            bmi_status = "Normal"
        elif bmi < 30:
            bmi_status = "Overweight"
        else:
            bmi_status = "Obese"

    # 🧮 OVERVIEW (TODAY BASED)
    nutrition_cal = today_intake
    nutrition_protein = round(nutrition_cal * 0.25 / 4) if nutrition_cal else 0
    nutrition_carbs = round(nutrition_cal * 0.50 / 4) if nutrition_cal else 0

    context = {
        'user': user,
        'profile': profile,

        # DIET
        'today_diets_list': today_diets_list,
        'recommended_diets': recommended_diets,

        # WORKOUT
        'today_workouts': today_workouts,

        # OVERVIEW
        'nutrition_cal': nutrition_cal,
        'nutrition_protein': nutrition_protein,
        'nutrition_carbs': nutrition_carbs,
        'today_burn': today_burn,

        # BODY
        'current_weight': current_weight,
        'bmi': bmi,
        'bmi_status': bmi_status,
    }

    return render(request, 'dashboard.html', context)
def diets(request):
    uid = request.session.get('loginid')
    if not uid:
        return redirect('login')

    user = Signup.objects.get(id=uid)
    profile = Profile.objects.get(signup=user)

    goal = profile.goal.strip().lower()

    veg_diets = []
    nonveg_diets = []

    # 🎯 DIET RECOMMENDATION BASED ON GOAL
    if goal == "weight loss":
        veg_diets = [
            {'food_item': 'Oats Bowl', 'calories': 250, 'protein': 10, 'is_veg': 1, 'img': 'images/oats.jpg'},
            {'food_item': 'Dal Roti', 'calories': 300, 'protein': 15, 'is_veg': 1, 'img': 'images/dal.jpg'},
        ]
        nonveg_diets = [
            {'food_item': 'Boiled Eggs', 'calories': 280, 'protein': 18, 'is_veg': 0, 'img': 'images/eggs.jpg'},
            {'food_item': 'Grilled Fish', 'calories': 320, 'protein': 22, 'is_veg': 0, 'img': 'images/fish.jpg'},
        ]

    elif goal == "weight gain":
        veg_diets = [
            {'food_item': 'Paneer Rice', 'calories': 450, 'protein': 25, 'is_veg': 1, 'img': 'images/paneer.jpg'},
            {'food_item': 'Khichdi', 'calories': 400, 'protein': 18, 'is_veg': 1, 'img': 'images/khichdi.jpg'},
        ]
        nonveg_diets = [
            {'food_item': 'Chicken Rice', 'calories': 500, 'protein': 30, 'is_veg': 0, 'img': 'images/chicken_rice.jpg'},
        ]

    else:  # maintain fitness
        veg_diets = [
            {'food_item': 'Veg Thali', 'calories': 350, 'protein': 18, 'is_veg': 1, 'img': 'images/dal.jpg'},
            {'food_item': 'Paneer Salad', 'calories': 300, 'protein': 20, 'is_veg': 1, 'img': 'images/paneer.jpg'},
        ]
        nonveg_diets = [
            {'food_item': 'Egg Omelette', 'calories': 300, 'protein': 20, 'is_veg': 0, 'img': 'images/eggs.jpg'},
        ]

    # ✅ SAVE SELECTED DIET
    if request.method == "POST":
        calories = request.POST.get('calories')
        protein = request.POST.get('protein')

        if calories and protein:
            Diets.objects.create(
                signup=user,
                meal_type=request.POST.get('meal_type'),
                food_item=request.POST.get('food_item'),
                calories=int(calories),
                protein=int(protein),
                is_veg=True if request.POST.get('is_veg') == '1' else False,
                goal=profile.goal
            )

        return redirect('dashboard')

    return render(request, 'diet.html', {
        'veg_diets': veg_diets,
        'nonveg_diets': nonveg_diets
    })

def progress(request):
    uid = request.session.get('loginid')
    if not uid:
        return redirect('login')

    user = Signup.objects.get(id=uid)

    profile = Profile.objects.filter(signup=user).first()

    records = Progress.objects.filter(
        signup=user
    ).order_by('-date')[:7]

    workout_days = Workout.objects.filter(signup=user).count()

    # 🔹 Current weight
    if records:
        current_weight = records[0].weight
    else:
        current_weight = profile.weight if profile else 0

    # 📊 Chart data
    labels = [r.date.strftime('%a') for r in reversed(records)]
    weights = [r.weight for r in reversed(records)]

    # 🔹 BMI calculation
    bmi = None
    bmi_status = None

    if profile and profile.height:
        height_m = profile.height / 100
        bmi = round(current_weight / (height_m ** 2), 1)

        if bmi < 18.5:
            bmi_status = "Underweight"
        elif bmi < 25:
            bmi_status = "Normal"
        elif bmi < 30:
            bmi_status = "Overweight"
        else:
            bmi_status = "Obese"

    context = {
        'current_weight': current_weight,
        'records': records,
        'labels': labels,
        'weights': weights,
        'bmi': bmi,
        'bmi_status': bmi_status,
        'workout_days': workout_days
    }

    return render(request, 'progress.html', context)



def progresssave(request):
    uid = request.session.get('loginid')
    if request.method == "POST" and uid:
        user = Signup.objects.get(id=uid)

        Progress.objects.create(
            signup=user,
            weight=request.POST.get('weight')
        )
        return redirect('progress')

def about(request):
    return render(request,'about.html')


def remove_diet(request, id):
    uid = request.session.get('loginid')
    if not uid:
        return redirect('login')

    Diets.objects.filter(id=id, signup_id=uid).delete()
    return redirect('dashboard')

from django.shortcuts import render, redirect
from .models import Signup, Profile, Workout

def recommended_workouts(request):
    uid = request.session.get('loginid')
    if not uid:
        return redirect('login')

    user = Signup.objects.get(id=uid)
    profile = Profile.objects.get(signup=user)

    goal = (profile.goal or "").strip().lower()
    workouts = []

    # 🏃 CARDIO / WEIGHT LOSS
    if goal == "weight loss":
        workouts = [
            {
                'title': 'Jumping Jacks',
                'duration': 20,
                'calories': 200,
                'img': 'images/jumping_jacks.jpeg'
            },
            {
                'title': 'Running',
                'duration': 30,
                'calories': 300,
                'img': 'images/running.jpeg'
            },
            {
                'title': 'Treadmill',
                'duration': 25,
                'calories': 280,
                'img': 'images/treadmill.jpeg'
            },
            {
                'title': 'Cycling',
                'duration': 30,
                'calories': 250,
                'img': 'images/cycling.jpeg'
            },
            {
                'title': 'Rope Skipping',
                'duration': 15,
                'calories': 220,
                'img': 'images/rope_skipping.jpeg'
            },
            {
                'title': 'Burpees',
                'duration': 15,
                'calories': 240,
                'img': 'images/burpees.jpeg'
            },
        ]

    # 🧘 YOGA / MAINTAIN FITNESS
    elif goal == "maintain fitness":
        workouts = [
            {
                'title': 'Yoga Pose',
                'duration': 30,
                'calories': 150,
                'img': 'images/yoga_pose.jpeg'
            },
            {
                'title': 'Surya Namaskar',
                'duration': 20,
                'calories': 180,
                'img': 'images/surya_namaskar.jpeg'
            },
            {
                'title': 'Meditation',
                'duration': 15,
                'calories': 80,
                'img': 'images/meditation.jpeg'
            },
            {
                'title': 'Stretching',
                'duration': 20,
                'calories': 100,
                'img': 'images/stretching.jpeg'
            },
        ]

    # 🏋️ STRENGTH / WEIGHT GAIN
    elif goal == "weight gain":
        workouts = [
            {
                'title': 'Push Ups',
                'duration': 20,
                'calories': 200,
                'img': 'images/pushups.jpeg'
            },
            {
                'title': 'Squats',
                'duration': 30,
                'calories': 250,
                'img': 'images/squats.jpeg'
            },
            {
                'title': 'Deadlift',
                'duration': 30,
                'calories': 300,
                'img': 'images/deadlift.jpeg'
            },
            {
                'title': 'Bench Press',
                'duration': 30,
                'calories': 320,
                'img': 'images/bench_press.jpeg'
            },
            {
                'title': 'Dumbbell Workout',
                'duration': 25,
                'calories': 260,
                'img': 'images/dumbbell_workout.jpeg'
            },
            {
                'title': 'Bicep Curl',
                'duration': 20,
                'calories': 220,
                'img': 'images/bicep_curl.jpeg'
            },
        ]

    # ✅ SAVE WORKOUT
    if request.method == "POST":
        Workout.objects.create(
            signup=user,
            title=request.POST.get('title'),
            duration=int(request.POST.get('duration')),
            calories=int(request.POST.get('calories'))
        )
        return redirect('dashboard')

    return render(request, 'recommended-workouts.html', {
        'workouts': workouts
    })


def remove_workout(request, id):
    uid = request.session.get('loginid')
    if not uid:
        return redirect('login')

    Workout.objects.filter(id=id, signup_id=uid).delete()
    return redirect('dashboard')





