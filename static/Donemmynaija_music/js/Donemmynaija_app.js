(function () {
  function getCsrf() {
    const m = document.cookie.match(/csrftoken=([^;]+)/);
    return m ? m[1] : "";
  }

  function openModal(id) {
    const el = document.getElementById(id);
    if (el) el.hidden = false;
  }

  function closeModal(id) {
    const el = document.getElementById(id);
    if (el) el.hidden = true;
  }

  document.querySelectorAll("[data-open-modal]").forEach((btn) => btn.addEventListener("click", () => openModal(btn.dataset.openModal)));
  document.querySelectorAll("[data-close-modal]").forEach((btn) => btn.addEventListener("click", () => closeModal(btn.dataset.closeModal)));
  document.querySelectorAll(".Donemmynaija_modal").forEach((m) => m.addEventListener("click", (e) => { if (e.target === m) closeModal(m.id); }));

  document.getElementById("Donemmynaija_avatar_btn")?.addEventListener("click", (e) => {
    e.stopPropagation();
    const d = document.getElementById("Donemmynaija_profile_dropdown");
    if (d) d.hidden = !d.hidden;
  });
  document.addEventListener("click", () => {
    const d = document.getElementById("Donemmynaija_profile_dropdown");
    if (d) d.hidden = true;
  });
  document.getElementById("Donemmynaija_menu_toggle")?.addEventListener("click", () => {
    document.getElementById("Donemmynaija_sidebar")?.classList.toggle("is-open");
  });

  // Banner & Avatar live preview + removal
  const bannerInput = document.getElementById("Donemmynaija_banner_input");
  const bannerPreview = document.getElementById("Donemmynaija_banner_preview");
  const removeBannerInput = document.getElementById("Donemmynaija_remove_banner_input");
  bannerInput?.addEventListener("change", () => {
    const file = bannerInput.files?.[0];
    if (!file || !bannerPreview) return;
    bannerPreview.src = URL.createObjectURL(file);
    bannerPreview.hidden = false;
    if (removeBannerInput) removeBannerInput.value = "0";
  });
  document.getElementById("Donemmynaija_remove_banner_btn")?.addEventListener("click", () => {
    if (bannerInput) bannerInput.value = "";
    if (bannerPreview) { bannerPreview.src = ""; bannerPreview.hidden = true; }
    if (removeBannerInput) removeBannerInput.value = "1";
  });

  const avatarInput = document.getElementById("Donemmynaija_avatar_input");
  const avatarPreview = document.getElementById("Donemmynaija_avatar_preview");
  const avatarFallback = document.getElementById("Donemmynaija_avatar_fallback");
  const removeAvatarInput = document.getElementById("Donemmynaija_remove_avatar_input");
  avatarInput?.addEventListener("change", () => {
    const file = avatarInput.files?.[0];
    if (!file || !avatarPreview) return;
    avatarPreview.src = URL.createObjectURL(file);
    avatarPreview.hidden = false;
    if (avatarFallback) avatarFallback.hidden = true;
    if (removeAvatarInput) removeAvatarInput.value = "0";
  });

  // Bio character counter
  const bioInput = document.getElementById("Donemmynaija_bio_input");
  const bioCount = document.getElementById("Donemmynaija_bio_count");
  bioInput?.addEventListener("input", () => {
    if (bioCount) bioCount.textContent = String(Math.max(0, 800 - bioInput.value.length));
  });

  // Player + API toggles
  document.querySelectorAll(".Donemmynaija_play_btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const card = btn.closest(".Donemmynaija_card");
      if (!card) return;
      const id = card.dataset.releaseId;
      document.getElementById("Donemmynaija_player_title").textContent = card.dataset.title;
      document.getElementById("Donemmynaija_player_artist").textContent = card.dataset.artist;
      const audio = document.getElementById("Donemmynaija_audio_el");
      if (audio && card.dataset.audio) { audio.src = card.dataset.audio; audio.play().catch(() => {}); }
      try {
        const res = await fetch(`/api/play/${id}/`, { method: "POST", headers: { "X-CSRFToken": getCsrf() } });
        const data = await res.json();
        if (data.ok) {
          const el = document.getElementById(`Donemmynaija_plays_${id}`);
          if (el) el.textContent = `${data.plays} plays`;
        }
      } catch (_) {}
    });
  });

  async function toggleApi(url, onOk) {
    const res = await fetch(url, { method: "POST", headers: { "X-CSRFToken": getCsrf() } });
    if (res.status === 401) { openModal("Donemmynaija_auth_modal"); return; }
    const data = await res.json();
    if (data.ok) onOk(data);
  }

  document.querySelectorAll(".Donemmynaija_like_btn").forEach((b) => b.addEventListener("click", () => toggleApi(`/api/like/${b.dataset.likeId}/`, (d) => b.classList.toggle("is-active", d.liked))));
  document.querySelectorAll(".Donemmynaija_reup_btn").forEach((b) => b.addEventListener("click", () => toggleApi(`/api/reup/${b.dataset.reupId}/`, (d) => b.classList.toggle("is-active", d.reupped))));
  document.querySelectorAll(".Donemmynaija_save_btn").forEach((b) => b.addEventListener("click", () => toggleApi(`/api/library/${b.dataset.saveId}/`, (d) => b.classList.toggle("is-active", d.saved))));
  document.querySelectorAll(".Donemmynaija_follow_btn").forEach((b) => b.addEventListener("click", () => toggleApi(`/api/follow/${b.dataset.followId}/`, (d) => {
    b.textContent = d.following ? "Following" : "Follow";
    const c = document.getElementById("Donemmynaija_followers_count");
    if (c) c.textContent = String(d.followers_count);
  })));
})();