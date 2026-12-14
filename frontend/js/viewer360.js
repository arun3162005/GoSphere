let pannellumLoadPromise;

function loadPannellum() {
  if (window.pannellum) return Promise.resolve();
  if (pannellumLoadPromise) return pannellumLoadPromise;

  pannellumLoadPromise = new Promise((resolve, reject) => {
    const script = document.createElement("script");
    const fail = (error) => {
      window.clearTimeout(timeout);
      script.remove();
      pannellumLoadPromise = null;
      reject(error);
    };
    const timeout = window.setTimeout(() => fail(new Error("Panorama script timed out")), 10000);
    script.src = "https://cdn.jsdelivr.net/npm/pannellum@2.5.7/build/pannellum.js";
    script.onload = () => {
      window.clearTimeout(timeout);
      resolve();
    };
    script.onerror = () => fail(new Error("Panorama script failed to load"));
    document.head.appendChild(script);
  });

  return pannellumLoadPromise;
}

function init360Viewer(vehicle) {
  const btn = document.getElementById("btn-open-360");
  const cubeMap = VEHICLE_CUBE_MAPS[Number(vehicle.vehicle_id)];
  const hasCubeMap = Boolean(cubeMap);
  if (!has360Media(vehicle)) return;

  btn.style.display = "inline-flex";
  if (hasCubeMap) btn.textContent = `Open ${cubeMap.title} 360° Cabin`;
  if (location.hash === "#360") setTimeout(() => btn.click(), 200);

  btn.onclick = async () => {
    const modal = document.getElementById("modal-360");
    const box = document.getElementById("panorama-box");
    const strip = document.getElementById("turntable-strip");
    modal.classList.add("open");

    if (vehicle.supports_360) {
      try {
        await apiFetch(`/api/vehicles/${vehicle.vehicle_id}/view-360`, {method: "POST"});
      } catch (error) {
        console.warn("Unable to record 360° view:", error);
      }
    }

    if (!box.dataset.ready) {
      box.replaceChildren();
      modal.querySelector("[data-viewer-error]")?.remove();

      if (hasCubeMap) {
        strip.hidden = true;
        modal.querySelector("h3").textContent = `${cubeMap.title} · Interior 360°`;
      } else {
        box.insertAdjacentHTML("beforebegin", '<div class="viewer-tabs" style="display:flex;gap:8px;margin:8px 0"><button class="btn btn-outline btn-sm" data-view="interior">Interior 360°</button><button class="btn btn-outline btn-sm" data-view="exterior">Exterior walkaround</button></div>');
        const tabs = box.previousElementSibling;
        tabs.querySelector('[data-view="interior"]').onclick = () => {
          box.style.display = "block";
          strip.style.display = "none";
        };
        tabs.querySelector('[data-view="exterior"]').onclick = () => {
          box.style.display = "none";
          strip.style.display = "block";
        };
      }

      try {
        await loadPannellum();
        const options = hasCubeMap
          ? {
              type: "cubemap",
              cubeMap: cubeMap.faces,
              autoLoad: true,
              showControls: true,
              crossOrigin: "anonymous",
              yaw: 0,
              pitch: -5,
              hfov: 100,
              minHfov: 60,
              maxHfov: 120
            }
          : {
              type: "equirectangular",
              panorama: vehicle.panorama_url || vehicle.image_url,
              autoLoad: true,
              showZoomCtrl: true
            };

        const viewer = window.pannellum.viewer("panorama-box", options);
        viewer.on("error", (message) => {
          console.error("Unable to load vehicle panorama:", message);
          let errorNotice = modal.querySelector("[data-viewer-error]");
          if (!errorNotice) {
            errorNotice = document.createElement("p");
            errorNotice.setAttribute("role", "alert");
            errorNotice.dataset.viewerError = "true";
            errorNotice.style.cssText = "margin:8px 0;color:#8d2929;font-size:13px";
            box.before(errorNotice);
          }
          errorNotice.textContent = "The cabin images could not be loaded. Check your connection and try again.";
        });
        window.requestAnimationFrame(() => viewer.resize());
        box.dataset.ready = "1";
      } catch (error) {
        console.error("Unable to initialize vehicle panorama:", error);
        box.innerHTML = '<p role="alert" style="padding:20px;color:#8d2929">The 360° cabin view could not be loaded. Please check your connection and try again.</p>';
      }

      if (!hasCubeMap) {
        const frames = Array.isArray(vehicle.turntable_frames) && vehicle.turntable_frames.length
          ? vehicle.turntable_frames
          : [vehicle.image_url];
        strip.style.display = "none";
        const initial = Math.floor(frames.length / 2);
        strip.innerHTML = `<div style="width:100%"><div style="display:flex;justify-content:space-between"><b>Exterior angle</b><span id="angle-label">${initial + 1} / ${frames.length}</span></div><input id="angle-scrubber" type="range" min="0" max="${frames.length - 1}" value="${initial}" step="1" style="width:100%"><img id="angle-preview" src="${frames[initial]}" alt="Exterior view" style="width:100%;height:300px;object-fit:contain;background:#f3f1ed;border-radius:12px"><p>Drag the slider to walk around this vehicle.</p></div>`;
        const slider = document.getElementById("angle-scrubber");
        slider.oninput = () => {
          const index = Number(slider.value);
          document.getElementById("angle-preview").src = frames[index];
          document.getElementById("angle-label").textContent = `${index + 1} / ${frames.length}`;
          document.getElementById("v-image").src = frames[index];
        };
      }
    }
  };
}
