// Адрес твоего сервера FastAPI. Другой порт? Поменяй только здесь.
const API_URL = "http://127.0.0.1:8000";

// ---------- Демо-данные ----------
// Нужны, пока эндпоинт не написан. Как только сервер начнёт отвечать,
// сайт сам возьмёт настоящие данные. Когда бэкенд будет готов, DEMO можно удалить.
const DEMO = {
  services: [
    { id: 1, name: "Чистка лица", price: 1200, duration_minutes: 90, description: "Комбинированная чистка и успокаивающая маска." },
    { id: 2, name: "Пилинг", price: 900, duration_minutes: 45, description: "Мягкое обновление и выравнивание тона кожи." },
    { id: 3, name: "Массаж лица", price: 800, duration_minutes: 60, description: "Снимает напряжение и отёчность." },
  ],
  masters: [
    { id: 1, name: "Анна", specialization: "Чистки и пилинги", description: "Подбирает процедуру под тип кожи и объясняет каждый шаг. После визита расскажет, как ухаживать за кожей дома." },
    { id: 2, name: "Мария", specialization: "Массаж лица", description: "Работает мягко и без спешки. К ней приходят, чтобы снять напряжение и отдохнуть после рабочего дня." },
    { id: 3, name: "Ольга", specialization: "Уход за чувствительной кожей", description: "Начинает с короткой беседы о вашей коже и выбирает только бережные средства." },
  ],
  slots: ["10:00", "11:30", "13:00", "14:30", "16:00"],
};

// Показываем, если сервер не прислал description у мастера.
const LOREM = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.";
const PHOTOS_COUNT = 3; // сколько картинок master-N.svg лежит в папке images

const $ = (id) => document.getElementById(id);

let services = [];
let masters = [];
let currentMaster = 0;       // какой мастер сейчас открыт в галерее
let slotsRequest = 0;        // номер последнего запроса слотов
const demoParts = new Map(); // что показано из демо и почему

// ---------- Общение с сервером ----------

// status = 0 значит, что ответа нет: сервер выключен или запрос закрыл CORS.
class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function api(path, options) {
  let response;
  try {
    response = await fetch(API_URL + path, options);
  } catch {
    throw new ApiError(0, "Нет связи с сервером. Попробуйте ещё раз чуть позже.");
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(response.status, errorText(response.status, data));
  return data;
}

// raise HTTPException присылает detail строкой, а ошибка 422 от Pydantic - списком.
function errorText(status, data) {
  if (typeof data?.detail === "string") return data.detail;
  if (Array.isArray(data?.detail)) {
    return data.detail.map((e) => `${(e.loc ?? []).at(-1)}: ${e.msg}`).join("; ");
  }
  return `Ошибка сервера (${status}). Попробуйте ещё раз.`;
}

// Демо включается, только если сервера или эндпоинта ещё нет.
// Ошибки 422 и 500 не прячем: их нужно видеть и чинить.
const isNotReady = (error) => error.status === 0 || error.status === 404;

async function loadOrDemo(path, key) {
  try {
    const data = await api(path);
    if (!Array.isArray(data)) throw new ApiError(200, `${path} должен вернуть список.`);
    demoParts.delete(key);
    return data;
  } catch (error) {
    if (!isNotReady(error)) throw error;
    demoParts.set(key, error.status);
    return DEMO[key];
  } finally {
    showDemoBanner();
  }
}

function showDemoBanner() {
  const names = { services: "услуги", masters: "мастера", slots: "время" };
  const banner = $("demo-banner");
  banner.hidden = demoParts.size === 0;
  if (banner.hidden) return;
  const parts = [...demoParts.keys()].map((key) => names[key]).join(", ");
  const reason = [...demoParts.values()].includes(0)
    ? "Сервер не запущен или не настроен CORS."
    : "Этих эндпоинтов на сервере ещё нет.";
  banner.textContent = `Демо-данные: ${parts}. ${reason}`;
}

// ---------- Отрисовка ----------

// textContent, а не innerHTML: чужой текст не сможет выполниться как код.
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

const formatPrice = (price) => `${Number(price).toLocaleString("ru-RU")} грн`;

function fillSelect(select, items, placeholder, label) {
  select.replaceChildren(new Option(placeholder, ""), ...items.map((i) => new Option(label(i), i.id)));
}

function chooseAndGo(select, id) {
  showForm();
  select.value = id;
  select.dispatchEvent(new Event("change"));
  $("booking").scrollIntoView();
  select.focus({ preventScroll: true });
}

function renderServices() {
  $("services-list").replaceChildren(...services.map((service) => {
    const row = el("li", "");
    const about = el("div", "service-about");
    about.append(el("h3", "", service.name), el("p", "", service.description));
    const facts = el("div", "service-facts");
    facts.append(
      el("p", "service-time", `${service.duration_minutes} мин`),
      el("p", "service-price", formatPrice(service.price)),
    );
    const button = el("button", "button button-light", "Выбрать");
    button.type = "button";
    button.setAttribute("aria-label", `Выбрать услугу: ${service.name}`);
    button.addEventListener("click", () => chooseAndGo($("service"), service.id));
    row.append(about, facts, button);
    return row;
  }));
  fillSelect($("service"), services, "Выберите услугу", (s) => `${s.name}, ${formatPrice(s.price)}`);
}

function renderMasters() {
  $("masters-list").replaceChildren(...masters.map((master, index) => {
    const card = el("li", "master");
    const photo = el("img", "master-photo");
    // photo и description необязательны: если сервер их не прислал, будет заглушка
    photo.src = master.photo ?? `images/master-${(index % PHOTOS_COUNT) + 1}.png`;
    photo.alt = "";
    const about = el("div", "master-about");
    const button = el("button", "button", "Записаться к мастеру");
    button.type = "button";
    button.addEventListener("click", () => chooseAndGo($("master"), master.id));
    about.append(
      el("h3", "", master.name),
      el("p", "master-role", master.specialization),
      el("p", "master-text", master.description ?? LOREM),
      button,
    );
    card.append(photo, about);
    return card;
  }));
  $("gallery-controls").hidden = masters.length < 2;
  if (masters.length > 0) showMaster(0);
  fillSelect($("master"), masters, "Выберите", (m) => m.name);
}

// Остаток от деления замыкает круг: после последнего мастера снова идёт первый.
function showMaster(index) {
  currentMaster = (index + masters.length) % masters.length;
  [...$("masters-list").children].forEach((card, i) => card.classList.toggle("active", i === currentMaster));
  $("gallery-count").textContent = `${currentMaster + 1} из ${masters.length}`;
}

function renderSlots(slots) {
  $("slots").replaceChildren(...slots.map((time) => {
    const label = el("label", "slot");
    const input = el("input", "");
    input.type = "radio";
    input.name = "time";
    input.value = time;
    input.required = true;
    label.append(input, el("span", "", time.slice(0, 5)));
    return label;
  }));
}

// ---------- Свободное время ----------

async function loadSlots() {
  const request = ++slotsRequest;
  renderSlots([]);
  const [service, master, date] = [$("service").value, $("master").value, $("date").value];
  if (!service || !master || !date) {
    $("slots-message").textContent = "Сначала выберите услугу, мастера и дату.";
    return;
  }
  $("slots-message").textContent = "Ищем свободное время…";
  try {
    // service_id нужен, чтобы сервер знал длительность процедуры
    const params = new URLSearchParams({ date, master_id: master, service_id: service });
    const slots = await loadOrDemo(`/api/slots?${params}`, "slots");
    if (request !== slotsRequest) return; // пока ждали, человек выбрал другое
    renderSlots(slots);
    $("slots-message").textContent = slots.length ? "" : "На этот день всё занято. Попробуйте другую дату.";
  } catch (error) {
    if (request === slotsRequest) $("slots-message").textContent = error.message;
  }
}

// ---------- Запись ----------

function showForm() {
  $("booking-form").hidden = false;
  $("success").hidden = true;
}

function showResult(title, text) {
  $("booking-form").hidden = true;
  $("success-title").textContent = title;
  $("success-text").textContent = text;
  $("success").hidden = false;
  $("success").focus();
}

async function submitBooking(event) {
  event.preventDefault();
  $("form-message").textContent = "";

  const time = document.querySelector('input[name="time"]:checked')?.value;
  if (!time) {
    $("form-message").textContent = "Выберите время.";
    return;
  }

  const booking = {
    client_name: $("client-name").value.trim(),
    client_phone: $("client-phone").value.trim(),
    service_id: Number($("service").value),
    master_id: Number($("master").value),
    date: $("date").value,
    time,
  };
  const service = services.find((s) => s.id === booking.service_id);
  const master = masters.find((m) => m.id === booking.master_id);
  const day = new Date(`${booking.date}T00:00`).toLocaleDateString("ru-RU", { day: "numeric", month: "long" });
  const summary = `${service.name}, мастер ${master.name}, ${day} в ${time.slice(0, 5)}.`;

  $("submit").disabled = true;
  $("submit").textContent = "Записываем…";
  try {
    // На демо-данных запрос не отправляем: таких id на сервере может не быть.
    if (demoParts.size > 0) {
      showResult("Демо: запись не отправлена", `${summary} Когда сервер начнёт отдавать настоящие данные, запись уйдёт в POST /api/bookings.`);
      return;
    }
    await api("/api/bookings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(booking),
    });
    showResult("Вы записаны", summary);
  } catch (error) {
    if (error.status === 409) await loadSlots(); // время только что заняли, обновляем список
    $("form-message").textContent = error.message;
  } finally {
    $("submit").disabled = false;
    $("submit").textContent = "Записаться";
  }
}

// ---------- Запуск ----------

async function loadSection(path, key, listId, selectId, render) {
  try {
    render(await loadOrDemo(path, key));
  } catch (error) {
    $(listId).replaceChildren(el("li", "error", error.message));
    fillSelect($(selectId), [], "Не удалось загрузить", () => "");
  }
}

function start() {
  const now = new Date();
  // Не toISOString(): она даёт дату по UTC, и ночью это ещё вчера
  const pad = (n) => String(n).padStart(2, "0");
  $("date").min = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;

  for (const id of ["service", "master", "date"]) $(id).addEventListener("change", loadSlots);
  $("gallery-prev").addEventListener("click", () => showMaster(currentMaster - 1));
  $("gallery-next").addEventListener("click", () => showMaster(currentMaster + 1));
  $("booking-form").addEventListener("submit", submitBooking);
  $("book-again").addEventListener("click", () => {
    showForm();
    loadSlots();
    $("service").focus();
  });

  loadSlots();
  loadSection("/api/services", "services", "services-list", "service", (data) => { services = data; renderServices(); });
  loadSection("/api/masters", "masters", "masters-list", "master", (data) => { masters = data; renderMasters(); });
}

start();
