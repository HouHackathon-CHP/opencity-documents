/* SPDX-FileCopyrightText: 2026 HouHackathon-CHP
 * SPDX-License-Identifier: Apache-2.0 */

/* Bấm vào ảnh chụp màn hình để xem to toàn màn hình; bấm lần nữa hoặc Esc để đóng. */
document$.subscribe(function () {
  document.querySelectorAll(".md-typeset figure img").forEach(function (img) {
    if (img.dataset.zoomReady) return;
    img.dataset.zoomReady = "1";
    img.style.cursor = "zoom-in";
    img.addEventListener("click", function () {
      var overlay = document.createElement("div");
      overlay.className = "oc-lightbox";
      var big = document.createElement("img");
      big.src = img.currentSrc || img.src;
      big.alt = img.alt;
      overlay.appendChild(big);
      var close = function () {
        overlay.remove();
        document.removeEventListener("keydown", onKey);
      };
      var onKey = function (e) { if (e.key === "Escape") close(); };
      overlay.addEventListener("click", close);
      document.addEventListener("keydown", onKey);
      document.body.appendChild(overlay);
    });
  });
});
