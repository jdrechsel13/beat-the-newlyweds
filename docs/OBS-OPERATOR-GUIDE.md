# OBS Operator Guide, Shortcuts & Live Runbook

This manual is for the person running **live tech** (laptop with OBS Studio + PowerPoint connected to the projector).

---

## 1. Live Broadcast Layout

![OBS Studio live view with numbered callouts 1 to 5](media/obs-operator-annotated.png)

| # | Area | Purpose & Control |
|---|---|---|
| **①** | **PowerPoint Stage** (`Monitor / PPT`) | Shows your running PowerPoint presentation. All game slides leave room on the left and right for the team overlays. |
| **②** | **Round Indicator** *(in `4 Rounds` only)* | Displays the active round (`Round 1` … `Round 4`), stepped via `Ctrl + Alt + C` (next) / `Ctrl + Alt + Shift + C` (previous). |
| **③** | **Team Audience + Score** *(bottom left)* | Displays the audience icon and live score for Team Audience. |
| **④** | **Team Newlyweds + Photo + Score** *(bottom right)* | Displays the couple's photo (`Newlyweds Photo`, automatically cropped edge-to-edge) and live score for Team Newlyweds. |
| **⑤** | **4-Round Score Strip (`R1`–`R4`)** *(in `4 Rounds` only)* | Four individual rounds side-by-side — the large total above updates automatically. |

### Other OBS Scenes at a Glance

| `Quiz` Scene (Default Game View) | `Scoreboard` Scene (Overall Score Between Games) |
|---|---|
| ![OBS Quiz Scene](media/obs-safezone-overview.png) | ![OBS Scoreboard Scene](media/obs-scoreboard-view.png) |

---

## 2. One-Time Setup in OBS: Couple Photo & `Monitor / PPT`

After running the 1-click setup (`setup-obs`), only **two personal settings** remain in OBS:

### 2.1 Insert the Newlyweds' Photo (`Newlyweds Photo`)

By default, the right-hand team card shows a placeholder silhouette. Replacing it once updates `Quiz`, `4 Rounds`, and `Scoreboard` everywhere:

1. Click the **`Game Layout`** scene in OBS (bottom left).
2. Double-click **`Newlyweds Photo`** in the Sources list.
3. Click **Browse**, select a great photo of the couple, and click **OK**.
4. OBS automatically scales and crops it cleanly inside the blue frame *(landscape or square photos with both faces centered work best)*.

### 2.2 Select Your PowerPoint Display (`Monitor / PPT`)

So OBS can display your PowerPoint slides live:

1. Click the **`Monitor / PPT`** scene in OBS.
2. Double-click **`Display Capture`** in the Sources list.
3. Under **Display**, pick the exact monitor where PowerPoint runs full-screen (`F5`).
4. **Tip:** Uncheck **Capture Cursor** so your mouse pointer never shows up on the big screen.

### Pro Tip: Virtual Display (3-Screen Setup on a Regular Laptop!)

A normal laptop + HDMI projector gives you only **2 displays**. Running PowerPoint full-screen takes over one of them. Adding a **virtual monitor** (a 3rd display in the background) gives you a true broadcast desk on a single laptop:

```
┌──────────────────────────────────────────────┐
│            LAPTOP SCREEN (Split-Screen)      │
│  ┌────────────────────┬───────────────────┐  │
│  │ PowerPoint         │ OBS Studio        │  │
│  │ Presenter View     │ Preview, Scenes,  │  │
│  │ (Notes & Clicks)   │ Audio Mixer       │  │
│  └────────────────────┴───────────────────┘  │
└──────────────────────────────────────────────┘
          │                          │
          ▼ (background)             ▼ (HDMI cable)
┌────────────────────┐     ┌────────────────────┐
│  VIRTUAL DISPLAY   │     │     PROJECTOR      │
│ PowerPoint Full-   │────▶│ OBS Fullscreen     │
│ Screen (F5) ->     │     │ Projector (Preview │
│ captured in OBS    │     │ -> live TV show)   │
└────────────────────┘     └────────────────────┘
```

**How to set up a virtual display in 2 minutes:**
- **Windows:** Install the free [Virtual Display Driver (MTT / IddSampleDriver)](https://github.com/VirtualDrivers/Virtual-Display-Driver) set to `1920×1080` — **or** simply plug a cheap **HDMI dummy plug** (~$5) into a spare port.
- **macOS:** Use [BetterDisplay](https://github.com/waydabber/BetterDisplay) (*Create Virtual Screen → 16:9 / 1920×1080*).
- **PowerPoint:** Go to **Slide Show → Monitor**, choose the **Virtual Display**, and check **Use Presenter View**.
- **OBS:**
  1. In **`Monitor / PPT` → `Display Capture`**, select the **Virtual Display**.
  2. Right-click the OBS preview → **Fullscreen Projector (Preview)** → select your **HDMI Projector**.
- **Result:** Left half of your laptop = PowerPoint Presenter View, right half = OBS Studio, projector = pure TV game show!

**Alternative without a virtual display:** In PowerPoint, open **Slide Show → Set Up Slide Show**, choose **Browsed by an individual (window)**, and add a **Window Capture** in `Monitor / PPT` *(keep the PowerPoint window unminimized)*.

---

## 3. US / International QWERTY Shortcuts (Keyboard Map)

![OBS Live Shortcuts on a US QWERTY Keyboard](media/obs-shortcuts-qwerty.png)

> **Simple, Consistent Logic:**
> - **Every OBS hotkey** uses **`Ctrl + Alt + Key`** (never collides with PowerPoint `F5` or typing).
> - **`+ Shift`** consistently means **Minus / Previous / Full Reset**.
> - **Left hand = Scores & Rounds** (left column `A / D / Z` = **Audience** on the left of the screen; right column `S / F / X` = **Newlyweds** on the right of the screen).
> - **Right hand = Audio** (`U I O P` = sound effects, `J K L` = background music toggles).
> - **Top row (`F1–F6`) = OBS Scenes** in show order.

All shortcuts are **pre-configured automatically** when you run `.\tools\setup-obs.ps1` or `./tools/setup-obs.sh` (customizable anytime under **OBS → Settings → Hotkeys**).

### A. Scores, Rounds & Reset (Left Hand)

| Action | Shortcut | With `+ Shift` |
|---|---|---|
| **Current Game:** Audience `+1` *(left)* | `Ctrl + Alt + A` | `Ctrl + Alt + Shift + A` (`-1`) |
| **Current Game:** Newlyweds `+1` *(right)* | `Ctrl + Alt + S` | `Ctrl + Alt + Shift + S` (`-1`) |
| **Overall Score:** Audience `+1` *(left)* | `Ctrl + Alt + D` | `Ctrl + Alt + Shift + D` (`-1`) |
| **Overall Score:** Newlyweds `+1` *(right)* | `Ctrl + Alt + F` | `Ctrl + Alt + Shift + F` (`-1`) |
| **`4 Rounds`:** Audience `+1` *(left)* | `Ctrl + Alt + Z` | `Ctrl + Alt + Shift + Z` (`-1`) |
| **`4 Rounds`:** Newlyweds `+1` *(right)* | `Ctrl + Alt + X` | `Ctrl + Alt + Shift + X` (`-1`) |
| **`4 Rounds`:** Next Round | `Ctrl + Alt + C` | `Ctrl + Alt + Shift + C` *(previous round)* |
| **Reset:** Game & Round Scores to `0` *(keeps overall!)* | `Ctrl + Alt + R` | `Ctrl + Alt + Shift + R` *(**Reset All** incl. overall)* |

### B. Sound Effects & Background Music (Right Hand)

| OBS Audio Source | Shortcut | Action |
|---|---|---|
| **Correct** (`Sound Correct`) | `Ctrl + Alt + U` | Plays success chime |
| **Wrong / Buzzer** (`Sound Wrong`) | `Ctrl + Alt + I` | Plays wrong-answer buzzer |
| **3-Second Countdown** (`Countdown 3s`) | `Ctrl + Alt + O` | Plays `3-2-1-Horn` |
| **5-Second Countdown** (`Countdown 5s`) | `Ctrl + Alt + P` | Plays 5-second countdown |
| **Music Action** | `Ctrl + Alt + J` | Toggle on/off (loop) |
| **Music Focus** | `Ctrl + Alt + K` | Toggle on/off (loop) |
| **Music Show & Break** | `Ctrl + Alt + L` | Toggle on/off (loop) |

*(Tip: In the OBS Audio Mixer, click the gear icon → **Advanced Audio Properties → Audio Monitoring** and set sources to **Monitor and Output** if you want OBS audio routed directly to the speakers/PA.)*

### C. OBS Scenes (Function Row)

| OBS Scene | Shortcut | When to Use |
|---|---|---|
| `Monitor / PPT` | `Ctrl + Alt + F1` | Show intro, game intros (`GAME 1–5`), intermission, closing logo |
| `Quiz` | `Ctrl + Alt + F2` | Rules, prompts, statements, Photo Quiz |
| `4 Rounds` | `Ctrl + Alt + F3` | Multi-round skill challenges (e.g., Cornhole / Bean Bag Toss) |
| `Scoreboard` | `Ctrl + Alt + F4` | Big overall score reveal between games (plays `Scoreboard Sound` automatically) |
| `Quiz Mini` | `Ctrl + Alt + F5` | Compact bottom score counters only (no team portraits) |
| `Black` | `Ctrl + Alt + F6` | Blank black screen before start & after finale |

### D. PowerPoint Live Shortcuts

| Key in PowerPoint | Action |
|---|---|
| `F5` / `Shift + F5` | Start presentation from Slide 1 / from current slide |
| `Space` / `→` | Advance slide or reveal click-to-reveal answer |
| `←` | Previous slide |
| `Number` + `Enter` | Jump directly to a slide number (e.g., `15` + `Enter` = Intermission) |
| `B` | Momentarily toggle black screen |

---

## 4. One-Click Setup, Python Controller & Custom Audio

### 4.1 Automatic OBS Setup (`setup-obs`)

```powershell
# Windows (PowerShell)
.\tools\setup-obs.ps1

# macOS / Linux (Bash)
./tools/setup-obs.sh
```

This installs the scene collection, resolves all local asset paths, preloads `scripts/beat_the_newlyweds_controller.py`, wires all QWERTY hotkeys, and reloads a running OBS automatically over WebSocket. *(Pass `--default` to force the public MIT + CC BY 4.0 audio version if you also built a local custom audio JSON.)*

**One-time OBS Python path note:** If the score hotkeys don't respond on first launch, open **OBS → Tools → Scripts → Python Settings** and point OBS to your Python 3 folder (`setup-obs` prints the exact path for you).

### 4.2 Local Custom Sounds & Music (`apply-custom-audio`)

```powershell
# 1. Create the gitignored local folder
.\tools\apply-custom-audio.ps1 --init

# 2. Drop your own MP3/WAV/M4A/FLAC files into custom-audio/ (every slot is optional!)
# 3. Convert, auto-level, and inject into local copies of PowerPoint & OBS:
.\tools\apply-custom-audio.ps1 custom-audio\

# 4. Reload OBS with your custom audio:
.\tools\setup-obs.ps1
```

Supported slot filenames in `custom-audio/`: `title-intro.mp3`, `game-bumper.mp3`, `finale-fanfare.mp3`, `success.wav`, `failure.wav`, `score.wav`, `countdown.wav`, `countdown-5s.wav`, `music-action.mp3`, `music-concentration.mp3`, `music-show.mp3` (optional flags: `--trim-intro 8.0`, `--trim-bumper 6.5`, `--restore-default`).

---

## 5. Live Show Runbook & Pre-Show Checklist

### 10 Minutes Before Showtime
- [ ] Turn on **Do Not Disturb** and disable **sleep / screensaver**.
- [ ] **Window focus tip:** Keep mouse focus inside PowerPoint (or use a wireless clicker) so `Space`/`→` always advances slides — all `Ctrl+Alt+...` OBS hotkeys work globally in the background!
- [ ] **Sound check:** Trigger `Ctrl + Alt + U` (Correct SFX) and Slide 1 once; verify PowerPoint and OBS both output cleanly to the PA with no echo.
- [ ] **Zero all counters:** Press `Ctrl + Alt + Shift + R`.
- [ ] **Standby screen:** Switch to `Black` (`Ctrl + Alt + F6`).

### Typical Flow Per Game
1. **Start show:** Switch to `Monitor / PPT` (`Ctrl+Alt+F1`), press `F5` in PowerPoint → Show Intro plays.
2. **Game intro:** Advance slide → `GAME X` bumper plays full-screen with audio.
3. **Play game:** Switch to `Quiz` (`Ctrl+Alt+F2`) or `4 Rounds` (`Ctrl+Alt+F3`), optionally start background music (`Ctrl+Alt+J/K`).
4. **Live scoring:** `Ctrl+Alt+A` (Audience) / `Ctrl+Alt+S` (Newlyweds) — or `Z/X` + `C` in `4 Rounds` — plus `U` (Correct) / `I` (Wrong).
5. **End of game → Scoreboard:** Stop music, add the game's points to the winning team's overall score (`Ctrl+Alt+D` or `F`, e.g. 3× after Game 3), switch to `Scoreboard` (`Ctrl+Alt+F4`).
6. **Reset for next game:** Press `Ctrl+Alt+R` (resets game & round scores to `0`, keeps overall score!) → switch back to `Monitor / PPT` (`Ctrl+Alt+F1`) → advance to the next game intro!
