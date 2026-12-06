/* Copyright 2026 HouHackathon-CHP
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License. */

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
