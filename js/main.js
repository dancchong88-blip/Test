/* Pedro's Tire Shop — bilingual toggle + scroll reveals
   Every piece of visible copy lives in the two dictionaries below.
   Elements opt in with data-i18n="key". Choice persists in localStorage. */

(function () {
  "use strict";

  var I18N = {
    en: {
      "topbar.note": "Open 7 days a week · Se habla español",
      "nav.services": "Services",
      "nav.drivers": "Who we serve",
      "nav.story": "Our story",
      "nav.reviews": "Reviews",
      "nav.visit": "Visit us",
      "nav.call": "Call now",

      "hero.family": "Family-owned since 2006",
      "hero.hood": "Near Northside · Houston, TX",
      "hero.line1": "New &amp; used tires.",
      "hero.line2": "In fast. Out fast.",
      "hero.line3": "Done right, every time.",
      "hero.sub":
        "Pedro's Tire Shop has kept Houston rolling from the same corner of N&nbsp;Main&nbsp;St for almost twenty years — honest prices, straight answers and a crew that shows you the work while they do it.",
      "hero.ctaCall": "Call (832) 876-3728",
      "hero.ctaMap": "Get directions",
      "hero.rating": "4.8 out of 5 · 500+ reviews on Google &amp; Birdeye",
      "hero.signOpen": "OPEN · 7 DAYS",

      "trust.1t": "Since 2006",
      "trust.1s": "Same family, same corner of N Main St",
      "trust.2t": "4.8-star rated",
      "trust.2s": "500+ reviews across Google, Yelp &amp; Birdeye",
      "trust.3t": "Open 7 days",
      "trust.3s": "Weekends too — because flats don't wait",
      "trust.4t": "Fully bilingual",
      "trust.4s": "English and Spanish, in the shop and on the phone",

      "services.eyebrow": "The service board",
      "services.title": "Everything your wheels need, under one roof",
      "services.lede":
        "From a five-minute plug to a full set of name-brand tires — most jobs are done while you wait, and many in under twenty minutes.",

      "svc.new.t": "New name-brand tires",
      "svc.new.d": "Major brands in stock for cars, trucks and SUVs, mounted and balanced the same visit.",
      "svc.used.t": "Quality used tires",
      "svc.used.d": "Inspected, safe used tires with plenty of tread — the budget-friendly way to get rolling again.",
      "svc.flat.t": "Flat &amp; puncture repair",
      "svc.flat.d": "Nails, screws, slow leaks. Fast, proper repairs so one bad morning doesn't cost you a tire.",
      "svc.balance.t": "Mounting &amp; balancing",
      "svc.balance.d": "Precision computer balancing to kill vibration and make every set of tires last longer.",
      "svc.align.t": "Rotation &amp; alignment",
      "svc.align.d": "Regular rotations and alignment checks that keep wear even and steering straight.",
      "svc.brakes.t": "Brake service",
      "svc.brakes.d": "Pads, rotors and inspections — we show you the parts and explain the why before any work.",
      "svc.oil.t": "Oil changes",
      "svc.oil.d": "Quick, clean oil changes while you're here for tires — one stop instead of two.",
      "svc.mobile.flag": "We come to you",
      "svc.mobile.t": "Mobile tire service",
      "svc.mobile.d": "Stuck at home, at work or on the roadside? If you can't get to the shop, our truck brings the shop to you.",
      "svc.mobile.cta": "Call for mobile service",

      "drivers.eyebrow": "Who rolls through",
      "drivers.title": "Built for every driver on N Main",
      "drivers.lede":
        "Nearly twenty years on one of Houston's busiest corridors means we've seen — and serviced — a little bit of everything.",

      "drv.daily.t": "Daily drivers &amp; commuters",
      "drv.daily.d": "Sedans, compacts and hybrids. Honest advice on new vs. used so you only pay for what your car actually needs.",
      "drv.truck.t": "Trucks &amp; SUVs",
      "drv.truck.d": "Highway, all-terrain and heavier load ranges for Texas-sized vehicles — mounted, balanced and torqued right.",
      "drv.work.t": "Work trucks &amp; vans",
      "drv.work.d": "Contractors and small businesses can't afford downtime. Fast turnarounds and early Saturday hours keep you on the job.",
      "drv.gig.t": "Rideshare &amp; delivery drivers",
      "drv.gig.d": "Your car is your paycheck. In-and-out service, seven days a week, so a flat never eats a full day of fares.",

      "story.eyebrow": "Our story",
      "story.title": "Fifteen years learning the trade. Twenty years perfecting it.",
      "story.p1":
        "Before he ever hung his own sign, Pedro spent more than fifteen years working the bays at Firestone and Pep Boys — learning tires, brakes and, above all, how customers deserve to be treated.",
      "story.p2":
        "In 2006 he opened Pedro's Tire Shop at 1802 N Main St, in Houston's Near Northside. It's been family-owned and family-run ever since: the same corner, the same standards, and a crew — ask for Victor — that neighbors mention by name in their reviews.",
      "story.p3":
        "No franchise playbook, no upsells. Just the shop your neighbors already trust, in whichever language you prefer.",
      "story.ticketHead": "SHOP TICKET · EST. 2006",
      "story.f1t": "Founded",
      "story.f1d": "2006 · family-owned",
      "story.f2t": "Experience",
      "story.f2d": "15+ yrs at Firestone &amp; Pep Boys",
      "story.f3t": "Neighborhood",
      "story.f3d": "Near Northside, Houston",
      "story.f4t": "Languages",
      "story.f4d": "English · Español",
      "story.f5t": "Rating",
      "story.f5d": "4.8 ★ · 500+ reviews",

      "reviews.eyebrow": "Word on the street",
      "reviews.title": "What Houston says about Pedro's",
      "reviews.lede":
        "A 4.8-star average across more than 500 public reviews. Here's the kind of thing drivers keep writing.",
      "rev.1q":
        "“Victor with a V was amazing and professional. Made our trip here seamless and inviting. Will come back because of him!”",
      "rev.1a": "Google review",
      "rev.2q":
        "“Crazy fast and precise — they replaced my studs in less than twenty minutes and showed me the work as they went.”",
      "rev.2a": "Google review",
      "rev.3q":
        "“Better prices than the big franchise shops and no hidden fees. This is the neighborhood spot for a reason.”",
      "rev.3a": "Google review",
      "reviews.note": "Quotes drawn from public customer reviews on Google, Yelp and Birdeye.",

      "visit.eyebrow": "Find the shop",
      "visit.title": "On N Main, just north of Downtown",
      "visit.hoursHead": "HOURS · HORARIO",
      "visit.monfri": "Mon–Fri",
      "visit.sat": "Saturday",
      "visit.sun": "Sunday",
      "visit.cta": "Open in Google Maps",

      "cta.title": "Flat tire? Worn tread? Weird vibration?",
      "cta.sub": "Call ahead or just pull in — most jobs are done while you wait.",
      "cta.btn": "Call (832) 876-3728",

      "footer.tag": "Family-owned in Houston's Near Northside since 2006.",
      "footer.visit": "Visit",
      "footer.hours": "Hours",
      "footer.hoursBody": "Mon–Fri 8:30–6 · Sat 7:30–6 · Sun 11–6",
      "footer.fine": "Independent, family-owned business. Not affiliated with any national franchise."
    },

    es: {
      "topbar.note": "Abierto los 7 días de la semana · We speak English",
      "nav.services": "Servicios",
      "nav.drivers": "A quién servimos",
      "nav.story": "Nuestra historia",
      "nav.reviews": "Reseñas",
      "nav.visit": "Visítanos",
      "nav.call": "Llámanos",

      "hero.family": "Negocio familiar desde 2006",
      "hero.hood": "Near Northside · Houston, TX",
      "hero.line1": "Llantas nuevas y usadas.",
      "hero.line2": "Entra y sale rápido.",
      "hero.line3": "Bien hecho, siempre.",
      "hero.sub":
        "Pedro's Tire Shop mantiene a Houston rodando desde la misma esquina de N&nbsp;Main&nbsp;St por casi veinte años — precios honestos, respuestas claras y un equipo que te muestra el trabajo mientras lo hace.",
      "hero.ctaCall": "Llama al (832) 876-3728",
      "hero.ctaMap": "Cómo llegar",
      "hero.rating": "4.8 de 5 · más de 500 reseñas en Google y Birdeye",
      "hero.signOpen": "ABIERTO · 7 DÍAS",

      "trust.1t": "Desde 2006",
      "trust.1s": "La misma familia, la misma esquina de N Main St",
      "trust.2t": "4.8 estrellas",
      "trust.2s": "Más de 500 reseñas en Google, Yelp y Birdeye",
      "trust.3t": "Abierto 7 días",
      "trust.3s": "Fines de semana también — las ponchaduras no esperan",
      "trust.4t": "Totalmente bilingüe",
      "trust.4s": "Español e inglés, en el taller y por teléfono",

      "services.eyebrow": "La tabla de servicios",
      "services.title": "Todo lo que tus llantas necesitan, en un solo lugar",
      "services.lede":
        "Desde un parche de cinco minutos hasta un juego completo de llantas de marca — la mayoría de los trabajos se hacen mientras esperas, muchos en menos de veinte minutos.",

      "svc.new.t": "Llantas nuevas de marca",
      "svc.new.d": "Marcas reconocidas en existencia para autos, trocas y SUVs, montadas y balanceadas en la misma visita.",
      "svc.used.t": "Llantas usadas de calidad",
      "svc.used.d": "Llantas usadas inspeccionadas y seguras, con buen dibujo — la opción económica para volver al camino.",
      "svc.flat.t": "Reparación de ponchaduras",
      "svc.flat.d": "Clavos, tornillos, fugas lentas. Reparaciones rápidas y bien hechas para que una mala mañana no te cueste una llanta.",
      "svc.balance.t": "Montaje y balanceo",
      "svc.balance.d": "Balanceo computarizado de precisión para eliminar vibraciones y alargar la vida de tus llantas.",
      "svc.align.t": "Rotación y alineación",
      "svc.align.d": "Rotaciones y revisiones de alineación que mantienen el desgaste parejo y la dirección derecha.",
      "svc.brakes.t": "Servicio de frenos",
      "svc.brakes.d": "Balatas, discos e inspecciones — te mostramos las piezas y te explicamos el porqué antes de trabajar.",
      "svc.oil.t": "Cambios de aceite",
      "svc.oil.d": "Cambios de aceite rápidos y limpios mientras estás aquí por llantas — un solo viaje en lugar de dos.",
      "svc.mobile.flag": "Vamos a donde estés",
      "svc.mobile.t": "Servicio móvil de llantas",
      "svc.mobile.d": "¿Varado en casa, en el trabajo o en la carretera? Si no puedes llegar al taller, nuestra troca te lleva el taller a ti.",
      "svc.mobile.cta": "Llama para servicio móvil",

      "drivers.eyebrow": "Quién pasa por aquí",
      "drivers.title": "Para cada conductor de N Main",
      "drivers.lede":
        "Casi veinte años en uno de los corredores más transitados de Houston significa que hemos visto — y atendido — de todo un poco.",

      "drv.daily.t": "Conductores diarios",
      "drv.daily.d": "Sedanes, compactos e híbridos. Consejo honesto entre nueva y usada para que solo pagues lo que tu carro realmente necesita.",
      "drv.truck.t": "Trocas y SUVs",
      "drv.truck.d": "Llantas de carretera, todo terreno y de mayor carga para vehículos tamaño Texas — montadas, balanceadas y apretadas como debe ser.",
      "drv.work.t": "Trocas y vans de trabajo",
      "drv.work.d": "Los contratistas y negocios no pueden darse el lujo de parar. Servicio rápido y sábados desde temprano para que sigas trabajando.",
      "drv.gig.t": "Conductores de Uber y repartidores",
      "drv.gig.d": "Tu carro es tu sueldo. Servicio de entrada por salida, los 7 días, para que una ponchadura no te coma un día de trabajo.",

      "story.eyebrow": "Nuestra historia",
      "story.title": "Quince años aprendiendo el oficio. Veinte perfeccionándolo.",
      "story.p1":
        "Antes de colgar su propio letrero, Pedro pasó más de quince años trabajando en Firestone y Pep Boys — aprendiendo de llantas, de frenos y, sobre todo, de cómo se merece ser tratado un cliente.",
      "story.p2":
        "En 2006 abrió Pedro's Tire Shop en el 1802 de N Main St, en el Near Northside de Houston. Desde entonces es un negocio familiar: la misma esquina, los mismos estándares y un equipo — pregunta por Victor — que los vecinos mencionan por nombre en sus reseñas.",
      "story.p3":
        "Sin manual de franquicia, sin ventas forzadas. Solo el taller en el que tus vecinos ya confían, en el idioma que prefieras.",
      "story.ticketHead": "NOTA DEL TALLER · DESDE 2006",
      "story.f1t": "Fundado",
      "story.f1d": "2006 · negocio familiar",
      "story.f2t": "Experiencia",
      "story.f2d": "15+ años en Firestone y Pep Boys",
      "story.f3t": "Colonia",
      "story.f3d": "Near Northside, Houston",
      "story.f4t": "Idiomas",
      "story.f4d": "Español · English",
      "story.f5t": "Calificación",
      "story.f5d": "4.8 ★ · 500+ reseñas",

      "reviews.eyebrow": "Lo que se dice en la calle",
      "reviews.title": "Lo que Houston dice de Pedro's",
      "reviews.lede":
        "Un promedio de 4.8 estrellas en más de 500 reseñas públicas. Esto es lo que los clientes escriben una y otra vez.",
      "rev.1q":
        "“Victor fue increíble y muy profesional. Hizo que nuestra visita fuera fácil y agradable. ¡Volveremos por él!”",
      "rev.1a": "Reseña de Google (traducida)",
      "rev.2q":
        "“Rapidísimos y precisos — me cambiaron los birlos en menos de veinte minutos y me fueron mostrando el trabajo.”",
      "rev.2a": "Reseña de Google (traducida)",
      "rev.3q":
        "“Mejores precios que las franquicias grandes y sin cobros escondidos. Por algo es el taller del barrio.”",
      "rev.3a": "Reseña de Google (traducida)",
      "reviews.note": "Citas tomadas de reseñas públicas de clientes en Google, Yelp y Birdeye.",

      "visit.eyebrow": "Encuentra el taller",
      "visit.title": "En N Main, al norte del centro",
      "visit.hoursHead": "HORARIO · HOURS",
      "visit.monfri": "Lun–Vie",
      "visit.sat": "Sábado",
      "visit.sun": "Domingo",
      "visit.cta": "Abrir en Google Maps",

      "cta.title": "¿Ponchadura? ¿Llanta lisa? ¿Vibración rara?",
      "cta.sub": "Llama antes o simplemente llega — la mayoría de los trabajos se hacen mientras esperas.",
      "cta.btn": "Llama al (832) 876-3728",

      "footer.tag": "Negocio familiar en el Near Northside de Houston desde 2006.",
      "footer.visit": "Visítanos",
      "footer.hours": "Horario",
      "footer.hoursBody": "Lun–Vie 8:30–6 · Sáb 7:30–6 · Dom 11–6",
      "footer.fine": "Negocio independiente y familiar. Sin afiliación con ninguna franquicia nacional."
    }
  };

  var TITLES = {
    en: "Pedro's Tire Shop — New & Used Tires | Llantas Nuevas y Usadas | Houston, TX",
    es: "Pedro's Tire Shop — Llantas Nuevas y Usadas | New & Used Tires | Houston, TX"
  };

  var toggle = document.getElementById("langToggle");
  var STORAGE_KEY = "ptshop-lang";

  function applyLang(lang) {
    var dict = I18N[lang] || I18N.en;
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (dict[key] !== undefined) el.innerHTML = dict[key];
    });
    document.documentElement.lang = lang;
    document.title = TITLES[lang];
    toggle.classList.toggle("is-es", lang === "es");
    toggle.setAttribute(
      "aria-label",
      lang === "es" ? "Switch site to English" : "Cambiar el sitio a español"
    );
    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch (e) {
      /* private mode — the toggle still works for this visit */
    }
  }

  toggle.addEventListener("click", function () {
    applyLang(document.documentElement.lang === "es" ? "en" : "es");
  });

  var saved = null;
  try {
    saved = localStorage.getItem(STORAGE_KEY);
  } catch (e) { /* ignore */ }
  if (saved === "es" || saved === "en") {
    applyLang(saved);
  } else if ((navigator.language || "").toLowerCase().indexOf("es") === 0) {
    applyLang("es");
  }

  /* Scroll reveals — sections fade in as they enter the viewport */
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduceMotion && "IntersectionObserver" in window) {
    var targets = document.querySelectorAll(
      ".svc, .driver, .review, .trust__list li, .story__card"
    );
    targets.forEach(function (el) { el.classList.add("reveal"); });
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    targets.forEach(function (el) { io.observe(el); });
  }
})();
