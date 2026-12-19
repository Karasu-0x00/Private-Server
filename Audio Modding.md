# DBD 6.7.2 audio modding: replace, port and build Wwise sound banks

Change a sound, port one from a newer DBD build, or add a whole custom sound bank, by hand, step by step.

**Game:** Dead by Daylight 6.7.2 · **Engine:** Unreal Engine 4.27 · **Audio:** Wwise 2021.1.11 (bank version 140)

**Files in this folder:** `Audio Modding.md` (this guide) and [`bnktool.py`](bnktool.py) (the helper script it uses).

## Contents

- [Start here](#start-here)
- [Requirements](#requirements)
- [One-time setup](#one-time-setup)
- [Find the sound you want](#find-the-sound-you-want)
- [Make a .wem from your WAV](#make-a-wem-from-your-wav)
- [Path A: replace sounds in an existing bank](#path-a-replace-sounds-in-an-existing-bank)
- [Path B: port audio from a newer DBD build](#path-b-port-audio-from-a-newer-dbd-build)
- [Path C: build your own custom sound bank](#path-c-build-your-own-custom-sound-bank)
- [Play custom events in game (Unreal setup)](#play-custom-events-in-game-unreal-setup)
- [Pack and install](#pack-and-install)
- [Troubleshooting](#troubleshooting)
- [Appendix: bnktool.py](#appendix-bnktoolpy)

## Start here

This guide takes you from "I want this sound to be different" to a working `.pak` in the game.

**Pick your path:**

| You want to… | Do these sections |
| --- | --- |
| Change a sound the game already plays (a scream, a laugh, a menu click) | [Requirements](#requirements) → [Setup](#one-time-setup) → [Find](#find-the-sound-you-want) → [Make a .wem](#make-a-wem-from-your-wav) → **[Path A](#path-a-replace-sounds-in-an-existing-bank)** → [Pack](#pack-and-install) |
| Bring a sound over from a newer DBD version | [Requirements](#requirements) → [Setup](#one-time-setup) → [Find](#find-the-sound-you-want) → **[Path B](#path-b-port-audio-from-a-newer-dbd-build)** → then Path A or C → [Pack](#pack-and-install) |
| Add brand-new sounds the game never had | [Requirements](#requirements) → [Setup](#one-time-setup) → [Make a .wem](#make-a-wem-from-your-wav) → **[Path C](#path-c-build-your-own-custom-sound-bank)** → [Play in game](#play-custom-events-in-game-unreal-setup) → [Pack](#pack-and-install) |

> [!IMPORTANT]
> **The 6 rules that matter.** Most "it's silent" problems break one of these.
>
> 1. **Wwise version must be 2021.1.x.** 6.7.2 only reads bank version **140**. Newer Wwise = the game silently ignores your bank.
> 2. **Sounds are found by number, not name.** Every sound inside a bank has a media ID (like `179751071`). You replace by that ID.
> 3. **Events, buses, states and banks are found by name.** Their ID is a hash of the name (lower-case). Same name = same ID. That is how your custom bank can use the game's buses.
> 4. **A sound is either embedded or streamed.** Embedded = inside a `.bnk`. Streamed = its own loose `<id>.wem` file. You change them differently.
> 5. **Never ship your own `Init.bnk`.** The game's `Init.bnk` holds all the buses. Yours would break every sound in the game.
> 6. **One mod per bank file.** A pak that replaces `SVR_F11.bnk` overwrites the whole file. Two mods changing the same bank = only one wins.

## Requirements

You need a **Windows PC**, the **6.7.2 game files**, and the tools below. Everything is free.

| Tool | Version | Needed for | Get it |
| --- | --- | --- | --- |
| Dead by Daylight 6.7.2 | 6.7.2 | Everything | Your install |
| Python | 3.8 or newer | Running `bnktool.py` | [python.org](https://www.python.org/downloads/) — tick **Add python.exe to PATH** while installing |
| bnktool.py | — | Finding, listing, replacing sounds in banks | [`bnktool.py`](bnktool.py) in this folder (source also in the [Appendix](#appendix-bnktoolpy)) |
| repak | 0.2.x | Unpacking the game's paks, packing your mod | [github.com/trumank/repak](https://github.com/trumank/repak/releases) |
| Audiokinetic Launcher + **Wwise 2021.1.11** | exactly 2021.1.x | Turning WAV into `.wem`; building custom banks | [audiokinetic.com/download](https://www.audiokinetic.com/download/) (free account) |
| vgmstream | any recent | Listening to `.wem` / `.bnk` files, converting them to WAV | [vgmstream.org](https://vgmstream.org/) (CLI, or the foobar2000 plugin) |
| Audacity | any | Trimming and setting the volume of your WAVs | [audacityteam.org](https://www.audacityteam.org/) |
| FModel | optional | Browsing paks with a GUI, previewing audio | [fmodel.app](https://fmodel.app/) — set the game to UE **4.27** |
| wwiser | optional | Seeing a bank's inside (which container plays which sound) | [github.com/bnnm/wwiser](https://github.com/bnnm/wwiser) |
| UE 4.27 editor (DBDModKit project) | 4.27 | **Path C only**, if a Blueprint has to play your new sounds | Your DBDModKit install |

**When installing Wwise** in the Audiokinetic Launcher:

1. Open the **Wwise** tab → **Install a new version**.
2. Tick **Show all versions**, pick **2021.1.11** (another 2021.1.x also writes version 140, but 2021.1.11 is what the game shipped with).
3. Packages: **Authoring** only. Platforms: **Microsoft → Windows**. Skip the SDK and samples.
4. Install. It asks you to sign in; a free account works.

> [!NOTE]
> **Not needed:** an AES key (6.7.2 paks are not encrypted) and `.sig` files (mod paks load without them).

## One-time setup

You do this once: make a work folder and unpack all of the game's audio into it (about 2.8 GB).

**1. Make these folders** (any drive works; this guide uses `C:\DBDAudio`):

```
C:\DBDAudio\tools        repak.exe, bnktool.py, vgmstream
C:\DBDAudio\game_audio   the game's unpacked audio (read-only reference)
C:\DBDAudio\work         your WAVs, new .wem files, scratch
C:\DBDAudio\mod          what goes into your pak
```

**2. Put the tools in `tools`:** `repak.exe`, [`bnktool.py`](bnktool.py), and the vgmstream CLI folder.

**3. Unpack the game's audio.** Open **PowerShell** in `C:\DBDAudio\tools` (Shift + right-click the folder → *Open PowerShell window here*) and run this. Change the game path to yours:

```powershell
$paks = "C:\Program Files (x86)\Steam\steamapps\common\Dead by Daylight\DeadByDaylight\Content\Paks"
Get-ChildItem "$paks\pakchunk*-WindowsNoEditor*.pak" |
  Where-Object Name -notmatch '\(' |
  ForEach-Object { .\repak.exe unpack -q -f -o C:\DBDAudio\game_audio -i DeadByDaylight/Content/WwiseAudio $_.FullName }
```

- The `-notmatch '\('` part skips mod paks (they have `(Name)` in the file name), so you only get the original files.
- `-o` must be a **full path**. A relative path makes repak refuse with *outside of output directory*.
- Paks without audio are skipped silently. That is normal.

**4. Check the result.** Open `C:\DBDAudio\game_audio\DeadByDaylight\Content\WwiseAudio\Windows`. You should see:

| What | Count | What it is |
| --- | --- | --- |
| `*.bnk` | ~190 | Sound banks (events + embedded sounds) |
| `*.xml` | ~190 | One per bank: its event names and the original WAV name of every sound. **This is your map.** |
| `<number>.wem` | ~2,850 | Streamed sounds (long ones: music, lobby voice lines) |
| `en\`, `fr\`, `ja\` | 3 folders | Localized voice banks and their streamed `.wem` files |

From now on, "the Windows folder" means `C:\DBDAudio\game_audio\DeadByDaylight\Content\WwiseAudio\Windows`.

## Find the sound you want

You need two things before changing anything: the sound's **media ID** and **where it lives** (which bank, or a loose file).

**How names work in DBD's audio:**

| Name looks like | Means |
| --- | --- |
| `SVR_F11.bnk` | Survivor voice bank (F = female, M = male, number = voice) |
| `KLR_23.bnk` | Killer bank (K23 = 23rd killer): power sounds, voice, music |
| `Global_Gameplay.bnk`, `Global_Menu.bnk` | Shared sounds (generators, hooks, UI, chase music) |
| `AMB_05.bnk` | Map ambience (map number) |
| `AudioEvent_SVR_F11_Grunt_Cough` | An **event**: what the game asks Wwise to play |
| `vo_svr_f11_grunt_cough_12.wav` | One **sound** inside that event (its original file name) |

> [!TIP]
> One event usually plays **one of several sounds** at random (13 different coughs, for example). Change all of them, or the old ones still play sometimes.

**Step 1: search by a word.** In PowerShell, in `C:\DBDAudio\tools`:

```powershell
$W = "C:\DBDAudio\game_audio\DeadByDaylight\Content\WwiseAudio\Windows"
python bnktool.py find $W grunt_cough
```

It prints matching events and sounds:

```
EVENT  AudioEvent_SVR_F11_Grunt_Cough   bank: Global_Gameplay.bnk, SVR_F11.bnk
SOUND  179751071  Character\SVR_F11\vo_svr_f11_grunt_cough_12.wav   embedded in SVR_F11.bnk
```

**Step 2: list every sound of one event:**

```powershell
python bnktool.py event $W AudioEvent_SVR_F11_Grunt_Cough
```

```
 542119796  Character\SVR_F11\vo_svr_f11_grunt_cough_02.wav   embedded in SVR_F11.bnk
 179751071  Character\SVR_F11\vo_svr_f11_grunt_cough_12.wav   embedded in SVR_F11.bnk
 ...
13 sound(s)
```

The last column tells you which path to take later:

- **embedded in X.bnk** → you edit that bank (Path A, steps for embedded sounds).
- **streamed file 123.wem** → you only replace that loose file (no bank edit).

Ignore `Global_Gameplay.bnk` in the EVENT line. It also *defines* many events, but the sounds themselves sit only where the SOUND lines say.

**Step 3: listen to be sure.** Convert a whole bank to WAVs named by media ID:

```powershell
mkdir C:\DBDAudio\work\listen
.\vgmstream\vgmstream-cli.exe -S 0 -o "C:\DBDAudio\work\listen\?n.wav" "$W\SVR_F11.bnk"
```

- `-S 0` = every sound in the bank. `?n` = name each file by its media ID.
- For a streamed sound: `vgmstream-cli.exe -o out.wav "$W\859478238.wem"`.

**Write down** for each sound you will change: media ID, embedded or streamed, bank name, and channels / sample rate (`python bnktool.py list "$W\SVR_F11.bnk"` shows e.g. `vorbis 1ch 48000Hz`).

## Make a .wem from your WAV

The game only plays `.wem` files encoded by Wwise 2021. DBD uses the **Vorbis** codec for all of them.

> [!WARNING]
> Renaming a WAV to `.wem` does **not** work.

**1. Prepare the WAV (Audacity)**

- **Channels:** same as the sound you replace. Voices and 3D sounds are **mono**. Music is usually stereo. (*Tracks → Mix → Mix Stereo Down to Mono*.)
- **Sample rate:** 48000 Hz (bottom-left *Project Rate*).
- **Trim** silence at the start, or the sound plays late.
- **Volume:** play the original next to yours and match by ear. Too quiet is the most common complaint.
- *File → Export → Export as WAV*, **Signed 16-bit PCM**. Use simple names: `cough_01.wav`.

**2. Make a Wwise project (once)**

1. Start **Wwise 2021.1.11** from the Launcher.
2. *Project → New*. Name `DBDAudio`, location `C:\DBDAudio\wwise`. Platform: **Windows** only. OK.
3. *Project → Project Settings → Source Settings* tab → **Default Conversion Settings** → pick **Vorbis Quality High**. OK.

**3. Import and convert**

1. Left panel, **Audio** tab → **Actor-Mixer Hierarchy** → **Default Work Unit**.
2. Drag your WAVs onto *Default Work Unit*. In the *Audio File Importer*: **Import as Sound SFX** → **Import**.
3. Select all the new sounds → right-click → **Convert…** → tick **Windows** → **Convert**.

**4. Collect the .wem files**

- They are in `C:\DBDAudio\wwise\DBDAudio\.cache\Windows\SFX\` (`.cache` is a hidden folder: type the path in the Explorer address bar).
- Names look like `cough_01_7FA8D501.wem`. Copy them to `C:\DBDAudio\work\wem\`. You can rename them.

**5. Check one**

```powershell
.\vgmstream\vgmstream-cli.exe -m C:\DBDAudio\work\wem\cough_01_7FA8D501.wem
```

Look for `channels: 1` (or 2), `sample rate: 48000 Hz` and a Vorbis encoding line. Play it once to hear it is right.

> [!NOTE]
> **About loops:** whether a sound loops is set in the bank, not in the `.wem`. If you replace a looping sound (ambience, a power hum), make your WAV loop cleanly end-to-start.

## Path A: replace sounds in an existing bank

The game keeps loading its own bank and events; only the audio inside changes. No Unreal editor needed.

You need: the media IDs (from [Find the sound you want](#find-the-sound-you-want)) and your new `.wem` files (from [Make a .wem](#make-a-wem-from-your-wav)).

### A1. Embedded sounds ("embedded in X.bnk")

**1. Run `replace`.** It reads the original bank from `game_audio` and writes the changed copy straight into your mod folder, at the path the game expects:

```powershell
$W   = "C:\DBDAudio\game_audio\DeadByDaylight\Content\WwiseAudio\Windows"
$OUT = "C:\DBDAudio\mod\DeadByDaylight\Content\WwiseAudio\Windows"
python bnktool.py replace "$W\SVR_F11.bnk" "$OUT\SVR_F11.bnk" `
    179751071 C:\DBDAudio\work\wem\cough_01.wem `
    542119796 C:\DBDAudio\work\wem\cough_02.wem
```

- Add as many `ID file.wem` pairs as you like. The same `.wem` can be used for several IDs.
- The backtick `` ` `` at a line end continues the command on the next line (PowerShell).

**2. Read the output.** Every line should say **1 sound object(s) updated** (or more):

```
179751071: 13868 -> 9120 bytes, 1 sound object(s) updated
542119796: 6529 -> 8840 bytes, 1 sound object(s) updated
saved C:\DBDAudio\mod\...\SVR_F11.bnk
```

- `is not embedded in` → that sound is streamed: use [A2](#a2-streamed-sounds-streamed-file-123wem) instead.
- `WARNING ... was vorbis 1ch, new is vorbis 2ch` → fix the channel count in Audacity and convert again.
- `WARNING ... has a 'hash' chunk` → the file came from a newer Wwise: see [Path B](#path-b-port-audio-from-a-newer-dbd-build).

**3. Listen to the result** (optional, quick):

```powershell
.\vgmstream\vgmstream-cli.exe -S 0 -o "C:\DBDAudio\work\check\?n.wav" "$OUT\SVR_F11.bnk"
```

Open `179751071.wav`: it should be your sound.

> [!NOTE]
> **Why `bnktool` and not a generic bank editor:** each sound object in the bank also stores the byte size of its audio. Tools that only swap the audio leave the old size behind. `replace` updates both.

### A2. Streamed sounds ("streamed file 123.wem")

No bank edit. Put your `.wem` in the mod folder under the **exact same file name**:

| Original file (in game_audio) | Your file goes to |
| --- | --- |
| `Windows\859478238.wem` | `C:\DBDAudio\mod\DeadByDaylight\Content\WwiseAudio\Windows\859478238.wem` |
| `Windows\en\1000246723.wem` | `C:\DBDAudio\mod\DeadByDaylight\Content\WwiseAudio\Windows\en\1000246723.wem` |

Localized voice lines exist once per language (`en`, `fr`, `ja`, each with **different** IDs). Replace the language(s) your players use.

### A3. Done → go to Pack and install

Your mod folder now holds only the files you changed. That is all a pak needs. Next: [Pack and install](#pack-and-install).

## Path B: port audio from a newer DBD build

> [!WARNING]
> Port the **audio files**, never the newer **bank**. Newer banks do not work in 6.7.2, even when they look compatible.

| Source build | Bank version | Copy the whole bank? | Its .wem files |
| --- | --- | --- | --- |
| 7.x (UE4, e.g. 7.6) | 140 | **No.** It loads, then plays **silent**: it routes to buses that 6.7.2's `Init.bnk` does not have. | Work as they are |
| Live / current (UE5) | 154 | **No.** 6.7.2 refuses it. | Need `striphash` first (one extra 24-byte chunk) |

Check a bank's version any time with `python bnktool.py info SOMEBANK.bnk`.

**1. Get the newer build's audio out.**

- 7.x builds: unpack exactly like [One-time setup](#one-time-setup), into a separate folder (e.g. `C:\DBDAudio\game_audio_76`).
- Live builds use IoStore (`.utoc`/`.ucas`) with extra encryption. Getting files out of them is its own job; start this path once you have the `.bnk` / `.wem` files. Live keeps most sounds as loose files under `WwiseAudio\Cooked\Media\NN\<id>.wem`.

**2. Find the sound.** Same as [Find the sound you want](#find-the-sound-you-want):

- If the newer build ships `.xml` files next to its banks: `python bnktool.py find C:\DBDAudio\game_audio_76\...\Windows laugh`.
- If not: convert the bank to WAVs with `vgmstream-cli -S 0 -o "...\?n.wav" BANK.bnk` and pick by ear. The WAV names are media IDs.

> [!TIP]
> Media IDs are **not** the same across versions. Always look them up in the build you are copying from.

**3. Pull the .wem out.**

```powershell
# embedded in a bank: writes every sound as <id>.wem
python bnktool.py extract C:\path\to\newer\KLR_23.bnk C:\DBDAudio\work\port
# streamed: just copy the <id>.wem file into C:\DBDAudio\work\port
```

**4. Live files only: strip the hash chunk.**

```powershell
python bnktool.py striphash C:\DBDAudio\work\port\495296940.wem C:\DBDAudio\work\wem\rank_s.wem
```

It prints e.g. `... 61234 -> 61210 bytes`. 7.x files skip this step.

**5. Use the file.** Pick one:

- **Replace** an existing 6.7.2 sound with it → [Path A](#path-a-replace-sounds-in-an-existing-bank) (the `.wem` goes in as it is; keep the channel count the same).
- **New** sound or event the game never had → decode it to WAV first, then [Path C](#path-c-build-your-own-custom-sound-bank). Wwise cannot import `.wem`:

```powershell
.\vgmstream\vgmstream-cli.exe -o C:\DBDAudio\work\rank_s.wav C:\DBDAudio\work\wem\rank_s.wem
```

**Porting a whole character's voice?** The 6.7.2 game only posts event names that exist in 6.7.2. A new character's events (`AudioEvent_SVR_F27_...`) need a custom bank (Path C) **and** something that plays them ([Play custom events in game](#play-custom-events-in-game-unreal-setup)). The quick win is replacing an existing character's voice (Path A), sound by sound.

## Path C: build your own custom sound bank

You build a small bank in Wwise 2021.1.11 holding your own events and sounds. The game loads it next to its own banks. The one trick: **route your sounds to a bus whose name exists in the game.**

### C1. Why bus names matter

Buses (volume groups, effects, the game's volume sliders) live only in the game's `Init.bnk`. Your bank refers to a bus by the hash of its **name**.

> [!CAUTION]
> If that name is not in the game's `Init.bnk`, the game **rejects your whole bank, silently**. Wwise's default *Master Audio Bus* is **not** in the game.

Bus names in 6.7.2 (capitals don't matter):

| Bus name | Use it for |
| --- | --- |
| `Gameplay` (inside `Sfx`) | In-match sounds: powers, voices, objects |
| `World` (inside `Sfx`) | Sounds placed in the map |
| `Footstep` (inside `Sfx`) | Footsteps |
| `HUD` (inside `Sfx`) | 2D interface sounds during a match |
| `Menu` (inside `Sfx`) | Lobby and menu sounds |
| `Sfx` | General sound effects |
| `Music` | Music |
| `Ambience` | Ambient loops |
| `MASTER` | Top bus (works, but skips the game's category volumes) |

### C2. Set up the buses (once per project)

1. Open your `DBDAudio` Wwise project. Left panel, **Audio** tab → **Master-Mixer Hierarchy** → **Default Work Unit** → **Master Audio Bus**.
2. Right-click *Master Audio Bus* → **New Child → Audio Bus**. Name it `Sfx`.
3. Right-click `Sfx` → **New Child → Audio Bus** → `Gameplay`. Add `Menu`, `HUD`, `World` the same way if you need them.
4. Optional: `Music` and `Ambience` as children of *Master Audio Bus*.

Only the **names** reach the game. Volumes you set on these buses here are ignored; the game uses its own.

### C3. Add your sounds

1. **Actor-Mixer Hierarchy** → right-click **Default Work Unit** → **New Child → Actor-Mixer**. Name it with a unique prefix: `MyMod`.
2. Select `MyMod` → **General Settings** tab → **Output Bus** → pick `Gameplay` (or another bus from C1). Everything inside inherits it.
3. Drag your WAVs onto `MyMod` → **Import as Sound SFX** (not *Sound Voice*: that adds language folders).
4. Several takes of one sound? Right-click `MyMod` → **New Child → Random Container**, drag the sounds into it. Wwise picks one each time.
5. **3D or 2D?** On `MyMod`, **Positioning** tab:
   - **3D** (heard from a character or place): *3D Spatialization* = **Position + Orientation**; *Attenuation* → **New** → set **Max distance** (survivor voices use about **1900** = 19 m).
   - **2D** (UI, menu, music): *3D Spatialization* = **None**.
6. Leave **Stream** unticked on the sounds (*Source Settings*). Embedded is simplest.

### C4. Make events

1. Right-click a sound or random container → **New Event → Play**.
2. Rename the event with your prefix, e.g. `MyMod_Play_Laugh`. This exact name is what the game posts later.
3. Optional: a **Stop** event for long or looping sounds (*New Event → Stop*).

> [!WARNING]
> Game event names start with `AudioEvent_`. Never reuse one: same name = same ID = a clash.

### C5. Make and generate the bank

1. *Layouts → SoundBank* (F7). **SoundBanks** tab → right-click **Default Work Unit** → **New Child → SoundBank** → `MyMod_Audio`.
2. Drag your events from the Events tab into the **SoundBank Editor** (right side). Leave Events, Structures and Media all included.
3. *Project → Project Settings → SoundBanks* tab → tick **Use SoundBank names** (so the file is `MyMod_Audio.bnk`, not a number). OK.
4. **SoundBank Manager** → tick `MyMod_Audio`, platform **Windows** → **Generate**.
5. The file is in `C:\DBDAudio\wwise\DBDAudio\GeneratedSoundBanks\Windows\MyMod_Audio.bnk`. An `Init.bnk` appears next to it: **ignore it, never ship it** (see [rule 5](#start-here)).

### C6. Check, fix the header, copy

```powershell
$GEN = "C:\DBDAudio\wwise\DBDAudio\GeneratedSoundBanks\Windows"
$W   = "C:\DBDAudio\game_audio\DeadByDaylight\Content\WwiseAudio\Windows"
$OUT = "C:\DBDAudio\mod\DeadByDaylight\Content\WwiseAudio\Windows"
python bnktool.py info "$GEN\MyMod_Audio.bnk"
python bnktool.py fixheader "$GEN\MyMod_Audio.bnk" "$W\SVR_F11.bnk"
copy "$GEN\MyMod_Audio.bnk" "$OUT\"
```

- `info` must say **bank version 140**. Anything else = wrong Wwise version.
- `fixheader` copies the game's project ID (1796) into your bank header, so it matches the game's own banks. Run it after **every** Generate.

Your bank is ready, but nothing plays it yet: the game does not know your event names. Next: [Play custom events in game](#play-custom-events-in-game-unreal-setup).

## Play custom events in game (Unreal setup)

Only needed for Path C. A Blueprint in your mod loads your bank once, then posts your events by name. Paths A and B (replacing) skip this section.

**What you need:** the **DBDModKit** UE 4.27 editor project (it already has the Wwise plugin, version 2021.1.11, so the audio nodes exist) and a Blueprint that runs in game: a power, an item, a cosmetic or an actor your mod spawns.

### Load the bank (once)

In the Blueprint's **Event BeginPlay**:

1. Right-click → search **Load Bank by Name** (category *Audiokinetic*).
2. **Bank Name** = `MyMod_Audio` (the file name without `.bnk`).

Loading an already loaded bank again is harmless.

### Play a sound

| Node | Use when | Inputs |
| --- | --- | --- |
| **Post Event by Name** | The sound comes from an actor (3D, follows it) | **Event Name** = `MyMod_Play_Laugh`, **Actor** = the character or self |
| **Post Event at Location by Name** | A one-off sound at a spot | **Event Name**, **Location**, **Orientation** |
| **Post Event by Name** with your Stop event | Stopping a long or looping sound | **Event Name** = `MyMod_Stop_Laugh`, same **Actor** |

> [!NOTE]
> These nodes run on each player's own machine (they are cosmetic). In a match, every player whose game should hear the sound must run the node, e.g. from a multicast event or from logic every client already runs.

### When something needs an event *asset* instead of a name

Anim notifies (`AnimNotify_AkEvent`), data tables and some game fields want an **AkAudioEvent asset**, not a string. The game posts an asset by its **asset name**, so a renamed copy of any game event asset works:

1. Unpack one game event asset (both files):

   ```powershell
   $paks = "C:\...\DeadByDaylight\Content\Paks"
   .\repak.exe unpack -q -o C:\DBDAudio\work\evt -i "DeadByDaylight/Content/Audio/AudioEvents/Dialog/Survivor/SVR_F19/AudioEvent_DIALOG_SVR_F19_MENU_STOP.*" "$paks\pakchunk1-WindowsNoEditor.pak"
   ```

2. Open the `.uasset` in **UAssetGUI** ([github.com/atenfyr/UAssetGUI](https://github.com/atenfyr/UAssetGUI)), engine version **4.27**.
3. In the **Name Map**, change the two entries that hold the old name:
   - `/Game/Audio/AudioEvents/Dialog/Survivor/SVR_F19/AudioEvent_DIALOG_SVR_F19_MENU_STOP` → `/Game/Audio/AudioEvents/MyMod/MyMod_Play_Laugh`
   - `AudioEvent_DIALOG_SVR_F19_MENU_STOP` → `MyMod_Play_Laugh`
4. **Save As** `C:\DBDAudio\mod\DeadByDaylight\Content\Audio\AudioEvents\MyMod\MyMod_Play_Laugh.uasset` (the `.uexp` is written next to it).
5. Point your notify or table at `/Game/Audio/AudioEvents/MyMod/MyMod_Play_Laugh`.

> [!IMPORTANT]
> The bank still has to be loaded first (**Load Bank by Name**, above). An event asset alone does not load it.

### Cook

Cook your Blueprints in the DBDModKit editor as usual, then copy the cooked `.uasset`/`.uexp` files into `C:\DBDAudio\mod\DeadByDaylight\Content\...` at their game paths. The `.bnk` does not need cooking: it is already in the mod folder from [C6](#c6-check-fix-the-header-copy).

## Pack and install

One command turns `C:\DBDAudio\mod` into a pak; you drop it in the game's `Paks` folder.

**1. Check the mod folder.** Paths inside must match the game exactly. Example with all three kinds of files:

```
C:\DBDAudio\mod\
  DeadByDaylight\Content\WwiseAudio\Windows\SVR_F11.bnk        (Path A, embedded)
  DeadByDaylight\Content\WwiseAudio\Windows\859478238.wem       (Path A, streamed)
  DeadByDaylight\Content\WwiseAudio\Windows\MyMod_Audio.bnk     (Path C)
  DeadByDaylight\Content\Audio\AudioEvents\MyMod\MyMod_Play_Laugh.uasset / .uexp   (Path C, optional)
```

No `.xml`, no `Init.bnk`, no leftovers.

**2. Pick a name.** Format: `pakchunk<number>(<ModName>)-WindowsNoEditor.pak`. Sound mods use numbers **8000–8999**. No spaces in the name. Example: `pakchunk8001(CheerfulCoughs)-WindowsNoEditor.pak`.

**3. Pack** (PowerShell, in `C:\DBDAudio\tools`):

```powershell
.\repak.exe pack --version V11 C:\DBDAudio\mod "C:\DBDAudio\pakchunk8001(CheerfulCoughs)-WindowsNoEditor.pak"
```

- `V11` = the pak format of UE 4.27. The mount point (`../../../`) is repak's default; leave it.
- Quote the output path: the brackets in the name confuse PowerShell otherwise.

**4. Verify** (optional): `.\repak.exe list "C:\DBDAudio\pakchunk8001(CheerfulCoughs)-WindowsNoEditor.pak"` must show paths starting with `DeadByDaylight/Content/...`.

**5. Install.** Copy the pak to `...\Dead by Daylight\DeadByDaylight\Content\Paks\`. Start the game and trigger the sound.

**Uninstall:** delete the pak. The game's own files were never touched.

**Changing it later:** edit, re-run the `replace` / Generate + `fixheader` steps, pack again, overwrite the pak. Close the game first; Windows locks paks while it runs.

## Troubleshooting

Wwise in the game never shows an error: a bad bank or file is simply skipped. Work down the row that matches what you hear.

| What happens | Most likely cause | Fix |
| --- | --- | --- |
| Nothing changed at all | Pak not loaded: wrong folder, or wrong paths inside | `repak list` the pak: paths must start `DeadByDaylight/Content/WwiseAudio/Windows/`. Pak must sit in `Content\Paks`. |
| Nothing changed at all | Another mod replaces the same bank | Remove the other mod, or do both changes in one bank |
| Nothing changed at all | Wrong spot: sound is streamed but you edited the bank (or the reverse); or wrong language folder | Re-check with `bnktool event`: the last column says where it lives |
| Old sound still plays sometimes | The event picks from several takes | `bnktool event` lists all of them: replace every ID |
| Replaced sound is silent | File is not a Wwise 2021 `.wem` (a renamed WAV, or a live file with a hash chunk) | Make it in Wwise 2021.1.11, or run `striphash` |
| Replaced sound is silent or garbled | Channel count differs from the original | Match mono/stereo, convert again |
| Custom bank: total silence | Bank version not 140 | `bnktool info`; regenerate with Wwise 2021.1.x |
| Custom bank: total silence | Output bus is *Master Audio Bus* or another name the game lacks | Route to a bus from the [C1 table](#c1-why-bus-names-matter), generate, `fixheader` again |
| Custom bank: total silence | Bank never loaded | **Load Bank by Name** must run first; the name must equal the file name. File called a number like `1234567.bnk`? Tick *Use SoundBank names*. |
| Custom bank: total silence | Event name typo, or event not added to the bank | Names must match exactly; check the SoundBank Editor list |
| Custom bank: total silence | Sounds imported as *Sound Voice*, or *Stream* ticked | Re-import as *Sound SFX*, untick *Stream*, generate |
| Only you hear it, others don't | The node ran only on your machine | Run it on every client (multicast or shared logic) |
| All game audio broke | You shipped an `Init.bnk` | Delete it from the mod folder, repack |
| Plays flat when it should come from a character (or the reverse) | Positioning settings | C3 step 5: 3D needs Position + Orientation and an attenuation |
| Too quiet / too loud | WAV level | Adjust in Audacity, redo the `.wem` (custom bank: or the actor-mixer's Voice Volume) |
| Starts late | Silence at the start of the WAV | Trim it |
| Pak can't be overwritten | The game is running | Close the game first |

> [!TIP]
> **Good habit:** always run `replace` on the **original** bank from `game_audio` with **all** your swaps in one command. Re-running it on an already changed bank works too, but starting from the original keeps mistakes from piling up.

## Appendix: bnktool.py

### Cheat sheet

| Command | Does |
| --- | --- |
| `python bnktool.py find FOLDER word` | Search events and sound names in every bank's `.xml` |
| `python bnktool.py event FOLDER AudioEvent_Name` | Every sound one event plays, and where each lives |
| `python bnktool.py list BANK.bnk` | Every embedded sound: ID, size, codec, channels, rate, original name |
| `python bnktool.py info BANK.bnk` | Bank version (must be 140) and project ID |
| `python bnktool.py extract BANK.bnk OUTFOLDER` | Save every embedded sound as `<id>.wem` |
| `python bnktool.py replace IN.bnk OUT.bnk ID new.wem [ID new.wem ...]` | Swap embedded sounds, write a new bank |
| `python bnktool.py striphash in.wem out.wem` | Make a live-build `.wem` playable in 6.7.2 |
| `python bnktool.py fixheader MyBank.bnk GameBank.bnk` | Give your custom bank the game's project ID |

### Source

The script is [`bnktool.py`](bnktool.py) in this folder. Copy it to `C:\DBDAudio\tools\`. It needs nothing but Python.

No download possible? Open the full source below and save it as `bnktool.py` (Notepad: *Save as type* = *All files*).

<details>
<summary>Show the full bnktool.py source</summary>

```python
#!/usr/bin/env python3
"""bnktool.py - small Wwise SoundBank helper for Dead by Daylight 6.7.2 (Wwise 2021.1, bank version 140).

Needs only Python 3.8+. No other installs.

  python bnktool.py info     BANK.bnk                    version, bank id, project id, media/object counts
  python bnktool.py list     BANK.bnk                    every embedded sound: media id, size, channels, rate
                                                         (+ original file name if BANK.xml sits next to it)
  python bnktool.py extract  BANK.bnk OUT_FOLDER         write every embedded sound as OUT_FOLDER/<id>.wem
  python bnktool.py find     WWISE_FOLDER TEXT           search every bank's .xml (event names, file names, ids)
  python bnktool.py event    WWISE_FOLDER EVENT_NAME     every sound one event can play, and where each one is
  python bnktool.py replace  IN.bnk OUT.bnk ID NEW.wem [ID NEW.wem ...]
                                                         swap embedded sound(s) by media id, write OUT.bnk
  python bnktool.py striphash IN.wem OUT.wem             make a newer-Wwise (2023+) .wem playable in 2021.1
  python bnktool.py fixheader CUSTOM.bnk GAME.bnk        copy the game bank's project id into your custom bank
"""
import os, re, struct, sys


def u32(b, o): return struct.unpack_from("<I", b, o)[0]


class Bank:
    def __init__(self, path):
        self.path = path
        d = open(path, "rb").read()
        self.order, self.raw, o = [], {}, 0
        while o + 8 <= len(d):
            tag, n = d[o:o + 4].decode("latin1"), u32(d, o + 4)
            self.order.append(tag); self.raw[tag] = bytearray(d[o + 8:o + 8 + n]); o += 8 + n
        if "BKHD" not in self.raw: sys.exit(f"{path}: not a Wwise SoundBank")
        self.version, self.bank_id = struct.unpack_from("<II", self.raw["BKHD"], 0)
        self.media = {}                                   # id -> bytes, in DIDX order
        if "DIDX" in self.raw:
            dx, da = self.raw["DIDX"], self.raw["DATA"]
            for i in range(0, len(dx), 12):
                mid, off, sz = struct.unpack_from("<III", dx, i)
                self.media[mid] = bytes(da[off:off + sz])
        self.objs = []                                    # [type, id, bytearray body]
        if "HIRC" in self.raw:
            h = self.raw["HIRC"]; p = 4
            for _ in range(u32(h, 0)):
                t, sz, oid = h[p], u32(h, p + 1), u32(h, p + 5)
                self.objs.append([t, oid, bytearray(h[p + 9:p + 5 + sz])]); p += 5 + sz

    def save(self, path):
        if "HIRC" in self.raw:
            self.raw["HIRC"] = bytearray(struct.pack("<I", len(self.objs)) + b"".join(
                struct.pack("<BII", t, len(b) + 4, i) + b for t, i, b in self.objs))
        if self.media:
            dx, da = bytearray(), bytearray()
            for mid, data in self.media.items():
                while len(da) % 16: da += b"\0"            # Wwise aligns each sound to 16 bytes
                dx += struct.pack("<III", mid, len(da), len(data)); da += data
            self.raw["DIDX"], self.raw["DATA"] = dx, da
        out = b"".join(t.encode("latin1") + struct.pack("<I", len(self.raw[t])) + self.raw[t] for t in self.order)
        open(path, "wb").write(out)


def wem_fmt(w):
    """(codec, channels, sample rate) from a .wem RIFF header, or None"""
    if w[:4] not in (b"RIFF", b"RIFX"): return None
    p = 12
    while p + 8 <= len(w):
        tag, n = w[p:p + 4], u32(w, p + 4)
        if tag == b"fmt ":
            codec, ch, rate = struct.unpack_from("<HHI", w, p + 8)
            return {0xFFFF: "vorbis", 0x0002: "adpcm", 0xFFFE: "pcm", 0x0001: "pcm", 0x3041: "opus"}.get(codec, hex(codec)), ch, rate
        p += 8 + n + (n & 1)
    return None


def xml_names(bank_path):
    x = os.path.splitext(bank_path)[0] + ".xml"
    if not os.path.exists(x): return {}
    t = open(x, encoding="utf-8", errors="ignore").read()
    return {int(i): n for i, n in re.findall(r'<File Id="(\d+)"[^>]*>\s*<ShortName>([^<]+)</ShortName>', t)}


def cmd_info(bank):
    b = Bank(bank); h = b.raw["BKHD"]
    proj = u32(h, 16) if len(h) >= 20 else None
    print(f"bank version {b.version}  (6.7.2 = 140)\nbank id      {b.bank_id}\nproject id   {proj}  (6.7.2 = 1796)")
    print(f"embedded sounds {len(b.media)}\nHIRC objects    {len(b.objs)}")
    if b.version != 140: print("WARNING: not version 140 -> 6.7.2 will refuse to load this bank")


def cmd_list(bank):
    b = Bank(bank); names = xml_names(bank)
    for mid, data in b.media.items():
        f = wem_fmt(data); f = f"{f[0]} {f[1]}ch {f[2]}Hz" if f else "?"
        print(f"{mid:>10}  {len(data):>9} B  {f:<22} {names.get(mid, '')}")
    print(f"{len(b.media)} embedded sounds")


def cmd_extract(bank, out):
    b = Bank(bank); os.makedirs(out, exist_ok=True)
    for mid, data in b.media.items(): open(os.path.join(out, f"{mid}.wem"), "wb").write(data)
    print(f"{len(b.media)} .wem files -> {out}")


def didx_ids(bank_path):
    if not os.path.exists(bank_path): return set()
    d = open(bank_path, "rb").read(); o = 0
    while o + 8 <= len(d):
        tag, n = d[o:o + 4], u32(d, o + 4)
        if tag == b"DIDX": return {u32(d, o + 8 + i) for i in range(0, n, 12)}
        o += 8 + n
    return set()


def cmd_find(folder, text):
    """folder = the WwiseAudio/Windows folder you unpacked (banks + .xml + streamed .wem)"""
    text_l = text.lower(); events, sounds = {}, {}
    loose = {}                                            # id -> path of a streamed .wem
    for root, _, files in os.walk(folder):
        for f in files:
            if f.endswith(".wem") and f[:-4].isdigit(): loose[int(f[:-4])] = os.path.relpath(os.path.join(root, f), folder)
    for root, _, files in os.walk(folder):
        for f in sorted(files):
            if not f.endswith(".xml") or f == "SoundbanksInfo.xml": continue
            bank = os.path.join(root, f[:-4] + ".bnk"); rel = os.path.relpath(bank, folder)
            x = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
            emb = didx_ids(bank)
            for m in re.finditer(r'<Event Id="(\d+)" Name="([^"]+)"', x):
                if text_l in m.group(2).lower() or text == m.group(1):
                    events.setdefault(m.group(2), set()).add(rel)
            for m in re.finditer(r'<File Id="(\d+)" Language="([^"]+)">\s*<ShortName>([^<]+)</ShortName>', x):
                mid = int(m.group(1))
                if not (text_l in m.group(3).lower() or text == m.group(1)): continue
                s = sounds.setdefault(mid, [m.group(3), set()])
                if mid in emb: s[1].add(f"embedded in {rel}")
                elif mid in loose: s[1].add(f"streamed file {loose[mid]}")
    for name, banks in sorted(events.items()):
        print(f"EVENT  {name}   bank: {', '.join(sorted(banks))}")
    for mid, (name, where) in sorted(sounds.items(), key=lambda kv: kv[1][0]):
        print(f"SOUND  {mid}  {name}   {'; '.join(sorted(where)) or 'not found in this folder'}")
    print(f"{len(events)} event(s), {len(sounds)} sound(s)")


def cmd_event(folder, name):
    loose = {}
    for root, _, files in os.walk(folder):
        for f in files:
            if f.endswith(".wem") and f[:-4].isdigit(): loose[int(f[:-4])] = os.path.relpath(os.path.join(root, f), folder)
    found = {}
    for root, _, files in os.walk(folder):
        for f in sorted(files):
            if not f.endswith(".xml") or f == "SoundbanksInfo.xml": continue
            x = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
            m = re.search(r'<Event Id="\d+" Name="%s"[^>]*?(/>|>(.*?)</Event>)' % re.escape(name), x, re.S | re.I)
            if not m: continue
            for fm in re.finditer(r'<File Id="(\d+)"[^>]*>\s*<ShortName>([^<]+)</ShortName>', m.group(2) or ""):
                found[int(fm.group(1))] = fm.group(2)
    if not found: sys.exit(f"no sounds listed for event {name} (check the spelling with: find)")
    embedded = {}
    for root, _, files in os.walk(folder):
        for f in files:
            if f.endswith(".bnk"):
                for mid in didx_ids(os.path.join(root, f)) & set(found):
                    embedded.setdefault(mid, []).append(os.path.relpath(os.path.join(root, f), folder))
    for mid, n in sorted(found.items(), key=lambda kv: kv[1]):
        where = ("embedded in " + ", ".join(embedded[mid])) if mid in embedded else \
                (f"streamed file {loose[mid]}" if mid in loose else "not in this folder")
        print(f"{mid:>10}  {n}   {where}")
    print(f"{len(found)} sound(s)")


def cmd_replace(bank, out, pairs):
    b = Bank(bank)
    if len(pairs) % 2: sys.exit("replace needs ID NEW.wem pairs")
    for i in range(0, len(pairs), 2):
        mid, new = int(pairs[i]), open(pairs[i + 1], "rb").read()
        if mid not in b.media:
            sys.exit(f"{mid} is not embedded in {bank} (streamed? then replace the loose {mid}.wem file instead)")
        old = b.media[mid]
        fo, fn = wem_fmt(old), wem_fmt(new)
        if fn is None: sys.exit(f"{pairs[i + 1]} is not a .wem file")
        if b"hash" in new[12:200]: print(f"WARNING {pairs[i + 1]}: has a 'hash' chunk (Wwise 2023+): run striphash first")
        if fo and fn and fo[:2] != fn[:2]: print(f"WARNING {mid}: was {fo[0]} {fo[1]}ch, new is {fn[0]} {fn[1]}ch")
        # every sound / music track that plays this media stores its size: stream type 0, media id, size
        pat_old = struct.pack("<BII", 0, mid, len(old)); pat_new = struct.pack("<BII", 0, mid, len(new)); n = 0
        for o in b.objs:
            if o[0] in (2, 11) and pat_old in o[2]:
                o[2] = bytearray(bytes(o[2]).replace(pat_old, pat_new)); n += 1
        b.media[mid] = new
        print(f"{mid}: {len(old)} -> {len(new)} bytes, {n} sound object(s) updated")
    if os.path.dirname(out): os.makedirs(os.path.dirname(out), exist_ok=True)
    b.save(out); print(f"saved {out}")


def cmd_striphash(src, dst):
    w = open(src, "rb").read(); out, p = bytearray(w[:12]), 12
    while p + 8 <= len(w):
        tag, n = w[p:p + 4], u32(w, p + 4)
        if tag != b"hash": out += w[p:p + 8 + n + (n & 1)]
        p += 8 + n + (n & 1)
    struct.pack_into("<I", out, 4, len(out) - 8)
    open(dst, "wb").write(out); print(f"{src}: {len(w)} -> {len(out)} bytes -> {dst}")


def cmd_fixheader(custom, game):
    g, c = open(game, "rb").read(), bytearray(open(custom, "rb").read())
    if g[:4] != b"BKHD" or c[:4] != b"BKHD": sys.exit("both files must be .bnk")
    if u32(c, 8) != 140: print(f"WARNING: your bank is version {u32(c, 8)}, 6.7.2 needs 140 (use Wwise 2021.1.x)")
    old, new = u32(c, 24), u32(g, 24)
    struct.pack_into("<I", c, 24, new); open(custom, "wb").write(c)
    print(f"{custom}: project id {old} -> {new}")


if __name__ == "__main__":
    a = sys.argv[1:]
    cmds = {"info": (cmd_info, 1), "list": (cmd_list, 1), "extract": (cmd_extract, 2), "find": (cmd_find, 2), "event": (cmd_event, 2),
            "striphash": (cmd_striphash, 2), "fixheader": (cmd_fixheader, 2)}
    if a and a[0] == "replace" and len(a) >= 5: cmd_replace(a[1], a[2], a[3:])
    elif a and a[0] in cmds and len(a) - 1 == cmds[a[0]][1]: cmds[a[0]][0](*a[1:])
    else: print(__doc__)
```

</details>
