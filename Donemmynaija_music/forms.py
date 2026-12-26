from django import forms
from .models import Donemmynaija_Release, Donemmynaija_Playlist


class Donemmynaija_UploadForm(forms.ModelForm):
    class Meta:
        model = Donemmynaija_Release
        fields = [
            "Donemmynaija_title",
            "Donemmynaija_artist",
            "Donemmynaija_release_type",
            "Donemmynaija_genre",
            "Donemmynaija_cover",
            "Donemmynaija_audio",
            "Donemmynaija_is_highlighted",
        ]


class Donemmynaija_PlaylistForm(forms.ModelForm):
    class Meta:
        model = Donemmynaija_Playlist
        fields = ["Donemmynaija_title", "Donemmynaija_cover", "Donemmynaija_tracks"]