(() => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const menu = document.querySelector("[data-menu]");
  const nav = document.getElementById("primary-navigation");
  const mobile = matchMedia("(max-width: 760px)");

  function updateMenu(open) {
    nav.hidden = mobile.matches && !open;
    document.body.classList.toggle("mobile-nav-running",mobile.matches && open);
    menu.hidden = !mobile.matches;
    menu.setAttribute("aria-expanded", String(mobile.matches && open));
    menu.querySelector("span").textContent = open ? "−" : "+";
  }
  updateMenu(false);
  menu.addEventListener("click", () => updateMenu(nav.hidden));
  mobile.addEventListener("change", () => updateMenu(false));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
      updateMenu(false);
      menu.focus();
    }
  });

  let scrollFrame;
  function updateProgress() {
    const distance = document.documentElement.scrollHeight - innerHeight;
    const progress = distance > 0 ? Math.min(1, Math.max(0, scrollY / distance)) : 0;
    document.documentElement.style.setProperty("--progress", progress);
    scrollFrame = null;
  }
  function requestProgress() {
    if (scrollFrame == null) scrollFrame = requestAnimationFrame(updateProgress);
  }
  updateProgress();
  addEventListener("scroll", requestProgress, { passive: true });
  addEventListener("resize", requestProgress);
  if ("ResizeObserver" in window) new ResizeObserver(requestProgress).observe(document.body);

  if ("IntersectionObserver" in window && !reduced.matches) {
    const observer = new IntersectionObserver((entries) => {
      entries.filter(entry => entry.isIntersecting).forEach(({ target }) => {
        target.classList.add("in-view");
        observer.unobserve(target);
      });
    }, { rootMargin: "0px 0px -9% 0px" });
    document.querySelectorAll("[data-reveal]").forEach(element => observer.observe(element));
  }

  function press(buttons, index) {
    buttons.forEach((button, i) => {
      button.setAttribute("aria-pressed", String(i === index));
    });
  }

  function arrowNavigation(buttons, activate) {
    buttons.forEach((button, index) => button.addEventListener("keydown", event => {
      const offset = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
      if (!offset) return;
      event.preventDefault();
      const next = (index + offset + buttons.length) % buttons.length;
      buttons[next].focus();
      activate(next);
    }));
  }

  document.querySelectorAll("[data-tabs]").forEach(group => {
    const buttons = [...group.querySelectorAll("button")];
    const panels = buttons.map(button => document.getElementById(button.getAttribute("aria-controls")));
    function select(index, animate = true) {
      press(buttons, index);
      panels.forEach((panel, i) => { panel.hidden = i !== index; });
      if (animate && !reduced.matches) {
        panels[index].animate([{ opacity: .45, translate: "0 5px" }, { opacity: 1 }], { duration: 250 });
      }
    }
    select(0, false);
    group.hidden = false;
    buttons.forEach((button, i) => button.addEventListener("click", () => select(i)));
    arrowNavigation(buttons, select);
  });

  document.querySelectorAll("[data-copy]").forEach(button => {
    button.addEventListener("click", async () => {
      const text = button.dataset.copy;
      const original = button.textContent;
      try {
        await navigator.clipboard.writeText(text);
      } catch {
        const area = document.createElement("textarea");
        area.value = text;
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.append(area);
        area.select();
        try { document.execCommand("copy"); } catch {}
        area.remove();
      }
      button.textContent = "已复制，去微信搜索";
      setTimeout(() => { button.textContent = original; }, 2200);
    });
  });

  const gallery = [...document.querySelectorAll("[data-gallery]")];
  if (gallery.length && "HTMLDialogElement" in window) {
    const dialog = document.createElement("dialog");
    dialog.className = "viewer";
    dialog.setAttribute("aria-label", "赛场和战队照片");
    dialog.innerHTML = '<figure><img alt=""><figcaption aria-live="polite"></figcaption></figure><div class="actions"><button type="button" class="button" data-previous>上一张</button><button type="button" class="button" data-next>下一张</button><button type="button" class="button button--primary" autofocus>关闭</button></div>';
    document.body.append(dialog);
    let active = 0;
    let opener;
    let touchStart;
    function show(index) {
      const step = index >= active ? 1 : -1;
      do { active = (index + gallery.length) % gallery.length; index += step; }
      while (gallery[active].closest(".photo-entry")?.hidden);
      const link = gallery[active];
      const image = dialog.querySelector("img");
      image.src = link.href;
      image.alt = link.querySelector("img").alt;
      dialog.querySelector("figcaption").textContent = link.dataset.caption || image.alt;
    }
    gallery.forEach((link, i) => link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      show(i);
      dialog.showModal();
      if (!reduced.matches) {
        const thumb = link.querySelector("img").getBoundingClientRect();
        const full = dialog.querySelector("img");
        const target = full.getBoundingClientRect();
        const shift = "translate(" + (thumb.left+thumb.width/2-target.left-target.width/2) + "px," +
          (thumb.top+thumb.height/2-target.top-target.height/2) + "px)";
        full.animate([{transform:shift+" scale("+Math.max(.16,Math.min(thumb.width/target.width,thumb.height/target.height))+")",opacity:.45},
          {transform:"none",opacity:1}],{duration:425,easing:"cubic-bezier(.26,.73,.24,1)"});
      }
    }));
    dialog.querySelector("[data-previous]").addEventListener("click", () => show(active - 1));
    dialog.querySelector("[data-next]").addEventListener("click", () => show(active + 1));
    dialog.querySelector("[autofocus]").addEventListener("click", () => dialog.close());
    dialog.addEventListener("keydown", event => {
      if (event.key === "ArrowLeft") show(active - 1);
      if (event.key === "ArrowRight") show(active + 1);
    });
    dialog.addEventListener("click", event => { if (event.target === dialog) dialog.close(); });
    dialog.addEventListener("close", () => opener?.focus({preventScroll:true}));
    dialog.addEventListener("touchstart", event => { touchStart = event.touches.length === 1 ? event.touches[0] : null; }, {passive:true});
    dialog.addEventListener("touchend", event => {
      if (!touchStart) return;
      const dx = event.changedTouches[0].clientX - touchStart.clientX;
      const dy = event.changedTouches[0].clientY - touchStart.clientY;
      touchStart = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > 1.6*Math.abs(dy)) show(active + (dx < 0 ? 1 : -1));
    }, {passive:true});
  }

  const gait = document.querySelector("[data-control]");
  if (gait) {
    const range = gait.querySelector("input");
    const canvas = gait.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    function draw() {
      const frequency = Number(range.value);
      gait.style.setProperty("--pace", 1 / frequency + "s");
      gait.querySelector("output").textContent = frequency.toFixed(1) + " Hz";
      if (!ctx) return;
      const { width, height } = canvas;
      ctx.clearRect(0, 0, width, height);
      ctx.strokeStyle = "#ffffff28";
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (let x = 20; x < width; x += 40) {
        ctx.moveTo(x, 14);
        ctx.lineTo(x, height - 14);
      }
      for (let y = 20; y < height; y += 40) {
        ctx.moveTo(14, y);
        ctx.lineTo(width - 14, y);
      }
      ctx.stroke();
      for (const [lag, color] of [[0, "#ebff78"], [.45, "#de81db"]]) {
        ctx.strokeStyle = color;
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        for (let x = 14; x < width - 14; ++x) {
          const y = height / 2 - Math.sin((x / width * frequency * 2 - lag) * Math.PI * 2) * 50;
          if (x === 14) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    }
    range.addEventListener("input", draw);
    draw();
  }
})();
