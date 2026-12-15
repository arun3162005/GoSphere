const API_BASE = "";
const FALLBACK_IMG = "/assets/vehicles/1.svg";
const HYUNDAI_CRETA_CUBE_FACES = [
  "https://imgd.aeplcdn.com/0x0/cw/360/hyundai/1729/16039/interior/d/1.jpg?v=20250926013201&ao=1&q=75",
  "https://imgd.aeplcdn.com/0x0/cw/360/hyundai/1729/16039/interior/d/2.jpg?v=20250926013201&ao=1&q=75",
  "https://imgd.aeplcdn.com/0x0/cw/360/hyundai/1729/16039/interior/d/3.jpg?v=20250926013201&ao=1&q=75",
  "https://imgd.aeplcdn.com/0x0/cw/360/hyundai/1729/16039/interior/d/4.jpg?v=20250926013201&ao=1&q=75",
  "https://imgd.aeplcdn.com/0x0/cw/360/hyundai/1729/16039/interior/d/5.jpg?v=20250926013201&ao=1&q=75",
  "https://imgd.aeplcdn.com/0x0/cw/360/hyundai/1729/16039/interior/d/6.jpg?v=20250926013201&ao=1&q=75"
];
const VEHICLE_CUBE_MAPS = {
  1: {
    title: "Maruti Suzuki Swift",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2633/17321/interior/d/1.jpg?v=20250925061034&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2633/17321/interior/d/2.jpg?v=20250925061034&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2633/17321/interior/d/3.jpg?v=20250925061034&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2633/17321/interior/d/4.jpg?v=20250925061034&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2633/17321/interior/d/5.jpg?v=20250925061034&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2633/17321/interior/d/6.jpg?v=20250925061034&ao=1&q=75"
    ]
  },
  5: {
    title: "Maruti Suzuki Dzire",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2743/18023/interior/d/1.jpg?v=20250122121827&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2743/18023/interior/d/2.jpg?v=20250122121827&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2743/18023/interior/d/3.jpg?v=20250122121827&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2743/18023/interior/d/4.jpg?v=20250122121827&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2743/18023/interior/d/5.jpg?v=20250122121827&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2743/18023/interior/d/6.jpg?v=20250122121827&ao=1&q=75"
    ]
  },
  10: {
    title: "Tata Nexon EV",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2503/22019/interior/d/1.jpg?v=20241118050941&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2503/22019/interior/d/2.jpg?v=20241118050941&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2503/22019/interior/d/3.jpg?v=20241118050941&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2503/22019/interior/d/4.jpg?v=20241118050941&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2503/22019/interior/d/5.jpg?v=20241118050941&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2503/22019/interior/d/6.jpg?v=20241118050941&ao=1&q=75"
    ]
  },
  11: {
    title: "Hyundai Creta Petrol Manual",
    faces: HYUNDAI_CRETA_CUBE_FACES
  },
  12: {
    title: "Hyundai Creta Diesel Manual",
    faces: HYUNDAI_CRETA_CUBE_FACES
  },
  13: {
    title: "Hyundai Creta Petrol Automatic",
    faces: HYUNDAI_CRETA_CUBE_FACES
  },
  16: {
    title: "Maruti Suzuki e Vitara",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2247/19343/interior/d/1.jpg?v=20261124044118&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2247/19343/interior/d/2.jpg?v=20261124044118&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2247/19343/interior/d/3.jpg?v=20261124044118&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2247/19343/interior/d/4.jpg?v=20261124044118&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2247/19343/interior/d/5.jpg?v=20261124044118&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/marutisuzuki/2247/19343/interior/d/6.jpg?v=20261124044118&ao=1&q=75"
    ]
  },
  17: {
    title: "Tata Sierra EV",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2255/24568/interior/d/1.jpg?v=20261126102444&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2255/24568/interior/d/2.jpg?v=20261126102444&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2255/24568/interior/d/3.jpg?v=20261126102444&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2255/24568/interior/d/4.jpg?v=20261126102444&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2255/24568/interior/d/5.jpg?v=20261126102444&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2255/24568/interior/d/6.jpg?v=20261126102444&ao=1&q=75"
    ]
  },
  18: {
    title: "Tata Harrier Diesel Manual",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/1.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/2.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/3.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/4.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/5.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/6.jpg?v=20241224101615&ao=1&q=75"
    ]
  },
  19: {
    title: "Tata Harrier Diesel Automatic",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/1.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/2.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/3.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/4.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/5.jpg?v=20241224101615&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/tata/2241/21450/interior/d/6.jpg?v=20241224101615&ao=1&q=75"
    ]
  },
  36: {
    title: "Toyota Fortuner Legender",
    faces: [
      "https://imgd.aeplcdn.com/1875x1875/cw/360/toyota/1309/7725/interior/d/1.jpg?v=20220601053147&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/toyota/1309/7725/interior/d/2.jpg?v=20220601053147&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/toyota/1309/7725/interior/d/3.jpg?v=20220601053147&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/toyota/1309/7725/interior/d/4.jpg?v=20220601053147&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/toyota/1309/7725/interior/d/5.jpg?v=20220601053147&ao=1&q=75",
      "https://imgd.aeplcdn.com/1875x1875/cw/360/toyota/1309/7725/interior/d/6.jpg?v=20220601053147&ao=1&q=75"
    ]
  }
};
function formatINR(amount) { return "₹" + Number(amount || 0).toLocaleString("en-IN", {maximumFractionDigits: 0}); }
function getToken() { return localStorage.getItem("gosphere_token"); }
function getUser() { try { return JSON.parse(localStorage.getItem("gosphere_user") || "null"); } catch { return null; } }
function setAuth(token, user) { localStorage.setItem("gosphere_token", token); localStorage.setItem("gosphere_user", JSON.stringify(user)); }
function clearAuth() { localStorage.removeItem("gosphere_token"); localStorage.removeItem("gosphere_user"); }
async function apiFetch(path, options = {}) {
  const headers = {...(options.headers || {})}, token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (!(options.body instanceof FormData) && options.body && !headers["Content-Type"]) headers["Content-Type"] = "application/json";
  const res = await fetch(API_BASE + path, {...options, headers});
  const text = await res.text(); let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = {detail:text}; }
  if (!res.ok) throw new Error(data?.detail || `Request failed (${res.status})`);
  return data;
}
function getDashboardUrl(user) { return user?.role === "admin" ? "/admin-dashboard.html" : user?.role === "operator" ? "/operator-dashboard.html" : "/customer-dashboard.html"; }
function renderAuthNav() {
  const btn = document.getElementById("nav-auth-btn"); if (!btn) return;
  const user = getUser(); btn.textContent = user ? `${user.full_name.split(" ")[0]} · Dashboard` : "Sign in / Create account";
  btn.onclick = () => user ? location.assign(getDashboardUrl(user)) : openAuthModal();
}
function has360Media(vehicle) {
  const vehicleId = Number(vehicle.vehicle_id);
  if ([30, 31, 32].includes(vehicleId)) return false;
  return Boolean(vehicle.supports_360) || Object.prototype.hasOwnProperty.call(VEHICLE_CUBE_MAPS, vehicleId);
}
function openAuthModal(mode="login") {
  let modal = document.getElementById("gosphere-auth-modal");
  if (!modal) { modal=document.createElement("div"); modal.id="gosphere-auth-modal"; modal.className="modal-backdrop"; document.body.append(modal); }
  modal.innerHTML=`<div class="modal-card" style="max-width:440px"><div style="display:flex;justify-content:space-between"><h2>${mode === "login" ? "Welcome to GoSphere" : "Create your GoSphere account"}</h2><button class="btn btn-outline btn-sm" id="auth-close">Close</button></div><form id="auth-form" style="display:grid;gap:12px">${mode === "register" ? '<label>Full name<input class="input" name="full_name" required minlength="2"></label><label>Account type<select class="select" name="role"><option value="customer">Customer</option><option value="operator">Coach operator</option></select></label>' : ''}<label>Email<input class="input" type="email" name="email" required value="${mode === 'login' ? 'arun@gosphere.in' : ''}"></label><label>Password<input class="input" type="password" name="password" minlength="8" required value="${mode === 'login' ? 'Pass@123' : ''}"></label><div id="auth-error" style="color:var(--danger)"></div><button class="btn btn-primary">${mode === "login" ? "Sign in" : "Create account"}</button></form><p style="font-size:12px">${mode === "login" ? 'Demo accounts use Pass@123. <button id="auth-switch" class="text-link">Create an account</button>' : '<button id="auth-switch" class="text-link">Already registered? Sign in</button>'}</p></div>`;
  modal.classList.add("open"); modal.querySelector("#auth-close").onclick=()=>modal.classList.remove("open"); modal.querySelector("#auth-switch").onclick=(e)=>{e.preventDefault();openAuthModal(mode === "login" ? "register" : "login");};
  modal.querySelector("#auth-form").onsubmit=async e=>{e.preventDefault();const form=Object.fromEntries(new FormData(e.target));try{const res=await apiFetch(`/api/auth/${mode}`,{method:"POST",body:JSON.stringify(form)});setAuth(res.access_token,res.user);location.reload();}catch(err){modal.querySelector("#auth-error").textContent=err.message;}};
}
async function toggleWishlist(id,button) {
  if(!getToken()) return openAuthModal();
  try { const r=await apiFetch('/api/wishlists/toggle',{method:'POST',body:JSON.stringify({vehicle_id:Number(id)})}); button.textContent=r.wishlisted?'?':'?';button.setAttribute('aria-pressed',String(r.wishlisted)); }
  catch(e){alert(e.message);}
}
function vehicleCardHTML(v) {
  const rate=Number(v.daily_rate||0),kind=v.category==='tourist_bus'?'Operator Coach':(v.tier||'Standard');
  const availability=v.availability===true?'Available for selected dates':v.availability===false?'Unavailable for selected dates':'Select dates to check availability';
  return `<article class="card vehicle-card"><div class="vehicle-img-pad"><img src="${v.image_url||FALLBACK_IMG}" alt="${v.brand} ${v.model_name}" onerror="this.onerror=null;this.src='${FALLBACK_IMG}'"><div class="vehicle-badges"><span class="badge ${v.tier==='luxury'?'badge-luxury':'badge-standard'}">${kind}</span></div><button class="wishlist-heart" aria-label="Save ${v.brand} ${v.model_name}" onclick="toggleWishlist(${v.vehicle_id},this)">&#9825;</button></div><div class="vehicle-body"><div><small>${(v.category||'').replaceAll('_',' ')} &middot; ${v.home_city||''}</small><h3>${v.brand} ${v.model_name}</h3></div><div class="vehicle-specs"><span>${v.seats} seats</span><span>${v.fuel_type}</span><span>${v.transmission}</span><span>${v.free_km_per_day||250} free km/day</span></div><div class="vehicle-tariffs" style="display:grid;grid-template-columns:repeat(3,1fr);gap:5px;font-size:11px;color:var(--text-muted)"><span>Daily<br><b>${formatINR(rate)}</b>/day</span><span>Weekly &middot; 10% off<br><b>${formatINR(rate*.9)}</b>/day</span><span>14+ days &middot; 18% off<br><b>${formatINR(rate*.82)}</b>/day</span></div><div class="vehicle-footer"><span class="badge ${v.availability===false?'badge-danger':'badge-pine'} availability-pill">${availability}</span></div><div class="vehicle-footer"><div style="display:flex;gap:8px">${has360Media(v)?`<a class="btn btn-outline btn-sm" href="/vehicle-detail.html?id=${v.vehicle_id}#360">360&#176; View</a>`:''}<a href="/vehicle-detail.html?id=${v.vehicle_id}" class="btn btn-primary btn-sm">Reserve Now</a></div></div></div></article>`;
}
renderAuthNav();

function initHomeHeroCarousel() {
  const frame = document.querySelector(".home-hero-image");
  const image = frame?.querySelector("img");
  if (!frame || !image) return;

  const imageCount = 36;
  const imageInterval = 3500;
  let currentIndex = 0;
  let requestId = 0;

  const createButton = (text, label) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = text;
    button.setAttribute("aria-label", label);
    return button;
  };

  const controls = document.createElement("div");
  controls.className = "home-hero-controls";
  controls.setAttribute("aria-label", "Vehicle photo carousel controls");
  const previousButton = createButton("‹", "Show previous vehicle photo");
  const nextButton = createButton("›", "Show next vehicle photo");
  controls.append(previousButton, nextButton);
  frame.append(controls);

  const showImage = (index) => {
    currentIndex = (index + imageCount) % imageCount;
    const vehicleId = currentIndex + 1;
    const source = `/assets/vehicles/catalog/vehicle-${String(vehicleId).padStart(3, "0")}.webp`;
    const currentRequestId = ++requestId;
    const preloadedImage = new Image();

    preloadedImage.onload = () => {
      if (currentRequestId !== requestId) return;
      frame.classList.add("is-transitioning");
      window.setTimeout(() => {
        if (currentRequestId !== requestId) return;
        image.src = source;
        image.alt = `GoSphere fleet vehicle ${vehicleId} of ${imageCount}`;
        frame.classList.remove("is-transitioning");
      }, 150);
    };
    preloadedImage.onerror = () => {
      if (currentRequestId === requestId) {
        console.error(`Unable to load homepage vehicle photo: ${source}`);
      }
    };
    preloadedImage.src = source;
  };

  previousButton.addEventListener("click", () => showImage(currentIndex - 1));
  nextButton.addEventListener("click", () => showImage(currentIndex + 1));

  image.src = "/assets/vehicles/catalog/vehicle-001.webp";
  image.alt = `GoSphere fleet vehicle 1 of ${imageCount}`;
  window.setInterval(() => {
    if (document.visibilityState === "visible") showImage(currentIndex + 1);
  }, imageInterval);
}

initHomeHeroCarousel();
