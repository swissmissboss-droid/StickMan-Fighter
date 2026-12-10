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
        '        player.fighterClass = selectedFighterClass;\n'
        '        opponent.fighterClass = "balanced";\n'
        '        gameStarted = true;',
        "apply selected class",
    )

    backtick = chr(96)
    dollar = chr(36)
    old_hud = '        movePhaseEl.textContent = ' + backtick + dollar + '{stanceText} • ' + dollar + '{subText}' + dollar + '{comboText}' + backtick + ';'
    new_hud = '        movePhaseEl.textContent = ' + backtick + dollar + '{stanceText} • ' + dollar + '{subText}' + dollar + '{comboText} • ' + dollar + '{player.fighterClass.toUpperCase()} CLASS' + backtick + ';'
    html = replace_once(html, old_hud, new_hud, "show active class in HUD")

    target.write_text(html, encoding="utf-8")
    print("Applied fighter-class picker, class balance modifiers, and arcade lift-and-slam presentation.")


if __name__ == "__main__":
    main()
