const USTUNLAR = ["mavzu", "bolim_nomi", "foydalanuvchi", "holat_nomi", "yaratilgan"];
const MANZIL = "/api/murojaatlar/";

const qatorlar = document.getElementById("qatorlar");
const tugmalar = {
  previous: document.getElementById("oldingi"),
  next: document.getElementById("keyingi"),
};

function matn(qiymat) {
  if (qiymat === null || qiymat === undefined || qiymat === "") return "-";
  if (qiymat === true) return "ha";
  if (qiymat === false) return "yo'q";
  if (/^\d{4}-\d{2}-\d{2}T/.test(qiymat)) return new Date(qiymat).toLocaleString("ru-RU");
  return String(qiymat);
}

function xabar(yozuv) {
  const qator = document.createElement("tr");
  const katak = document.createElement("td");
  katak.colSpan = USTUNLAR.length;
  katak.textContent = yozuv;
  qator.append(katak);
  qatorlar.replaceChildren(qator);
}

function chizish(royxat) {
  if (royxat.length === 0) return xabar("Ma'lumot topilmadi.");

  qatorlar.replaceChildren(
    ...royxat.map((element) => {
      const qator = document.createElement("tr");
      for (const ustun of USTUNLAR) {
        const katak = document.createElement("td");
        // textContent HTML kodni bajarmaydi, bu XSS dan himoya qiladi
        katak.textContent = matn(element[ustun]);
        qator.append(katak);
      }
      return qator;
    }),
  );
}

async function yuklash(manzil) {
  xabar("Yuklanmoqda...");
  try {
    const javob = await fetch(manzil, { headers: { Accept: "application/json" } });
    const data = await javob.json();
    if (!javob.ok) return xabar(data.detail || "Xatolik yuz berdi.");

    chizish(data.results);
    for (const [kalit, tugma] of Object.entries(tugmalar)) {
      tugma.hidden = !data[kalit];
      tugma.onclick = () => yuklash(data[kalit]);
    }
  } catch {
    xabar("Server bilan bog'lanib bo'lmadi.");
  }
}

document.getElementById("qidiruv").addEventListener("submit", (hodisa) => {
  hodisa.preventDefault();
  const soz = new FormData(hodisa.target).get("search").trim();
  yuklash(`${MANZIL}?search=${encodeURIComponent(soz)}`);
});

yuklash(MANZIL);
