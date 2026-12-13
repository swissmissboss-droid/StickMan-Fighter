#!/usr/bin/env python3
"""Verified source transforms for the single-file StickMan Fighter build."""
from pathlib import Path
import sys


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Patch stopped: expected one {label} anchor, found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: patch_game.py path/to/index.html")

    target = Path(sys.argv[1])
    html = target.read_text(encoding="utf-8")

    # Temporary build diagnostic: locate the existing combo/damage bonus logic.
    import re
    for term in ("combo", "streak", "damageBonus", "damageMult", "hitChain"):
        matches = list(re.finditer(term, html, re.IGNORECASE))
        print(f"DIAGNOSTIC {term}: {len(matches)} matches")
        for match in matches[:12]:
            start = max(0, match.start() - 180)
            end = min(len(html), match.end() + 260)
            print("DIAGNOSTIC CONTEXT:", re.sub(r"\\s+", " ", html[start:end]))

    html = replace_once(
        html,
        '          this.isAI = Boolean(options.isAI);',
        '          this.fighterClass = options.fighterClass || "balanced";\n'
        '          this.isAI = Boolean(options.isAI);',
        "fighter-class default",
    )

    html = replace_once(
        html,
        '          const zoneMult = zone === "head" ? 1.25 : zone === "body" ? 1.0 : 0.85;\n'
        '          const baseDamage = (damageMap[moveName] || 5) * zoneMult;',
        '          const attackerClass = attacker && attacker.fighterClass || "balanced";\n'
        '          const classStrikeScale = attackerClass === "striker" ? 1.15 : (attackerClass === "grappler" ? 0.90 : 1);\n'
        '          const zoneMult = (zone === "head" ? 1.25 : zone === "body" ? 1.0 : 0.85) * classStrikeScale;\n'
        '          const baseDamage = (damageMap[moveName] || 5) * zoneMult;',
        "strike class multiplier",
    )

    html = replace_once(
        html,
        '          const dmg = isHipThrow ? 12 : 11;',
        '          const throwClass = attacker && attacker.fighterClass || "balanced";\n'
        '          const throwScale = throwClass === "grappler" ? 1.25 : (throwClass === "striker" ? 0.85 : 1);\n'
        '          const dmg = (isHipThrow ? 12 : 11) * throwScale;',
        "throw class multiplier",
    )

    html = replace_once(
        html,
        '          this.throwAirborne = false;\n'
        '          // A player-controlled fighter stays down until input or a landed hit.',
        '          this.throwAirborne = false;\n'
        '          this.throwHoldTimer = 0;\n'
        '          this.throwSource = null;\n'
        '          // A player-controlled fighter stays down until input or a landed hit.',
        "throw hold reset state",
    )

    html = replace_once(
        html,
        '          // Advance hitstun recoil timer\n'
        '          if (this.hitstunTimer > 0) {\n'
        '            this.hitstunTimer = Math.max(0, this.hitstunTimer - dt);\n'
        '          }',
        '          // Advance hitstun recoil timer\n'
        '          if (this.hitstunTimer > 0) {\n'
        '            this.hitstunTimer = Math.max(0, this.hitstunTimer - dt);\n'
        '          }\n'
        '\n'
        '          // Brief, deliberately arcade-like overhead lift before the mat impact.\n'
        '          if (this.throwHoldTimer > 0) {\n'
        '            this.throwHoldTimer = Math.max(0, this.throwHoldTimer - dt);\n'
        '            if (this.throwHoldTimer > 0 && this.throwSource) {\n'
        '              const liftScale = getArenaScale();\n'
        '              this.x = this.throwSource.x + this.throwSource.facing * 28 * liftScale;\n'
        '              this.y = this.throwSource.y + 78 * liftScale;\n'
        '              this.vx = 0;\n'
        '              this.vy = 0;\n'
        '            } else if (this.throwSource) {\n'
        '              const releaseScale = getArenaScale();\n'
        '              this.x = this.throwSource.x + this.throwSource.facing * 54 * releaseScale;\n'
        '              this.vx = this.throwSource.facing * 260 * releaseScale;\n'
        '              this.vy = 0;\n'
        '              this.throwSource = null;\n'
        '            }\n'
        '          }',
        "arcade throw lift timer",
    )

    html = replace_once(
        html,
        '          // Vertical physics (Jump & Gravity)\n'
        '          if (!this.grounded) {',
        '          // Vertical physics (Jump & Gravity). Pause gravity during the short visual lift.\n'
        '          if (!this.grounded && this.throwHoldTimer <= 0) {',
        "lift gravity gate",
    )

    html = replace_once(
        html,
        '              if (this.throwAirborne) this.throwAirborne = false;',
        '              if (this.throwAirborne) {\n'
        '                this.throwAirborne = false;\n'
        '                this.throwHoldTimer = 0;\n'
        '                this.throwSource = null;\n'
        '              }',
        "clear lift state on landing",
    )

    html = replace_once(
        html,
        '          this.throwAirborne = true;\n'
        '          this.throwImpactPending = true;',
        '          this.throwAirborne = true;\n'
        '          this.throwHoldTimer = 0.22;\n'
        '          this.throwSource = attacker;\n'
        '          this.throwImpactPending = true;',
        "start arcade lift",
    )

    picker_code = '''
      let selectedFighterClass = "balanced";
      const classPickerStyle = document.createElement("style");
      classPickerStyle.textContent = [
        ".fighter-class-picker{width:min(100%,540px);margin:18px auto 15px}",
        ".fighter-class-heading{margin-bottom:9px;color:#cbd5e1;font-size:10px;font-weight:900;letter-spacing:.16em}",
        ".fighter-class-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}",
        ".fighter-class-choice{min-width:0;padding:11px 9px;border:1px solid rgba(255,255,255,.16);border-radius:12px;background:rgba(255,255,255,.045);color:#f8fafc;font:inherit;text-align:left;cursor:pointer;transition:background .15s,border-color .15s,transform .15s}",
        ".fighter-class-choice:hover{background:rgba(255,255,255,.09);transform:translateY(-1px)}",
        ".fighter-class-choice[aria-pressed=true]{border-color:#f87171;background:rgba(220,38,38,.16);box-shadow:0 0 0 1px rgba(248,113,113,.18) inset}",
        ".fighter-class-name{display:block;margin-bottom:5px;font-size:12px;font-weight:950;letter-spacing:.06em}",
        ".fighter-class-desc{display:block;min-height:29px;color:#cbd5e1;font-size:10px;line-height:1.35}",
        ".fighter-class-trade{display:block;margin-top:6px;color:#fca5a5;font-size:9px;font-weight:850;letter-spacing:.04em}",
        "@media(max-width:640px){.fighter-class-picker{margin:14px auto 12px}.fighter-class-grid{grid-template-columns:1fr;gap:6px}.fighter-class-choice{display:grid;grid-template-columns:92px 1fr;column-gap:8px;align-items:center;padding:9px 10px}.fighter-class-name{grid-row:span 2;margin:0}.fighter-class-desc{min-height:0}.fighter-class-trade{margin-top:2px}}"
      ].join("\\n");
      document.head.appendChild(classPickerStyle);

      const classPickerEl = document.createElement("section");
      classPickerEl.className = "fighter-class-picker";
      classPickerEl.setAttribute("aria-label", "Choose your fighter class");
      classPickerEl.innerHTML = [
        '<div class="fighter-class-heading">CHOOSE YOUR FIGHTER CLASS</div>',
        '<div class="fighter-class-grid">',
        '<button class="fighter-class-choice" type="button" data-class="striker" aria-pressed="false"><span class="fighter-class-name">STRIKER</span><span class="fighter-class-desc">Stronger strikes.</span><span class="fighter-class-trade">STRIKES +15% · THROWS -15%</span></button>',
        '<button class="fighter-class-choice" type="button" data-class="grappler" aria-pressed="false"><span class="fighter-class-name">GRAPPLER</span><span class="fighter-class-desc">The strongest class for throws.</span><span class="fighter-class-trade">THROWS +25% · STRIKES -10%</span></button>',
        '<button class="fighter-class-choice" type="button" data-class="balanced" aria-pressed="true"><span class="fighter-class-name">BALANCED</span><span class="fighter-class-desc">Even strength across every move.</span><span class="fighter-class-trade">NO MAJOR WEAKNESS</span></button>',
        '</div>'
      ].join("");
      const classChoiceButtons = Array.from(classPickerEl.querySelectorAll("[data-class]"));
      function refreshClassPicker() {
        for (const button of classChoiceButtons) {
          const active = button.dataset.class === selectedFighterClass;
          button.setAttribute("aria-pressed", String(active));
        }
      }
      for (const button of classChoiceButtons) {
        button.addEventListener("click", () => {
          selectedFighterClass = button.dataset.class;
          refreshClassPicker();
        });
      }
      const homePanelEl = homeScreenEl ? homeScreenEl.querySelector(".home-panel") : null;
      if (homePanelEl && playButtonEl) {
        homePanelEl.insertBefore(classPickerEl, playButtonEl);
      }
      refreshClassPicker();
'''
    html = replace_once(
        html,
        '      const gameContainerEl = document.getElementById("game-container");',
        '      const gameContainerEl = document.getElementById("game-container");\n' + picker_code,
        "home screen class picker",
    )

    html = replace_once(
        html,
        '        resetSparringRound();\n        gameStarted = true;',
        '        resetSparringRound();\n'
        '        if (onlineActive) {\n'
        '          player.isAI = false;\n'
        '          opponent.isAI = false;\n'
        '          player.fighterClass = onlineHostFighterClass;\n'
        '          opponent.fighterClass = onlineGuestFighterClass;\n'
        '        } else {\n'
        '          opponent.isAI = true;\n'
        '          player.fighterClass = selectedFighterClass;\n'
        '          opponent.fighterClass = "balanced";\n'
        '        }\n'
        '        gameStarted = true;',
        "apply local and online fighter roles",
    )

    backtick = chr(96)
    dollar = chr(36)
    old_hud = '        movePhaseEl.textContent = ' + backtick + dollar + '{stanceText} • ' + dollar + '{subText}' + dollar + '{comboText}' + backtick + ';'
    new_hud = '        movePhaseEl.textContent = ' + backtick + dollar + '{stanceText} • ' + dollar + '{subText}' + dollar + '{comboText} • ' + dollar + '{player.fighterClass.toUpperCase()} CLASS' + backtick + ';'
    html = replace_once(html, old_hud, new_hud, "show active class in HUD")


    html = replace_once(
        html,
        "</head>",
        '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0"></script>\n</head>',
        "pinned Supabase Realtime browser SDK",
    )

    online_panel_code = r"""
      const onlinePanelEl = document.createElement("section");
      onlinePanelEl.className = "online-panel";
      onlinePanelEl.innerHTML = [
        '<div class="online-panel-heading">ONLINE 2 PLAYER</div>',
        '<p class="online-panel-copy">Create a room and share its code, or join a room with a code.</p>',
        '<div class="online-room-actions">',
        '<button id="online-create-room" class="online-action-button" type="button">CREATE ROOM</button>',
        '<input id="online-room-code-input" class="online-room-code-input" type="text" inputmode="text" maxlength="14" autocomplete="off" spellcheck="false" placeholder="ENTER 14-CHARACTER CODE" aria-label="Room code">',
        '<button id="online-join-room" class="online-action-button secondary" type="button">JOIN ROOM</button>',
        '</div>',
        '<div id="online-room-code-row" class="online-room-code-row" hidden><span>ROOM CODE</span><strong id="online-room-code-value"></strong><button id="online-copy-room-code" type="button">COPY</button></div>',
        '<div id="online-room-status" class="online-room-status" role="status" aria-live="polite">Online mode is ready.</div>',
        '<button id="online-start-match" class="online-start-button" type="button" hidden>START ONLINE MATCH</button>',
        '<button id="online-leave-room" class="online-leave-button" type="button" hidden>LEAVE ROOM</button>',
        '<div class="online-room-note">Both players need this page open. Online matches use the same controls and best-of-three rules.</div>',
        '</section>'
      ].join("");
      const onlineStyleEl = document.createElement("style");
      onlineStyleEl.textContent = [
        "[hidden]{display:none !important}",
        ".online-panel{width:min(100%,540px);margin:12px auto 15px;padding:14px;border:1px solid rgba(148,163,184,.22);border-radius:14px;background:rgba(15,23,42,.42);text-align:left}",
        ".online-panel-heading{color:#f8fafc;font-size:11px;font-weight:950;letter-spacing:.16em;text-align:center}",
        ".online-panel-copy{margin:7px 0 10px;color:#cbd5e1;font-size:11px;line-height:1.4;text-align:center}",
        ".online-room-actions{display:grid;grid-template-columns:1fr 1fr;gap:7px}",
        ".online-action-button,.online-start-button,.online-leave-button{min-height:38px;border:1px solid rgba(248,250,252,.18);border-radius:9px;background:linear-gradient(135deg,#991b1b,#dc2626);color:white;font:inherit;font-size:10px;font-weight:950;letter-spacing:.06em;cursor:pointer}",
        ".online-action-button.secondary{background:rgba(255,255,255,.07)}",
        ".online-room-code-input{grid-column:1/-1;min-width:0;width:100%;padding:10px;border:1px solid rgba(148,163,184,.3);border-radius:8px;background:rgba(2,6,23,.7);color:#f8fafc;font:700 12px ui-monospace,monospace;letter-spacing:.11em;text-align:center;text-transform:uppercase}",
        ".online-room-code-row{display:flex;align-items:center;justify-content:center;gap:9px;margin-top:10px;color:#cbd5e1;font-size:9px;font-weight:800;letter-spacing:.1em}",
        ".online-room-code-row strong{color:#fff;font:900 13px ui-monospace,monospace;letter-spacing:.16em}",
        ".online-room-code-row button{padding:6px 9px;border:1px solid rgba(255,255,255,.2);border-radius:7px;background:rgba(255,255,255,.07);color:#fff;font:900 9px sans-serif;cursor:pointer}",
        ".online-room-status{margin-top:9px;color:#93c5fd;font-size:10px;line-height:1.4;text-align:center;min-height:14px}",
        ".online-start-button,.online-leave-button{display:block;width:100%;margin-top:9px}",
        ".online-start-button{background:linear-gradient(135deg,#166534,#16a34a)}",
        ".online-leave-button{background:rgba(255,255,255,.07)}",
        ".online-room-note{margin-top:8px;color:#94a3b8;font-size:9px;line-height:1.4;text-align:center}",
        ".online-panel button:disabled{opacity:.45;cursor:not-allowed}",
        "@media(max-width:640px){.online-panel{margin:10px auto;padding:11px}.online-room-actions{grid-template-columns:1fr 1fr}.online-room-code-input{grid-column:1/-1}}"
      ].join("\n");
      document.head.appendChild(onlineStyleEl);
      if (homePanelEl && playButtonEl) homePanelEl.insertBefore(onlinePanelEl, playButtonEl);
      const onlineCreateButton = onlinePanelEl.querySelector("#online-create-room");
      const onlineJoinButton = onlinePanelEl.querySelector("#online-join-room");
      const onlineCodeInput = onlinePanelEl.querySelector("#online-room-code-input");
      const onlineCodeRow = onlinePanelEl.querySelector("#online-room-code-row");
      const onlineCodeValue = onlinePanelEl.querySelector("#online-room-code-value");
      const onlineCopyButton = onlinePanelEl.querySelector("#online-copy-room-code");
      const onlineStatusEl = onlinePanelEl.querySelector("#online-room-status");
      const onlineStartButton = onlinePanelEl.querySelector("#online-start-match");
      const onlineLeaveButton = onlinePanelEl.querySelector("#online-leave-room");
"""
    html = replace_once(
        html,
        '      if (homePanelEl && playButtonEl) {\n        homePanelEl.insertBefore(classPickerEl, playButtonEl);\n      }\n      refreshClassPicker();\n',
        '      if (homePanelEl && playButtonEl) {\n        homePanelEl.insertBefore(classPickerEl, playButtonEl);\n      }\n      refreshClassPicker();\n' + online_panel_code,
        "online multiplayer room panel",
    )

    online_logic = r"""
      const STICKMAN_SUPABASE_URL = "https://xjhnvbzgupesxxuqwnye.supabase.co";
      const STICKMAN_SUPABASE_KEY = "sb_publishable_4sPNO0MIz73riHZcwsQIDQ_vm0kxLnY";
      const onlineClient = window.supabase && window.supabase.createClient
        ? window.supabase.createClient(STICKMAN_SUPABASE_URL, STICKMAN_SUPABASE_KEY, {
            auth: { persistSession: false, autoRefreshToken: false }
          })
        : null;
      let onlineActive = false;
      let onlineRole = null;
      let onlineRoomCode = "";
      let onlineChannel = null;
      let onlineClientId = "";
      let onlineHostClientId = "";
      let onlineGuestClientId = "";
      let onlineGuestConnected = false;
      let onlineStarted = false;
      let onlineStarting = false;
      let onlineHelloSent = false;
      let onlineHostFighterClass = "balanced";
      let onlineGuestFighterClass = "balanced";
      let onlineSnapshotTimer = 0;
      let onlineRenderTargets = null;
      const remoteHeldKeys = new Set();
      const ONLINE_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
      const ONLINE_CONTROL_CODES = new Set([
        "KeyA", "KeyD", "KeyS", "KeyW",
        "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"
      ]);

      function setOnlineStatus(message) {
        if (onlineStatusEl) onlineStatusEl.textContent = message;
      }

      function setOnlineControlsVisible(connected) {
        if (onlineCreateButton) onlineCreateButton.hidden = connected;
        if (onlineJoinButton) onlineJoinButton.hidden = connected;
        if (onlineCodeInput) onlineCodeInput.hidden = connected;
        if (onlineLeaveButton) onlineLeaveButton.hidden = !connected;
        if (onlineStartButton) {
          onlineStartButton.hidden = !(connected && onlineRole === "host" && onlineGuestConnected && !onlineStarted);
          onlineStartButton.disabled = !(onlineGuestConnected && !onlineStarted);
        }
        if (onlineCodeRow) onlineCodeRow.hidden = !connected;
      }

      function makeRoomCode() {
        const bytes = new Uint8Array(14);
        crypto.getRandomValues(bytes);
        return Array.from(bytes, value => ONLINE_CODE_ALPHABET[value % ONLINE_CODE_ALPHABET.length]).join("");
      }

      function sendOnlineEvent(eventName, payload) {
        if (!onlineChannel) return Promise.resolve("closed");
        return onlineChannel.send({
          type: "broadcast",
          event: eventName,
          payload: payload
        }).catch(error => {
          setOnlineStatus("Connection issue: " + (error && error.message ? error.message : "message could not be sent"));
          return "error";
        });
      }

      function presenceMembers() {
        if (!onlineChannel) return [];
        const state = onlineChannel.presenceState();
        return Object.values(state).flat();
      }

      function applyOnlinePresence() {
        if (!onlineChannel || !onlineActive) return;
        const members = presenceMembers();
        if (members.length > 2) {
          setOnlineStatus("That room already has two players. Join a different room.");
          cleanupOnlineRoom(false);
          return;
        }
        if (onlineRole === "host") {
          const guest = members.find(member => member && member.role === "guest");
          if (guest) {
            if (!onlineGuestClientId) onlineGuestClientId = guest.clientId || "";
            onlineGuestConnected = Boolean(onlineGuestClientId && guest.clientId === onlineGuestClientId);
            if (onlineGuestConnected) {
              onlineGuestFighterClass = guest.fighterClass || onlineGuestFighterClass;
              setOnlineStatus("PLAYER 2 CONNECTED. You can start the match.");
              sendOnlineEvent("lobby", {
                clientId: onlineClientId,
                hostClientId: onlineClientId,
                hostClass: onlineHostFighterClass
              });
            }
          } else if (onlineGuestConnected) {
            onlineGuestConnected = false;
            onlineGuestClientId = "";
            remoteHeldKeys.clear();
            setOnlineStatus("Player 2 disconnected. Waiting for a new player.");
          }
          setOnlineControlsVisible(true);
        } else if (onlineRole === "guest") {
          const host = members.find(member => member && member.role === "host");
          if (host && host.clientId) {
            onlineHostClientId = host.clientId;
            if (!onlineHelloSent) {
              onlineHelloSent = true;
              sendOnlineEvent("hello", {
                clientId: onlineClientId,
                fighterClass: selectedFighterClass
              });
            }
            setOnlineStatus("CONNECTED. Waiting for the host to start the match.");
          } else {
            setOnlineStatus("Waiting for the room host to reconnect...");
          }
          setOnlineControlsVisible(true);
        }
      }

      function cleanupOnlineRoom(clearStatus = true) {
        const oldChannel = onlineChannel;
        onlineChannel = null;
        if (oldChannel && onlineClient) onlineClient.removeChannel(oldChannel);
        onlineActive = false;
        onlineRole = null;
        onlineRoomCode = "";
        onlineClientId = "";
        onlineHostClientId = "";
        onlineGuestClientId = "";
        onlineGuestConnected = false;
        onlineStarted = false;
        onlineStarting = false;
        onlineHelloSent = false;
        onlineSnapshotTimer = 0;
        onlineRenderTargets = null;
        remoteHeldKeys.clear();
        if (opponent) opponent.isAI = true;
        if (onlineCreateButton) onlineCreateButton.disabled = false;
        if (onlineJoinButton) onlineJoinButton.disabled = false;
        setOnlineControlsVisible(false);
        if (onlineCodeValue) onlineCodeValue.textContent = "";
        if (clearStatus) setOnlineStatus("Online mode is ready.");
      }

      async function connectOnlineRoom(code, role) {
        if (!onlineClient) {
          setOnlineStatus("Online connection could not load. Refresh the page and try again.");
          return;
        }
        if (onlineChannel) cleanupOnlineRoom(false);
        onlineActive = true;
        onlineRole = role;
        onlineRoomCode = code;
        onlineClientId = crypto.randomUUID();
        onlineHostClientId = role === "host" ? onlineClientId : "";
        onlineHostFighterClass = role === "host" ? selectedFighterClass : "balanced";
        onlineGuestFighterClass = role === "guest" ? selectedFighterClass : "balanced";
        onlineGuestConnected = false;
        onlineStarted = false;
        onlineHelloSent = false;
        if (onlineCodeValue) onlineCodeValue.textContent = code;
        if (onlineCodeRow) onlineCodeRow.hidden = false;
        if (onlineCreateButton) onlineCreateButton.disabled = true;
        if (onlineJoinButton) onlineJoinButton.disabled = true;
        setOnlineStatus("Connecting to room...");
        setOnlineControlsVisible(true);

        const channel = onlineClient.channel("fight:" + code, {
          config: {
            private: true,
            presence: { key: onlineClientId },
            broadcast: { self: false, ack: false }
          }
        });
        onlineChannel = channel;

        channel.on("presence", { event: "sync" }, applyOnlinePresence);
        channel.on("broadcast", { event: "hello" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "host" || !data || !data.clientId) return;
          if (!onlineGuestClientId) onlineGuestClientId = data.clientId;
          if (data.clientId !== onlineGuestClientId) return;
          onlineGuestConnected = true;
          onlineGuestFighterClass = data.fighterClass || "balanced";
          setOnlineStatus("PLAYER 2 CONNECTED. You can start the match.");
          setOnlineControlsVisible(true);
          sendOnlineEvent("lobby", {
            clientId: onlineClientId,
            hostClientId: onlineClientId,
            hostClass: onlineHostFighterClass
          });
        });
        channel.on("broadcast", { event: "lobby" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "guest" || !data || data.clientId !== onlineHostClientId) return;
          onlineHostFighterClass = data.hostClass || "balanced";
          setOnlineStatus("CONNECTED. Waiting for the host to start the match.");
        });
        channel.on("broadcast", { event: "guest-class" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "host" || !data || data.clientId !== onlineGuestClientId) return;
          onlineGuestFighterClass = data.fighterClass || "balanced";
        });
        channel.on("broadcast", { event: "control" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "host" || !onlineStarted || !data || data.clientId !== onlineGuestClientId) return;
          if (!ONLINE_CONTROL_CODES.has(data.code)) return;
          if (data.down) {
            remoteHeldKeys.add(data.code);
            if (data.code === "KeyA" || data.code === "KeyD") {
              opponent.handleMoveKeyDown(data.code);
            } else if (data.code === "KeyW") {
              opponent.requestJump();
            } else if (data.code.startsWith("Arrow")) {
              opponent.handleAttackKey(data.code, remoteHeldKeys);
            }
          } else {
            remoteHeldKeys.delete(data.code);
          }
        });
        channel.on("broadcast", { event: "remote-move" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "host" || !onlineStarted || !data || data.clientId !== onlineGuestClientId) return;
          if (data.move && MOVE_CATALOG[data.move]) opponent.triggerMove(data.move);
        });
        channel.on("broadcast", { event: "match-start" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "guest" || !data || data.clientId !== onlineHostClientId) return;
          beginOnlineMatch(data);
        });
        channel.on("broadcast", { event: "state" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "guest" || !onlineStarted || !data || data.clientId !== onlineHostClientId) return;
          applyOnlineMatchState(data);
        });
        channel.on("broadcast", { event: "finish" }, packet => {
          const data = packet && packet.payload ? packet.payload : packet;
          if (onlineRole !== "guest" || !data || data.clientId !== onlineHostClientId || !onlineStarted) return;
          youWins = data.guestWins || 0;
          rivalWins = data.hostWins || 0;
          showFinalScreen(data.winner === "guest");
        });

        try {
          await new Promise((resolve, reject) => {
            let settled = false;
            const timer = setTimeout(() => {
              if (!settled) {
                settled = true;
                reject(new Error("The room connection timed out."));
              }
            }, 15000);
            channel.subscribe((status, error) => {
              if (status === "SUBSCRIBED" && !settled) {
                settled = true;
                clearTimeout(timer);
                resolve(status);
              } else if ((status === "CHANNEL_ERROR" || status === "TIMED_OUT" || status === "CLOSED") && !settled) {
                settled = true;
                clearTimeout(timer);
                reject(error || new Error("Could not join this room."));
              }
            });
          });
          const trackResult = await channel.track({
            clientId: onlineClientId,
            role: role,
            fighterClass: selectedFighterClass
          });
          if (trackResult !== "ok") throw new Error("Room presence could not be registered.");
          if (role === "host") {
            setOnlineStatus("ROOM CREATED. Share the code with Player 2.");
          } else {
            setOnlineStatus("ROOM JOINED. Connecting to the host...");
            applyOnlinePresence();
          }
          setOnlineControlsVisible(true);
          applyOnlinePresence();
        } catch (error) {
          cleanupOnlineRoom(false);
          setOnlineStatus(error && error.message ? error.message : "Could not connect to this room.");
          if (onlineCreateButton) onlineCreateButton.disabled = false;
          if (onlineJoinButton) onlineJoinButton.disabled = false;
        }
      }

      function serializeFighter(fighter) {
        const state = {};
        for (const key of Object.keys(fighter)) {
          if (key === "isAI" || key === "defaultFacing" || key === "joints" || key === "trails" || key === "throwSource") continue;
          const value = fighter[key];
          if (typeof value === "function" || value === undefined) continue;
          try {
            state[key] = JSON.parse(JSON.stringify(value));
          } catch (_) {
            // Skip anything that is not plain JSON state.
          }
        }
        return state;
      }

      function restoreFighter(fighter, state) {
        if (!state || typeof state !== "object") return;
        for (const [key, value] of Object.entries(state)) {
          if (key === "throwSource" || key === "joints" || key === "trails" || key === "isAI") continue;
          fighter[key] = value;
        }
        fighter.isAI = false;
        fighter.throwSource = null;
        fighter.trails = [];
        fighter.joints = fighter.currentPose ? fighter.solveSkeleton(fighter.currentPose) : null;
      }

      function sendOnlineSnapshot() {
        if (!onlineActive || onlineRole !== "host" || !onlineStarted) return;
        sendOnlineEvent("state", {
          clientId: onlineClientId,
          arenaWidth: logicalWidth,
          hostWins: youWins,
          guestWins: rivalWins,
          roundOverTimer: roundOverTimer,
          player: serializeFighter(player),
          opponent: serializeFighter(opponent),
          effects: {
            slamShake: effects.slamShake,
            sparks: JSON.parse(JSON.stringify(effects.sparks))
          }
        });
      }

      function scaleOnlineFighterState(state, scaleX) {
        const scaled = JSON.parse(JSON.stringify(state || {}));
        if (Number.isFinite(scaled.x)) scaled.x *= scaleX;
        if (Number.isFinite(scaled.vx)) scaled.vx *= scaleX;
        return scaled;
      }

      function interpolateOnlineStateValue(current, target, amount) {
        if (typeof target === "number" && Number.isFinite(target)) {
          if (typeof current !== "number" || !Number.isFinite(current)) return target;
          if (Number.isInteger(current) && Number.isInteger(target)) return target;
          return current + (target - current) * amount;
        }
        if (Array.isArray(target)) {
          return target.map((value, index) =>
            interpolateOnlineStateValue(Array.isArray(current) ? current[index] : undefined, value, amount)
          );
        }
        if (target && typeof target === "object") {
          const currentObject = current && typeof current === "object" && !Array.isArray(current)
            ? current
            : {};
          const result = {};
          for (const key of Object.keys(target)) {
            result[key] = interpolateOnlineStateValue(currentObject[key], target[key], amount);
          }
          return result;
        }
        return target;
      }

      function interpolateOnlineFighter(fighter, target, amount) {
        if (!target) return;
        const currentState = {};
        for (const key of Object.keys(target)) currentState[key] = fighter[key];
        restoreFighter(fighter, interpolateOnlineStateValue(currentState, target, amount));
      }

      function applyOnlineMatchState(data) {
        const hostArenaWidth = Number(data.arenaWidth);
        const scaleX = onlineRole === "guest" && Number.isFinite(hostArenaWidth) && hostArenaWidth > 0
          ? logicalWidth / hostArenaWidth
          : 1;
        const nextPlayerState = scaleOnlineFighterState(data.player, scaleX);
        const nextOpponentState = scaleOnlineFighterState(data.opponent, scaleX);

        if (onlineRole === "guest") {
          if (!onlineRenderTargets) {
            restoreFighter(player, nextPlayerState);
            restoreFighter(opponent, nextOpponentState);
          }
          onlineRenderTargets = {
            player: nextPlayerState,
            opponent: nextOpponentState
          };
        } else {
          restoreFighter(player, data.player);
          restoreFighter(opponent, data.opponent);
        }
        youWins = data.guestWins || 0;
        rivalWins = data.hostWins || 0;
        roundOverTimer = data.roundOverTimer || 0;
        if (data.effects) {
          effects.slamShake = data.effects.slamShake || 0;
          effects.sparks = Array.isArray(data.effects.sparks) ? data.effects.sparks : [];
        }
        if (roundBannerEl) {
          if (roundOverTimer > 0) {
            roundBannerEl.classList.add("visible");
            roundBannerEl.classList.toggle("rival-win", youWins < rivalWins);
          } else {
            roundBannerEl.classList.remove("visible", "rival-win");
          }
        }
        if (roundKoTitleEl && roundOverTimer > 0) roundKoTitleEl.textContent = "ROUND OVER";
        updateLocalHUD();
      }

      function beginOnlineMatch(data = {}) {
        if (!onlineActive || onlineStarted) return;
        onlineHostFighterClass = data.hostClass || onlineHostFighterClass || "balanced";
        onlineGuestFighterClass = data.guestClass || onlineGuestFighterClass || selectedFighterClass;
        player.isAI = false;
        opponent.isAI = false;
        player.fighterClass = onlineHostFighterClass;
        opponent.fighterClass = onlineGuestFighterClass;
        onlineStarting = true;
        startGame();
        onlineStarting = false;
        onlineStarted = true;
        onlineSnapshotTimer = 0;
        onlineRenderTargets = null;
        setOnlineStatus("ONLINE MATCH IN PROGRESS.");
        if (onlineRole === "host") {
          sendOnlineEvent("lobby", {
            clientId: onlineClientId,
            hostClientId: onlineClientId,
            hostClass: onlineHostFighterClass
          });
        }
        updateLocalHUD();
      }

      async function startHostedOnlineMatch() {
        if (onlineRole !== "host" || !onlineGuestConnected || onlineStarted) return;
        const data = {
          clientId: onlineClientId,
          hostClass: selectedFighterClass,
          guestClass: onlineGuestFighterClass
        };
        beginOnlineMatch(data);
        await sendOnlineEvent("match-start", data);
        sendOnlineSnapshot();
      }

      function updateLocalHUD() {
        if (onlineActive && onlineRole === "guest") {
          updateHUD(opponent, player);
        } else {
          updateHUD(player, opponent);
        }
      }

      for (const button of classChoiceButtons) {
        button.addEventListener("click", () => {
          if (!onlineActive) return;
          if (onlineRole === "host") {
            onlineHostFighterClass = selectedFighterClass;
            sendOnlineEvent("lobby", {
              clientId: onlineClientId,
              hostClientId: onlineClientId,
              hostClass: onlineHostFighterClass
            });
          } else if (onlineRole === "guest") {
            onlineGuestFighterClass = selectedFighterClass;
            sendOnlineEvent("guest-class", {
              clientId: onlineClientId,
              fighterClass: onlineGuestFighterClass
            });
          }
        });
      }

      if (onlineCreateButton) {
        onlineCreateButton.addEventListener("click", () => {
          connectOnlineRoom(makeRoomCode(), "host");
        });
      }
      if (onlineJoinButton) {
        onlineJoinButton.addEventListener("click", () => {
          const code = (onlineCodeInput ? onlineCodeInput.value : "").toUpperCase().replace(/[^A-HJ-NP-Z2-9]/g, "");
          if (!/^[A-HJ-NP-Z2-9]{14}$/.test(code)) {
            setOnlineStatus("Enter the full 14-character room code.");
            return;
          }
          connectOnlineRoom(code, "guest");
        });
      }
      if (onlineCodeInput) {
        onlineCodeInput.addEventListener("input", () => {
          onlineCodeInput.value = onlineCodeInput.value.toUpperCase().replace(/[^A-HJ-NP-Z2-9]/g, "").slice(0, 14);
        });
      }
      if (onlineCopyButton) {
        onlineCopyButton.addEventListener("click", async () => {
          try {
            await navigator.clipboard.writeText(onlineRoomCode);
            setOnlineStatus("Room code copied. Send it to Player 2.");
          } catch (_) {
            setOnlineStatus("Select and copy the room code shown above.");
          }
        });
      }
      if (onlineStartButton) onlineStartButton.addEventListener("click", startHostedOnlineMatch);
      if (onlineLeaveButton) onlineLeaveButton.addEventListener("click", returnToHomeScreen);
"""

    html = replace_once(
        html,
        '      const opponent = new StickmanFighter(logicalWidth * 0.66, { isAI: true, facing: -1 });\n',
        '      const opponent = new StickmanFighter(logicalWidth * 0.66, { isAI: true, facing: -1 });\n' + online_logic,
        "online realtime client and room logic",
    )

    html = replace_once(
        html,
        '      function startGame() {\n        if (gameStarted) return;',
        '      function startGame() {\n        if (gameStarted || (onlineActive && !onlineStarting)) return;',
        "prevent unintended start while in room",
    )



    html = replace_once(
        html,
        '        updateHUD(player, opponent);\n      }\n\n      function showFinalScreen',
        '        updateLocalHUD();\n      }\n\n      function showFinalScreen',
        "update correct local HUD on match start",
    )

    html = replace_once(
        html,
        '        if (finalScreenEl) {\n          finalScreenEl.classList.toggle("rival-win", !playerWon);\n          finalScreenEl.classList.add("visible");\n        }\n      }',
        '        if (finalScreenEl) {\n          finalScreenEl.classList.toggle("rival-win", !playerWon);\n          finalScreenEl.classList.add("visible");\n        }\n'
        '        if (onlineActive && onlineRole === "host") {\n'
        '          sendOnlineEvent("finish", { clientId: onlineClientId, winner: playerWon ? "host" : "guest", hostWins: youWins, guestWins: rivalWins });\n'
        '        }\n'
        '      }',
        "broadcast online match finish",
    )

    html = replace_once(
        html,
        '      function returnToHomeScreen() {\n        finalScreenTimer = 0;',
        '      function returnToHomeScreen() {\n'
        '        if (onlineActive) cleanupOnlineRoom(true);\n'
        '        finalScreenTimer = 0;',
        "cleanup online channel after match",
    )

    html = replace_once(
        html,
        '          if (!gameStarted) {\n            if (e.code === "Enter" || e.code === "Space") startGame();\n            return;\n          }\n\n          heldKeys.add(e.code);',
        '          if (!gameStarted) {\n'
        '            if (!onlineActive && (e.code === "Enter" || e.code === "Space")) startGame();\n'
        '            return;\n'
        '          }\n\n'
        '          heldKeys.add(e.code);\n'
        '        if (onlineActive && onlineRole === "guest") {\n'
        '          if (ONLINE_CONTROL_CODES.has(e.code)) sendOnlineEvent("control", { clientId: onlineClientId, code: e.code, down: true });\n'
        '          return;\n'
        '        }\n'
        '        if (onlineActive && e.code === "KeyR") return;',
        "route guest keyboard controls over realtime",
    )

    html = replace_once(
        html,
        '      window.addEventListener("keyup", (e) => {\n        heldKeys.delete(e.code);\n      });',
        '      window.addEventListener("keyup", (e) => {\n'
        '        heldKeys.delete(e.code);\n'
        '        if (onlineActive && onlineRole === "guest" && ONLINE_CONTROL_CODES.has(e.code)) {\n'
        '          sendOnlineEvent("control", { clientId: onlineClientId, code: e.code, down: false });\n'
        '        }\n'
        '      });',
        "route guest key releases over realtime",
    )

    html = replace_once(
        html,
        '      window.addEventListener("blur", () => {\n        heldKeys.clear();\n      });',
        '      window.addEventListener("blur", () => {\n'
        '        if (onlineActive && onlineRole === "guest") {\n'
        '          for (const code of heldKeys) {\n'
        '            if (ONLINE_CONTROL_CODES.has(code)) sendOnlineEvent("control", { clientId: onlineClientId, code: code, down: false });\n'
        '          }\n'
        '        }\n'
        '        heldKeys.clear();\n'
        '      });',
        "release online controls when browser loses focus",
    )

    html = replace_once(
        html,
        '          if (move && gameStarted) {\n            player.triggerMove(move);\n          }',
        '          if (move && gameStarted) {\n'
        '            if (onlineActive && onlineRole === "guest") {\n'
        '              sendOnlineEvent("remote-move", { clientId: onlineClientId, move: move });\n'
        '            } else if (onlineActive && onlineRole === "host") {\n'
        '              player.triggerMove(move);\n'
        '            } else {\n'
        '              player.triggerMove(move);\n'
        '            }\n'
        '          }',
        "route quick move controls in online mode",
    )

    html = replace_once(
        html,
        '        if (gameStarted) {\n          const input = {',
        '        if (gameStarted) {\n'
        '          if (!(onlineActive && onlineRole === "guest")) {\n'
        '          const input = {',
        "guest waits for authoritative host snapshots",
    )

    html = replace_once(
        html,
        '          opponent.update(dt, null, logicalWidth, player, effects);',
        '          const remoteInput = onlineActive && onlineRole === "host"\n'
        '            ? { left: remoteHeldKeys.has("KeyA"), right: remoteHeldKeys.has("KeyD"), crouch: remoteHeldKeys.has("KeyS") }\n'
        '            : null;\n'
        '          opponent.update(dt, remoteInput, logicalWidth, player, effects);',
        "host simulates remote player controls",
    )

    html = replace_once(
        html,
        '          }\n        }\n\n        if (finalScreenTimer > 0) {',
        '          }\n'
        '          if (onlineActive && onlineRole === "host") {\n'
        '            onlineSnapshotTimer += dt;\n'
        '            if (onlineSnapshotTimer >= (1 / 30)) {\n'
        '              onlineSnapshotTimer = 0;\n'
        '              sendOnlineSnapshot();\n'
        '            }\n'
        '          }\n'
        '          }\n'
        '        }\n'
        '        if (onlineActive && onlineRole === "guest" && gameStarted) {\n'
        '          if (onlineRenderTargets) {\n'
        '            const blend = 1 - Math.exp(-dt * 42);\n'
        '            interpolateOnlineFighter(player, onlineRenderTargets.player, blend);\n'
        '            interpolateOnlineFighter(opponent, onlineRenderTargets.opponent, blend);\n'
        '          }\n'
        '          updateLocalHUD();\n'
        '        }\n\n'
        '        if (finalScreenTimer > 0) {',
        "send regular authoritative online state snapshots",
    )

    target.write_text(html, encoding="utf-8")
    print("Applied fighter-class picker, class balance modifiers, and arcade lift-and-slam presentation.")


if __name__ == "__main__":
    main()
