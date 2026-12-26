from django.db import models
from django.contrib.auth.models import User


class Donemmynaija_Genre(models.Model):
    Donemmynaija_name = models.CharField(max_length=60, unique=True)
    Donemmynaija_slug = models.SlugField(max_length=70, unique=True)

    class Meta:
        ordering = ["Donemmynaija_name"]

    def __str__(self):
        return self.Donemmynaija_name


class Donemmynaija_Profile(models.Model):
    Donemmynaija_user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="donemmynaija_profile",
    )
    Donemmynaija_display_name = models.CharField(max_length=120, blank=True)
    Donemmynaija_brand_label = models.CharField(max_length=140, default="Donemmynaija Digital Broadcast", blank=True)
    Donemmynaija_tagline = models.CharField(max_length=180, blank=True)
    Donemmynaija_bio = models.TextField(max_length=800, blank=True)
    Donemmynaija_hometown = models.CharField(max_length=120, default="Lagos, Nigeria", blank=True)
    Donemmynaija_website = models.URLField(blank=True)
    Donemmynaija_primary_genre = models.CharField(max_length=80, default="Afrosounds", blank=True)
    Donemmynaija_verified = models.BooleanField(default=True)
    Donemmynaija_avatar = models.ImageField(upload_to="Donemmynaija_music/avatars/", blank=True, null=True)
    Donemmynaija_banner = models.ImageField(upload_to="Donemmynaija_music/banners/", blank=True, null=True)

    # Social handles / URLs
    Donemmynaija_twitter = models.CharField(max_length=140, blank=True)
    Donemmynaija_instagram = models.CharField(max_length=140, blank=True)
    Donemmynaija_facebook = models.CharField(max_length=200, blank=True)
    Donemmynaija_youtube = models.CharField(max_length=200, blank=True)
    Donemmynaija_tiktok = models.CharField(max_length=200, blank=True)
    Donemmynaija_linktree = models.CharField(max_length=200, blank=True)

    # Preferences
    Donemmynaija_notify_followers = models.BooleanField(default=True)
    Donemmynaija_notify_reposts = models.BooleanField(default=True)
    Donemmynaija_notify_messages = models.BooleanField(default=True)
    Donemmynaija_app_connected = models.BooleanField(default=False)

    def __str__(self):
        return self.Donemmynaija_display_name or self.Donemmynaija_user.username


class Donemmynaija_Release(models.Model):
    RELEASE_TYPES = [("SONG", "Song"), ("ALBUM", "Album")]

    Donemmynaija_title = models.CharField(max_length=160)
    Donemmynaija_artist = models.CharField(max_length=120)
    Donemmynaija_release_type = models.CharField(max_length=10, choices=RELEASE_TYPES, default="SONG")
    Donemmynaija_genre = models.ForeignKey(Donemmynaija_Genre, on_delete=models.SET_NULL, null=True, blank=True, related_name="releases")
    Donemmynaija_cover = models.ImageField(upload_to="Donemmynaija_music/covers/", blank=True, null=True)
    Donemmynaija_audio = models.FileField(upload_to="Donemmynaija_music/audio/", blank=True, null=True)
    Donemmynaija_plays = models.PositiveIntegerField(default=0)
    Donemmynaija_is_highlighted = models.BooleanField(default=False)
    Donemmynaija_is_trending = models.BooleanField(default=True)
    Donemmynaija_uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="donemmynaija_releases")
    Donemmynaija_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-Donemmynaija_plays", "-Donemmynaija_created_at"]

    def __str__(self):
        return f"{self.Donemmynaija_title} — {self.Donemmynaija_artist}"


class Donemmynaija_Playlist(models.Model):
    Donemmynaija_owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_playlists")
    Donemmynaija_title = models.CharField(max_length=140)
    Donemmynaija_cover = models.ImageField(upload_to="Donemmynaija_music/covers/", blank=True, null=True)
    Donemmynaija_tracks = models.ManyToManyField(Donemmynaija_Release, blank=True, related_name="playlists")
    Donemmynaija_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-Donemmynaija_created_at"]


class Donemmynaija_Follow(models.Model):
    Donemmynaija_follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_following")
    Donemmynaija_following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_followers")
    Donemmynaija_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("Donemmynaija_follower", "Donemmynaija_following")


class Donemmynaija_Like(models.Model):
    Donemmynaija_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_likes")
    Donemmynaija_release = models.ForeignKey(Donemmynaija_Release, on_delete=models.CASCADE, related_name="likes")
    Donemmynaija_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("Donemmynaija_user", "Donemmynaija_release")


class Donemmynaija_Reup(models.Model):
    Donemmynaija_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_reups")
    Donemmynaija_release = models.ForeignKey(Donemmynaija_Release, on_delete=models.CASCADE, related_name="reups")
    Donemmynaija_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("Donemmynaija_user", "Donemmynaija_release")


class Donemmynaija_LibraryItem(models.Model):
    Donemmynaija_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_library")
    Donemmynaija_release = models.ForeignKey(Donemmynaija_Release, on_delete=models.CASCADE)
    Donemmynaija_saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("Donemmynaija_user", "Donemmynaija_release")


class Donemmynaija_Message(models.Model):
    Donemmynaija_sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_sent_messages")
    Donemmynaija_recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donemmynaija_received_messages")
    Donemmynaija_body = models.TextField()
    Donemmynaija_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-Donemmynaija_created_at"]


class Donemmynaija_CustomerCareTicket(models.Model):
    Donemmynaija_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="donemmynaija_care_tickets")
    Donemmynaija_subject = models.CharField(max_length=160)
    Donemmynaija_message = models.TextField()
    Donemmynaija_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-Donemmynaija_created_at"]