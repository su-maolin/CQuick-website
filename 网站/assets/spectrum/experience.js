(() => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const easing = "cubic-bezier(.26,.73,.24,1)";
  const transitions = {
    split: {ms:520, mask:"polygon(0 0, 0 0, 16% 100%, 0 100%)", shift:"-5%"},
    pulse: {ms:600, mask:"inset(48% 0 48% 0)", shift:"5%"},
    shutter: {ms:640, mask:"inset(0 48% 0 48%)", shift:"0%"}
  };
  const full = {
    split:"polygon(0 0, 100% 0, 100% 100%, 0 100%)",
    pulse:"inset(0 0 0 0)",
    shutter:"inset(0 0 0 0)"
  };
  const hero = document.querySelector("[data-hero]");
  if (hero) {
    const frames = [...hero.querySelectorAll("[data-hero-frame]")];
    const controls = frames.map(frame => hero.querySelector('button[aria-controls="' + frame.id + '"]'));
    const visual = hero.querySelector(".hero-visual");
    const [flash, echo] = hero.querySelectorAll(".hero-cut");
    const link = hero.querySelector("[data-hero-link]");
    const play = hero.querySelector("[data-play]");
    let current = 0;
    let requested = 0;
    let version = 0;
    let animation = [];
    let playing = false;
    let visible = true;
    let pointer = false;
    let elapsed = 0;
    let last = 0;
    let tickId = 0;
    let touch;

    function lightPass(kind, direction, options) {
      const vector = kind === "pulse" ? "Y" : "X";
      const move = distance => "translate" + vector + "(" + distance * direction + "%)";
      const light = flash.animate([
        {opacity:0, transform:move(-68)},
        {opacity:.72, offset:.43},
        {opacity:0, transform:move(71)}
      ], options);
      if (kind === "pulse") return [light];
      const trail = echo.animate([
        {opacity:0, transform:move(kind === "shutter" ? 60 : -79)},
        {opacity:.43, offset:.51},
        {opacity:0, transform:move(kind === "shutter" ? -76 : 66)}
      ], {...options, delay:kind === "split" ? 48 : 0});
      return [light, trail];
    }
    function cancelAnimation() {
      animation.forEach(item => item.cancel());
      animation = [];
      frames.forEach((frame, i) => {
        frame.hidden = i !== current;
        frame.classList.toggle("is-current", i === current);
      });
    }
    function sync() {
      const {title, caption, target, label} = frames[current].dataset;
      hero.querySelector("[data-hero-title]").textContent = title;
      hero.querySelector("[data-hero-caption]").textContent = caption;
      hero.querySelector("[data-photo-count]").textContent = String(current + 1).padStart(2, "0") + " / " + String(frames.length).padStart(2, "0");
      link.href = target;
      link.firstChild.nodeValue = label + " ";
      hero.dataset.scene = frames[current].dataset.motion;
      controls.forEach((button, index) => {
        button.setAttribute("aria-pressed", String(index === current));
        button.style.removeProperty("--play-progress");
      });
    }
    async function show(index) {
      requested = index;
      const change = ++version;
      elapsed = 0;
      if (index === current) {
        sync();
        return;
      }
      const next = frames[index];
      const image = next.querySelector("img");
      image.loading = "eager";
      try { await image.decode(); }
      catch {
        if (change === version) {
          hero.querySelector("[data-hero-caption]").textContent = "这张照片暂时无法加载，可选择其他照片。";
          requested = current;
        }
        return;
      }
      if (change !== version) return;
      cancelAnimation();
      const previous = frames[current];
      const kind = next.dataset.motion;
      const { ms, mask, shift } = transitions[kind];
      next.hidden = false;
      next.classList.add("is-current");
      previous.classList.remove("is-current");
      current = index;
      sync();
      if (reduced.matches) {
        previous.hidden = true;
        return;
      }
      const options = { duration:ms, easing, fill:"both" };
      const direction = index > frames.indexOf(previous) ? 1 : -1;
      animation = [
        next.animate([{clipPath:mask, opacity:.55}, {clipPath:full[kind], opacity:1}], options),
        image.animate([{transform:"scale(1.09) translateX(" + shift + ")"}, {transform:"none"}], options),
        hero.querySelector(".film-info").animate([{opacity:.55,translate:"0 5px"},{opacity:1,translate:"0 0"}], {duration:ms*.7,delay:ms*.2,easing}),
        previous.animate([{transform:"none", opacity:1}, {transform:"translateX(" + (-direction*5) + "%) scale(.99)", opacity:.38}], options),
        ...lightPass(kind, direction, options)
      ];
      animation[0].finished.then(() => {
        if (current === index && animation[0]?.playState === "finished") cancelAnimation();
      }).catch(() => {});
    }

    function playbackFrame(now) {
      tickId = 0;
      if (!playing || !visible || pointer || document.hidden || reduced.matches || document.querySelector("dialog[open]") || (hero.contains(document.activeElement) && document.activeElement !== play)) { last = 0; return; }
      if (last) elapsed += Math.min(50, now - last);
      last = now;
      controls[current].style.setProperty("--play-progress", Math.min(1, elapsed / 6000));
      if (elapsed >= 6000) show((current + 1) % frames.length);
      tickId = requestAnimationFrame(playbackFrame);
    }
    function schedule() {
      if (!tickId && playing) tickId = requestAnimationFrame(playbackFrame);
    }
    function setPlay(value) {
      playing = value && !reduced.matches;
      play.setAttribute("aria-pressed", String(playing));
      play.querySelector("span").textContent = playing ? "暂停轮播" : "播放轮播";
      play.firstChild.nodeValue = playing ? "Ⅱ " : "▷ ";
      if (!playing) {
        elapsed = last = 0;
        controls[current].style.removeProperty("--play-progress");
      }
      schedule();
    }

    hero.querySelector("[data-photo-list]").hidden = false;
    frames[0].classList.add("is-current");
    if (!reduced.matches) {
      const options = {duration:700, easing};
      hero.dataset.scene = "split";
      animation = [
        frames[0].animate([{clipPath:transitions.split.mask, opacity:.34}, {clipPath:full.split, opacity:1}], options),
        hero.querySelector(".hero-film").animate([{opacity:.22,translate:"0 10px"},{opacity:1,translate:"0 0"}],{duration:525,delay:190,easing,fill:"backwards"}),
        ...lightPass("split", 1, options)
      ];
    }
    controls.forEach((button,i) => {
      button.addEventListener("click", () => show(i));
      button.addEventListener("keydown", event => {
        if (!["ArrowLeft","ArrowRight","Home","End"].includes(event.key)) return;
        event.preventDefault();
        const next = event.key === "Home" ? 0 : event.key === "End" ? frames.length-1 :
          (i + (event.key === "ArrowLeft" ? -1 : 1) + frames.length) % frames.length;
        controls[next].focus();
        show(next);
      });
    });
    play.addEventListener("click", () => {
      setPlay(!playing);
    });
    hero.addEventListener("pointerenter", event => { pointer = event.pointerType === "mouse"; });
    hero.addEventListener("pointerleave", () => { pointer = false; schedule(); });
    hero.addEventListener("focusout", schedule);
    document.addEventListener("visibilitychange", schedule);
    document.addEventListener("close", schedule, true);
    reduced.addEventListener("change", event => { if (event.matches) { setPlay(false); cancelAnimation(); } play.hidden = event.matches; });
    play.hidden = reduced.matches;
    if ("IntersectionObserver" in window) new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; schedule(); }, {threshold:.15}).observe(hero);

    visual.addEventListener("touchstart", event => { touch = event.touches.length === 1 ? event.touches[0] : null; }, {passive:true});
    visual.addEventListener("touchend", event => {
      if (!touch) return;
      const {clientX,clientY} = event.changedTouches[0];
      const dx = clientX - touch.clientX;
      const dy = clientY - touch.clientY;
      touch = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)*1.6) show((requested + (dx < 0 ? 1 : -1) + frames.length) % frames.length);
    }, {passive:true});
    visual.addEventListener("touchcancel", () => { touch = null; });
  }

  const chapters = document.querySelector("[data-home-rail]");
  const chapterLinks = chapters ? [...chapters.querySelectorAll("a")] : [];
  const sections = chapterLinks.map(link => document.getElementById(link.hash.slice(1)));
  const stageMedia = matchMedia("(min-width: 900px) and (min-height: 620px) and (prefers-reduced-motion: no-preference)");
  const stories = [...document.querySelectorAll("[data-story]")].map(section => {
    const stage = section.querySelector(".story-stage");
    return {section, stage, active:0, animation:[],
      sweep:stage.querySelector(".story-sweep"), beats:[...section.querySelectorAll("[data-beat]")],
      shots:[...stage.querySelectorAll("[data-shot]")], links:[...stage.querySelectorAll("a")]};
  });
  function storyChange(story, index, animate) {
    story.animation.forEach(item => item.cancel());
    story.animation = [];
    const previous = story.active;
    const {shots,links} = story;
    story.active = index;
    shots.forEach((shot,i) => {
      shot.hidden = i !== index;
      shot.classList.toggle("is-current",i === index);
      if (i === index) links[i].setAttribute("aria-current","location");
      else links[i].removeAttribute("aria-current");
    });
    story.beats.forEach((beat,i) => beat.classList.toggle("is-active",i===index));
    if (!animate || previous === index) return;
    const left = index > previous;
    const old = shots[previous];
    old.hidden = false;
    const options = {duration:580,easing};
    story.animation = [
      shots[index].animate([{clipPath:left ? "inset(0 98% 0 0)" : "inset(0 0 0 98%)",opacity:.55},{clipPath:"inset(0)",opacity:1}],options),
      old.animate([{opacity:1,transform:"none"},{opacity:.4,transform:"scale(1.045)"}],options),
      story.sweep.animate([{opacity:0,transform:"translateX(-70%)"},{opacity:.65,offset:.43},{opacity:0,transform:"translateX(74%)"}],options)
    ];
    story.animation[0].finished.then(() => { if (story.active !== previous) old.hidden = true; }).catch(() => {});
  }
  let pendingFrame = 0;
  function updateStories() {
    pendingFrame = 0;
    const marker = innerHeight*.53;
    if (chapters) {
      const selected = Math.max(0,sections.reduce((match,section,i) => section.getBoundingClientRect().top <= marker ? i : match, 0));
      chapterLinks.forEach((link,i) => {
        if (i === selected) link.setAttribute("aria-current","location");
        else link.removeAttribute("aria-current");
      });
    }
    if (!stageMedia.matches) return;
    stories.forEach(story => {
      const rect = story.section.getBoundingClientRect();
      const read = Math.min(1,Math.max(0, (marker-rect.top) / rect.height));
      story.stage.style.setProperty("--story-progress",read);
      story.section.style.setProperty("--scene-energy",Math.sin(read*Math.PI));
      if (rect.bottom < -innerHeight || rect.top > innerHeight*1.25) return;
      const index = story.beats.reduce((match,beat,i) => beat.getBoundingClientRect().top <= marker ? i : match, 0);
      if (index !== story.active) storyChange(story,index,true);
      story.shots[index].style.setProperty("--camera", Math.max(0,Math.min(1,(marker-story.beats[index].getBoundingClientRect().top)/story.beats[index].clientHeight)));
    });
  }
  function scheduleScroll() { if (!pendingFrame) pendingFrame = requestAnimationFrame(updateStories); }
  function stageMode() {
    stories.forEach(story => {
      story.stage.hidden = !stageMedia.matches;
      story.section.classList.toggle("has-stage",stageMedia.matches);
      storyChange(story,0,false);
    });
    scheduleScroll();
  }
  stageMedia.addEventListener("change",stageMode);
  addEventListener("scroll",scheduleScroll,{passive:true});
  addEventListener("resize",scheduleScroll);
  stageMode();

  document.querySelectorAll("[data-open]").forEach(button => {
    const dialog = document.getElementById(button.dataset.open);
    if (!dialog?.showModal) return;
    button.hidden = false;
    button.setAttribute("aria-haspopup","dialog");
    button.setAttribute("aria-controls",dialog.id);
    button.addEventListener("click",() => {
      dialog.showModal();
      if (!reduced.matches) {
        [...dialog.querySelectorAll(".explore-grid > *, .index-grid > *, .event-facts > div, .roster-item")].forEach((entry,i) => {
          entry.animate([{opacity:.24,transform:"translateY(14px)"},{opacity:1,transform:"none"}],{duration:390,delay:40+i*48,easing,fill:"backwards"});
        });
      }
      button.setAttribute("aria-expanded","true");
    });
    dialog.addEventListener("close",() => {
      button.removeAttribute("aria-expanded");
      button.focus({preventScroll:true});
    });
    dialog.addEventListener("click",event => { if (event.target === dialog) dialog.close(); });
  });

  const roster = document.getElementById("member-roster");
  const alumniRoster = document.getElementById("alumni-roster");
  function focusMember() {
    const member = /^#member-([a-z0-9-]+)$/i.exec(location.hash);
    const alumnus = /^#(alumni-\d+)$/i.exec(location.hash);
    const dialog = member ? roster : alumnus ? alumniRoster : null;
    if (!dialog) return;
    const target = dialog.querySelector(member ? "#member-" + member[1] : "#" + alumnus[1]);
    if (!target) return;
    if (!dialog.open) dialog.showModal();
    requestAnimationFrame(() => {
      target.scrollIntoView({ block: "center" });
      setTimeout(() => {
        target.classList.add("is-flash");
        setTimeout(() => target.classList.remove("is-flash"), 2800);
      }, 160);
    });
  }
  focusMember();
  addEventListener("hashchange", focusMember);

  const moreTile = document.querySelector("[data-more-faces]");
  if (moreTile && !reduced.matches) {
    const face = moreTile.querySelector(".member-more-face");
    const urls = (moreTile.dataset.moreFaces || "").split(" ").filter(Boolean);
    const first = face?.querySelector("img");
    if (face && first && urls.length > 1 && typeof first.animate === "function") {
      let current = first;
      let currentUrl = first.getAttribute("src");
      let paused = false;
      const ways = [[0, 1], [0, -1], [1, 0], [-1, 0]];
      if ("IntersectionObserver" in window) {
        new IntersectionObserver(entries => { paused = !entries[0].isIntersecting; }, { threshold: 0.15 }).observe(moreTile);
      }
      setInterval(() => {
        if (paused || document.hidden || document.querySelector("dialog[open]")) return;
        let url;
        do { url = urls[Math.floor(Math.random() * urls.length)]; } while (url === currentUrl);
        currentUrl = url;
        const [dx, dy] = ways[Math.floor(Math.random() * ways.length)];
        const incoming = new Image();
        incoming.alt = "";
        incoming.className = "member-more-shot";
        incoming.src = url;
        incoming.style.transform = "translate(" + dx * 100 + "%," + dy * 100 + "%)";
        const swap = () => {
          face.append(incoming);
          requestAnimationFrame(() => {
            const outgoing = current;
            const move = { duration: 560, easing: "cubic-bezier(.22,.68,.27,1)", fill: "forwards" };
            const enter = incoming.animate([
              { transform: "translate(" + dx * 100 + "%," + dy * 100 + "%)" },
              { transform: "translate(0,0)" }
            ], move);
            outgoing.animate([
              { transform: "translate(0,0)" },
              { transform: "translate(" + -dx * 100 + "%," + -dy * 100 + "%)" }
            ], move);
            enter.onfinish = () => {
              incoming.style.transform = "translate(0,0)";
              outgoing.remove();
            };
            current = incoming;
          });
        };
        if (incoming.complete) swap(); else incoming.onload = swap;
      }, 2000);
    }
  }

  const filter = document.querySelector("[data-filters]");
  if (filter) {
    const buttons = [...filter.querySelectorAll("button")];
    const items = [...document.querySelectorAll("[data-category]")];
    filter.hidden = false;
    function applyFilter() {
      const hash = (() => { try { return decodeURIComponent(location.hash.slice(1)); } catch { return ""; } })();
      const found = buttons.find(button => button.dataset.filter === hash);
      const value = found?.dataset.filter || "全部";
      buttons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.filter === value)));
      const positions = reduced.matches ? null : new Map(items.filter(item => !item.hidden).map(item => [item,item.getBoundingClientRect()]));
      items.forEach(item => {
        const show = value === "全部" || item.dataset.category === value;
        if (!reduced.matches && show && item.hidden) item.animate([{opacity:.3,translate:"0 8px"},{opacity:1,translate:"0 0"}],{duration:320,easing});
        item.hidden = !show;
      });
      if (positions) items.forEach(item => {
        if (item.hidden || !positions.has(item)) return;
        const before = positions.get(item);
        const after = item.getBoundingClientRect();
        const dx = before.left-after.left;
        const dy = before.top-after.top;
        if (dx || dy) item.animate([{transform:"translate(" + dx + "px," + dy + "px)"},{transform:"none"}],{duration:400,easing});
      });
      document.querySelector("[data-filter-status]").textContent = value + " · " + items.filter(item => !item.hidden).length + " 张照片";
    }
    buttons.forEach((button,i) => {
      button.addEventListener("click",() => {
        history.replaceState(null,"",button.dataset.filter === "全部" ? "#photos" : "#" + encodeURIComponent(button.dataset.filter));
        applyFilter();
      });
      button.addEventListener("keydown",event => {
        const offset = {ArrowLeft:-1,ArrowRight:1}[event.key];
        if (!offset) return;
        event.preventDefault();
        const next = buttons[(i+offset+buttons.length)%buttons.length];
        next.focus();
        next.click();
      });
    });
    addEventListener("hashchange",applyFilter);
    applyFilter();
  }

  if ((!("onpagereveal" in window) || location.protocol === "file:") && !reduced.matches && document.referrer) {
    document.querySelector("main").animate([{opacity:.45,translate:"6px 0"},{opacity:1,translate:"0 0"}],{duration:345,easing});
  }

  const finale = document.querySelector("[data-celebration]");
  if (finale) {
    const button = finale.querySelector("[data-celebrate]");
    const canvas = finale.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    let frame = 0;
    let active = false;
    let timer;
    let start;
    let particles;
    const palette = ["#ebff78","#ffcf6d","#de81db","#8bf9f2","#f6f2e9"];
    function stop() {
      active = false;
      cancelAnimationFrame(frame);
      clearTimeout(timer);
      canvas.hidden = true;
      finale.classList.remove("is-celebrating");
      button.setAttribute("aria-pressed","false");
      button.textContent = "点亮赛场";
    }
    function animate(now) {
      const t = (now-start)/1000;
      ctx.clearRect(0,0,canvas.clientWidth,canvas.clientHeight);
      particles.forEach(particle => {
        const time = t-particle.delay;
        if (time < 0 || time > 2.4) return;
        ctx.save();
        ctx.globalAlpha = Math.min(1,(2.4-time)*1.6);
        ctx.translate(particle.x+particle.vx*time, particle.y+particle.vy*time+155*time*time);
        ctx.rotate(particle.spin*time);
        ctx.fillStyle = particle.color;
        ctx.fillRect(0,0,particle.size,particle.size*1.9);
        ctx.restore();
      });
      if (active) frame = requestAnimationFrame(animate);
    }
    button.hidden = !ctx;
    button.addEventListener("click",() => {
      if (active) { stop(); return; }
      active = true;
      canvas.hidden = false;
      finale.classList.add("is-celebrating");
      button.setAttribute("aria-pressed","true");
      button.textContent = "关闭庆祝";
      const ratio = Math.min(devicePixelRatio,2);
      const {clientWidth:w,clientHeight:h} = canvas;
      canvas.width = w*ratio;
      canvas.height = h*ratio;
      ctx.setTransform(ratio,0,0,ratio,0,0);
      particles = Array.from({length:w<650 ? 100 : 235},(_,i) => ({
        x:w*[.19,.49,.81][i%3], y:h*.82, vx:(Math.random()-.5)*w*.49, vy:-130-Math.random()*h,
        delay:(i%3)*.34+Math.random()*.34, spin:(Math.random()-.5)*12, size:2+Math.random()*4, color:palette[i%palette.length]
      }));
      start = performance.now();
      if (!reduced.matches) frame = requestAnimationFrame(animate);
      timer = setTimeout(stop,reduced.matches ? 900 : 3900);
    });
    document.addEventListener("visibilitychange",() => { if (document.hidden && active) stop(); });
    addEventListener("resize",() => { if (active) stop(); });
    addEventListener("pagehide",() => { if (active) stop(); });
    reduced.addEventListener("change",() => { if (active) stop(); });
  }
  const glowCards = [...document.querySelectorAll(".frame, .panel, .tile, .match-record, .steps li, .placeholder, .resource-list > *, .faq, .clip-card, .member-card, .work-card, .follow-card, .roster-item, .event-facts > div, .index-grid article, .explore-grid > div")];
  glowCards.forEach(card => card.classList.add("glow-target"));
  if (glowCards.length && matchMedia("(pointer: fine)").matches && !reduced.matches) {
    const radius = 170;
    let frame = 0, pointerX = -9999, pointerY = -9999;
    function glow() {
      frame = 0;
      glowCards.forEach(card => {
        const rect = card.getBoundingClientRect();
        if (rect.bottom < -radius || rect.top > innerHeight + radius || rect.right < -radius || rect.left > innerWidth + radius) {
          card.style.setProperty("--glow", "0");
          return;
        }
        const dx = Math.max(rect.left - pointerX, 0, pointerX - rect.right);
        const dy = Math.max(rect.top - pointerY, 0, pointerY - rect.bottom);
        const distance = Math.hypot(dx, dy);
        const strength = distance > radius ? 0 : 1 - distance / radius;
        card.style.setProperty("--glow", strength.toFixed(3));
        if (strength > 0) {
          card.style.setProperty("--mx", (pointerX - rect.left).toFixed(0) + "px");
          card.style.setProperty("--my", (pointerY - rect.top).toFixed(0) + "px");
        }
      });
    }
    addEventListener("pointermove", event => {
      pointerX = event.clientX; pointerY = event.clientY;
      if (!frame) frame = requestAnimationFrame(glow);
    }, { passive: true });
    addEventListener("pointerleave", () => {
      glowCards.forEach(card => card.style.setProperty("--glow", "0"));
    });
  }
})();
