(() => {
  const board = document.querySelector("[data-tactics]");
  if (!board) return;

  // Each frame lists positions for robots 1–3, opponents A–B, and the ball.
  // Positions are percentages of the illustrated pitch.
  const tactics = {
    wing: [
      ["后场控球", "1 号机器人控球，2 号机器人向边线接应，3 号机器人在中路牵制。",
        [[20,51],[40,29],[47,68],[59,49],[77,62],[24,49]]],
      ["分球到边路", "1 号把球传给边路的 2 号，3 号同时前插。",
        [[28,49],[54,22],[59,68],[53,43],[76,59],[57,24]]],
      ["倒三角回传", "2 号下底后将球回传，3 号在禁区前接应。",
        [[36,52],[80,19],[69,53],[63,40],[76,59],[71,52]]],
      ["完成射门", "3 号接球后射门，1 号留在中场保护。",
        [[48,51],[84,24],[75,50],[69,41],[81,57],[94,48]]]
    ],
    center: [
      ["拉开接球空间", "1 号持球推进，2 号回到中路接应，3 号跑向防守身后。",
        [[23,54],[44,42],[48,67],[58,49],[76,57],[27,53]]],
      ["中路短传", "1 号把球交给 2 号，自己继续向空位跑动。",
        [[39,61],[55,45],[61,66],[63,38],[77,59],[58,46]]],
      ["直传前插队友", "2 号吸引防守后送出直传，3 号向右前方接球。",
        [[48,62],[59,43],[77,52],[66,41],[81,64],[80,50]]],
      ["直面球门", "3 号调整位置后射门，队友跟进准备接应。",
        [[56,63],[68,42],[83,50],[72,43],[85,59],[94,49]]]
    ],
    press: [
      ["识别对方接球", "对方 A 控球，己方两名机器人靠近，第三名保持中路站位。",
        [[48,45],[64,29],[55,70],[69,48],[84,62],[66,47]]],
      ["封住传球路线", "1 号向持球人施压，2 号和 3 号分头封住传球方向。",
        [[61,43],[74,29],[73,62],[72,44],[85,63],[74,46]]],
      ["拦截并转入进攻", "对方尝试横传，3 号在路线中拦截，2 号同步向前。",
        [[65,43],[81,33],[78,54],[71,41],[88,63],[80,53]]],
      ["就地组织反击", "3 号把球交给前插的 2 号，1 号在后方接应。",
        [[63,46],[85,37],[81,57],[72,39],[88,64],[88,39]]]
    ]
  };

  const modes = [...board.querySelectorAll("[data-tactic]")];
  const steps = [...board.querySelectorAll("[data-tactics-frame]")];
  const markers = [...board.querySelectorAll("[data-marker]")];
  const pitch = board.querySelector(".pitch");
  const route = board.querySelector("[data-pitch-route]");
  const step = board.querySelector("[data-tactics-step]");
  const title = board.querySelector("[data-tactics-phase]");
  const description = board.querySelector("[data-tactics-description]");
  const play = board.querySelector("[data-tactics-play]");
  const playLabel = play.querySelector("[data-tactics-play-label]");
  const playIcon = play.querySelector("[aria-hidden]");
  let mode = "wing";
  let frame = 0;
  let timer = null;

  function setRoute(positions) {
    if (frame === 0) {
      route.removeAttribute("style");
      return;
    }
    const [fromX, fromY] = tactics[mode][frame - 1][2].at(-1);
    const [toX, toY] = positions.at(-1);
    const dx = (toX - fromX) * pitch.clientWidth / 100;
    const dy = (toY - fromY) * pitch.clientHeight / 100;
    route.style.left = fromX + "%";
    route.style.top = fromY + "%";
    route.style.width = Math.hypot(dx, dy) + "px";
    route.style.transform = "rotate(" + Math.atan2(dy, dx) + "rad)";
  }

  function render() {
    const [phase, text, positions] = tactics[mode][frame];
    step.textContent = String(frame + 1).padStart(2, "0") + " / " + String(steps.length).padStart(2, "0");
    title.textContent = phase;
    description.textContent = text;
    modes.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.tactic === mode)));
    steps.forEach((button, index) => button.setAttribute("aria-pressed", String(index === frame)));
    markers.forEach((marker, index) => {
      marker.style.setProperty("--x", positions[index][0] + "%");
      marker.style.setProperty("--y", positions[index][1] + "%");
    });
    setRoute(positions);
  }

  function updatePlayButton() {
    const label = timer !== null ? "暂停演示" : frame === steps.length - 1 ? "重播演示" : "播放演示";
    playLabel.textContent = label;
    playIcon.textContent = timer !== null ? "Ⅱ" : "▶";
  }

  function pause() {
    clearInterval(timer);
    timer = null;
    updatePlayButton();
  }

  function selectFrame(index) {
    pause();
    frame = index;
    render();
    updatePlayButton();
  }

  play.addEventListener("click", () => {
    if (timer !== null) {
      pause();
      return;
    }
    if (frame === steps.length - 1) {
      frame = 0;
      render();
    }
    timer = setInterval(() => {
      frame += 1;
      render();
      if (frame === steps.length - 1) pause();
    }, 1300);
    updatePlayButton();
  });
  board.querySelector("[data-tactics-reset]").addEventListener("click", () => selectFrame(0));
  modes.forEach((button) => {
    button.addEventListener("click", () => {
      if (mode === button.dataset.tactic) return;
      mode = button.dataset.tactic;
      selectFrame(0);
    });
  });
  steps.forEach((button, index) => {
    button.addEventListener("click", () => selectFrame(index));
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) pause();
  });
  if ("ResizeObserver" in window) {
    new ResizeObserver(() => setRoute(tactics[mode][frame][2])).observe(pitch);
  }
  board.querySelectorAll("[data-tactics-controls]").forEach((controls) => { controls.hidden = false; });
})();
