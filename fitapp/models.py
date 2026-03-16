from django.db import models

# Create your models here.
class Signup(models.Model):
	name=models.CharField(max_length=30)
	email=models.CharField(max_length=30)
	password=models.CharField(max_length=30)
	class Meta:
		db_table='Signup'

class Profile(models.Model):
    signup = models.ForeignKey(Signup, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    gender = models.CharField(max_length=10)
    age = models.IntegerField(null=True, blank=True)
    goal = models.CharField(max_length=50)
    height = models.FloatField(null=True, blank=True)
    weight = models.IntegerField()
    activity = models.CharField(max_length=50)
    health_issue = models.CharField(max_length=50)

    class Meta:
        db_table = "Profile"

class Workout(models.Model):
    signup = models.ForeignKey(Signup, on_delete=models.CASCADE)
    title = models.CharField(max_length=50)
    duration = models.IntegerField()
    calories = models.IntegerField()
    date = models.DateField(auto_now_add=True)

    class Meta:
        db_table = "Workout"
        
class Diets(models.Model):
    signup = models.ForeignKey(Signup, on_delete=models.CASCADE)
    meal_type = models.CharField(max_length=50)
    food_item = models.CharField(max_length=100)
    calories = models.IntegerField()
    protein = models.IntegerField(default=0)
    is_veg = models.BooleanField(default=True)
    goal = models.CharField(max_length=50)
    date = models.DateField(auto_now_add=True)

    class Meta:
        db_table = "diets"


class Progress(models.Model):
    signup = models.ForeignKey(Signup, on_delete=models.CASCADE)
    weight = models.FloatField()
    date = models.DateField(auto_now_add=True)

    class Meta:
        db_table = "Progress"



		