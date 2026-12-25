/* theclamlife.com. Small enhancements only; every page reads fine without this file. */
(function () {
  "use strict";
  var root = document.documentElement;
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- theme toggle: light or dark, remembered in this browser only */
  var themeBtn = document.getElementById("theme");
  function currentTheme() {
    var set = root.getAttribute("data-theme");
    if (set) return set;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function labelTheme() {
    var next = currentTheme() === "dark" ? "Light" : "Dark";
    themeBtn.textContent = next;
    themeBtn.setAttribute("aria-label", "Switch to the " + next.toLowerCase() + " theme");
  }
  if (themeBtn) {
    themeBtn.hidden = false;
    labelTheme();
    themeBtn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) { /* not remembered, still applied */ }
      labelTheme();
    });
  }

  /* ---- the menu: on a narrow screen it scrolls sideways, so show the current page and fade the side that hides more */
  var menu = document.querySelector(".top nav");
  if (menu) {
    var edges = function () {
      var hidden = menu.scrollWidth - menu.clientWidth;
      menu.classList.toggle("more-left", hidden > 1 && menu.scrollLeft > 1);
      menu.classList.toggle("more-right", hidden > 1 && menu.scrollLeft < hidden - 1);
    };
    var here = menu.querySelector('[aria-current="page"]');
    if (here && menu.scrollWidth > menu.clientWidth) {
      menu.scrollLeft = Math.max(0, here.offsetLeft - (menu.clientWidth - here.offsetWidth) / 2);
    }
    menu.addEventListener("scroll", edges, { passive: true });
    window.addEventListener("resize", edges);
    edges();
  }

  /* ---- the story figure on the home page: one scene per era, played once, then yours to step through */
  var story = document.querySelector(".story");
  if (story) {
    var items = Array.prototype.slice.call(story.querySelectorAll(".scenes li"));
    var order = items.map(function (li) { return li.getAttribute("data-scene"); });
    var timer = null;

    var show = function (scene) {
      story.setAttribute("data-scene", scene);
      items.forEach(function (li) {
        var on = li.getAttribute("data-scene") === scene;
        li.classList.toggle("on", on);
        var b = li.querySelector("button");
        if (b) b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    };
    var stop = function () {
      if (timer) { window.clearTimeout(timer); timer = null; }
    };

    items.forEach(function (li) {
      var label = li.querySelector(".when");
      var button = document.createElement("button");
      button.type = "button";
      button.className = "when";
      while (label.firstChild) button.appendChild(label.firstChild);
      label.parentNode.replaceChild(button, label);
      li.addEventListener("click", function () {
        stop();
        show(li.getAttribute("data-scene"));
      });
    });

    if (calm) {
      show(order[order.length - 1]);
    } else {
      var step = 0;
      var play = function () {
        show(order[step]);
        step += 1;
        if (step < order.length) timer = window.setTimeout(play, 2600);
      };
      play();
    }
  }

  /* ---- deploy stamp: the server writes /deploy.json when it switches releases */
  var deployed = document.querySelectorAll("[data-deploy]");
  var launched = document.querySelectorAll("[data-launch]");
  if ((deployed.length || launched.length) && window.fetch) {
    var fmt = function (iso) {
      var d = new Date(iso);
      if (isNaN(d.getTime())) return null;
      var day = d.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
      var time = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "UTC" });
      return day + " at " + time + " UTC";
    };
    var fill = function (nodes, iso, selector) {
      var text = iso ? fmt(iso) : null;
      if (!text) return;
      Array.prototype.forEach.call(nodes, function (node) {
        var t = node.querySelector(selector);
        if (!t) return;
        t.setAttribute("datetime", iso);
        t.textContent = text;
        node.hidden = false;
      });
    };
    window.fetch("/deploy.json", { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (info) {
        if (!info) return;
        fill(deployed, info.deployed_at, "[data-deploy-time]");
        fill(launched, info.instance_launched_at, "[data-launch-time]");
        Array.prototype.forEach.call(document.querySelectorAll("[data-deploy-sha]"), function (node) {
          if (typeof info.sha === "string" && /^[0-9a-f]{40}$/.test(info.sha)) node.textContent = info.sha.slice(0, 7);
        });
      })
      .catch(function () { /* the stamp is a nicety; the page is complete without it */ });
  }

  /* ---- the layer map on the platform page: a stack of buttons beside one open panel */
  Array.prototype.forEach.call(document.querySelectorAll(".layers"), function (map) {
    var panels = Array.prototype.slice.call(map.querySelectorAll(".layer"));
    if (panels.length < 2) return;
    var tabs = document.createElement("ul");
    tabs.className = "layer-tabs";
    tabs.setAttribute("role", "tablist");
    tabs.setAttribute("aria-label", "Layers of the platform, bottom to top");
    var holder = document.createElement("div");
    holder.className = "layer-panels";
    var buttons = [];
    var wide = window.matchMedia("(min-width: 860px)");

    var select = function (index, focus) {
      panels.forEach(function (p, i) {
        var on = i === index;
        buttons[i].setAttribute("aria-selected", on ? "true" : "false");
        buttons[i].tabIndex = on ? 0 : -1;
        p.hidden = wide.matches ? !on : false;
      });
      if (focus) buttons[index].focus();
    };

    panels.forEach(function (panel, i) {
      var title = panel.querySelector("h3");
      var kicker = panel.querySelector(".layer-kicker");
      var li = document.createElement("li");
      li.setAttribute("role", "presentation");
      var b = document.createElement("button");
      b.type = "button";
      b.id = panel.id + "-tab";
      b.setAttribute("role", "tab");
      b.setAttribute("aria-controls", panel.id);
      b.appendChild(document.createTextNode(title ? title.textContent : "Layer"));
      if (kicker) {
        var s = document.createElement("small");
        s.textContent = kicker.textContent;
        b.appendChild(s);
      }
      b.addEventListener("click", function () { select(i, false); });
      b.addEventListener("keydown", function (e) {
        /* the stack is drawn bottom to top, so "up" moves to the next layer */
        if (e.key === "ArrowUp" || e.key === "ArrowRight") { e.preventDefault(); select(Math.min(i + 1, panels.length - 1), true); }
        if (e.key === "ArrowDown" || e.key === "ArrowLeft") { e.preventDefault(); select(Math.max(i - 1, 0), true); }
      });
      li.appendChild(b);
      tabs.appendChild(li);
      buttons.push(b);
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", b.id);
      holder.appendChild(panel);
    });

    map.appendChild(tabs);
    map.appendChild(holder);
    map.classList.add("enhanced");
    var start = 0;
    if (window.location.hash) {
      panels.forEach(function (p, i) { if ("#" + p.id === window.location.hash) start = i; });
    }
    select(start, false);
    var relayout = function () {
      var open = 0;
      buttons.forEach(function (b, i) { if (b.getAttribute("aria-selected") === "true") open = i; });
      select(open, false);
    };
    if (wide.addEventListener) wide.addEventListener("change", relayout);
  });

  /* ---- print button on the resume */
  Array.prototype.forEach.call(document.querySelectorAll("[data-print]"), function (b) {
    b.hidden = false;
    b.addEventListener("click", function () { window.print(); });
  });
})();
