from django.db import models

class UserProfile(models.Model):
    username = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    score = models.IntegerField(default=0)

    def __str__(self):
        return self.username


class ImageItem(models.Model):
    title = models.CharField(max_length=200, blank=True)
    image_url = models.URLField(unique=True)
    label = models.CharField(max_length=10, default="AI")   
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.title or self.image_url


class UserPrediction(models.Model):
    """
    Record when a user votes on an image.
    """
    email = models.EmailField()
    image = models.ForeignKey(ImageItem, on_delete=models.CASCADE)
    prediction = models.CharField(max_length=20)   # "Real" or "AI"
    notes = models.TextField(blank=True)           # annotation optionally
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("email", "image")  # allow only one vote per user per image

    def __str__(self):
        return f"{self.email} - {self.image_id} - {self.prediction}"
 

class PlagHistory(models.Model):
    email = models.EmailField()
    hashcode = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
    


class ImageHistory(models.Model):
    email = models.EmailField()
    hashcode = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
