from django.urls import path
from . import views

urlpatterns = [
    path("", views.Donemmynaija_index, name="Donemmynaija_index"),
    path("auth/signup/", views.Donemmynaija_signup, name="Donemmynaija_signup"),
    path("auth/signin/", views.Donemmynaija_signin, name="Donemmynaija_signin"),
    path("auth/signout/", views.Donemmynaija_signout, name="Donemmynaija_signout"),
    path("profile/edit/basic/", views.Donemmynaija_edit_profile_basic, name="Donemmynaija_edit_profile_basic"),
    path("profile/edit/password/", views.Donemmynaija_change_password, name="Donemmynaija_change_password"),
    path("profile/edit/email/", views.Donemmynaija_update_email, name="Donemmynaija_update_email"),
    path("profile/edit/url/", views.Donemmynaija_update_artist_url, name="Donemmynaija_update_artist_url"),
    path("profile/edit/preferences/", views.Donemmynaija_update_preferences, name="Donemmynaija_update_preferences"),
    path("profile/edit/delete/", views.Donemmynaija_delete_account, name="Donemmynaija_delete_account"),
    path("playlists/create/", views.Donemmynaija_create_playlist, name="Donemmynaija_create_playlist"),
    path("upload/", views.Donemmynaija_upload_release, name="Donemmynaija_upload_release"),
    path("messages/send/", views.Donemmynaija_send_message, name="Donemmynaija_send_message"),
    path("customer-care/", views.Donemmynaija_customer_care, name="Donemmynaija_customer_care"),
    path("api/follow/<int:user_id>/", views.Donemmynaija_toggle_follow, name="Donemmynaija_toggle_follow"),
    path("api/like/<int:release_id>/", views.Donemmynaija_toggle_like, name="Donemmynaija_toggle_like"),
    path("api/reup/<int:release_id>/", views.Donemmynaija_toggle_reup, name="Donemmynaija_toggle_reup"),
    path("api/library/<int:release_id>/", views.Donemmynaija_toggle_library, name="Donemmynaija_toggle_library"),
    path("api/play/<int:release_id>/", views.Donemmynaija_increment_play, name="Donemmynaija_increment_play"),
]