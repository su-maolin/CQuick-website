(() => {
  const root = document.documentElement;
  const storageKey = "cquick-season-transition";
  let selectedCover = null;
  const page = url => new URL(url).pathname.split("/").pop() || "index.html";
  const eventPage = "competition-events.html";

  function setRoute(url) {
    root.dataset.route = ["index.html", "competition.html", "technology.html"].includes(page(url)) ? "feature" : "short";
  }

  function shareImage(image, transition) {
    if (!image?.getClientRects().length) return false;
    image.style.viewTransitionName = "season-cover";
    const restore = () => { image.style.viewTransitionName = ""; };
    transition.finished.then(restore, restore);
    return true;
  }

  function saveCover(value) {
    try {
      if (value) sessionStorage.setItem(storageKey, value);
      else sessionStorage.removeItem(storageKey);
    } catch {
      // The route motion stays available when storage is unavailable.
    }
  }

  setRoute(location.href);
  addEventListener("click", event => {
    selectedCover = null;
    if (event.button || event.metaKey || event.shiftKey || event.ctrlKey || event.altKey) return;
    const link = event.target instanceof Element && event.target.closest("a[href]");
    if (!link || !link.pathname.endsWith("/" + eventPage)) return;

    if (link.matches("[data-shared]")) selectedCover = link.querySelector("img");
    else if (link.matches("[data-route-cover]")) selectedCover = document.querySelector("#hero-photo-cup img");
    else if (link.matches("[data-story-cover]")) {
      const beat = link.closest("[data-beat]");
      const story = beat.closest("[data-story]");
      selectedCover = story.classList.contains("has-stage")
        ? story.querySelector("[data-shot].is-current img")
        : beat.querySelector("img");
      if (!selectedCover?.currentSrc.includes("/cup-")) selectedCover = null;
    }
  });

  addEventListener("pageswap", event => {
    const destination = event.activation?.entry?.url;
    const transition = event.viewTransition;
    if (!destination || !transition) return;
    setRoute(destination);
    saveCover(page(destination) === eventPage && shareImage(selectedCover, transition) ? page(location.href) : "");
    selectedCover = null;
  });

  addEventListener("pagereveal", event => {
    setRoute(location.href);
    const transition = event.viewTransition;
    if (!transition || page(location.href) !== eventPage) return;
    const source = window.navigation?.activation?.from?.url || document.referrer;
    if (!source) return;
    let sourceCover;
    try { sourceCover = sessionStorage.getItem(storageKey); } catch {}
    saveCover("");
    if (sourceCover === page(source)) shareImage(document.querySelector(".event-cover [data-shared] img"), transition);
  });
})();
