// vegas-fenix.uc.js - Firefox for Android's button row, tab counter, tab tray and menu sheet, for desktop Firefox on the phone.
// Loaded into each browser window by the loader in /usr/lib/firefox/archpad.cfg (only if this file is in <profile>/chrome/).
(function () {
  "use strict";
  if (window.vegasFenix || !window.gBrowser) return;
  window.vegasFenix = true;
  const doc = document, win = window;
  const HTML = "http://www.w3.org/1999/xhtml";
  const chromeDir = Services.dirsvc.get("UChrm", Ci.nsIFile);
  const iconURL = n => { const f = chromeDir.clone(); f.append("icons"); f.append(n + ".svg"); return Services.io.newFileURI(f).spec; };
  const U = Math.max(1, Math.round((win.innerWidth || 540) / 540 * 100) / 100); // one Android dp in CSS px
  const h = (tag, attrs, ...kids) => {
    const e = doc.createElementNS(HTML, tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") e.className = v; else if (k.startsWith("on")) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v);
    }
    for (const k of kids.flat()) if (k != null) e.append(k.nodeType ? k : doc.createTextNode(k));
    return e;
  };
  const ic = (name, cls) => h("span", { class: "vf-ic " + (cls || ""), style: `--m:url("${iconURL(name)}")` });

  // ---------- style ----------
  const css = `
  #vf-row { display:flex; flex:none; order:5; align-items:center; margin:0 0 0 calc(4*${U}px); padding:0; }
  #vf-row button { all:unset; flex:none; width:calc(52*${U}px); display:flex; align-items:center; justify-content:center; height:calc(54*${U}px); color:#e6e1e5; }
  #vf-row button:active { background:rgba(255,255,255,.08); border-radius:calc(27*${U}px); }
  .vf-ic { display:inline-block; width:calc(24*${U}px); height:calc(24*${U}px); background:currentColor;
           -webkit-mask:var(--m) center/contain no-repeat; mask:var(--m) center/contain no-repeat; }
  #vf-count { box-sizing:border-box; min-width:calc(25*${U}px); height:calc(16*${U}px); border:calc(2*${U}px) solid currentColor; border-radius:calc(5*${U}px);
              display:flex; align-items:center; justify-content:center; font:700 calc(11*${U}px)/1 sans-serif; color:#e6e1e5; }
  #vf-tray, #vf-sheet-wrap { position:fixed; left:0; right:0; top:0; z-index:2147483000; display:none; font-family:sans-serif; color:#e6e1e5; }
  #vf-tray { background:#1d1b1f; flex-direction:column; }
  #vf-tray.on { display:flex; }
  #vf-tabtypes { flex:none; height:calc(54*${U}px); background:#252428; display:flex; }
  #vf-tabtypes > div { flex:1; display:flex; align-items:center; justify-content:center; position:relative; color:#cac4d0; }
  #vf-tabtypes > div.sel { color:#e6e1e5; }
  #vf-tabtypes > div.sel::after { content:""; position:absolute; left:calc(50% - 13*${U}px); width:calc(26*${U}px); bottom:0; height:calc(3*${U}px); border-radius:calc(2*${U}px) calc(2*${U}px) 0 0; background:#e6e1e5; }
  #vf-grid { flex:1; overflow-y:auto; display:grid; grid-template-columns:repeat(3,1fr); gap:calc(18*${U}px) calc(18*${U}px); align-content:start; padding:calc(18*${U}px) calc(19*${U}px) calc(110*${U}px); }
  .vf-card { box-sizing:border-box; border-radius:calc(12*${U}px); background:#312f33; border:calc(3*${U}px) solid transparent; overflow:hidden; height:calc(195*${U}px); display:flex; flex-direction:column; }
  .vf-card.sel { border-color:#ab8afa; }
  .vf-head { flex:none; height:calc(34*${U}px); display:flex; align-items:center; padding:0 calc(6*${U}px) 0 calc(8*${U}px); gap:calc(6*${U}px); }
  .vf-head img { width:calc(16*${U}px); height:calc(16*${U}px); border-radius:calc(3*${U}px); }
  .vf-head .t { flex:1; min-width:0; font-size:calc(13*${U}px); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
  .vf-head .x { width:calc(28*${U}px); height:calc(28*${U}px); display:flex; align-items:center; justify-content:center; }
  .vf-head .x .vf-ic { width:calc(18*${U}px); height:calc(18*${U}px); }
  .vf-thumb { flex:1; background:#fff center top/cover no-repeat; border-radius:calc(2*${U}px); margin:0 calc(2*${U}px) calc(2*${U}px); }
  .vf-thumb.blank { background:#1d1b1f; }
  #vf-tray .fab { position:absolute; right:calc(18*${U}px); bottom:calc(36*${U}px); width:calc(63*${U}px); height:calc(63*${U}px); border-radius:calc(16*${U}px); background:#5939a8; color:#f2f0f8; display:flex; align-items:center; justify-content:center; box-shadow:0 calc(3*${U}px) calc(8*${U}px) rgba(0,0,0,.4); }
  #vf-tray .minibar { position:absolute; left:calc(18*${U}px); bottom:calc(36*${U}px); height:calc(63*${U}px); border-radius:calc(30*${U}px); background:#312f33; display:flex; align-items:center; padding:0 calc(10*${U}px); gap:calc(6*${U}px); }
  #vf-tray .minibar > div { width:calc(46*${U}px); height:calc(46*${U}px); display:flex; align-items:center; justify-content:center; }
  #vf-sheet-wrap { bottom:0; background:rgba(0,0,0,.45); z-index:2147483100; }
  #vf-sheet-wrap.on { display:flex; align-items:flex-end; }
  #vf-sheet { width:100%; max-height:92%; overflow-y:auto; background:#1d1b1f; border-radius:calc(28*${U}px) calc(28*${U}px) 0 0; padding:calc(14*${U}px) calc(10*${U}px) calc(20*${U}px); box-sizing:border-box; }
  #vf-sheet .handle { width:calc(36*${U}px); height:calc(4*${U}px); border-radius:calc(2*${U}px); background:#817f84; margin:0 auto calc(14*${U}px); }
  .vf-item { display:flex; align-items:center; gap:calc(18*${U}px); height:calc(58*${U}px); padding:0 calc(26*${U}px); background:#312f33; border-radius:calc(2*${U}px); margin-bottom:calc(2*${U}px); font-size:calc(16*${U}px); }
  .vf-item.first { border-radius:calc(28*${U}px) calc(28*${U}px) calc(2*${U}px) calc(2*${U}px); }
  .vf-item.last { border-radius:calc(2*${U}px) calc(2*${U}px) calc(28*${U}px) calc(28*${U}px); }
  .vf-item.only { border-radius:calc(28*${U}px); }
  .vf-tiles { display:flex; gap:calc(2*${U}px); margin:calc(10*${U}px) 0; }
  .vf-tile { flex:1; height:calc(78*${U}px); background:#312f33; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:calc(8*${U}px); font-size:calc(13*${U}px); }
  .vf-tile:first-child { border-radius:calc(28*${U}px) calc(2*${U}px) calc(2*${U}px) calc(28*${U}px); }
  .vf-tile:last-child { border-radius:calc(2*${U}px) calc(28*${U}px) calc(28*${U}px) calc(2*${U}px); }
  #vf-ptr { position:fixed; left:calc(50% - 22*${U}px); top:calc(var(--vf-top, 72)*1px); width:calc(44*${U}px); height:calc(44*${U}px); border-radius:50%; background:#131215; color:#fff; display:none; align-items:center; justify-content:center; z-index:2147482000; box-shadow:0 2px 6px rgba(0,0,0,.5); pointer-events:none; } #vf-ptr.spin .vf-ic { animation:vfspin .8s linear infinite; } @keyframes vfspin { to { transform:rotate(360deg) } }
  .vf-gap { height:calc(10*${U}px); }
  .vf-footer { display:flex; margin-top:calc(8*${U}px); } .vf-foot { flex:1; display:flex; flex-direction:column; align-items:center; gap:calc(6*${U}px); padding:calc(10*${U}px) 0; font-size:calc(13*${U}px); } .vf-foot.off { opacity:.4; }
  #vf-toast { position:fixed; left:50%; transform:translateX(-50%); bottom:calc(150*${U}px); background:#e6e1e5; color:#1d1b1f; padding:calc(10*${U}px) calc(20*${U}px); border-radius:calc(22*${U}px); font:calc(14*${U}px) sans-serif; z-index:2147483600; display:none; }
  `;
  doc.documentElement.append(h("style", { id: "vf-style" }, css));

  // ---------- toast ----------
  const toast = h("div", { id: "vf-toast" });
  doc.documentElement.append(toast);
  let toastT;
  const say = t => { toast.textContent = t; toast.style.display = "block"; clearTimeout(toastT); toastT = setTimeout(() => (toast.style.display = "none"), 1600); };

  // ---------- helpers ----------
  const tabs = () => gBrowser.tabs.filter(t => !t.hidden && !t.closing);
  const bottomOffset = () => Math.ceil(gNavToolbox.getBoundingClientRect().height);
  const newTab = () => { try { (win.BrowserCommands?.openTab ?? win.BrowserOpenTab)(); } catch (e) { gBrowser.selectedTab = gBrowser.addTrustedTab("about:newtab"); } };
  const openURL = (u) => { gBrowser.selectedTab = gBrowser.addTrustedTab(u); };

  // ---------- snapshots ----------
  const thumbs = new WeakMap();
  async function snap(tab) {
    try {
      const b = tab.linkedBrowser, wg = b.browsingContext?.currentWindowGlobal;
      if (!wg || b.currentURI?.spec === "about:blank") return;
      const w = Math.max(1, b.clientWidth), hh = Math.max(1, b.clientHeight);
      const bmp = await wg.drawSnapshot(new DOMRect(0, 0, w, hh), 0.4, "white");
      const c = doc.createElementNS(HTML, "canvas"); c.width = bmp.width; c.height = bmp.height;
      c.getContext("2d").drawImage(bmp, 0, 0);
      thumbs.set(tab, c.toDataURL("image/jpeg", 0.7));
    } catch (e) { /* keep the previous one */ }
  }
  const snapSoon = () => setTimeout(() => snap(gBrowser.selectedTab), 900);

  // ---------- button row ----------
  const starBox = doc.getElementById("star-button-box");
  const star = h("button", { id: "vf-star", title: "Bookmark", onclick: () => { try { win.BookmarkingUI.onStarCommand({ target: starBox, preventDefault() {}, stopPropagation() {} }); } catch (e) { try { win.PlacesCommandHook.bookmarkPage(); } catch (e2) { say("Can't bookmark here"); } } } }, ic("bookmark", "star"));
  const share = h("button", { id: "vf-share", title: "Copy link", onclick: () => { Cc["@mozilla.org/widget/clipboardhelper;1"].getService(Ci.nsIClipboardHelper).copyString(gBrowser.currentURI.spec); say("Link copied"); } }, ic("share"));
  const plus = h("button", { id: "vf-new", title: "New tab", onclick: newTab }, ic("plus"));
  const count = h("span", { id: "vf-count" }, "1");
  const tabsBtn = h("button", { id: "vf-tabs", title: "Tabs", onclick: () => toggleTray() }, count);
  const menuBtn = h("button", { id: "vf-menu", title: "Menu", onclick: () => toggleSheet() }, ic("more_vert"));
  const row = h("div", { id: "vf-row" }, plus, tabsBtn, menuBtn);
  doc.getElementById("nav-bar").append(row);
  const updateCount = () => { count.textContent = String(tabs().length); };
  const updateStar = () => {
    const on = starBox && starBox.hasAttribute("starred");
    star.firstChild.style.setProperty("--m", `url("${iconURL(on ? "bookmark-fill" : "bookmark")}")`);
    star.firstChild.style.color = on ? "#ab8afa" : "";
  };
  if (starBox) new win.MutationObserver(updateStar).observe(starBox, { attributes: true, attributeFilter: ["starred"] });

  // ---------- tab tray ----------
  const tray = h("div", { id: "vf-tray" });
  doc.documentElement.append(tray);
  let view = "tabs", selMode = false; const picked = new Set(), menuOpen = { v: false };
  function setView(v) { view = v; buildTray(); }
  function buildTray() {
    tray.textContent = "";
    tray.style.bottom = "0px";
    const list = tabs();
    const types = h("div", { id: "vf-tabtypes" },
      h("div", { onclick: () => { closeTray(); win.OpenBrowserWindow({ private: true }); } }, ic("mask")),
      h("div", { class: view === "tabs" ? "sel" : "", onclick: () => view === "tabs" ? closeTray() : setView("tabs") }, h("span", { style: `box-sizing:border-box;min-width:${24 * U}px;height:${24 * U}px;border:${2 * U}px solid currentColor;border-radius:${6 * U}px;display:flex;align-items:center;justify-content:center;font:700 ${12 * U}px/1 sans-serif` }, String(list.length))),
      h("div", { class: view.startsWith("group") ? "sel" : "", onclick: () => setView(view.startsWith("group") ? "tabs" : "groups") }, ic("more_grid")),
      h("div", { class: view === "sync" ? "sel" : "", onclick: () => setView("sync") }, ic("synced")));
    const grid = h("div", { id: "vf-grid" });
    if (view === "sync") {
      grid.style.display = "block";
      grid.append(h("div", { style: `text-align:center;padding:${80 * U}px ${24 * U}px;color:#e6e1e5;font-size:${16 * U}px` },
        h("div", { style: `font-size:${20 * U}px;margin-bottom:${10 * U}px` }, "Sign in to see tabs from your other devices"),
        h("div", { style: `opacity:.7;margin-bottom:${24 * U}px` }, "Sync your tabs, bookmarks and passwords."),
        h("div", { style: `display:inline-block;background:#ab8afa;color:#1d1b1f;border-radius:${100 * U}px;padding:${12 * U}px ${28 * U}px;font-weight:600`, onclick: () => { closeTray(); openURL("about:preferences#sync"); } }, "Sign in")));
    }
    const GC = { blue: "#4f8cff", purple: "#ab8afa", cyan: "#3cc8d8", orange: "#ff9a3c", yellow: "#f2cf3a", pink: "#ff6fae", green: "#4cc774", gray: "#9a98a0", red: "#ff6b6b" };
    const moveToGroup = (t, g) => (gBrowser.moveTabToExistingGroup || gBrowser.moveTabToGroup).call(gBrowser, t, g);
    const groupTabs = (src, tgt) => {
      try { if (tgt.group) moveToGroup(src, tgt.group); else gBrowser.addTabGroup([tgt, src], { label: "Group", insertBefore: tgt }); say("Tabs grouped"); } catch (e) { dump("vegas-fenix group: " + e + "\n"); say("Couldn't group those"); }
      buildTray();
    };
    const tabCard = (t) => {
      const sel = t === gBrowser.selectedTab, th = thumbs.get(t), fav = t.getAttribute("image");
      const card = h("div", { class: "vf-card" + (sel && !selMode ? " sel" : "") + (picked.has(t) ? " sel" : "") + (t.group && view === "tabs" ? " grouped" : ""), onclick: () => { if (card._dragged) { card._dragged = false; return; } if (selMode) { picked.has(t) ? picked.delete(t) : picked.add(t); buildTray(); return; } gBrowser.selectedTab = t; closeTray(); snapSoon(); } },
        h("div", { class: "vf-head" },
          fav ? h("img", { src: fav }) : null,
          h("div", { class: "t" }, t.label || "New tab"),
          h("div", { class: "x", onclick: (ev) => { ev.stopPropagation(); closeTab(t, card); } }, ic("close"))),
        h("div", { class: "vf-thumb" + (th ? "" : " blank"), style: th ? `background-image:url(${th})` : "" }));
      card._tab = t; card.addEventListener("contextmenu", (ev) => ev.preventDefault());
      if (t.group) card.style.setProperty("--gc", GC[t.group.color] || "#ab8afa");
      // long-press, then drag onto another card to group them (like Fenix)
      let timer = null, ghost = null, sx = 0, sy = 0;
      card.addEventListener("touchstart", (e) => { const p = e.touches[0]; sx = p.clientX; sy = p.clientY; timer = setTimeout(() => { timer = null; ghost = card.cloneNode(true); ghost.style.cssText = `position:fixed;z-index:2147483300;width:${card.offsetWidth}px;opacity:.85;pointer-events:none;left:${sx - card.offsetWidth / 2}px;top:${sy - 40}px`; tray.append(ghost); card.style.opacity = ".35"; }, 450); }, { passive: true });
      card.addEventListener("touchmove", (e) => { const p = e.touches[0]; if (timer && Math.hypot(p.clientX - sx, p.clientY - sy) > 10) { clearTimeout(timer); timer = null; } if (ghost) { e.preventDefault(); ghost.style.left = p.clientX - card.offsetWidth / 2 + "px"; ghost.style.top = p.clientY - 40 + "px"; } }, { passive: false });
      const end = (e) => { clearTimeout(timer); timer = null; if (!ghost) return; const p = e.changedTouches[0]; ghost.style.display = "none"; const over = doc.elementFromPoint(p.clientX, p.clientY); const tc = over && over.closest && over.closest(".vf-card"); ghost.remove(); ghost = null; card.style.opacity = ""; card._dragged = true; if (tc && tc._tab && tc._tab !== t) groupTabs(t, tc._tab); };
      card.addEventListener("touchend", end, { passive: true }); card.addEventListener("touchcancel", end, { passive: true });
      return card;
    };
    const groups = () => gBrowser.tabGroups || [];
    if (view === "groups") {
      if (!groups().length) grid.append(h("div", { style: `grid-column:1/-1;text-align:center;padding:${70 * U}px ${24 * U}px;color:#cac4d0;font-size:${16 * U}px` }, "No tab groups yet. Press and hold a tab, then drag it onto another one to group them."));
      for (const g of groups()) {
        const first = g.tabs[0], th = first && thumbs.get(first);
        const c = h("div", { class: "vf-card", style: `border:${3 * U}px solid ${GC[g.color] || "#ab8afa"}`, onclick: () => setView("group:" + g.id) },
          h("div", { class: "vf-head" }, h("div", { class: "t" }, (g.label || "Group") + " · " + g.tabs.length)),
          h("div", { class: "vf-thumb" + (th ? "" : " blank"), style: th ? `background-image:url(${th})` : "" }));
        grid.append(c);
      }
    } else if (view.startsWith("group:")) {
      const g = groups().find((x) => x.id === view.slice(6));
      if (!g) { view = "groups"; return buildTray(); }
      grid.append(h("div", { style: `grid-column:1/-1;display:flex;align-items:center;gap:${12 * U}px;color:#e6e1e5;font-size:${18 * U}px` },
        h("div", { onclick: () => setView("groups") }, ic("back")),
        h("div", { style: "flex:1", onclick: () => { const n = win.prompt("Group name", g.label || ""); if (n != null) { g.label = n; buildTray(); } } }, (g.label || "Group") + " (" + g.tabs.length + ")"),
        h("div", { style: `font-size:${14 * U}px;color:#ab8afa`, onclick: () => { try { g.ungroupTabs(); } catch (e) {} setView("groups"); } }, "Ungroup")));
      for (const t of g.tabs) grid.append(tabCard(t));
    } else if (view === "tabs") {
      const tipKey = "vegas.fenix.tipDismissed"; let i = 0;
      for (const t of list) {
        grid.append(tabCard(t)); i++;
        if (i === 3 && list.length >= 2 && !Services.prefs.getBoolPref(tipKey, false)) {
          grid.append(h("div", { style: `grid-column:1/-1;background:#413561;border-radius:${20 * U}px;padding:${18 * U}px;display:flex;align-items:center;gap:${12 * U}px` },
            h("div", { style: "flex:1" }, h("div", { style: `font-size:${17 * U}px;font-weight:600` }, "Create a tab group"), h("div", { style: `font-size:${14 * U}px;color:#cac4d0;margin-top:${4 * U}px` }, "Press and hold a tab, then drag it onto another one to group them.")),
            h("div", { onclick: () => { Services.prefs.setBoolPref(tipKey, true); buildTray(); } }, ic("close"))));
        }
      }
      if (list.length >= 2 && list.length < 3 && !Services.prefs.getBoolPref(tipKey, false)) grid.append(h("div", { style: `grid-column:1/-1;background:#413561;border-radius:${20 * U}px;padding:${18 * U}px;display:flex;align-items:center;gap:${12 * U}px` },
        h("div", { style: "flex:1" }, h("div", { style: `font-size:${17 * U}px;font-weight:600` }, "Create a tab group"), h("div", { style: `font-size:${14 * U}px;color:#cac4d0;margin-top:${4 * U}px` }, "Press and hold a tab, then drag it onto another one to group them.")),
        h("div", { onclick: () => { Services.prefs.setBoolPref(tipKey, true); buildTray(); } }, ic("close"))));
    }
    const mini = h("div", { class: "minibar" },
      h("div", { onclick: () => { closeTray(); win.gURLBar.focus(); win.gURLBar.select(); } }, ic("search")),
      h("div", { onclick: () => { menuOpen.v = !menuOpen.v; buildTray(); } }, ic("more_vert")));
    if (selMode) { mini.textContent = ""; mini.append(h("div", { style: `padding:0 ${6 * U}px;font-size:${15 * U}px` }, picked.size + " selected"), h("div", { onclick: () => { for (const t of [...picked]) gBrowser.removeTab(t); picked.clear(); selMode = false; if (!tabs().length) newTab(); buildTray(); updateCount(); } }, ic("close")), h("div", { onclick: () => { selMode = false; picked.clear(); buildTray(); } }, ic("back"))); }
    const pmenu = h("div", { style: `position:absolute;left:${18 * U}px;bottom:${108 * U}px;background:#2b292d;border-radius:${12 * U}px;padding:${8 * U}px 0;min-width:${236 * U}px;box-shadow:0 4px 14px rgba(0,0,0,.5);z-index:5;display:${menuOpen.v && !selMode ? "block" : "none"}` });
    const mi = (icon, text, fn, red) => pmenu.append(h("div", { style: `display:flex;align-items:center;gap:${16 * U}px;padding:${14 * U}px ${16 * U}px;font-size:${16 * U}px;${red ? "color:#ff7b8a" : ""}`, onclick: () => { menuOpen.v = false; fn(); } }, ic(icon), text));
    mi("bookmark_tray", "Select tabs", () => { selMode = true; picked.clear(); buildTray(); });
    mi("more_grid", "Select all", () => { selMode = true; for (const t of tabs()) picked.add(t); buildTray(); });
    mi("history", "Recently closed tabs", () => { closeTray(); try { win.SessionStore.getClosedTabCountForWindow(win) ? win.undoCloseTab() : say("No recently closed tabs"); } catch (e) { say("Nothing to restore"); } });
    mi("settings", "Tab settings", () => { closeTray(); win.vfScreens.settings(); });
    mi("close", "Close all tabs", () => { const all = tabs(); newTab(); for (const t of all) gBrowser.removeTab(t); closeTray(); updateCount(); }, true);
    tray.append(pmenu);
    const fab = h("div", { class: "fab", onclick: () => { closeTray(); newTab(); } }, ic("plus"));
    const chip = h("div", { style: `grid-column:1/-1;display:none;justify-content:center;margin-top:${6 * U}px` }, h("div", { style: `display:flex;align-items:center;gap:${10 * U}px;background:#312f33;border-radius:100px;padding:${9 * U}px ${18 * U}px ${9 * U}px ${14 * U}px;font-size:${15 * U}px`, onclick: openTrackers }, ic("shield", "trk"), h("span", {}, "")));
    { const t = chip.querySelector(".trk"); t.style.width = 20 * U + "px"; t.style.height = 20 * U + "px"; t.style.background = "#ab8afa"; }
    grid.append(chip);
    trackerStats().then((B) => { if (!chip.isConnected) return; if (B && B.total) { chip.querySelector("span:last-child").textContent = B.total + " trackers blocked"; chip.style.display = "flex"; } });
    tray.append(types, grid, mini, fab);
  }
  function closeTab(t, card) {
    if (tabs().length <= 1) { newTab(); }
    card.remove(); gBrowser.removeTab(t); setTimeout(updateCount, 50);
  }
  async function openTray() {
    await snap(gBrowser.selectedTab);
    view = "tabs"; selMode = false; menuOpen.v = false; picked.clear(); buildTray(); tray.classList.add("on");
  }
  function closeTray() { tray.classList.remove("on"); }
  function toggleTray() { tray.classList.contains("on") ? closeTray() : openTray(); }

  // ---------- menu sheet ----------
  const wrap = h("div", { id: "vf-sheet-wrap", onclick: (ev) => { if (ev.target === wrap) closeSheet(); } });
  doc.documentElement.append(wrap);
  const go = (fn) => () => { closeSheet(); try { fn(); } catch (e) { say("Can't open that"); } };
  let moreOpen = false;
  function buildSheet() {
    wrap.textContent = ""; wrap.style.bottom = "0px";
    const starred = starBox && starBox.hasAttribute("starred");
    const sheet = h("div", { id: "vf-sheet" }, h("div", { class: "handle" }));
    const item = (icon, text, fn, pos, accent) => h("div", { class: "vf-item " + (pos || ""), style: accent ? "color:#ab8afa" : "", onclick: go(fn) }, ic(icon), text);
    const tile = (icon, text, fn) => h("div", { class: "vf-tile", onclick: go(fn) }, ic(icon), text);
    const foot = (icon, text, fn, off) => h("div", { class: "vf-foot" + (off ? " off" : ""), onclick: go(fn) }, ic(icon), text);
    const bookmark = () => { try { win.BookmarkingUI.onStarCommand({ target: starBox, preventDefault() {}, stopPropagation() {} }); } catch (e) { win.PlacesCommandHook.bookmarkPage(); } };
    const MOBILE_UA = "Mozilla/5.0 (Android 15; Mobile; rv:136.0) Gecko/136.0 Firefox/136.0";
    const desktop = !Services.prefs.getStringPref("general.useragent.override", "");
    const toggle = h("div", { class: "vf-item", onclick: () => {
      // Desktop site = stop sending the Android user-agent, so sites serve their desktop layout (resets on restart, like a session choice)
      if (desktop) Services.prefs.setStringPref("general.useragent.override", MOBILE_UA); else Services.prefs.clearUserPref("general.useragent.override");
      closeSheet(); gBrowser.reloadWithFlags(Ci.nsIWebNavigation.LOAD_FLAGS_BYPASS_CACHE); say(desktop ? "Mobile site" : "Desktop site");
    } }, ic("synced"), "Desktop site", h("span", { style: `margin-left:auto;background:${desktop ? "#ab8afa" : "#1d1b1f"};color:${desktop ? "#1d1b1f" : "#e6e1e5"};border-radius:100px;padding:${6 * U}px ${14 * U}px;font-size:${14 * U}px` }, desktop ? "On" : "Off"));
    const more = h("div", { class: "vf-item" + (moreOpen ? "" : " last"), onclick: () => { moreOpen = !moreOpen; buildSheet(); } }, ic("more_grid"), "More", h("span", { style: `margin-left:auto;transform:rotate(${moreOpen ? 180 : 0}deg)` }, ic("chevron")));
    const moreItems = moreOpen ? [
      item("share", "Copy link", () => { Cc["@mozilla.org/widget/clipboardhelper;1"].getService(Ci.nsIClipboardHelper).copyString(gBrowser.currentURI.spec); say("Link copied"); }),
      item("download", "Print / save as PDF", () => win.PrintUtils.startPrintWindow(gBrowser.selectedBrowser.browsingContext, {})),
    ] : [];
    sheet.append(
      h("div", { class: "vf-footer" },
        foot("back", "Back", () => gBrowser.goBack(), !gBrowser.canGoBack),
        foot("forward", "Forward", () => gBrowser.goForward(), !gBrowser.canGoForward),
        foot("share", "Share", () => { Cc["@mozilla.org/widget/clipboardhelper;1"].getService(Ci.nsIClipboardHelper).copyString(gBrowser.currentURI.spec); say("Link copied"); }),
        foot("reload", "Refresh", () => gBrowser.reload())),
      ...(isReader() ? [item("settings", "Customize Reader View", () => openReaderBar(), "only")] : []),
      item(starred ? "bookmark-fill" : "bookmark", starred ? "Edit bookmark" : "Bookmark this page", bookmark, "first", starred),
      item("search", "Find in page", () => gBrowser.getFindBar().then((fb) => fb.onFindCommand())),
      toggle,
      item("extension", "Extensions", () => win.vfScreens.addons()),
      more, ...moreItems,
      h("div", { class: "vf-tiles" },
        tile("history", "History", () => win.vfScreens.history()),
        tile("bookmark_tray", "Bookmarks", () => win.vfScreens.bookmarks()),
        tile("download", "Downloads", () => win.vfScreens.downloads()),
        tile("login", "Passwords", () => openURL("about:logins"))),
      item("login", "Sign in", () => openURL("about:preferences#sync"), "first"),
      item("settings", "Settings", () => win.vfScreens.settings(), "last")
    );

    wrap.append(sheet);
  }
  // Real data from Firefox's own tracker-blocking database (the same one about:protections uses).
  async function trackerStats() {
    try {
      const db = Cc["@mozilla.org/tracking-db-service;1"].getService(Ci.nsITrackingDBService);
      const now = Date.now(), ev = await db.getEventsByDateRange(now - 7 * 86400e3, now), n = {};
      for (const e of ev) { const t = e.getResultByName("type"); n[t] = (n[t] || 0) + e.getResultByName("count"); }
      const first = await db.getEarliestRecordedDate();
      const total = Object.values(n).reduce((a, b) => a + b, 0);
      return { total, cookies: n[db.TRACKING_COOKIES_ID] || 0, social: n[db.SOCIAL_ID] || 0, fingerprint: n[db.FINGERPRINTERS_ID] || 0, content: (n[db.TRACKERS_ID] || 0) + (n[db.CRYPTOMINERS_ID] || 0),
        since: first ? new Date(first).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }) : "today" };
    } catch (e) { dump("vegas-fenix trackers: " + e + "\n"); return null; }
  }
  async function openTrackers() {
    const B = await trackerStats(); if (!B) return;
    wrap.textContent = "";
    const row = (txt, first) => h("div", { style: `background:#2b292d;padding:${15 * U}px ${18 * U}px;font-size:${16 * U}px;margin-bottom:${2 * U}px;border-radius:${first ? 20 * U : 0}px ${first ? 20 * U : 0}px 0 0` }, txt);
    const bar = h("div", { style: `height:${8 * U}px;border-radius:${4 * U}px;background:#3a3840;margin-top:${10 * U}px` }, h("div", { style: `height:100%;width:${B.total ? Math.round(100 * B.cookies / B.total) : 0}%;border-radius:${4 * U}px;background:#7542e5` }));
    const first = row(B.cookies + " cross-site tracking cookies", true); first.append(bar);
    const sheet = h("div", { id: "vf-sheet", style: "padding:0 0 20px" },
      h("div", { style: `text-align:center;padding:${30 * U}px 0 ${22 * U}px;background:linear-gradient(135deg,#2a1c4d,#5c2a1c);border-radius:${28 * U}px ${28 * U}px 0 0` },
        h("div", { style: `font-size:${48 * U}px;font-weight:700` }, String(B.total)),
        h("div", { style: `color:#cac4d0;font-size:${16 * U}px` }, "Trackers blocked this week")),
      h("div", { style: `margin:${18 * U}px ${18 * U}px 0;border-radius:${20 * U}px;overflow:hidden` }, first, row(B.social + " social media trackers"), row(B.fingerprint + " fingerprinters"), row(B.content + " tracking content")),
      h("div", { style: `padding:${22 * U}px ${36 * U}px ${4 * U}px;font-size:${14 * U}px` }, B.total + " trackers blocked since " + B.since));
    wrap.append(sheet); wrap.classList.add("on");
  }
  function openSheet() { moreOpen = false; buildSheet(); wrap.classList.add("on"); }
  function closeSheet() { wrap.classList.remove("on"); }
  function toggleSheet() { wrap.classList.contains("on") ? closeSheet() : openSheet(); }

  // ---------- wiring ----------
  const upd = () => { updateCount(); updateStar(); };
  for (const ev of ["TabOpen", "TabClose", "TabSelect", "TabAttrModified"]) gBrowser.tabContainer.addEventListener(ev, upd);
  gBrowser.tabContainer.addEventListener("TabSelect", () => { closeTray(); snapSoon(); });
  gBrowser.addTabsProgressListener({ onStateChange(b, wp, req, flags) { if (flags & Ci.nsIWebProgressListener.STATE_STOP && b === gBrowser.selectedBrowser) snapSoon(); } });
  upd();


  // Firefox pins the address text size in CSS; an inline !important wins. 8.5px x the 1.75 container zoom = ~15sp like Fenix.
  const imp = (e, o) => { if (e) for (const k in o) e.style.setProperty(k, o[k], "important"); };
  imp(win.gURLBar.inputField, { "font-size": "8.5px" });
  const onHomeNow = () => { const sp = gBrowser.currentURI.spec; return sp.endsWith("fenix-home.html") || sp === "about:newtab" || sp === "about:blank"; };
  const restyleUrlbar = () => {
    const u = win.gURLBar.textbox || win.gURLBar;
    imp(u.querySelector(".urlbar-background"), { "background": "#312f33", "background-color": "#312f33", "border-radius": "100px", "outline-color": "#ab8afa" });
    const editing = onHomeNow() || u.hasAttribute("focused") || !!win.gURLBar.focused;
    for (const el of u.querySelectorAll("#identity-box, .trust-icon-container, #trust-icon-container, .trust-icon")) imp(el, editing ? { "display": "none" } : { "display": "" });
    imp(u.querySelector(".searchmode-switcher"), editing ? { "display": "flex", "position": "relative", "inset": "auto", "transform": "none", "translate": "none", "background": "#131215", "border-radius": "100px", "margin-inline": "4px" } : { "display": "none" });
    for (const i of u.querySelectorAll(".urlbar-icon")) imp(i, { width: "11px", height: "11px", padding: "7px" });
    imp(u.querySelector(".trust-icon"), { width: "9px", height: "9px", padding: "7px" });
    imp(u.querySelector(".trust-icon-container"), { "margin-inline": "0 2px" });
    imp(u.querySelector("#identity-icon-box"), { "margin-inline": "2px" });
  };
  const onHome = () => { const sp = gBrowser.currentURI.spec; return sp.endsWith("fenix-home.html") || sp === "about:newtab" || sp === "about:blank"; };
  const restyleAll = () => { try {
    restyleUrlbar();
    doc.documentElement.toggleAttribute("vf-home", onHome());
    const ub = win.gURLBar.textbox || win.gURLBar;
    imp(ub.querySelector(".urlbar-background"), { "outline": "none", "box-shadow": "none", "border": "none" });
    imp(ub, { "outline": "none", "box-shadow": "none" });
    const homeBg = onHome() ? "#0c1c3e" : "#1d1b1f";
    imp(doc.documentElement, { "--toolbar-bgcolor": homeBg, "--toolbar-non-lwt-bgcolor": homeBg, "--lwt-accent-color": homeBg, "--tabpanel-background-color": homeBg });
    for (const id of ["navigator-toolbox", "nav-bar", "nav-bar-customization-target", "urlbar-container", "browser"]) imp(doc.getElementById(id), { "background-color": homeBg, "background-image": "none" });
    for (const e of doc.querySelectorAll("#navigator-toolbox > toolbar, #navigator-toolbox > vbox, #nav-bar > *, #nav-bar-customization-target > toolbaritem, #urlbar-container > *:not(#urlbar), #vf-row, #vf-row > *")) if (e.id !== "urlbar") imp(e, { "background-color": "transparent" });
    if (onHome()) { win.gURLBar.inputField.setAttribute("placeholder", "Search"); win.gURLBar.inputField.value = ""; }
  } catch (e) { dump("vegas-fenix restyle: " + e + "\n"); } };
  restyleAll(); setInterval(restyleAll, 700);
  for (const ev of ["focus", "blur"]) win.gURLBar.inputField.addEventListener(ev, () => { restyleAll(); setTimeout(restyleAll, 60); });


  // ---- Fenix-style home page, used as the new-tab page ----
  const chromeDirFile = Services.dirsvc.get("UChrm", Ci.nsIFile);
  async function writeHome() {
    try {
      const q = (sql) => PlacesUtils.withConnectionWrapper("vf-home", (db) => db.executeCached(sql));
      const icon = async (u) => { try { const f = await PlacesUtils.favicons.getFaviconForPage(Services.io.newURI(u)); return f ? f.dataURI.spec : null; } catch (e) { return null; } };
      const top = await q("SELECT url,title FROM moz_places WHERE hidden=0 AND visit_count>0 AND url LIKE 'http%' AND title IS NOT NULL AND title<>'' ORDER BY frecency DESC LIMIT 12");
      const sites = []; const seen = new Set();
      for (const r of top) { const url = r.getResultByName("url"); let host; try { host = new URL(url).hostname; } catch (e) { continue; } if (seen.has(host)) continue; seen.add(host); sites.push({ url, title: r.getResultByName("title"), icon: await icon(url) }); if (sites.length >= 9) break; }
      const rec = await q("SELECT url,title FROM moz_places WHERE hidden=0 AND url LIKE 'http%' AND title IS NOT NULL ORDER BY last_visit_date DESC LIMIT 1");
      const recent = rec.length ? { url: rec[0].getResultByName("url"), title: rec[0].getResultByName("title"), icon: await icon(rec[0].getResultByName("url")), thumb: (() => { const t = gBrowser.tabs.find((x) => x.linkedBrowser.currentURI.spec === rec[0].getResultByName("url")); return t ? thumbs.get(t) || null : null; })() } : null;
      const f = chromeDirFile.clone(); f.append("home-data.js");
      await IOUtils.writeUTF8(f.path, "window.VF_HOME=" + JSON.stringify({ sites, recent, blocked: await trackerStats() }) + ";");
    } catch (e) { dump("vegas-fenix home: " + e + "\n"); }
  }
  try {
    const { AboutNewTab } = ChromeUtils.importESModule("resource:///modules/AboutNewTab.sys.mjs");
    const hf = chromeDirFile.clone(); hf.append("fenix-home.html");
    writeHome().then(() => { if (hf.exists()) { AboutNewTab.newTabURL = Services.io.newFileURI(hf).spec;
      // the startup page (about:home) and the first blank tab use the Fenix home too
      try { Services.prefs.setStringPref("browser.startup.homepage", AboutNewTab.newTabURL); } catch (e) {}
      const sp = gBrowser.currentURI.spec; if ((sp === "about:home" || sp === "about:newtab" || sp === "about:blank") && gBrowser.tabs.length === 1) { try { gBrowser.selectedBrowser.loadURI(Services.io.newURI(AboutNewTab.newTabURL), { triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal() }); } catch (e) {} }
    } });
    try { for (const n of ["searchTip_onboard", "searchTip_redirect", "searchTip_persist"]) Services.prefs.setIntPref("browser.urlbar.tipShownCount." + n, 99); } catch (e) {}
    gBrowser.tabContainer.addEventListener("TabOpen", () => writeHome());
  } catch (e) { dump("vegas-fenix newtab: " + e + "\n"); }

  // ---- pull to refresh (like Fenix): drag down at the top of a page ----
  const scrollY = new WeakMap();
  const fsScript = 'data:,' + encodeURIComponent('addEventListener("scroll",()=>{try{sendAsyncMessage("vf:scroll",{y:content.scrollY})}catch(e){}},{passive:true,capture:true});addEventListener("pageshow",()=>{try{sendAsyncMessage("vf:scroll",{y:content.scrollY})}catch(e){}});');
  const ptrEl = h("div", { id: "vf-ptr" }, ic("reload"));
  doc.documentElement.append(ptrEl);
  const hookBrowser = (b) => { if (b.__vfPtr) return; b.__vfPtr = true; try { b.messageManager.addMessageListener("vf:scroll", (m) => { const prev = scrollY.get(b) || 0; scrollY.set(b, m.data.y); if (b === gBrowser.selectedBrowser && win.vfOnScroll) win.vfOnScroll(m.data.y - prev, m.data.y); }); b.messageManager.loadFrameScript(fsScript, true); } catch (e) { dump("vegas-fenix ptr: " + e + "\n"); } };
  gBrowser.tabContainer.addEventListener("TabAttrModified", () => hookBrowser(gBrowser.selectedBrowser));
  gBrowser.tabContainer.addEventListener("TabSelect", () => hookBrowser(gBrowser.selectedBrowser));
  hookBrowser(gBrowser.selectedBrowser);
  let pull = null; const MAXP = 110 * U, TRIG = 100 * U;
  const ptrShow = (d) => { const y = Math.min(d, MAXP); ptrEl.style.display = "flex"; ptrEl.style.transform = `translateY(${y - 22 * U}px) rotate(${y * 3}deg)`; ptrEl.style.opacity = String(Math.min(1, y / (TRIG * .6))); };
  const ptrHide = () => { ptrEl.style.transition = "transform .2s, opacity .2s"; ptrEl.style.transform = `translateY(${-50 * U}px)`; ptrEl.style.opacity = "0"; setTimeout(() => { ptrEl.style.display = "none"; ptrEl.style.transition = ""; ptrEl.classList.remove("spin"); }, 220); };
  const box = gBrowser.tabpanels || gBrowser;
  const pt = (e) => (e.touches && e.touches[0]) || e;
  box.addEventListener("touchstart", (e) => { const b = gBrowser.selectedBrowser; pull = (e.touches.length === 1 && (scrollY.get(b) || 0) <= 0 && !b.currentURI.spec.startsWith("about:newtab") && !onHomeNow()) ? { y0: pt(e).clientY, d: 0 } : null; }, { capture: true, passive: true });
  box.addEventListener("touchmove", (e) => { if (!pull) return; const d = (pt(e).clientY - pull.y0) * 0.5; if (d <= 0) { pull.d = 0; ptrHide(); return; } pull.d = d; ptrShow(d); }, { capture: true, passive: true });
  const ptrEnd = () => { if (!pull) return; const d = pull.d; pull = null; if (d >= TRIG * 0.6) { ptrEl.classList.add("spin"); gBrowser.reload(); setTimeout(ptrHide, 900); } else ptrHide(); };
  box.addEventListener("touchend", ptrEnd, { capture: true, passive: true });
  box.addEventListener("touchcancel", ptrEnd, { capture: true, passive: true });

  // ======================= extras: link menu, site info, hide-on-scroll, swipe tabs, find bar, tab groups =======================
  let searchSvc = null; try { searchSvc = Cc["@mozilla.org/browser/search-service;1"].getService(Ci.nsISearchService); } catch (e) {}
  const sysPrincipal = Services.scriptSecurityManager.getSystemPrincipal();
  const clip = (t) => Cc["@mozilla.org/widget/clipboardhelper;1"].getService(Ci.nsIClipboardHelper).copyString(t);
  doc.documentElement.append(h("style", { id: "vf-style2" }, `
    #vf-modal { position:fixed; inset:0; z-index:2147483200; display:none; background:rgba(0,0,0,.5); align-items:center; justify-content:center; font-family:sans-serif; }
    #vf-modal.on { display:flex; }
    #vf-modal .box { background:#252428; color:#e6e1e5; border-radius:${28 * U}px; width:${440 * U}px; max-width:92%; padding:${14 * U}px 0; font-size:${16 * U}px; max-height:80%; overflow:auto; }
    #vf-modal .ttl { padding:${10 * U}px ${24 * U}px ${18 * U}px; font-size:${20 * U}px; word-break:break-all; }
    #vf-modal .it { padding:${16 * U}px ${24 * U}px; } #vf-modal .it.red { color:#ff7b8a; }
    #vf-top { position:fixed; inset:0; z-index:2147483200; display:none; background:rgba(0,0,0,.5); font-family:sans-serif; color:#e6e1e5; }
    #vf-top.on { display:block; }
    #vf-top .pn { background:#1d1b1f; border-radius:0 0 ${28 * U}px ${28 * U}px; padding:${14 * U}px ${18 * U}px ${22 * U}px; max-height:92%; overflow:auto; }
    #vf-top .row { background:#312f33; border-radius:${20 * U}px; padding:${14 * U}px ${18 * U}px; margin-top:${12 * U}px; display:flex; align-items:center; gap:${14 * U}px; }
    findbar { background:#1d1b1f !important; border:none !important; padding:${6 * U}px ${10 * U}px !important; }
    findbar checkbox, findbar .findbar-find-fast, findbar .findbar-highlight, findbar .findbar-matchcase, findbar .findbar-entire-word, findbar .findbar-match-diacritics { display:none !important; }
    findbar .findbar-textbox { background:transparent !important; border:none !important; color:#e6e1e5 !important; font-size:${16 * U}px !important; box-shadow:none !important; outline:none !important; }
    findbar .found-matches, findbar .findbar-find-status { color:#cac4d0 !important; font-size:${14 * U}px !important; }
    findbar toolbarbutton { color:#e6e1e5 !important; }
    #navigator-toolbox { transition: margin-top .18s; }
    .vf-card { touch-action:none; -moz-user-select:none; user-select:none; }
  .vf-card.grouped { box-shadow: inset 0 ${4 * U}px 0 var(--gc, #ab8afa); }
  `));
  const modal = h("div", { id: "vf-modal", onclick: (e) => { if (e.target === modal) modal.classList.remove("on"); } });
  doc.documentElement.append(modal);
  function showModal(title, items) {
    modal.textContent = ""; const box = h("div", { class: "box" });
    if (title) box.append(h("div", { class: "ttl" }, title));
    for (const [t, fn, red] of items) box.append(h("div", { class: "it" + (red ? " red" : ""), onclick: () => { modal.classList.remove("on"); try { fn(); } catch (e) { dump("vegas-fenix action: " + e + "\n"); say("That didn't work"); } } }, t));
    modal.append(box); modal.classList.add("on");
  }

  // ---- long-press menu (replaces the desktop right-click menu) ----
  const saveURLTo = (url) => win.saveURL(url, null, null, null, true, true, null, null, null, false, sysPrincipal);
  function openInGroup(url) {
    const t = gBrowser.addTrustedTab(url, { inBackground: true });
    const groups = gBrowser.tabGroups || [];
    if (!groups.length) { gBrowser.addTabGroup([t], { label: "" }); say("New tab group"); return; }
    showModal("Open in tab group", [["New group", () => { gBrowser.addTabGroup([t], { label: "" }); say("New tab group"); }], ...groups.map((g) => [g.label || "Group", () => { (gBrowser.moveTabToExistingGroup || gBrowser.moveTabToGroup).call(gBrowser, t, g); say("Added to group"); }])]);
  }
  const cm = doc.getElementById("contentAreaContextMenu");
  cm.addEventListener("popupshown", (e) => {
    if (e.target !== cm) return;
    const g = win.gContextMenu; if (!g) return;
    let info;
    try { info = { link: g.onLink ? g.linkURL : null, linkText: g.onLink ? (g.linkTextStr || (g.linkText && g.linkText())) : null, img: g.onImage ? g.mediaURL : null, sel: g.isTextSelected ? (g.selectionInfo && g.selectionInfo.text) : null, input: g.onTextInput }; } catch (err) { info = {}; }
    cm.hidePopup();
    if (info.link) {
      showModal(info.link, [
        ["Open link in new tab", () => { gBrowser.addTrustedTab(info.link, { inBackground: true }); say("New tab opened"); }],
        ["Open link in private tab", () => win.openTrustedLinkIn(info.link, "window", { private: true })],
        ["Open in tab group", () => openInGroup(info.link)],
        ["Copy link", () => { clip(info.link); say("Link copied"); }],
        ["Copy link text", () => { clip(info.linkText || info.link); say("Copied"); }],
        ["Download link", () => saveURLTo(info.link)],
        ["Share link", () => { clip(info.link); say("Link copied"); }],
      ]);
    } else if (info.img) {
      showModal(info.img, [
        ["Open image in new tab", () => { gBrowser.addTrustedTab(info.img, { inBackground: true }); say("New tab opened"); }],
        ["Copy image link", () => { clip(info.img); say("Link copied"); }],
        ["Save image", () => saveURLTo(info.img)],
        ["Share image", () => { clip(info.img); say("Link copied"); }],
      ]);
    } else if (info.sel) {
      const q = info.sel.length > 28 ? info.sel.slice(0, 28) + "…" : info.sel;
      showModal(null, [
        ["Copy", () => clip(info.sel)],
        ["Search \"" + q + "\"", () => { const u = searchSvc.defaultEngine.getSubmission(info.sel).uri.spec; gBrowser.selectedTab = gBrowser.addTrustedTab(u); }],
        ["Select all", () => win.goDoCommand("cmd_selectAll")],
        ["Share", () => { clip(info.sel); say("Copied"); }],
      ]);
    } else if (info.input) {
      showModal(null, [["Paste", () => win.goDoCommand("cmd_paste")], ["Select all", () => win.goDoCommand("cmd_selectAll")]]);
    }
  });

  // ---- site info panel (tap the shield / lock) ----
  const topPanel = h("div", { id: "vf-top", onclick: (e) => { if (e.target === topPanel) topPanel.classList.remove("on"); } });
  doc.documentElement.append(topPanel);
  let ContentBlockingAllowList = null;
  for (const u of ["moz-src:///toolkit/components/antitracking/ContentBlockingAllowList.sys.mjs", "resource://gre/modules/ContentBlockingAllowList.sys.mjs"]) { try { ContentBlockingAllowList = ChromeUtils.importESModule(u).ContentBlockingAllowList; break; } catch (e) {} }
  if (!ContentBlockingAllowList) dump("vegas-fenix: ContentBlockingAllowList not found\n");
  function openSiteInfo() {
    const b = gBrowser.selectedBrowser, uri = b.currentURI, tab = gBrowser.selectedTab;
    let host = ""; try { host = uri.host; } catch (e) {}
    const secure = uri.scheme === "https";
    let on = true; try { on = !ContentBlockingAllowList.includes(b); } catch (e) {}
    const canETP = (() => { try { return ContentBlockingAllowList.canHandle(b); } catch (e) { return false; } })();
    const fav = tab.getAttribute("image");
    topPanel.textContent = "";
    const pn = h("div", { class: "pn" },
      h("div", { style: `display:flex;align-items:center;gap:${14 * U}px;padding:${8 * U}px 0 ${14 * U}px` },
        fav ? h("img", { src: fav, style: `width:${36 * U}px;height:${36 * U}px;border-radius:${8 * U}px;background:#fff` }) : null,
        h("div", { style: "flex:1;min-width:0" }, h("div", { style: `font-size:${17 * U}px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis` }, tab.label || host), h("div", { style: `font-size:${14 * U}px;color:#cac4d0` }, host || uri.spec)),
        h("div", { style: `font-size:${14 * U}px;color:#cac4d0` }, secure ? "Secure connection" : "Not secure")),
      h("div", { style: `border-radius:${28 * U}px;padding:${22 * U}px ${18 * U}px;background:${on ? "linear-gradient(100deg,#b27dff,#ff8a65)" : "#3a3840"}` },
        h("div", { style: `font-size:${19 * U}px;font-weight:600` }, on ? "Firefox is on guard" : "Protections are off for this site"),
        h("div", { style: `font-size:${15 * U}px;margin-top:${4 * U}px` }, on ? "You're protected." : "Trackers on this site are not blocked.")));
    if (canETP) pn.append(h("div", { class: "row", style: "justify-content:space-between", onclick: async () => {
      try { if (on) ContentBlockingAllowList.add(b); else ContentBlockingAllowList.remove(b); } catch (e) { say("Can't change that here"); return; }
      topPanel.classList.remove("on"); gBrowser.reloadWithFlags(Ci.nsIWebNavigation.LOAD_FLAGS_BYPASS_CACHE);
    } }, h("div", {}, h("div", { style: `color:#ab8afa;font-size:${17 * U}px` }, "Enhanced Tracking Protection"), h("div", { style: `font-size:${13 * U}px;color:#cac4d0;margin-top:${3 * U}px` }, "If something looks broken on this site, try turning it off.")),
      h("div", { style: `background:${on ? "#1d1b1f" : "#4a4850"};border-radius:${12 * U}px;padding:${8 * U}px ${14 * U}px;font-weight:600;color:${on ? "#ab8afa" : "#e6e1e5"}` }, on ? "On" : "Off")));
    if (host) pn.append(h("div", { class: "row", onclick: () => {
      try { const base = Services.eTLD.getBaseDomain(uri); Services.clearData.deleteDataFromBaseDomain(base, true, Ci.nsIClearDataService.CLEAR_COOKIES | Ci.nsIClearDataService.CLEAR_DOM_STORAGES | Ci.nsIClearDataService.CLEAR_ALL_CACHES, () => { say("Cookies and site data cleared"); gBrowser.reload(); }); } catch (e) { say("Couldn't clear"); }
      topPanel.classList.remove("on");
    } }, ic("close"), "Clear cookies and site data"));
    pn.append(h("div", { style: `padding:${16 * U}px ${4 * U}px 0;color:#ab8afa;text-decoration:underline;font-size:${15 * U}px`, onclick: () => { topPanel.classList.remove("on"); openURL("about:preferences#privacy"); } }, "Privacy Settings"));
    topPanel.append(pn); topPanel.classList.add("on");
  }
  (win.gURLBar.textbox || win.gURLBar).addEventListener("click", (e) => {
    if (e.target.closest && e.target.closest(".trust-icon-container, #identity-box, #identity-icon-box, .urlbar-icon.identity-box-button")) { e.preventDefault(); e.stopImmediatePropagation(); openSiteInfo(); }
  }, true);

  // ---- hide the toolbar while scrolling down, bring it back scrolling up ----
  let barHidden = false, scrollAcc = 0;
  const toolbox = doc.getElementById("navigator-toolbox");
  function setBar(hide) { if (hide === barHidden) return; barHidden = hide; toolbox.style.setProperty("margin-top", hide ? `-${Math.ceil(toolbox.getBoundingClientRect().height)}px` : "0px", "important"); }
  win.vfOnScroll = (d, y) => {
    if (y <= 0 || onHomeNow() || win.gURLBar.focused || tray.classList.contains("on")) { scrollAcc = 0; setBar(false); return; }
    scrollAcc = (d > 0) === (scrollAcc > 0) ? scrollAcc + d : d;
    if (scrollAcc > 28) setBar(true); else if (scrollAcc < -14) setBar(false);
  };
  for (const ev of ["TabSelect", "TabAttrModified"]) gBrowser.tabContainer.addEventListener(ev, () => { scrollAcc = 0; setBar(false); });
  win.gURLBar.inputField.addEventListener("focus", () => setBar(false));

  // ---- swipe the toolbar sideways to switch tabs ----
  const navBar = doc.getElementById("nav-bar"), pillBox = doc.getElementById("urlbar-container");
  let sw = null;
  navBar.addEventListener("touchstart", (e) => { if (win.gURLBar.focused || e.touches.length !== 1) { sw = null; return; } sw = { x: e.touches[0].clientX, y: e.touches[0].clientY, dx: 0, on: false }; }, { capture: true, passive: true });
  navBar.addEventListener("touchmove", (e) => {
    if (!sw) return; const t = e.touches[0], dx = t.clientX - sw.x, dy = t.clientY - sw.y;
    if (!sw.on && Math.abs(dx) > 14 && Math.abs(dx) > Math.abs(dy) * 1.5) sw.on = true;
    if (sw.on) { sw.dx = dx; pillBox.style.transition = "none"; pillBox.style.transform = `translateX(${dx * 0.7}px)`; pillBox.style.opacity = String(1 - Math.min(.6, Math.abs(dx) / 400)); e.preventDefault(); }
  }, { capture: true, passive: false });
  const swEnd = () => {
    if (!sw) return; const s = sw; sw = null; if (!s.on) return;
    pillBox.style.transition = "transform .18s, opacity .18s"; pillBox.style.transform = ""; pillBox.style.opacity = "";
    if (Math.abs(s.dx) > 70) { gBrowser.tabContainer.advanceSelectedTab(s.dx < 0 ? 1 : -1, true); say(gBrowser.selectedTab.label || "Tab"); }
  };
  navBar.addEventListener("touchend", swEnd, { capture: true, passive: true });
  navBar.addEventListener("touchcancel", swEnd, { capture: true, passive: true });
  // a swipe must not also count as a tap on the pill
  navBar.addEventListener("click", (e) => { if (swJustDid) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);
  let swJustDid = false;

  const evc = { ts: 0, tm: 0, te: 0, md: 0, mm: 0, mu: 0, pd: 0, pt: [] };
  win.addEventListener("touchstart", () => evc.ts++, true); win.addEventListener("touchmove", () => evc.tm++, true); win.addEventListener("touchend", () => evc.te++, true);
  win.addEventListener("mousedown", () => evc.md++, true); win.addEventListener("mousemove", () => evc.mm++, true); win.addEventListener("mouseup", () => evc.mu++, true);
  win.addEventListener("pointerdown", (e) => { evc.pd++; evc.pt.push(e.pointerType); if (evc.pt.length > 6) evc.pt.shift(); }, true);
  // ======================= full screens: History, Bookmarks, Downloads, Settings (real data, Fenix look) =======================
  doc.documentElement.append(h("style", { id: "vf-style3" }, `
    #vf-screen { position:fixed; inset:0; z-index:2147483150; background:#1d1b1f; color:#e6e1e5; display:none; flex-direction:column; font-family:sans-serif; }
    #vf-screen.on { display:flex; }
    #vf-screen .top { display:flex; align-items:center; flex:none; height:${64 * U}px; padding:0 ${8 * U}px 0 ${12 * U}px; gap:${8 * U}px; }
    #vf-screen .top .b { width:${40 * U}px; height:${40 * U}px; display:flex; align-items:center; justify-content:center; border-radius:50%; }
    #vf-screen .top .b:active { background:rgba(255,255,255,.1); }
    #vf-screen .top .ttl { flex:1; font-size:${22 * U}px; margin-left:${6 * U}px; }
    #vf-screen .top input { flex:1; background:transparent; border:none; outline:none; color:#e6e1e5; font-size:${18 * U}px; }
    #vf-screen .body { flex:1; overflow-y:auto; padding-bottom:${40 * U}px; }
    #vf-screen .hd { padding:${22 * U}px ${18 * U}px ${8 * U}px; font-size:${14 * U}px; font-weight:600; letter-spacing:.2px; }
    #vf-screen .row { display:flex; align-items:center; gap:${18 * U}px; padding:${10 * U}px ${18 * U}px; min-height:${48 * U}px; }
    #vf-screen .row:active { background:rgba(255,255,255,.06); }
    #vf-screen .row .fav { width:${36 * U}px; height:${36 * U}px; border-radius:${4 * U}px; background:#fff; object-fit:contain; flex:none; }
    #vf-screen .row .fav.n { background:transparent; }
    #vf-screen .row .tx { flex:1; min-width:0; }
    #vf-screen .row .t { font-size:${16 * U}px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
    #vf-screen .row .s { font-size:${14 * U}px; color:#cac4d0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin-top:${2 * U}px; }
    #vf-screen .row .x { width:${40 * U}px; height:${40 * U}px; display:flex; align-items:center; justify-content:center; flex:none; }
    #vf-screen .sset { padding:${8 * U}px ${18 * U}px; min-height:${61 * U}px; } #vf-screen .sset.hs { min-height:${83 * U}px; }
    #vf-screen .card { margin:${8 * U}px ${10 * U}px; background:#312f33; border-radius:${12 * U}px; padding:${18 * U}px; display:flex; gap:${18 * U}px; align-items:center; }
    #vf-screen .sw { width:${52 * U}px; height:${32 * U}px; border-radius:${16 * U}px; border:${2 * U}px solid #938f99; box-sizing:border-box; position:relative; flex:none; }
    #vf-screen .sw i { position:absolute; top:${6 * U}px; left:${6 * U}px; width:${16 * U}px; height:${16 * U}px; border-radius:50%; background:#938f99; transition:all .15s; }
    #vf-screen .sw.on { background:#ab8afa; border-color:#ab8afa; } #vf-screen .sw.on i { left:${26 * U}px; top:${3 * U}px; width:${24 * U}px; height:${24 * U}px; background:#1d1b1f; }
    #vf-screen .rad { width:${22 * U}px; height:${22 * U}px; border-radius:50%; border:${2 * U}px solid #cac4d0; box-sizing:border-box; flex:none; }
    #vf-screen .rad.on { border-color:#ab8afa; box-shadow:inset 0 0 0 ${4 * U}px #1d1b1f, inset 0 0 0 ${20 * U}px #ab8afa; }
    #vf-screen .fab { position:absolute; right:${18 * U}px; bottom:${40 * U}px; width:${62 * U}px; height:${62 * U}px; border-radius:${18 * U}px; background:#5939a8; display:flex; align-items:center; justify-content:center; color:#f2f0f8; }
    #vf-screen .btn { margin:${18 * U}px; background:#ab8afa; color:#1d1b1f; border-radius:100px; text-align:center; padding:${14 * U}px; font-weight:600; font-size:${16 * U}px; }
    #vf-screen .empty { text-align:center; padding:${150 * U}px ${24 * U}px; color:#cac4d0; }
    #vf-screen .empty b { display:block; color:#e6e1e5; font-size:${20 * U}px; margin:${14 * U}px 0 ${6 * U}px; }
  `));
  const screenEl = h("div", { id: "vf-screen" });
  doc.documentElement.append(screenEl);
  const stack = [];
  const sIcon = (n) => ic(n);
  function screenRender() {
    screenEl.textContent = "";
    if (!stack.length) { screenEl.classList.remove("on"); return; }
    const sc = stack[stack.length - 1]();
    const top = h("div", { class: "top" }, h("div", { class: "b", onclick: popScreen }, ic("back")));
    if (sc.searchBox) top.append(sc.searchBox); else top.append(h("div", { class: "ttl" }, sc.title));
    for (const a of sc.actions || []) top.append(h("div", { class: "b", onclick: a.fn, title: a.title || "" }, ic(a.icon)));
    screenEl.append(top, sc.body); if (sc.fab) screenEl.append(sc.fab);
    screenEl.classList.add("on"); closeTray(); closeSheet();
  }
  function pushScreen(builder) { stack.push(builder); screenRender(); }
  function popScreen() { stack.pop(); screenRender(); }
  function replaceScreen(builder) { stack[stack.length - 1] = builder; screenRender(); }
  win.vfCloseScreens = () => { stack.length = 0; screenRender(); };
  const confirmBox = (msg, okText, fn) => showModal(msg, [[okText, fn, true], ["Cancel", () => {}]]);
  const emptyState = (title, sub) => h("div", { class: "empty" }, h("img", { src: Services.io.newFileURI((() => { const f = chromeDir.clone(); f.append("icons"); f.append("firefox-logo.png"); return f; })()).spec, style: `width:${90 * U}px;height:${90 * U}px;filter:grayscale(.2);opacity:.9` }), h("b", {}, title), sub);

  // ---- History ----
  async function historyRows(filter) {
    const q = (sql, params) => PlacesUtils.withConnectionWrapper("vf-hist", (db) => db.executeCached(sql, params || {}));
    const like = filter ? "%" + filter.replace(/[%_]/g, "") + "%" : "%";
    const rows = await q("SELECT url,title,last_visit_date FROM moz_places WHERE hidden=0 AND visit_count>0 AND last_visit_date IS NOT NULL AND (title LIKE :l OR url LIKE :l) AND url LIKE 'http%' ORDER BY last_visit_date DESC LIMIT 400", { l: like });
    return rows.map((r) => ({ url: r.getResultByName("url"), title: r.getResultByName("title") || r.getResultByName("url"), t: r.getResultByName("last_visit_date") / 1000 }));
  }
  const dayLabel = (ms) => { const d = new Date(ms), n = new Date(); const sameDay = (a, b) => a.toDateString() === b.toDateString(); const y = new Date(n - 86400e3); return sameDay(d, n) ? "Today" : sameDay(d, y) ? "Yesterday" : d.toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }); };
  function historyScreen(searching, filter) {
    const body = h("div", { class: "body" });
    const sb = searching ? h("input", { placeholder: "Search history", value: filter || "" }) : null;
    if (sb) { sb.addEventListener("input", () => replaceScreenKeepFocus(() => historyScreen(true, sb.value), sb)); setTimeout(() => sb.focus(), 50); }
    (async () => {
      const closed = (() => { try { return win.SessionStore.getClosedTabCountForWindow(win); } catch (e) { return 0; } })();
      if (!searching) body.append(h("div", { class: "row", onclick: () => { try { if (closed) { win.undoCloseTab(); win.vfCloseScreens(); } else say("No recently closed tabs"); } catch (e) {} } }, ic("history"), h("div", { class: "tx" }, h("div", { class: "t" }, "Recently closed tabs"), h("div", { class: "s" }, closed + (closed === 1 ? " tab" : " tabs")))));
      const rows = await historyRows(filter); let last = "";
      if (!rows.length) { body.append(emptyState("No history here", searching ? "Nothing matches your search." : "Pages you visit will appear here.")); return; }
      for (const r of rows) {
        const lab = dayLabel(r.t); if (lab !== last) { last = lab; body.append(h("div", { class: "hd" }, lab)); }
        const row = h("div", { class: "row", onclick: () => { win.vfCloseScreens(); gBrowser.selectedBrowser.loadURI(Services.io.newURI(r.url), { triggeringPrincipal: sysPrincipal }); } },
          h("img", { class: "fav", src: "page-icon:" + r.url }), h("div", { class: "tx" }, h("div", { class: "t" }, r.title), h("div", { class: "s" }, r.url)),
          h("div", { class: "x", onclick: async (e) => { e.stopPropagation(); await PlacesUtils.history.remove(r.url); row.remove(); } }, ic("close")));
        body.append(row);
      }
    })();
    return { title: "History", body, searchBox: sb, actions: [{ icon: "search", fn: () => replaceScreen(() => historyScreen(true, "")) }, { icon: "trash", title: "Delete history", fn: () => confirmBox("Delete browsing history?", "Delete", async () => { await PlacesUtils.history.clear(); replaceScreen(() => historyScreen(false)); say("History deleted"); }) }] };
  }
  const replaceScreenKeepFocus = (builder, input) => { const pos = input.selectionStart; stack[stack.length - 1] = builder; screenRender(); const ni = screenEl.querySelector("input"); if (ni) { ni.focus(); ni.setSelectionRange(pos, pos); } };

  // ---- Bookmarks ----
  const bm = () => PlacesUtils.bookmarks;
  async function bookmarkChildren(guid) {
    if (!guid) { const out = []; for (const g of [bm().menuGuid, bm().toolbarGuid, bm().unfiledGuid, bm().mobileGuid]) { try { const t = await PlacesUtils.promiseBookmarksTree(g); out.push(...(t.children || [])); } catch (e) {} } return out; }
    return (await PlacesUtils.promiseBookmarksTree(guid)).children || [];
  }
  function bookmarksScreen(folder, filter, searching) {
    const body = h("div", { class: "body" });
    const sb = searching ? h("input", { placeholder: "Search bookmarks", value: filter || "" }) : null;
    if (sb) { sb.addEventListener("input", () => replaceScreenKeepFocus(() => bookmarksScreen(folder, sb.value, true), sb)); setTimeout(() => sb.focus(), 50); }
    (async () => {
      let kids = await bookmarkChildren(folder && folder.guid);
      if (filter) { const f = filter.toLowerCase(); kids = kids.filter((k) => (k.title || "").toLowerCase().includes(f) || (k.uri || "").toLowerCase().includes(f)); }
      if (!kids.length) body.append(emptyState("No bookmarks here", "Bookmarks you save will appear here."));
      for (const k of kids) {
        const isF = k.type === PlacesUtils.bookmarks.TYPE_FOLDER; if (k.type === PlacesUtils.bookmarks.TYPE_SEPARATOR) continue;
        const menu = h("div", { class: "x", onclick: (e) => { e.stopPropagation(); showModal(k.title || k.uri, isF ? [["Rename", () => { const n = win.prompt("Folder name", k.title); if (n) bm().update({ guid: k.guid, title: n }).then(() => replaceScreen(() => bookmarksScreen(folder))); }], ["Delete", () => bm().remove(k.guid).then(() => replaceScreen(() => bookmarksScreen(folder))), true]] : [
          ["Open in new tab", () => { gBrowser.addTrustedTab(k.uri, { inBackground: true }); say("New tab opened"); }],
          ["Copy", () => { clip(k.uri); say("Link copied"); }],
          ["Edit title", () => { const n = win.prompt("Bookmark title", k.title); if (n) bm().update({ guid: k.guid, title: n }).then(() => replaceScreen(() => bookmarksScreen(folder))); }],
          ["Delete", () => bm().remove(k.guid).then(() => { replaceScreen(() => bookmarksScreen(folder)); say("Bookmark deleted"); }), true]]); } }, ic("more_vert"));
        body.append(h("div", { class: "row", onclick: () => { if (isF) pushScreen(() => bookmarksScreen(k)); else { win.vfCloseScreens(); gBrowser.selectedBrowser.loadURI(Services.io.newURI(k.uri), { triggeringPrincipal: sysPrincipal }); } } },
          isF ? ic("bookmark_tray") : h("img", { class: "fav", src: "page-icon:" + k.uri }), h("div", { class: "tx" }, h("div", { class: "t" }, k.title || k.uri), isF ? null : h("div", { class: "s" }, k.uri)), menu));
      }
    })();
    return { title: folder ? folder.title : "Bookmarks", body, searchBox: sb, fab: h("div", { class: "fab", onclick: () => replaceScreen(() => bookmarksScreen(folder, "", true)) }, ic("search")),
      actions: [{ icon: "more_grid", title: "New folder", fn: () => { const n = win.prompt("Folder name"); if (n) bm().insert({ parentGuid: folder ? folder.guid : bm().unfiledGuid, type: bm().TYPE_FOLDER, title: n }).then(() => replaceScreen(() => bookmarksScreen(folder))); } }] };
  }

  // ---- Downloads ----
  const { Downloads } = ChromeUtils.importESModule("resource://gre/modules/Downloads.sys.mjs");
  const fmtSize = (n) => !n ? "" : n > 1e9 ? (n / 1e9).toFixed(1) + " GB" : n > 1e6 ? (n / 1e6).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1e3)) + " KB";
  function downloadsScreen() {
    const body = h("div", { class: "body" });
    (async () => {
      const list = await Downloads.getList(Downloads.ALL); const all = (await list.getAll()).filter((d) => d.target && d.target.path).reverse();
      if (!all.length) { body.append(emptyState("No downloads yet", "Files you download will appear here.")); return; }
      for (const d of all) {
        const name = d.target.path.split("/").pop();
        const row = h("div", { class: "row", onclick: () => { try { const f = Cc["@mozilla.org/file/local;1"].createInstance(Ci.nsIFile); f.initWithPath(d.target.path); f.launch(); } catch (e) { say("Can't open that file"); } } },
          ic("download"), h("div", { class: "tx" }, h("div", { class: "t" }, name), h("div", { class: "s" }, (d.succeeded ? fmtSize(d.totalBytes) + " · " : d.error ? "Failed · " : "Downloading · ") + (d.source.url || ""))),
          h("div", { class: "x", onclick: async (e) => { e.stopPropagation(); try { await list.remove(d); await d.finalize(true); } catch (er) {} row.remove(); } }, ic("close")));
        body.append(row);
      }
    })();
    return { title: "Downloads", body, actions: [{ icon: "settings", title: "Download settings", fn: () => { win.vfCloseScreens(); openURL("about:preferences#general"); } }] };
  }

  // ---- Settings ----
  const P = Services.prefs;
  const swt = (on) => h("div", { class: "sw" + (on ? " on" : "") }, h("i"));
  const setRow = (title, sub, onclick, right) => h("div", { class: "row sset" + (sub ? " hs" : ""), onclick }, h("div", { class: "tx" }, h("div", { class: "t" }, title), sub ? h("div", { class: "s" }, sub) : null), right || null);
  const toggleRow = (title, sub, get, set) => { const s = swt(get()); const r = setRow(title, sub, () => { set(!get()); s.classList.toggle("on", get()); }, s); return r; };
  const radioScreen = (title, intro, options, getVal, setVal) => () => {
    const body = h("div", { class: "body" }); if (intro) body.append(h("div", { class: "hd", style: "font-weight:400;color:#cac4d0" }, intro));
    const draw = () => { for (const r of body.querySelectorAll(".row")) r.remove(); for (const [label, val, sub] of options) { const on = String(getVal()) === String(val); body.append(setRow(label, sub, () => { setVal(val); draw(); }, h("div", { class: "rad" + (on ? " on" : "") }))); } };
    draw(); return { title, body };
  };
  const link = (url) => () => { win.vfCloseScreens(); openURL(url); };
  async function searchScreen() {
    await searchSvc.init(); const engines = await searchSvc.getVisibleEngines();
    return radioScreen("Search", "Default search engine", engines.map((e) => [e.name, e.name]), () => searchSvc.defaultEngine.name, (v) => { searchSvc.defaultEngine = engines.find((e) => e.name === v); })();
  }
  const settingsDesc = {
    etp: () => (P.getStringPref("browser.contentblocking.category", "standard") === "strict" ? "Strict" : "Standard"),
    doh: () => ({ 0: "Default Protection", 2: "Increased Protection", 3: "Max Protection", 5: "Off" })[P.getIntPref("network.trr.mode", 0)] || "Default Protection",
    https: () => (P.getBoolPref("dom.security.https_only_mode", false) ? "On" : "Off"),
    quit: () => (P.getBoolPref("privacy.sanitize.sanitizeOnShutdown", false) ? "On" : "Off"),
    notif: () => (P.getIntPref("permissions.default.desktop-notification", 0) === 2 ? "Blocked" : "Ask to allow"),
    theme: () => ({ 0: "Dark", 1: "Light", 2: "Follow device theme" })[P.getIntPref("layout.css.prefers-color-scheme.content-override", 2)] || "Follow device theme",
  };
  // ---- remaining settings sub-screens (each row is bound to the real preference) ----
  const prefToggle = (title, sub, pref, def, inv) => toggleRow(title, sub, () => (inv ? !P.getBoolPref(pref, def) : P.getBoolPref(pref, def)), (v) => P.setBoolPref(pref, inv ? !v : v));
  const prefScreen = (title, intro, rows) => () => { const body = h("div", { class: "body" }); if (intro) body.append(h("div", { class: "hd", style: "font-weight:400;color:#cac4d0" }, intro)); for (const r of rows) body.append(r()); return { title, body }; };
  const ptg = (...a) => () => prefToggle(...a);
  const askBlock = (title, pref) => () => setRow(title, P.getIntPref(pref, 0) === 2 ? "Blocked" : "Ask to allow", () => pushScreen(radioScreen(title, "Websites asking for permission", [["Ask to allow", 0], ["Blocked", 2]], () => P.getIntPref(pref, 0), (v) => P.setIntPref(pref, +v))));
  // ---- Add-ons manager (installed list, details, recommended list from addons.mozilla.org, real install) ----
  const { AddonManager } = ChromeUtils.importESModule("resource://gre/modules/AddonManager.sys.mjs");
  const loc = (v) => typeof v === "string" ? v : ((v && (v["en-US"] || Object.values(v)[0])) || "");
  const AMO = "https://addons.mozilla.org/api/v4/addons/addon/";
  const REC = ["ublock-origin", "adguard-adblocker", "darkreader", "privacy-badger17", "ghostery", "foxyproxy-standard", "search_by_image", "noscript", "read-aloud", "clearurls", "private-relay", "decentraleyes", "youtube-high-definition", "tomato-clock", "view-page-archive", "video-background-play-fix", "google-search-fixer"];
  const stars = (avg) => { const w = h("div", { style: `display:flex;gap:${2 * U}px;align-items:center` }); for (let i = 1; i <= 5; i++) { const e = ic(avg >= i - 0.25 ? "star" : avg >= i - 0.75 ? "star_half" : "star_empty"); e.style.width = e.style.height = 16 * U + "px"; e.style.background = "#ab8afa"; w.append(e); } return w; };
  const addonIcon = (src) => h("img", { class: "fav", style: `background:#312f33;border-radius:${8 * U}px;width:${40 * U}px;height:${40 * U}px;padding:${4 * U}px;box-sizing:border-box`, src: src || "chrome://mozapps/skin/extensions/extensionGeneric.svg" });
  function addonDetail(a) {
    const body = h("div", { class: "body" }); const s = swt(a.isActive);
    body.append(h("div", { class: "row" }, addonIcon(a.iconURL), h("div", { class: "tx" }, h("div", { class: "t" }, a.name), h("div", { class: "s" }, "Version " + a.version))));
    body.append(h("div", { class: "row sset", onclick: async () => { try { if (a.isActive) await a.disable(); else await a.enable(); } catch (e) {} s.classList.toggle("on", a.isActive); } }, h("div", { class: "tx" }, h("div", { class: "t" }, "Enabled")), s));
    if (a.description) body.append(h("div", { class: "hd", style: "font-weight:400;color:#cac4d0" }, a.description));
    if (a.optionsURL) body.append(setRow("Settings", "", () => { win.vfCloseScreens(); gBrowser.selectedTab = gBrowser.addTrustedTab(a.optionsURL); }));
    const perms = [...((a.userPermissions && a.userPermissions.permissions) || []), ...((a.userPermissions && a.userPermissions.origins) || [])];
    body.append(setRow("Permissions", perms.length ? ((a.userPermissions.permissions || []).length + " permissions" + ((a.userPermissions.origins || []).length ? ", " + ((a.userPermissions.origins || []).some((o) => /all_urls|\*:\/\/\*\//.test(o)) ? "all websites" : (a.userPermissions.origins || []).length + " websites") : "")) : "None", () => pushScreen(() => { const b = h("div", { class: "body" }); if (!perms.length) b.append(h("div", { class: "hd" }, "This extension needs no special permissions.")); for (const p of perms) b.append(h("div", { class: "row sset" }, h("div", { class: "t" }, p))); return { title: "Permissions", body: b }; })));
    if (a.amoListingURL || a.homepageURL) body.append(setRow("Details", "Open the extension page", () => { win.vfCloseScreens(); gBrowser.selectedTab = gBrowser.addTrustedTab(a.amoListingURL || a.homepageURL); }));
    if (a.permissions & AddonManager.PERM_CAN_UNINSTALL) body.append(setRow("Remove extension", "", () => confirmBox("Remove " + a.name + "?", "Remove", async () => { await a.uninstall(); popScreen(); say("Extension removed"); })));
    return { title: a.name, body };
  }
  function addonsScreen() {
    const body = h("div", { class: "body" });
    (async () => {
      const list = (await AddonManager.getAddonsByTypes(["extension"])).filter((a) => !a.isSystem && !a.hidden && !(a.permissions & AddonManager.PERM_API_ONLY));
      const have = new Set(list.map((a) => a.id));
      if (list.length) {
        body.append(h("div", { class: "hd" }, "Enabled and installed"));
        for (const a of list) body.append(h("div", { class: "row", style: "min-height:" + 72 * U + "px", onclick: () => pushScreen(() => addonDetail(a)) }, addonIcon(a.iconURL), h("div", { class: "tx" }, h("div", { class: "t" }, a.name), h("div", { class: "s", style: "white-space:normal" }, a.isActive ? (a.description || "Enabled") : "Disabled")), h("div", { class: "x", style: "transform:rotate(-90deg)" }, ic("chevron"))));
      }
      body.append(h("div", { class: "hd" }, "Recommended"));
      const holder = h("div", {}); body.append(holder);
      for (const slug of REC) {
        try {
          const r = await (await win.fetch(AMO + slug + "/?lang=en-US", { cache: "force-cache" })).json();
          if (have.has(r.guid)) continue;
          const row = h("div", { class: "row", style: "align-items:flex-start;gap:" + 18 * U + "px;padding-top:" + 12 * U + "px" }, addonIcon(r.icon_url),
            h("div", { class: "tx" }, h("div", { class: "t" }, loc(r.name)), h("div", { class: "s", style: "white-space:normal;margin-top:" + 4 * U + "px" }, loc(r.summary)),
              h("div", { style: `display:flex;gap:${8 * U}px;align-items:center;margin-top:${6 * U}px;font-size:${14 * U}px;color:#cac4d0` }, stars((r.ratings || {}).average || 0), "Reviews: " + ((r.ratings || {}).count || 0).toLocaleString("en-US"))),
            h("div", { class: "x", onclick: () => showModal("Add " + (loc(r.name) || "this extension") + "?", [["Add", async () => {
              try { const inst = await AddonManager.getInstallForURL((r.current_version.file || r.current_version.files[0]).url, { telemetryInfo: { source: "amo" } }); say("Installing…"); await inst.install(); say("Extension added"); replaceScreen(addonsScreen); } catch (e) { dump("vegas-fenix addon install error: " + e + "\n"); say("Couldn't add extension"); } }], ["Cancel", () => {}]]) }, ic("plus")));
          holder.append(row);
        } catch (e) {}
      }
    })();
    body.style.paddingBottom = 125 * U + "px";
    const find = h("div", { style: `position:absolute;left:${14 * U}px;right:${14 * U}px;bottom:${64 * U}px;height:${46 * U}px;border-radius:100px;background:#cbbcff;color:#2c1f5c;display:flex;align-items:center;justify-content:center;font-size:${15 * U}px;font-weight:500;box-shadow:0 2px 8px rgba(0,0,0,.4)`, onclick: () => { win.vfCloseScreens(); gBrowser.selectedTab = gBrowser.addTrustedTab("https://addons.mozilla.org/firefox/"); } }, "Find more extensions");
    return { title: "Extensions", body, fab: find };
  }
  const subScreens = {
    search: prefScreen("Search", "Search suggestions", [
      ptg("Show search suggestions", "", "browser.search.suggest.enabled", true), ptg("Show search suggestions in private sessions", "", "browser.search.suggest.enabled.private", false),
      ptg("Show recent searches", "", "browser.urlbar.suggest.recentsearches", true), ptg("Show browsing history suggestions", "", "browser.urlbar.suggest.history", true),
      ptg("Show bookmark suggestions", "", "browser.urlbar.suggest.bookmark", true), ptg("Show open tab suggestions", "", "browser.urlbar.suggest.openpage", true)]),
    tabs: prefScreen("Tabs", "", [ptg("Confirm before closing several tabs", "", "browser.tabs.warnOnClose", false), ptg("Open new tabs next to the current one", "", "browser.tabs.insertRelatedAfterCurrent", true), ptg("Switch to a tab when a link opens it in the background", "", "browser.tabs.loadInBackground", true, true)]),
    home: () => radioScreen("Homepage", "When Firefox starts", [["Open on homepage", 1], ["Open the last tabs", 3]], () => P.getIntPref("browser.startup.page", 1), (v) => P.setIntPref("browser.startup.page", +v))(),
    passwords: () => { const b = prefScreen("Passwords", "", [ptg("Save passwords", "Ask to save logins for websites", "signon.rememberSignons", true), ptg("Autofill passwords", "Fill saved logins into forms", "signon.autofillForms", true), () => setRow("Saved logins", "", () => { win.vfCloseScreens(); openURL("about:logins"); })])(); return b; },
    autofill: prefScreen("Autofill", "", [ptg("Save and autofill addresses", "Includes phone numbers and email", "extensions.formautofill.addresses.enabled", true), ptg("Save and autofill payment methods", "", "extensions.formautofill.creditCards.enabled", true)]),
    access: () => radioScreen("Accessibility", "Minimum text size on web pages", [["Automatic", 0], ["Small", 12], ["Medium", 16], ["Large", 20], ["Extra large", 24]], () => P.getIntPref("font.minimum-size.x-western", 0), (v) => P.setIntPref("font.minimum-size.x-western", +v))(),
    lang: () => radioScreen("Language", "Preferred language for web pages", [["English (US)", "en-US, en"], ["Español", "es-ES, es, en"], ["Français", "fr, en"], ["Deutsch", "de, en"], ["Português", "pt-BR, pt, en"], ["Italiano", "it, en"], ["日本語", "ja, en"]], () => P.getStringPref("intl.accept_languages", "en-US, en"), (v) => P.setStringPref("intl.accept_languages", String(v)))(),
    trans: prefScreen("Translations", "", [ptg("Offer to translate pages", "Detect other languages and offer a translation", "browser.translations.automaticallyPopup", true), ptg("Translations", "Turn the translation feature on or off", "browser.translations.enable", true)]),
    priv: prefScreen("Private browsing", "", [ptg("Always use private browsing", "Takes effect after restart", "browser.privatebrowsing.autostart", false), ptg("Tell websites not to track me", "Send the Do Not Track signal", "privacy.donottrackheader.enabled", false), ptg("Global Privacy Control", "Opt out of the sale and sharing of data", "privacy.globalprivacycontrol.enabled", false)]),
    site: prefScreen("Site settings", "", [askBlock("Camera", "permissions.default.camera"), askBlock("Microphone", "permissions.default.microphone"), askBlock("Location", "permissions.default.geo"), askBlock("Notifications", "permissions.default.desktop-notification"),
      () => setRow("Autoplay", ({ 0: "Allow audio and video", 1: "Block audio only", 5: "Block audio and video" })[P.getIntPref("media.autoplay.default", 1)] || "Block audio only", () => pushScreen(radioScreen("Autoplay", "", [["Allow audio and video", 0], ["Block audio only", 1], ["Block audio and video", 5]], () => P.getIntPref("media.autoplay.default", 1), (v) => P.setIntPref("media.autoplay.default", +v)))),
      ptg("Block pop-up windows", "", "dom.disable_open_during_load", true)]),
    dl: prefScreen("Download settings", "", [ptg("Ask where to save files", "Otherwise saves to Downloads", "browser.download.useDownloadDir", true, true), ptg("Open downloaded files when finished", "", "browser.download.alwaysOpenPanel", true)]),
    ext: addonsScreen,
  };
  async function settingsScreen(filter) {
    const body = h("div", { class: "body" });
    let eng = "Google"; try { await searchSvc.init(); eng = searchSvc.defaultEngine.name; } catch (e) {}
    const items = [
      ["hdr", "General"],
      ["Search", eng, () => pushScreen(subScreens.search)],
      ["Tabs", "Close manually", () => pushScreen(subScreens.tabs)],
      ["Homepage", (P.getIntPref("browser.startup.page", 1) === 3 ? "Open the last tabs" : "Open on homepage"), () => pushScreen(subScreens.home)],
      ["Customize", settingsDesc.theme(), () => pushScreen(radioScreen("Customize", "Website appearance", [["Light", 1], ["Dark", 0], ["Follow device theme", 2]], () => P.getIntPref("layout.css.prefers-color-scheme.content-override", 2), (v) => P.setIntPref("layout.css.prefers-color-scheme.content-override", +v)))],
      ["Passwords", "", () => pushScreen(subScreens.passwords)],
      ["Autofill", "", () => pushScreen(subScreens.autofill)],
      ["Accessibility", "", () => pushScreen(subScreens.access)],
      ["Language", "", () => pushScreen(subScreens.lang)],
      ["Translations", "", () => pushScreen(subScreens.trans)],
      ["hdr", "Privacy and security"],
      ["Private browsing", "", () => pushScreen(subScreens.priv)],
      ["HTTPS-Only Mode", settingsDesc.https(), () => pushScreen(radioScreen("HTTPS-Only Mode", "Secure connections only", [["On", true, "Ask before using insecure sites"], ["Off", false]], () => P.getBoolPref("dom.security.https_only_mode", false), (v) => P.setBoolPref("dom.security.https_only_mode", v === true || v === "true")))],
      ["DNS over HTTPS", settingsDesc.doh(), () => pushScreen(radioScreen("DNS over HTTPS", "Protection level", [["Default Protection", 0], ["Increased Protection", 2], ["Max Protection", 3], ["Off", 5]], () => P.getIntPref("network.trr.mode", 0), (v) => P.setIntPref("network.trr.mode", +v)))],
      ["Enhanced Tracking Protection", settingsDesc.etp(), () => pushScreen(radioScreen("Enhanced Tracking Protection", "Choose what to block", [["Standard", "standard", "Blocks fewer trackers. Pages load normally."], ["Strict", "strict", "Blocks more trackers. Some pages may not work."]], () => P.getStringPref("browser.contentblocking.category", "standard"), (v) => P.setStringPref("browser.contentblocking.category", String(v))))],
      ["Site settings", "", () => pushScreen(subScreens.site)],
      ["Delete browsing data", "", () => pushScreen(deleteDataScreen)],
      ["Delete browsing data on quit", settingsDesc.quit(), () => pushScreen(radioScreen("Delete browsing data on quit", "", [["On", true], ["Off", false]], () => P.getBoolPref("privacy.sanitize.sanitizeOnShutdown", false), (v) => P.setBoolPref("privacy.sanitize.sanitizeOnShutdown", v === true || v === "true")))],
      ["Notifications", settingsDesc.notif(), () => pushScreen(radioScreen("Notifications", "Websites asking to send notifications", [["Ask to allow", 0], ["Blocked", 2]], () => P.getIntPref("permissions.default.desktop-notification", 0), (v) => P.setIntPref("permissions.default.desktop-notification", +v)))],
      ["Data collection", "", () => pushScreen(() => { const body2 = h("div", { class: "body" }); body2.append(toggleRow("Usage and technical data", "Shares performance and hardware info with Mozilla.", () => P.getBoolPref("datareporting.healthreport.uploadEnabled", true), (v) => P.setBoolPref("datareporting.healthreport.uploadEnabled", v))); return { title: "Data collection", body: body2 }; })],
      ["hdr", "Advanced"],
      ["Extensions", "", () => pushScreen(subScreens.ext)],
      ["Download Settings", "", () => pushScreen(subScreens.dl)],
      ["hdr", "Other"],
      ["Search engines", "Add or remove engines", link("about:preferences#search")],
      ["Appearance and themes", "Colours, fonts and themes", link("about:preferences#general")],
      ["Network settings", "Proxy and connection", link("about:preferences#general")],
      ["Import browser data", "", link("about:preferences#general")],
      ["Backup", "", link("about:preferences#sync")],
      ["Certificates", "", link("about:preferences#privacy")],
      ["Firefox Labs", "", link("about:preferences#experimental")],
      ["Password manager", "", link("about:logins")],
      ["Troubleshooting information", "", link("about:support")],
      ["Advanced configuration", "about:config", link("about:config")],
      ["hdr", "About"],
      ["About Firefox", "Version " + Services.appinfo.version, link("about:support")],
    ];
    const signin = h("div", { class: "card", onclick: link("about:preferences#sync") }, h("div", { style: `width:${64 * U}px;height:${64 * U}px;border-radius:50%;background:linear-gradient(135deg,#7b4dff,#3ad0ff);flex:none` }), h("div", {}, h("div", { style: `font-size:${19 * U}px` }, "Sign in"), h("div", { style: `font-size:${15 * U}px;color:#cac4d0;margin-top:${6 * U}px` }, "Sync tabs, bookmarks, passwords, and more.")));
    if (!filter) body.append(signin);
    let hdr = null;
    for (const it of items) {
      if (it[0] === "hdr") { hdr = h("div", { class: "hd" }, it[1]); if (!filter) body.append(hdr); continue; }
      if (filter && !it[0].toLowerCase().includes(filter.toLowerCase())) continue;
      body.append(setRow(it[0], it[1], it[2]));
    }
    return { title: "Settings", body, actions: [{ icon: "search", fn: () => { const q = win.prompt("Search settings"); if (q != null) settingsScreen(q).then((s) => replaceScreen(() => s)); } }] };
  }
  function deleteDataScreen() {
    const body = h("div", { class: "body" }); const C = Ci.nsIClearDataService;
    const opts = [["Browsing history", C.CLEAR_HISTORY | C.CLEAR_FORM_DATA, true], ["Cookies and site data", C.CLEAR_COOKIES | C.CLEAR_DOM_STORAGES, true], ["Cached images and files", C.CLEAR_ALL_CACHES, true], ["Downloads", C.CLEAR_DOWNLOADS, false]];
    const checks = opts.map((o) => ({ on: o[2] }));
    opts.forEach((o, i) => { const s = swt(checks[i].on); body.append(setRow(o[0], "", () => { checks[i].on = !checks[i].on; s.classList.toggle("on", checks[i].on); }, s)); });
    body.append(h("div", { class: "btn", onclick: () => confirmBox("Delete the selected browsing data?", "Delete", () => { const flags = opts.reduce((a, o, i) => a | (checks[i].on ? o[1] : 0), 0); if (!flags) return; Services.clearData.deleteData(flags, { onDataDeleted() { say("Browsing data deleted"); } }); }) }, "Delete browsing data"));
    return { title: "Delete browsing data", body };
  }
  win.vfScreens = {
    history: () => pushScreen(() => historyScreen(false)),
    bookmarks: () => pushScreen(() => bookmarksScreen(null)),
    downloads: () => pushScreen(downloadsScreen),
    addons: () => pushScreen(addonsScreen),
    settings: async () => { const s = await settingsScreen(); pushScreen(() => s); },
  };


  // ======================= Reader view: Fenix-style "Customize Reader View" bar =======================
  const isReader = () => (gBrowser.currentURI.spec || "").startsWith("about:reader");
  try { if (!P.prefHasUserValue("reader.color_scheme")) P.setStringPref("reader.color_scheme", "dark"); try { P.setBoolPref("narrate.enabled", false); } catch (e) {} if (!P.prefHasUserValue("reader.font_size")) P.setIntPref("reader.font_size", 3); if (!P.prefHasUserValue("reader.font_type")) P.setStringPref("reader.font_type", "serif"); } catch (e) {}
  doc.documentElement.append(h("style", { id: "vf-style4" }, `
    #vf-reader { position:fixed; left:0; right:0; bottom:0; z-index:2147483100; background:#1d1b1f; display:none; padding:${22 * U}px ${18 * U}px ${18 * U}px; border-radius:${16 * U}px ${16 * U}px 0 0; box-shadow:0 -4px 20px rgba(0,0,0,.5); }
    #vf-reader.on { display:block; }
    #vf-reader .r1, #vf-reader .r2, #vf-reader .r3 { display:flex; align-items:center; }
    #vf-reader .r1 { justify-content:space-around; font-size:${26 * U}px; padding:${6 * U}px 0 ${24 * U}px; }
    #vf-reader .r1 div { padding:${6 * U}px ${16 * U}px; color:#e6e1e5; } #vf-reader .r1 div.sel { color:#ab8afa; }
    #vf-reader .r2 { justify-content:space-around; padding-bottom:${22 * U}px; }
    #vf-reader .r2 div { width:${70 * U}px; height:${46 * U}px; display:flex; align-items:center; justify-content:center; font-size:${40 * U}px; line-height:1; color:#e6e1e5; border-radius:${10 * U}px; }
    #vf-reader .r2 div:active { background:rgba(255,255,255,.1); }
    #vf-reader .r3 { gap:${12 * U}px; }
    #vf-reader .r3 div { flex:1; height:${56 * U}px; border-radius:${10 * U}px; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:${14 * U}px; border:${2 * U}px solid transparent; box-sizing:border-box; }
    #vf-reader .r3 div.sel { border-color:#ab8afa; }
  `));
  const readerBar = h("div", { id: "vf-reader" }); doc.documentElement.append(readerBar);

  const FSIZE = [13, 15, 17, 19, 21, 23, 25, 28, 32];
  function applyReader() {
    try {
      const b = gBrowser.selectedBrowser; if (!(b.currentURI.spec || "").startsWith("about:reader")) return;
      const cfg = { cs: P.getStringPref("reader.color_scheme", "dark"), ft: P.getStringPref("reader.font_type", "serif"), px: FSIZE[Math.min(9, Math.max(1, P.getIntPref("reader.font_size", 3))) - 1] };
      const code = `(function(c){var d=content.document;if(!d||!d.body)return;var b=d.body;["dark","light","sepia","auto","serif","sans-serif"].forEach(function(k){b.classList.remove(k)});b.classList.add(c.cs);b.classList.add(c.ft);var st=d.getElementById("vf-rd");if(!st){st=d.createElement("style");st.id="vf-rd";d.documentElement.appendChild(st)}st.textContent="body .content,body .container .content{font-size:"+c.px+"px !important}"})(${JSON.stringify(cfg)});`;
      b.messageManager.loadFrameScript("data:application/javascript," + encodeURIComponent(code), false);
    } catch (e) {}
  }
  gBrowser.addTabsProgressListener({ onStateChange(br, wp, req, flags) { if ((flags & Ci.nsIWebProgressListener.STATE_STOP) && (flags & Ci.nsIWebProgressListener.STATE_IS_WINDOW) && br === gBrowser.selectedBrowser) { setTimeout(applyReader, 300); setTimeout(applyReader, 1200); } } });
  const rSet = (name, val) => { P.setStringPref("reader." + name, val); applyReader(); openReaderBar(); };
  function openReaderBar() {
    readerBar.textContent = "";
    const ft = P.getStringPref("reader.font_type", "serif"), cs = P.getStringPref("reader.color_scheme", "dark"), fs = P.getIntPref("reader.font_size", 5);
    const cls = (c, on) => (on ? c + " sel" : c);
    readerBar.append(
      h("div", { class: "r1" }, h("div", { class: ft === "sans-serif" ? "sel" : "", style: "font-family:sans-serif", onclick: () => rSet("font_type", "sans-serif") }, "Sans serif"), h("div", { class: ft === "serif" ? "sel" : "", style: "font-family:serif", onclick: () => rSet("font_type", "serif") }, "Serif")),
      h("div", { class: "r2" }, h("div", { onclick: () => { P.setIntPref("reader.font_size", Math.max(1, fs - 1)); applyReader(); openReaderBar(); } }, "−"), h("div", { onclick: () => { P.setIntPref("reader.font_size", Math.min(9, fs + 1)); applyReader(); openReaderBar(); } }, "+")),
      h("div", { class: "r3" }, h("div", { class: cs === "dark" ? "sel" : "", style: "background:#312f33;color:#e6e1e5", onclick: () => rSet("color_scheme", "dark") }, "Dark"), h("div", { class: cs === "sepia" ? "sel" : "", style: "background:#fbf0dc;color:#1d1b1f", onclick: () => rSet("color_scheme", "sepia") }, "Sepia"), h("div", { class: cs === "light" ? "sel" : "", style: "background:#f0f0f4;color:#1d1b1f", onclick: () => rSet("color_scheme", "light") }, "Light")));
    readerBar.classList.add("on");
  }
  // tapping the page or switching tabs closes the bar
  gBrowser.tabpanels.addEventListener("click", () => readerBar.classList.remove("on"), true);
  gBrowser.tabContainer.addEventListener("TabSelect", () => readerBar.classList.remove("on"));


  // ======================= Right-edge swipe = Back (finger on the right edge, drag left) =======================
  doc.documentElement.append(h("style", { id: "vf-style5" }, `#vf-edge { position:fixed; z-index:2147483600; width:${44 * U}px; height:${44 * U}px; margin-top:${-22 * U}px; border-radius:50%; background:#312f33; box-shadow:0 2px 8px rgba(0,0,0,.5); display:none; align-items:center; justify-content:center; color:#e6e1e5; pointer-events:none; } #vf-edge.on { display:flex; } #vf-edge.go { background:#ab8afa; color:#1d1b1f; }`));
  const edgeEl = h("div", { id: "vf-edge" }, ic("back")); doc.documentElement.append(edgeEl);
  function goBackSmart() {
    if (modal.classList.contains("on")) { modal.classList.remove("on"); return; }
    if (topPanel.classList.contains("on")) { topPanel.classList.remove("on"); return; }
    if (readerBar.classList.contains("on")) { readerBar.classList.remove("on"); return; }
    if (wrap.classList.contains("on")) { closeSheet(); return; }
    if (stack.length) { popScreen(); return; }
    if (tray.classList.contains("on")) { closeTray(); return; }
    if (gBrowser.canGoBack) gBrowser.goBack();
  }
  win.vfBackSmart = goBackSmart;
  { const EDGE = 28, NEED = 110; let tid = null, x0 = 0, y0 = 0, act = false;
    const prog = (e) => { const t = [...e.touches].find((x) => x.identifier === tid) || [...e.changedTouches].find((x) => x.identifier === tid); return t; };
    win.addEventListener("touchstart", (e) => { if (e.touches.length !== 1) { tid = null; return; } const t = e.touches[0]; if (t.clientX >= win.innerWidth - EDGE) { tid = t.identifier; x0 = t.clientX; y0 = t.clientY; act = false; } else tid = null; }, { capture: true, passive: true });
    win.addEventListener("touchmove", (e) => { if (tid === null) return; const t = prog(e); if (!t) return; const dx = x0 - t.clientX, dy = Math.abs(t.clientY - y0);
      if (!act) { if (dx > 10 && dx > dy) act = true; else if (dy > 24 && dy > dx) { tid = null; return; } }
      if (act) { const p = Math.min(1, dx / NEED); edgeEl.classList.add("on"); edgeEl.classList.toggle("go", p >= 1); edgeEl.style.top = Math.max(60, Math.min(win.innerHeight - 60, t.clientY)) + "px"; edgeEl.style.right = (-44 + p * 76) + "px"; edgeEl.style.opacity = String(0.3 + 0.7 * p); } }, { capture: true, passive: true });
    const done = (e) => { if (tid === null) return; const t = prog(e); const ok = act && t && (x0 - t.clientX) >= NEED && e.type === "touchend"; tid = null; act = false; edgeEl.classList.remove("on", "go"); edgeEl.style.right = "-44px"; if (ok) goBackSmart(); };
    win.addEventListener("touchend", done, { capture: true, passive: true }); win.addEventListener("touchcancel", done, { capture: true, passive: true }); }

  // ---------- dev hook: only active while <profile>/chrome/vf-dev exists. Commands are read from /tmp/vf-cmd. ----------
  (async () => {
    const marker = chromeDir.clone(); marker.append("vf-dev");
    if (!marker.exists()) return;
    setInterval(async () => {
      try {
        if (!(await IOUtils.exists("/tmp/vf-cmd"))) return;
        const cmd = (await IOUtils.readUTF8("/tmp/vf-cmd")).trim();
        await IOUtils.remove("/tmp/vf-cmd");
        if (cmd === "tray") openTray(); else if (cmd === "sheet") openSheet(); else if (cmd === "close") { closeTray(); closeSheet(); modal.classList.remove("on"); topPanel.classList.remove("on"); }
        else if (cmd.startsWith("open ")) openURL(cmd.slice(5));
        else if (cmd === "newtab") newTab();
        else if (cmd.startsWith("view ")) { setView(cmd.slice(5)); }
        else if (cmd === "mkgroup") { const t = tabs(); if (t.length >= 2) gBrowser.addTabGroup([t[0], t[1]], { label: "Research" }); buildTray(); }
        else if (cmd === "trk") { (async () => { try { const db = Cc["@mozilla.org/tracking-db-service;1"].getService(Ci.nsITrackingDBService); const now = Date.now(); const ev = await db.getEventsByDateRange(now - 7 * 86400e3, now); const sum = await db.sumAllEvents(); const first = await db.getEarliestRecordedDate(); dump("vegas-fenix trk: sum=" + sum + " ids=" + [db.TRACKERS_ID, db.TRACKING_COOKIES_ID, db.CRYPTOMINERS_ID, db.FINGERPRINTERS_ID, db.SOCIAL_ID] + " first=" + first + " week=" + JSON.stringify(ev.map(e => [e.getResultByName("type"), e.getResultByName("count")]).slice(0, 10)) + "\n"); } catch (e) { dump("vegas-fenix trk err: " + e + "\n"); } })(); }
        else if (cmd === "trackers") { openTrackers(); }
        else if (cmd === "traymenu") { menuOpen.v = true; buildTray(); }
        else if (cmd === "more") { openSheet(); moreOpen = true; buildSheet(); }
        else if (cmd === "site") { openSiteInfo(); }
        else if (cmd.startsWith("modal ")) { showModal(cmd.slice(6), [["Open link in new tab", () => {}], ["Copy link", () => {}]]); }
        else if (cmd === "find") { gBrowser.getFindBar().then((fb) => { fb.onFindCommand(); fb._findField.value = "firefox"; fb._find("firefox"); }); }
        else if (cmd === "hidebar") { setBar(true); }
        else if (cmd.startsWith("type ")) { win.gURLBar.focus(); win.gURLBar.search(cmd.slice(5)); }
        else if (cmd === "viewdom") { const p = win.gURLBar.view.panel; const o = []; const walk = (e, d) => { if (d > 6) return; o.push("  ".repeat(d) + e.localName + (e.id ? "#" + e.id : "") + (e.className && e.className.baseVal === undefined ? "." + String(e.className).split(" ").join(".") : "") + " " + Math.round(e.getBoundingClientRect().width) + "x" + Math.round(e.getBoundingClientRect().height)); for (const c of [...e.children].slice(0, 3)) walk(c, d + 1); }; walk(p, 0); const cs = win.getComputedStyle(p); dump("vegas-fenix viewdom: pos=" + cs.position + " left=" + cs.left + " right=" + cs.right + " width=" + cs.width + " zoom=" + cs.zoom + " inline=" + p.getAttribute("style") + " parent=" + p.parentElement.localName + "#" + p.parentElement.id + " top=" + cs.top + " bg=" + cs.backgroundColor + " zoom=" + cs.zoom + "\n" + o.join("\n") + "\n"); }
        else if (cmd === "sheets") { const o = []; for (const ss of doc.styleSheets) { let n = -1, last = ""; try { n = ss.cssRules.length; last = ss.cssRules[n - 1] ? ss.cssRules[n - 1].cssText.slice(0, 60) : ""; } catch (e) {} if ((ss.href || "").includes("chrome") || (ss.href || "").includes("userChrome")) o.push((ss.href || "inline") + " rules=" + n + " last=" + last); } dump("vegas-fenix sheets: " + o.join(" || ") + "\n"); }
        else if (cmd === "bis") { const cs = win.getComputedStyle(doc.documentElement); const o = []; for (let i = 1; i < 60; i++) if (cs.getPropertyValue("--t" + i).trim()) o.push(i); dump("vegas-fenix bis: tabsize=" + cs.tabSize + " pill=" + cs.getPropertyValue("--vf-pill") + " order=" + win.getComputedStyle(doc.getElementById("navigator-toolbox")).order + "\n"); }
        else if (cmd === "evc") { dump("vegas-fenix evc: " + JSON.stringify(evc) + "\n"); }
        else if (cmd === "rdrdom") { gBrowser.selectedBrowser.messageManager.loadFrameScript("data:application/javascript," + encodeURIComponent('(function(){var d=content.document,o=[];var e=d.querySelector(".moz-reader-content p")||d.querySelector("p");while(e&&e!==d.documentElement){var cs=content.getComputedStyle(e);o.push(e.tagName+"#"+e.id+"."+e.className+" fs="+cs.fontSize+" ml="+cs.marginLeft+" pl="+cs.paddingLeft+" w="+cs.width+" mw="+cs.maxWidth);e=e.parentElement}dump("vegas-fenix RD "+o.join(" | ")+"\\n")})()'), false); }
        else if (cmd === "stack") { for (const [x, y] of [[470, 20], [300, 36], [520, 66]]) { const o = doc.elementsFromPoint(x, y).slice(0, 9).map((e) => { const c = win.getComputedStyle(e); return e.localName + "#" + e.id + "." + String(e.className).split(" ")[0] + " bg=" + c.backgroundColor + " img=" + (c.backgroundImage || "").slice(0, 20) + " op=" + c.opacity; }); dump("vegas-fenix STACK " + x + "," + y + ": " + o.join(" | ") + "\n"); } }
        else if (cmd === "ub") { const u = win.gURLBar.textbox || win.gURLBar; const sw = u.querySelector(".searchmode-switcher"); dump("vegas-fenix UB attrs=" + [...u.attributes].map((a) => a.name + "=" + a.value).join(",") + " focusedProp=" + win.gURLBar.focused + " sw=" + (sw ? win.getComputedStyle(sw).display + " inl=" + sw.style.display + " w=" + sw.getBoundingClientRect().width + " x=" + sw.getBoundingClientRect().x + " y=" + sw.getBoundingClientRect().y + " op=" + win.getComputedStyle(sw).opacity + " vis=" + win.getComputedStyle(sw).visibility + " pos=" + win.getComputedStyle(sw).position + " hidden=" + sw.hidden + " idx=" + sw.parentNode.className + " ti=" + (u.querySelector(".trust-icon-container") ? win.getComputedStyle(u.querySelector(".trust-icon-container")).display : "n") : "none") + "\n"); }
        else if (cmd === "rdr") { const b = doc.getElementById("reader-mode-button"); dump("vegas-fenix rdr: hidden=" + (b && b.hidden) + " attrs=" + (b && [...b.attributes].map((a) => a.name + "=" + a.value).join(",")) + " isArticle=" + gBrowser.selectedBrowser.isArticle + " parse=" + Services.prefs.getBoolPref("reader.parse-on-load.enabled", null) + " pr=" + (b && b.parentNode && b.parentNode.id) + " disp=" + win.getComputedStyle(b).display + " w=" + b.getBoundingClientRect().width + " x=" + b.getBoundingClientRect().x + " pdisp=" + win.getComputedStyle(b.parentNode).display + " pw=" + b.parentNode.getBoundingClientRect().width + " pvis=" + win.getComputedStyle(b.parentNode).visibility + " op=" + win.getComputedStyle(b).opacity + " li=" + win.getComputedStyle(b).listStyleImage + "\n"); }
        else if (cmd.startsWith("js ")) { try { dump("vegas-fenix js: " + String((0, eval)(cmd.slice(3))) + "\n"); } catch (e) { dump("vegas-fenix js err: " + e + "\n"); } }
        else if (cmd.startsWith("screen ")) { win.vfScreens[cmd.slice(7)](); }
        else if (cmd === "uri") { dump("vegas-fenix uri: " + gBrowser.currentURI.spec + " | " + win.gURLBar.value + " | attr " + doc.documentElement.hasAttribute("vf-home") + " | " + win.gURLBar.inputField.getAttribute("placeholder") + "\n"); }
        else if (cmd === "dom") { const u=win.gURLBar.textbox||win.gURLBar; const o=[]; for (const e of u.querySelectorAll("*")) { const c=win.getComputedStyle(e); const r=e.getBoundingClientRect(); if (r.width>0) o.push((e.id||e.className||e.localName)+"["+Math.round(r.width)+"x"+Math.round(r.height)+" bg="+c.backgroundColor+"]"); } dump("vegas-fenix dom: "+o.join(" ; ")+"\n"); }
        else if (cmd === "bg2") { const u=win.gURLBar.textbox||win.gURLBar; const out=[]; for (const e of [u, ...u.querySelectorAll("*")]) { const c=win.getComputedStyle(e); const bg=c.backgroundColor; if (bg!=="rgba(0, 0, 0, 0)") out.push((e.id||e.className||e.localName)+" "+bg); } dump("vegas-fenix bg2: "+out.join(" | ")+"\n"); }
        else if (cmd === "bg") { const g=(id)=>{const e=doc.getElementById(id); if(!e) return id+" missing"; const c=win.getComputedStyle(e); return id+" "+c.backgroundColor+" "+c.backgroundImage+" op "+c.opacity;}; dump("vegas-fenix bg: "+["urlbar","urlbar-background","urlbar-input-container","urlbar-container","nav-bar"].map(g).join(" | ")+"\n"); }
        else if (cmd.startsWith("ptr ")) { ptrShow(+cmd.slice(4) * U); }
        else if (cmd === "ptrspin") { ptrEl.classList.add("spin"); }
        else if (cmd === "fs") { const i = win.gURLBar.inputField; const cs = win.getComputedStyle(i); dump("vegas-fenix fs: input " + cs.fontSize + " zoom-cont " + win.getComputedStyle(doc.getElementById("urlbar-container")).zoom + " urlbar " + win.getComputedStyle(win.gURLBar).fontSize + " innerWidth " + win.innerWidth + " dpr " + win.devicePixelRatio + " U " + U + "\n"); }
      } catch (e) { dump("vegas-fenix dev: " + e + "\n"); }
    }, 500);
  })();
  win.vegasFenixApi = { openTray, closeTray, openSheet, closeSheet, say };
})();
