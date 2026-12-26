from django.contrib import admin
from .models import (
    Donemmynaija_Genre,
    Donemmynaija_Profile,
    Donemmynaija_Release,
    Donemmynaija_Playlist,
    Donemmynaija_Follow,
    Donemmynaija_Like,
    Donemmynaija_Reup,
    Donemmynaija_LibraryItem,
    Donemmynaija_Message,
    Donemmynaija_CustomerCareTicket,
)

for model in (
    Donemmynaija_Genre,
    Donemmynaija_Profile,
    Donemmynaija_Release,
    Donemmynaija_Playlist,
    Donemmynaija_Follow,
    Donemmynaija_Like,
    Donemmynaija_Reup,
    Donemmynaija_LibraryItem,
    Donemmynaija_Message,
    Donemmynaija_CustomerCareTicket,
):
    admin.site.register(model)