import datetime
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.db import OperationalError, ProgrammingError
from django.db.models import F, Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from .forms import Donemmynaija_UploadForm, Donemmynaija_PlaylistForm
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


def _seed_genres():
    defaults = ["Afrosounds", "Afrobeats", "Amapiano", "Hip-Hop/Rap", "R&B", "Gospel", "Alté", "Street Pop"]
    try:
        for name in defaults:
            Donemmynaija_Genre.objects.get_or_create(Donemmynaija_slug=slugify(name), defaults={"Donemmynaija_name": name})
    except (OperationalError, ProgrammingError):
        pass


def _get_profile(user):
    if not user or not user.is_authenticated:
        return None
    try:
        profile, _ = Donemmynaija_Profile.objects.get_or_create(
            Donemmynaija_user=user,
            defaults={
                "Donemmynaija_display_name": "Donemmynaija Music Blog" if user.is_superuser else user.username,
                "Donemmynaija_tagline": "Online music promotion, artist discovery & visual branding",
            },
        )
        return profile
    except (OperationalError, ProgrammingError):
        return None


def Donemmynaija_index(request):
    _seed_genres()

    section = request.GET.get("section", "discover").strip().lower()
    if section not in {"discover", "charts", "profile", "edit-profile", "library"}:
        section = "discover"

    edit_tab = request.GET.get("edit_tab", "basic").strip().lower()
    if edit_tab not in {"basic", "password", "email", "url", "apps", "notifications", "delete"}:
        edit_tab = "basic"

    profile_tab = request.GET.get("tab", "all").strip().lower()
    selected_genre = request.GET.get("genre", "all").strip().lower()
    search_query = request.GET.get("q", "").strip()

    genres, all_releases = [], []
    try:
        genres = list(Donemmynaija_Genre.objects.all())
        qs = Donemmynaija_Release.objects.select_related("Donemmynaija_genre", "Donemmynaija_uploaded_by")
        if selected_genre != "all":
            qs = qs.filter(Donemmynaija_genre__Donemmynaija_slug=selected_genre)
        if search_query:
            qs = qs.filter(Q(Donemmynaija_title__icontains=search_query) | Q(Donemmynaija_artist__icontains=search_query))
        if section == "charts":
            qs = qs.order_by("-Donemmynaija_plays", "-Donemmynaija_created_at")
        all_releases = list(qs[:24])
    except (OperationalError, ProgrammingError):
        messages.warning(request, "Database tables are not migrated yet.")

    trending_songs = [r for r in all_releases if r.Donemmynaija_release_type == "SONG"][:10]
    trending_albums = [r for r in all_releases if r.Donemmynaija_release_type == "ALBUM"][:10]

    featured_user = request.user if request.user.is_authenticated else User.objects.filter(is_superuser=True).first() or User.objects.first()
    featured_profile = _get_profile(featured_user) if featured_user else None
    viewer_profile = _get_profile(request.user)

    artist_releases, playlists, liked_releases, reup_releases, followers_users = [], [], [], [], []
    total_account_plays = 0
    if featured_user:
        try:
            artist_releases = list(Donemmynaija_Release.objects.filter(Donemmynaija_uploaded_by=featured_user))
            total_account_plays = sum(r.Donemmynaija_plays for r in artist_releases)
            playlists = list(Donemmynaija_Playlist.objects.filter(Donemmynaija_owner=featured_user).prefetch_related("Donemmynaija_tracks"))
            liked_releases = list(Donemmynaija_Release.objects.filter(likes__Donemmynaija_user=featured_user).distinct())
            reup_releases = list(Donemmynaija_Release.objects.filter(reups__Donemmynaija_user=featured_user).distinct())
            followers_users = [e.Donemmynaija_follower for e in Donemmynaija_Follow.objects.filter(Donemmynaija_following=featured_user).select_related("Donemmynaija_follower")]
        except (OperationalError, ProgrammingError):
            pass

    following_ids, liked_ids, reup_ids, saved_ids = set(), set(), set(), set()
    library_items, inbox_messages, other_users = [], [], []
    if request.user.is_authenticated:
        try:
            following_ids = set(Donemmynaija_Follow.objects.filter(Donemmynaija_follower=request.user).values_list("Donemmynaija_following_id", flat=True))
            liked_ids = set(Donemmynaija_Like.objects.filter(Donemmynaija_user=request.user).values_list("Donemmynaija_release_id", flat=True))
            reup_ids = set(Donemmynaija_Reup.objects.filter(Donemmynaija_user=request.user).values_list("Donemmynaija_release_id", flat=True))
            lib_qs = Donemmynaija_LibraryItem.objects.filter(Donemmynaija_user=request.user).select_related("Donemmynaija_release")
            saved_ids = set(lib_qs.values_list("Donemmynaija_release_id", flat=True))
            library_items = [item.Donemmynaija_release for item in lib_qs]
            inbox_messages = list(Donemmynaija_Message.objects.filter(Q(Donemmynaija_recipient=request.user) | Q(Donemmynaija_sender=request.user)).select_related("Donemmynaija_sender", "Donemmynaija_recipient")[:25])
            other_users = list(User.objects.exclude(pk=request.user.pk).order_by("username"))
        except (OperationalError, ProgrammingError):
            pass

    bio_len = len(viewer_profile.Donemmynaija_bio or "") if viewer_profile else 0

    context = {
        "Donemmynaija_section": section,
        "Donemmynaija_edit_tab": edit_tab,
        "Donemmynaija_profile_tab": profile_tab,
        "Donemmynaija_genres": genres,
        "Donemmynaija_selected_genre": selected_genre,
        "Donemmynaija_search_query": search_query,
        "Donemmynaija_trending_songs": trending_songs,
        "Donemmynaija_trending_albums": trending_albums,
        "Donemmynaija_featured_user": featured_user,
        "Donemmynaija_featured_profile": featured_profile,
        "Donemmynaija_profile": viewer_profile,
        "Donemmynaija_bio_chars_left": max(0, 800 - bio_len),
        "Donemmynaija_artist_releases": artist_releases,
        "Donemmynaija_highlighted_releases": [r for r in artist_releases if r.Donemmynaija_is_highlighted] or artist_releases[:6],
        "Donemmynaija_playlists": playlists,
        "Donemmynaija_liked_releases": liked_releases,
        "Donemmynaija_reup_releases": reup_releases,
        "Donemmynaija_followers_users": followers_users,
        "Donemmynaija_followers_count": len(followers_users),
        "Donemmynaija_following_count": Donemmynaija_Follow.objects.filter(Donemmynaija_follower=featured_user).count() if featured_user else 0,
        "Donemmynaija_total_account_plays": total_account_plays,
        "Donemmynaija_following_ids": following_ids,
        "Donemmynaija_liked_ids": liked_ids,
        "Donemmynaija_reup_ids": reup_ids,
        "Donemmynaija_saved_ids": saved_ids,
        "Donemmynaija_library_items": library_items,
        "Donemmynaija_inbox_messages": inbox_messages,
        "Donemmynaija_other_users": other_users,
        "Donemmynaija_upload_form": Donemmynaija_UploadForm(),
        "Donemmynaija_playlist_form": Donemmynaija_PlaylistForm(),
        "Donemmynaija_year": datetime.datetime.now().year,
    }
    return render(request, "Donemmynaija_music/index.html", context)


@require_POST
def Donemmynaija_signup(request):
    username = request.POST.get("username", "").strip()
    email = request.POST.get("email", "").strip()
    password = request.POST.get("password", "")
    if not username or not password:
        messages.error(request, "Username and password are required.")
        return redirect("Donemmynaija_index")
    if User.objects.filter(username__iexact=username).exists():
        messages.error(request, "Username is already taken.")
        return redirect("Donemmynaija_index")
    user = User.objects.create_user(username=username, email=email, password=password)
    _get_profile(user)
    login(request, user)
    messages.success(request, f"Welcome, {user.username}!")
    return redirect("Donemmynaija_index")


@require_POST
def Donemmynaija_signin(request):
    identifier = request.POST.get("username", "").strip()
    password = request.POST.get("password", "")
    user = authenticate(request, username=identifier, password=password)
    if user is None and "@" in identifier:
        matched = User.objects.filter(email__iexact=identifier).first()
        if matched:
            user = authenticate(request, username=matched.username, password=password)
    if user:
        _get_profile(user)
        login(request, user)
        messages.success(request, f"Signed in as {user.username}.")
    else:
        messages.error(request, "Invalid credentials.")
    return redirect("Donemmynaija_index")


@require_POST
def Donemmynaija_signout(request):
    logout(request)
    messages.info(request, "Signed out.")
    return redirect("Donemmynaija_index")


@require_POST
def Donemmynaija_edit_profile_basic(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    profile = _get_profile(request.user)

    if request.POST.get("remove_banner") == "1":
        if profile.Donemmynaija_banner:
            profile.Donemmynaija_banner.delete(save=False)
        profile.Donemmynaija_banner = None
    if request.POST.get("remove_avatar") == "1":
        if profile.Donemmynaija_avatar:
            profile.Donemmynaija_avatar.delete(save=False)
        profile.Donemmynaija_avatar = None

    if request.FILES.get("banner"):
        profile.Donemmynaija_banner = request.FILES["banner"]
    if request.FILES.get("avatar"):
        profile.Donemmynaija_avatar = request.FILES["avatar"]

    profile.Donemmynaija_display_name = request.POST.get("display_name", "").strip()
    profile.Donemmynaija_brand_label = request.POST.get("brand_label", "").strip()
    profile.Donemmynaija_bio = request.POST.get("bio", "").strip()[:800]
    profile.Donemmynaija_primary_genre = request.POST.get("primary_genre", "Afrosounds").strip()
    profile.Donemmynaija_hometown = request.POST.get("hometown", "").strip()
    profile.Donemmynaija_website = request.POST.get("website", "").strip()
    profile.Donemmynaija_twitter = request.POST.get("twitter", "").strip()
    profile.Donemmynaija_instagram = request.POST.get("instagram", "").strip()
    profile.Donemmynaija_facebook = request.POST.get("facebook", "").strip()
    profile.Donemmynaija_youtube = request.POST.get("youtube", "").strip()
    profile.Donemmynaija_tiktok = request.POST.get("tiktok", "").strip()
    profile.Donemmynaija_linktree = request.POST.get("linktree", "").strip()
    profile.save()
    messages.success(request, "Creator profile updated.")
    return redirect("/?section=edit-profile&edit_tab=basic")


@require_POST
def Donemmynaija_change_password(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    current = request.POST.get("current_password", "")
    new_pw = request.POST.get("new_password", "")
    confirm = request.POST.get("confirm_password", "")
    if not request.user.check_password(current):
        messages.error(request, "Current password is incorrect.")
    elif len(new_pw) < 8 or new_pw != confirm:
        messages.error(request, "New passwords must match and be at least 8 characters.")
    else:
        request.user.set_password(new_pw)
        request.user.save()
        update_session_auth_hash(request, request.user)
        messages.success(request, "Password updated successfully.")
    return redirect("/?section=edit-profile&edit_tab=password")


@require_POST
def Donemmynaija_update_email(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    email = request.POST.get("email", "").strip()
    if email:
        request.user.email = email
        request.user.save(update_fields=["email"])
        messages.success(request, "Email address updated.")
    return redirect("/?section=edit-profile&edit_tab=email")


@require_POST
def Donemmynaija_update_artist_url(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    handle = slugify(request.POST.get("username", "").strip())
    if not handle:
        messages.error(request, "Enter a valid artist URL handle.")
    elif User.objects.exclude(pk=request.user.pk).filter(username__iexact=handle).exists():
        messages.error(request, "That artist URL is already taken.")
    else:
        request.user.username = handle
        request.user.save(update_fields=["username"])
        messages.success(request, f"Artist URL updated to @{handle}.")
    return redirect("/?section=edit-profile&edit_tab=url")


@require_POST
def Donemmynaija_update_preferences(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    profile = _get_profile(request.user)
    mode = request.POST.get("mode", "notifications")
    if mode == "apps":
        profile.Donemmynaija_app_connected = request.POST.get("app_connected") == "on"
        messages.success(request, "Creator app connection preferences saved.")
    else:
        profile.Donemmynaija_notify_followers = request.POST.get("notify_followers") == "on"
        profile.Donemmynaija_notify_reposts = request.POST.get("notify_reposts") == "on"
        profile.Donemmynaija_notify_messages = request.POST.get("notify_messages") == "on"
        messages.success(request, "Notification preferences saved.")
    profile.save()
    return redirect(f"/?section=edit-profile&edit_tab={mode}")


@require_POST
def Donemmynaija_delete_account(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    if request.POST.get("confirm_delete") == "DELETE":
        user = request.user
        logout(request)
        user.delete()
        messages.info(request, "Your account has been deleted.")
        return redirect("Donemmynaija_index")
    messages.error(request, "Type DELETE in uppercase to confirm account deletion.")
    return redirect("/?section=edit-profile&edit_tab=delete")


@require_POST
def Donemmynaija_create_playlist(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    form = Donemmynaija_PlaylistForm(request.POST, request.FILES)
    if form.is_valid():
        pl = form.save(commit=False)
        pl.Donemmynaija_owner = request.user
        pl.save()
        form.save_m2m()
        messages.success(request, f"Playlist '{pl.Donemmynaija_title}' created.")
    return redirect("/?section=profile&tab=playlists")


@require_POST
def Donemmynaija_upload_release(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    form = Donemmynaija_UploadForm(request.POST, request.FILES)
    if form.is_valid():
        release = form.save(commit=False)
        release.Donemmynaija_uploaded_by = request.user
        release.save()
        messages.success(request, f"Published '{release.Donemmynaija_title}'.")
    return redirect("Donemmynaija_index")


@require_POST
def Donemmynaija_send_message(request):
    if not request.user.is_authenticated:
        return redirect("Donemmynaija_index")
    recipient = get_object_or_404(User, pk=request.POST.get("recipient_id", ""))
    body = request.POST.get("body", "").strip()
    if body:
        Donemmynaija_Message.objects.create(Donemmynaija_sender=request.user, Donemmynaija_recipient=recipient, Donemmynaija_body=body)
        messages.success(request, f"Message sent to @{recipient.username}.")
    return redirect("Donemmynaija_index")


@require_POST
def Donemmynaija_customer_care(request):
    subject = request.POST.get("subject", "").strip()
    body = request.POST.get("message", "").strip()
    if subject and body:
        Donemmynaija_CustomerCareTicket.objects.create(
            Donemmynaija_user=request.user if request.user.is_authenticated else None,
            Donemmynaija_subject=subject,
            Donemmynaija_message=body,
        )
        messages.success(request, "Customer Care request submitted.")
    return redirect("Donemmynaija_index")


@require_POST
def Donemmynaija_toggle_follow(request, user_id):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False}, status=401)
    target = get_object_or_404(User, pk=user_id)
    if target.pk == request.user.pk:
        return JsonResponse({"ok": False}, status=400)
    edge, created = Donemmynaija_Follow.objects.get_or_create(Donemmynaija_follower=request.user, Donemmynaija_following=target)
    if not created:
        edge.delete()
    return JsonResponse({"ok": True, "following": created, "followers_count": Donemmynaija_Follow.objects.filter(Donemmynaija_following=target).count()})


@require_POST
def Donemmynaija_toggle_like(request, release_id):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False}, status=401)
    release = get_object_or_404(Donemmynaija_Release, pk=release_id)
    edge, created = Donemmynaija_Like.objects.get_or_create(Donemmynaija_user=request.user, Donemmynaija_release=release)
    if not created:
        edge.delete()
    return JsonResponse({"ok": True, "liked": created})


@require_POST
def Donemmynaija_toggle_reup(request, release_id):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False}, status=401)
    release = get_object_or_404(Donemmynaija_Release, pk=release_id)
    edge, created = Donemmynaija_Reup.objects.get_or_create(Donemmynaija_user=request.user, Donemmynaija_release=release)
    if not created:
        edge.delete()
    return JsonResponse({"ok": True, "reupped": created})


@require_POST
def Donemmynaija_toggle_library(request, release_id):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False}, status=401)
    release = get_object_or_404(Donemmynaija_Release, pk=release_id)
    item, created = Donemmynaija_LibraryItem.objects.get_or_create(Donemmynaija_user=request.user, Donemmynaija_release=release)
    if not created:
        item.delete()
    return JsonResponse({"ok": True, "saved": created})


@require_POST
def Donemmynaija_increment_play(request, release_id):
    release = get_object_or_404(Donemmynaija_Release, pk=release_id)
    Donemmynaija_Release.objects.filter(pk=release.pk).update(Donemmynaija_plays=F("Donemmynaija_plays") + 1)
    release.refresh_from_db()
    return JsonResponse({"ok": True, "plays": release.Donemmynaija_plays})