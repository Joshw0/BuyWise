from django.db import models

# Create your models here.
class User(models.Model):
    name=models.CharField(max_length=100,null=True,blank=True)
    dob=models.DateField(auto_now_add=True,null=True,blank=True)
    username=models.CharField(max_length=100,null=True,blank=True)
    email=models.EmailField(unique=True)
    password=models.CharField(max_length=100,null=True,blank=True)
    GENDER_CHOICES=[
        ('M','male'),
        ('F','female'),
        ('O','others'),
    ]
    gender=models.CharField(max_length=1,choices=GENDER_CHOICES,null=True,blank=True)
    profile=models.FileField(upload_to='image/',null=True,blank=True)


class PriceAlert(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product_name = models.CharField(max_length=200)
    target_price = models.FloatField()
    product_url = models.URLField()

    # 🔹 NEW FIELDS
    current_price = models.FloatField(null=True, blank=True)
    email_sent = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    alert_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.product_name} - {self.user.email}"



class PriceHistory(models.Model):
    product_name = models.CharField(max_length=200)
    old_price = models.FloatField()
    new_price = models.FloatField()
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.product_name
    

class SearchHistory(models.Model):
    user_email = models.CharField(max_length=200)
    search_text = models.CharField(max_length=300)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.search_text    