from django.db import models

class Residence(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    borough = models.CharField(max_length=50)
    postcode = models.CharField(max_length=10)

    def __str__(self):
        return self.name

class Room(models.Model):
    code = models.CharField(max_length=20, unique=True)
    residence = models.ForeignKey(Residence, on_delete=models.CASCADE)
    room_type = models.CharField(max_length=30)
    weekly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, default="available")

    def __str__(self):
        return self.code