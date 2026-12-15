# DBD 6.7.2: make a fully custom survivor

Build a brand-new survivor by hand: your own model, outfits, voice bank and perks. It shows up in the character select screen, and you can play it in a match.

**Game:** Dead by Daylight 6.7.2 · **Engine:** Unreal Engine 4.27 · **Audio:** Wwise 2021.1.11

**Companion guide:** [DBD 6.7.2 audio modding](../DBD-Audio-Modding/README.md). Its Path C explains how to build a Wwise bank. This guide links to it instead of repeating it.

## Contents

- [Start here](#start-here)
- [Requirements](#requirements)
- [One-time setup](#one-time-setup)
- [Step 1: pick your IDs](#step-1-pick-your-ids)
- [Step 2: make the model in Blender](#step-2-make-the-model-in-blender)
- [Step 3: import, texture and cook in the editor](#step-3-import-texture-and-cook-in-the-editor)
- [Step 4: materials](#step-4-materials)
- [Step 5: the two pawns](#step-5-the-two-pawns)
- [Step 6: portraits and icons](#step-6-portraits-and-icons)
- [Step 7: the data tables](#step-7-the-data-tables)
- [Step 8: outfits and extra cosmetics](#step-8-outfits-and-extra-cosmetics)
- [Step 9: the voice bank](#step-9-the-voice-bank)
- [Step 10: perks](#step-10-perks)
- [Step 11: private server files](#step-11-private-server-files)
- [Step 12: pack, install, test](#step-12-pack-install-test)
- [Troubleshooting](#troubleshooting)
- [Appendix](#appendix)

## Start here

A survivor is **not one file**. It is about ten kinds of file that point at each other. Most failures come from one of them pointing at the wrong name or number.

**The pieces:**

| Piece | What it is | Made in |
| --- | --- | --- |
| Head, Torso, Legs meshes | The visible body, as 3 swappable cosmetic parts | Blender → UE editor |
| Textures + materials | How the parts look | Image editor → UE editor + UAssetGUI |
| Game pawn | The Blueprint you play in a match | UAssetGUI (clone of Mikaela or Jonah) |
| Menu pawn | The Blueprint standing in the lobby | UAssetGUI (clone) |
| Portraits + icons | Character select, HUD, store, cosmetic icons | Image editor → UE editor |
| Data tables | Register the character, cosmetics, outfits and perks | UAssetGUI |
| Voice bank | Grunts, screams, lobby lines | Wwise 2021.1.11 |
| Perks | 3 Blueprints + table rows + icons | UE editor + UAssetGUI |
| Server files | Ownership, store, unlocked perks | Text editor (JSON) |

**The order:** follow the steps top to bottom. Every step ends with a ✅ check. Don't move on until the check passes.

> [!IMPORTANT]
> **The 7 rules that matter.**
>
> 1. **Clone, don't create.** Pawns, materials and tables all start as copies of the game's own files. Making a new Blueprint *class* in the editor that the game doesn't have crashes the game on load.
> 2. **One number, everywhere.** The character index (this guide uses `200`) must be the same in **5 places**: see the [Appendix](#ids-that-must-match).
> 3. **One name, everywhere.** The character ID (`Nova`) must match in the table and all 3 server files.
> 4. **Rig to the game's skeleton in the game's pose.** Every survivor uses one skeleton, `CamperMale_REF_Skeleton` (women too). Your mesh must use its bone names **and** its reference pose, or the animations twist it.
> 5. **Only instance existing materials.** 6.7.2 can't load new shaders from your mod. Make *instances* of the game's survivor material with new textures.
> 6. **Never pack stand-ins.** The editor has placeholder copies of game assets (skeletons, materials, effects). You point at them, but they never go in your pak.
> 7. **Text is plain text.** 6.7.2 has no translations for your rows. Every name and description is a *culture-invariant string*.

**The example used throughout:** a female survivor called **Nova**.

| Thing | Value in this guide | Yours |
| --- | --- | --- |
| Character ID | `Nova` | any short word, no spaces |
| Character index | `200` | 200–299 |
| DLC ID + table folder | `Nova` | same as character ID |
| Template survivor | Mikaela (S35), index 34, pawn `CamperFemale19`, voice `SVR_F19` | Jonah (S36) for a male survivor |
| Voice | `SVR_NOVA` | `SVR_` + your name, capitals |
| Pak | `pakchunk9700(Nova)-WindowsNoEditor.pak` | 9700–9899 |

## Requirements

You need a **Windows PC**, the **6.7.2 game files** with a working **private server** (the `CDN` and `Progression` JSON files in `Binaries\Win64`), and these tools. All are free.

| Tool | Version | Needed for | Get it |
| --- | --- | --- | --- |
| Dead by Daylight 6.7.2 | 6.7.2 | Everything | Your install |
| repak | 0.2.x | Unpacking the game's paks, packing your mod | [github.com/trumank/repak](https://github.com/trumank/repak/releases) |
| UAssetGUI | 1.0.x or newer | Cloning pawns, materials, tables | [github.com/atenfyr/UAssetGUI](https://github.com/atenfyr/UAssetGUI/releases) |
| FModel | latest | Browsing the game, exporting reference meshes | [fmodel.app](https://fmodel.app/) |
| Blender | 4.x / 5.x | Modelling and rigging | [blender.org](https://www.blender.org/) |
| io_scene_psk_psa (Blender add-on) | latest | Importing the game's meshes with the full skeleton | Blender → *Get Extensions* → search **PSK** |
| DBDModKit editor (UE 4.27) | 4.27 | Importing meshes and textures, perk Blueprints, cooking | Your DBDModKit install (see its `HOW_TO_USE.md`) |
| Wwise 2021.1.11 | exactly 2021.1.x | Your voice bank | See the [audio guide](../DBD-Audio-Modding/README.md#requirements) |
| bnktool.py + Python 3.8+ | — | Checking and fixing your bank | [audio guide](../DBD-Audio-Modding/README.md#appendix-bnktoolpy) |
| An image editor | any (GIMP, Krita, Photoshop) | Textures, portraits, icons | — |
| A text editor | any (VS Code, Notepad++) | Server JSON files | — |

> [!TIP]
> **Short on time?** You can skip the voice bank ([Step 9](#step-9-the-voice-bank) has a 2-minute "borrow a voice" route) and perks ([Step 10](#step-10-perks)). A selectable survivor needs Steps 1–8 + 11–12.

> [!NOTE]
> **Not needed:** an AES key (6.7.2 paks are not encrypted) and `.sig` files (mod paks load without them).

## One-time setup

**1. Make these folders** (this guide uses `C:\DBDSurvivor`):

```
C:\DBDSurvivor\tools      repak.exe, UAssetGUI.exe, bnktool.py
C:\DBDSurvivor\game       files unpacked from the game (templates; read-only)
C:\DBDSurvivor\blender    your .blend and exported .fbx files
C:\DBDSurvivor\art        your textures, portraits, icons (PNG)
C:\DBDSurvivor\mod        exactly what goes into your pak
```

**2. Unpack the template files.** Open **PowerShell** in `C:\DBDSurvivor\tools` and run this (change the game path to yours):

```powershell
$paks = "C:\Program Files (x86)\Steam\steamapps\common\Dead by Daylight\DeadByDaylight\Content\Paks"
$out  = "C:\DBDSurvivor\game"
# Mikaela's pawns, anim BPs, driver bodies, parts, materials, textures
.\repak.exe unpack -q -f -o $out -i DeadByDaylight/Content/Characters/Campers/S35/ -i DeadByDaylight/Content/Characters/Campers/Blueprints/BP_CamperFemale19_Character.* -i DeadByDaylight/Content/Characters/Campers/Blueprints/Menu/BP_Menu_CamperFemale19.* "$paks\pakchunk141-WindowsNoEditor.pak"
# Template tables
.\repak.exe unpack -q -f -o $out -i DeadByDaylight/Content/Data/Dlc/Saturn/ -i DeadByDaylight/Content/Data/Store/Campers/Ace/OutfitDB.* "$paks\pakchunk4-WindowsNoEditor.pak"
# Mikaela's voice bank asset
.\repak.exe unpack -q -f -o $out -i DeadByDaylight/Content/Audio/SoundBanks/SVR_F19.* "$paks\pakchunk1-WindowsNoEditor.pak"
```

> [!WARNING]
> **repak `-i` matches the start of a path.** End a folder with `/`, and a single asset with `.*` (that catches both `.uasset` and `.uexp`). A path without either extracts **nothing, with no error**. And `-o` must be a full path.

**3. Set up UAssetGUI.** Open it → *Utils → Engine version* → **4.27**. No mappings file is needed; 6.7.2 assets have normal tagged properties.

**4. Set up FModel.** *Settings → General*: game directory = the `Paks` folder, UE version **GAME_UE4_27**. No AES key.

✅ **Check:** `C:\DBDSurvivor\game\DeadByDaylight\Content\Characters\Campers\Blueprints\BP_CamperFemale19_Character.uasset` and `...\Data\Dlc\Saturn\CharacterDescriptionDB.uasset` exist.

## Step 1: pick your IDs

Write these down now. You'll type them a lot.

| What | Rule | Nova |
| --- | --- | --- |
| **Character ID** | Short, unique, no spaces or `_digits` at the end | `Nova` |
| **Character index** | 200–299, unused by any other mod you run | `200` |
| **Gender template** | Female → Mikaela (`CamperFemale19`, `SVR_F19`, `S35`). Male → Jonah (`CamperMale17`, `SVR_M17`, `S36`) | Female |
| **Pawn names** | `BP_CamperFemale<ID>_Character` and `BP_Menu_CamperFemale<ID>` | `BP_CamperFemaleNova_Character`, `BP_Menu_CamperFemaleNova` |
| **Content folder** | `/Game/Characters/Campers/<ID>/` | `/Game/Characters/Campers/Nova/` |
| **Item IDs** | `<ID>_Head01`, `<ID>_Torso01`, `<ID>_Legs01`, then `02`, `03`… | `Nova_Head01` … |
| **Perk IDs** | `<ID>P01`, `<ID>P02`, `<ID>P03` | `NovaP01` … |
| **Voice name** | `SVR_` + ID in capitals | `SVR_NOVA` |

> [!CAUTION]
> **Don't end a name with `_` + digits** (like `Nova_2`). Unreal stores those as "base name + number", so a rename in UAssetGUI silently keeps the old number. `Nova_Head01` is fine (no underscore right before the digits).

> [!TIP]
> **Why the gender template matters:** the game decides "male or female animation set" from the pawn's parent Blueprint, not from your mesh. A female model on Jonah's pawn walks like Jonah.

## Step 2: make the model in Blender

Your survivor is **3 separate skinned meshes** (Head, Torso, Legs) on the game's survivor skeleton. An invisible "driver" body plays the animations; your 3 parts copy its bones by name.

### 2.1 Get the skeleton and a reference body

1. In **FModel**, open `DeadByDaylight/Content/Characters/Campers/S35/Models/`.
2. Right-click each of these → **Export Model** (format **PSK**, in *Settings → Models*):
   - `Head/S35_Head00_REF`
   - `Torso/S35_Torso01_REF`
   - `legs/S35_Legs01_REF`
3. In Blender, **File → Import → Unreal PSK** for each. Each brings the **full 318-bone skeleton** (`joint_Char` is the root).

### 2.2 Build your parts

1. Keep **one** of the imported armatures. Delete Mikaela's meshes when you no longer need them as a size reference.
2. Model (or import) your character. Match Mikaela's height and proportions closely: the animations are made for this skeleton.
3. Split it into **3 objects**: `Nova_Head01`, `Nova_Torso01`, `Nova_Legs01`. Hair can stay part of the head.
4. Parent each to the armature (**Ctrl+P → With Empty Groups**) and weight-paint. Or transfer weights from Mikaela's parts: *Data Transfer* modifier → *Vertex Data → Vertex Groups*.

> [!WARNING]
> **Do not move, rotate, add or rename bones. Do not apply a new rest pose.** The game's animations store absolute bone rotations. A mesh bound in a different pose deforms in game (bent toes, twisted thumbs). Sculpt your mesh **to fit the skeleton**, never the other way round.

**Rules for the parts:**

| Part | Must have | Notes |
| --- | --- | --- |
| Head | Weights on `joint_Head_01`, `joint_NeckA_01` + the **face bones** (`jaw`, `eye_LT`, `eye_RT`, `lips_*`…) | No face weights = no facial animation. Eyes, lashes, teeth, hair go here. |
| Torso | Spine (`joint_TorsoA/B/C_01`), arms, hands, **all finger bones** | Hands belong to the torso. |
| Legs | Pelvis (`joint_Pelvis_01`), hips, knees, feet, toes | Shoes belong to the legs. |

- Where parts meet (neck, waist), the seam vertices must sit at **the same spot with the same weights** in both parts, or you'll see gaps when they bend.
- **Material slots:** one or two per part is plenty. Name them (e.g. `M_Nova_Torso`); you'll set the real materials in Step 4.
- Polycount: survivors are about 15–40k triangles for all 3 parts together.

### 2.3 Export to FBX

Select **one part + the armature** → *File → Export → FBX*, once per part:

| Setting | Value |
| --- | --- |
| Limit to | **Selected Objects** |
| Object types | Armature + Mesh |
| Apply Scalings | **FBX Units Scale** |
| Forward / Up | `-Y Forward`, `Z Up` (defaults) |
| Armature → Add Leaf Bones | **Off** |
| Armature → Only Deform Bones | Off |
| Bake Animation | **Off** |

Save as `C:\DBDSurvivor\blender\Nova_Head01.fbx`, `Nova_Torso01.fbx`, `Nova_Legs01.fbx`.

✅ **Check:** re-import one FBX into a fresh Blender scene. Its bones are named `joint_*`, there is no extra bone ending in `_end`, and the mesh stands in the same place and pose as before.

## Step 3: import, texture and cook in the editor

Here the DBDModKit editor turns your FBX and PNG files into cooked game files.

### 3.1 Textures

Per material you need up to 3 textures:

| Texture | Suffix | Channels | Import settings |
| --- | --- | --- | --- |
| Color | `_BC` | RGB = color | Compression **Default**, sRGB **on** |
| Normal map | `_N` | DirectX style (green **down**) | Compression **Normalmap**, sRGB **off** |
| ORM | `_ORM` | R = ambient occlusion, G = roughness, B = metallic | Compression **Masks**, sRGB **off** |

Sizes: powers of two, 2048×2048 for torso/legs, 1024–2048 for the head.

1. In the editor's Content Browser, make the folder `Content/Characters/Campers/Nova/Textures/`.
2. Drag your PNGs in. Name them `T_NovaTorso01_BC`, `T_NovaTorso01_N`, `T_NovaTorso01_ORM` and so on.
3. Open each and set the settings from the table. Save.

> [!TIP]
> Blender (OpenGL) normal maps have green **up**. Flip the green channel before importing, or the lighting dents inward.

### 3.2 Placeholder materials

The mesh import needs materials to point at. Make **empty placeholders at the paths your real materials will have** (they never ship; [Step 4](#step-4-materials) makes the real ones):

1. Make `Content/Characters/Campers/Nova/Materials/`.
2. Right-click → *Material → Material Instance*. Name it `MI_NovaTorso01`. Do the same for `MI_NovaHead01`, `MI_NovaLegs01` (and `MI_NovaHair01` if your hair has its own slot).

### 3.3 Meshes

1. Make `Content/Characters/Campers/Nova/Models/`.
2. Drag in `Nova_Torso01.fbx`. In the FBX dialog:

   | Option | Value |
   | --- | --- |
   | Skeleton | **CamperMale_REF_Skeleton** (the stand-in at `/Game/Characters/Campers/Models/`) |
   | Import Animations | Off |
   | Create Physics Asset | On |
   | Import Materials / Textures | Off |
   | Use T0 As Ref Pose | Off |

3. If it says **"failed to merge bones"**, your hierarchy doesn't match. Go back to [2.2](#22-build-your-parts).
4. Rename the mesh `Nova_Torso01_REF`. Open it → in each material slot pick your placeholder `MI_NovaTorso01`.
5. Repeat for Head and Legs.

### 3.4 Cook

Close the editor (it locks files), then run in PowerShell:

```powershell
& "<DBDModKit>\Engine\Binaries\Win64\UE4Editor-Cmd.exe" "<DBDModKit>\DeadByDaylight\DeadByDaylight.uproject" -run=cook -targetplatform=WindowsNoEditor -unversioned -iterate=false -unattended -nopause -cookdir="<DBDModKit>\DeadByDaylight\Content\Characters\Campers\Nova"
```

The log must end with **`Success - 0 error(s)`**.

### 3.5 Copy the good files

From `<DBDModKit>\DeadByDaylight\Saved\Cooked\WindowsNoEditor\DeadByDaylight\Content\Characters\Campers\Nova\` copy into `C:\DBDSurvivor\mod\DeadByDaylight\Content\Characters\Campers\Nova\`:

| Copy | Skip |
| --- | --- |
| `Models\*` (meshes + physics assets, `.uasset` + `.uexp` + `.ubulk`) | `Materials\*` (placeholders) |
| `Textures\*` (`.uasset` + `.uexp` + `.ubulk`) | anything outside the `Nova` folder (stand-ins) |

✅ **Check:** in FModel, open your **cooked** `Nova_Torso01_REF` from the mod folder (*Directory → Open* on the mod folder, or just pack and open the pak later). Its skeleton must read `/Game/Characters/Campers/Models/CamperMale_REF_Skeleton`.

## Step 4: materials

The game can only draw materials whose shaders it already has. So you **copy a cooked game material instance** and swap its textures. It then reuses the game's shader, and no new shader is needed.

**Template:** `MI_S35Torso01` (parent `MI_Camper_Cust` → `M_CAMPER_CUST`, the standard survivor skin/cloth material). Use it for head, torso and legs. For hair cards with transparency, use `MI_S35Hair01` instead (parent `MI_HairNextGenTAA`).

Per material:

1. Copy `C:\DBDSurvivor\game\...\S35\Materials\Outfit01\MI_S35Torso01.uasset` **and** `.uexp` to `C:\DBDSurvivor\mod\...\Characters\Campers\Nova\Materials\`. Rename both to `MI_NovaTorso01`.
2. Open `MI_NovaTorso01.uasset` in UAssetGUI → **Name Map**. Edit these entries (double-click to edit):

   | Old | New |
   | --- | --- |
   | `/Game/Characters/Campers/S35/Materials/Outfit01/MI_S35Torso01` | `/Game/Characters/Campers/Nova/Materials/MI_NovaTorso01` |
   | `MI_S35Torso01` | `MI_NovaTorso01` |
   | `/Game/Characters/Campers/S35/Textures/Outfit01/T_S35Torso01_BC` | `/Game/Characters/Campers/Nova/Textures/T_NovaTorso01_BC` |
   | `T_S35Torso01_BC` | `T_NovaTorso01_BC` |
   | … the same for `_N` and `_ORM` | … |

3. **Save** (File → Save). UAssetGUI writes both files.

> [!IMPORTANT]
> **Change only names and texture paths.** Don't add parameters, don't touch *static switches* or *Base Property Overrides* (blend mode, two-sided). Those create a new shader permutation the game doesn't have → the part renders invisible or crashes the renderer.

**Parameters you may tweak** in the export view (*Export 1 → ScalarParameterValues / VectorParameterValues*): `SpecularValue`, color tints, the hair's `OverallColor` / `Root Color` / `Tip color`.

✅ **Check:** UAssetGUI's **Import** list for the material shows your 3 `T_Nova…` textures, and the parent is still `/Game/Characters/Campers/Materials/MI_Camper_Cust`.

## Step 5: the two pawns

The game spawns your character from two Blueprints, found through the character table:

- **Game pawn**: the one you play.
- **Menu pawn**: the one in the lobby.

You clone Mikaela's and change names and numbers. Her invisible driver bodies (`S35_DSkeleton_REF`, `S35_DSkeleton_menu_REF`) and anim Blueprints stay as they are: they're game files and need no copy.

> [!NOTE]
> **What that means:** Nova uses Mikaela's facial idle and her lobby idle/sitting animations. That's the easy route. Custom lobby animations need sequences built on `CamperMenu_REF_Skeleton` in the editor plus a cloned `AB_Menu_S35`; that is beyond this guide.

### 5.1 Game pawn

1. Copy `game\...\Characters\Campers\Blueprints\BP_CamperFemale19_Character.uasset` + `.uexp` to `mod\...\Characters\Campers\Blueprints\` and rename both to `BP_CamperFemaleNova_Character`.
2. Open it in UAssetGUI → **Name Map**. Edit **every entry that contains `CamperFemale19`**, replacing `CamperFemale19` with `CamperFemaleNova`. There are at least these 4:
   - `/Game/Characters/Campers/Blueprints/BP_CamperFemale19_Character`
   - `BP_CamperFemale19_Character_C`
   - `Default__BP_CamperFemale19_Character_C`
   - `ExecuteUbergraph_BP_CamperFemale19_Character`
3. **Voice bank.** Edit these 2 entries (skip if you borrow a voice, see [Step 9](#step-9-the-voice-bank)):
   - `/Game/Audio/SoundBanks/SVR_F19` → `/Game/Audio/SoundBanks/SVR_NOVA`
   - `SVR_F19` → `SVR_NOVA`
4. **Export view** → find `Default__BP_CamperFemaleNova_Character_C`:
   - `_characterIndex` (Int) → **`200`**.
5. Find the export `CustomizedAudio_GEN_VARIABLE`:
   - `AudioCharacterNameDefaultSwitchState` (a **string**, so it's here and not in the name map) → **`SVR_NOVA`**.
   - `AudioCharacterShoesDefaultSwitchState`: footstep material (`Sandals`). Leave it as it is.
6. Save.

### 5.2 Menu pawn

1. Copy `BP_Menu_CamperFemale19.uasset` + `.uexp` to `mod\...\Characters\Campers\Blueprints\Menu\` → rename to `BP_Menu_CamperFemaleNova`.
2. Name Map: replace `CamperFemale19` with `CamperFemaleNova` in every entry, as above.
3. Export `Default__BP_Menu_CamperFemaleNova_C` → `_characterIndex` = **`200`**.
4. Export `CustomizedAudio_GEN_VARIABLE` → `AudioCharacterNameDefaultSwitchState` = **`SVR_NOVA`**.
5. Export `LobbyDialogueComponent_GEN_VARIABLE` holds Mikaela's lobby voice lines (`C1`…`C8` arrays). Either:
   - **Empty it:** delete the entries of each array → Nova is quiet in the lobby. Do this for now.
   - **Your own lines:** see [9.5](#95-optional-lobby-voice-lines).
6. Save.

> [!WARNING]
> **The `_digits` trap.** UAssetGUI shows some names as `Name` + a separate number (e.g. `AB_Survivor` with number `36` means `AB_Survivor_35`). If you ever rename something that ends in `_<digits>`, change the number on the import too. With the names in this guide you never have to.

✅ **Check:** search the Name Map (Ctrl+F) for `CamperFemale19` → **0 results**. For `SVR_F19` → 0 results, unless you kept the lobby lines.

## Step 6: portraits and icons

All UI images are textures under `/Game/UI/UMGAssets/Icons/`. Tables refer to most of them with a **fake file path**: `UI/Icons/X/Y.png` means the texture `/Game/UI/UMGAssets/Icons/X/Y`.

| Image | Size | Editor folder (`Content/UI/UMGAssets/Icons/…`) | Name |
| --- | --- | --- | --- |
| Character select portrait | 512×512 | `CharPortraits/Nova/` | `Nova_charSelect_portrait` |
| HUD portrait (in-match) | 128×128 | `CharPortraitsHUD/Nova/` | `T_Nova_charSelect_portrait_HUD` |
| Store background | 512 wide × 1024 tall | `StoreBackgrounds/Nova/` | `Nova_storeBackground` |
| Cosmetic icon (each part, each outfit) | 512×512 | `Customization/Nova/` | `Nova_Head01`, `Nova_Torso01`… |
| Perk icon | 256×256 | `Perks/Nova/` | `iconPerks_<PerkName>` |

**Make them:** transparent PNGs. Look at the game's icons in FModel (e.g. `Icons/CharPortraits/Saturn/S35_charSelect_portrait`) and match framing and style.

**Import** into those folders in the editor, then per texture:

| Setting | Value |
| --- | --- |
| Compression Settings | **Default** (DXT5 with alpha) |
| Mip Gen Settings | **NoMipmaps** (HUD portrait: leave default) |
| Texture Group | **UI** |
| sRGB | On |

Cook with `-cookdir=<DBDModKit>\DeadByDaylight\Content\UI\UMGAssets\Icons` and copy your folders (only the `Nova` ones) to `mod\DeadByDaylight\Content\UI\UMGAssets\Icons\…`.

✅ **Check:** each icon has `.uasset` + `.uexp` in the mod folder, under the same sub-path as in the editor.

## Step 7: the data tables

Tables tell the game "character 200 exists, here are its parts". The game reads **every** folder in `Content/Data/Dlc/`, so your tables go in `Data/Dlc/Nova/` and you never edit the game's own tables.

You copy the tables of Mikaela's chapter (`Saturn`), empty them, and fill in your own rows.

**General UAssetGUI moves** (for every table):

- Rows are under **Export 1 → Data**. Right-click a row → *Duplicate* / *Delete*. Click a row's name to rename it.
- **Text fields** (DisplayName, Description…) are `TextProperty`. Set **HistoryType = None** and type your text in **CultureInvariantString**. The game's localized keys won't resolve for your rows.
- **New names:** if UAssetGUI refuses a value with "not in name map", add it in **Name Map** first (right-click → *Add*), then type it.
- **Save as** into `C:\DBDSurvivor\mod\DeadByDaylight\Content\Data\Dlc\Nova\`. Then in the Name Map change `/Game/Data/Dlc/Saturn/<Table>` to `/Game/Data/Dlc/Nova/<Table>` and save again.

### 7.1 DlcDB

Template: `Saturn\DlcDB.uasset`. Keep **one** row, delete the rest.

| Field | Value |
| --- | --- |
| Row name | `Nova` |
| `ID` | `Nova` |
| `Description` | `Nova` |
| `UISortOrder` | `200` |
| `DlcIdSteam` etc. | anything unique, e.g. `900200` (no real store checks it) |

### 7.2 CharacterDescriptionDB

Template: `Saturn\CharacterDescriptionDB.uasset`. Keep row **`34`** (Mikaela), delete the others.

| Field | Value |
| --- | --- |
| Row name | `200` |
| `CharacterIndex` | `200` |
| `Role` | `EPlayerRole::VE_Camper` (keep) |
| `DisplayName` | `Nova` (culture-invariant) |
| `BackStory`, `Biography` | your text (culture-invariant) |
| `IconFilePath` | `UI/Icons/CharPortraits/Nova/Nova_charSelect_portrait.png` |
| `HudIcon` | object → `/Game/UI/UMGAssets/Icons/CharPortraitsHUD/Nova/T_Nova_charSelect_portrait_HUD` (edit the **Import** it points at: package path + object name) |
| `BackgroundImagePath` | `UI/Icons/StoreBackgrounds/Nova/Nova_storeBackground.png` |
| `CustomizationDescription[0..2]` | Category `SurvivorHead` / `SurvivorTorso` / `SurvivorLegs` → `DefaultItemId.RowValue` = `Nova_Head01` / `Nova_Torso01` / `Nova_Legs01` |
| `ChapterDlcId` | `Nova` |
| `AvailableIfDlcInstalled` | `True` |
| `DebugName` | `[Nova]` |
| `IsInChunk0` | `False` |
| `GamePawn` | `/Game/Characters/Campers/Blueprints/BP_CamperFemaleNova_Character.BP_CamperFemaleNova_Character_C` |
| `MenuPawn` | `/Game/Characters/Campers/Blueprints/Menu/BP_Menu_CamperFemaleNova.BP_Menu_CamperFemaleNova_C` |
| `Gender` | `EGender::VE_Female` |
| `CharacterId` | `Nova` |

Leave every other field as copied.

### 7.3 CustomizationItemDB

Template: `Saturn\CustomizationItemDB.uasset`. Keep one **S35 head**, one **S35 torso** and one **S35 legs** row as models, delete the rest.

For each part (row names `Nova_Head01`, `Nova_Torso01`, `Nova_Legs01`):

| Field | Value |
| --- | --- |
| `CustomizationId` | same as the row name |
| `Category` | `ECustomizationCategory::SurvivorHead` / `SurvivorTorso` / `SurvivorLegs` |
| `ItemMesh` | `/Game/Characters/Campers/Nova/Models/Nova_Torso01_REF.Nova_Torso01_REF` |
| `MaterialsMap` | **empty it** (the mesh already has its materials) |
| `SocketAttachements` | **empty it** (unless you made an accessory Blueprint) |
| `SkeletalComponentTags` | empty |
| `AssociatedCharacter` | `200` |
| `Rarity` | `EItemRarity::Common` |
| `CollectionName` | e.g. `Nova Essentials` |
| `UIData.DisplayName` / `Description` | your text (culture-invariant) |
| `UIData.IconFilePathList[0]` | `UI/Icons/Customization/Nova/Nova_Torso01.png` |
| `Availability.itemAvailability` | `Available` |
| `Availability.DLCId` | **`0`** (an empty value hides the item in 6.7.2) |
| `CustomSFXs` | empty |

✅ **Check:** the 3 row names exactly match the 3 `DefaultItemId` values in CharacterDescriptionDB.

At this point you have a **minimum working survivor** (once [server files](#step-11-private-server-files) and [packing](#step-12-pack-install-test) are done). Steps 8–10 add outfits, voice and perks.

## Step 8: outfits and extra cosmetics

**An extra part** (another shirt, say `Nova_Torso02`):

1. Model, import and cook it like [Steps 2–4](#step-2-make-the-model-in-blender) (new mesh, new material instance).
2. Duplicate the `Nova_Torso01` row in CustomizationItemDB → rename to `Nova_Torso02` → change `CustomizationId`, `ItemMesh`, `UIData` (name, icon), and `Rarity` if you like.
3. Add it to the server's catalog and inventory ([Step 11](#step-11-private-server-files)), or it won't show.

**A recolor** (same mesh, other textures): same as above, but keep the same `ItemMesh` and put your new material in `MaterialsMap`: key = the mesh's **slot name**, value = your new MI path.

**An outfit** (a set of parts that equip together):

Template: `Data\Store\Campers\Ace\OutfitDB.uasset`. Keep one row, delete the rest.

| Field | Value |
| --- | --- |
| Row name + `ID` | `Nova_outfit_01` |
| `OutfitItems` | `[Nova_Head02, Nova_Torso02, Nova_Legs02]` (parts that exist in CustomizationItemDB) |
| `UIData.DisplayName` / `Description` | your text |
| `UIData.IconFilePathList[0]` | `UI/Icons/Customization/Nova/Nova_outfit_01.png` |
| `Availability.DLCId` | `0` |
| `CollectionName` | your collection |

Save as `mod\...\Data\Dlc\Nova\OutfitDB.uasset` and fix the package path in the Name Map, as in Step 7.

> [!NOTE]
> **Alternate body** (an outfit that also changes the name and portrait, like a legendary) uses `CharacterDescriptionOverrideDB` and its own pair of pawns. Template: `Data\Dlc\Saturn` has none; take `Data\Dlc\Qatar\CharacterDescriptionOverrideDB` from pakchunk4. Fields: `RequiredItemIds`, `DisplayNameOverride`, `HudIconOverride`, `MenuBlueprint`, `GameBlueprint`.

## Step 9: the voice bank

The game never asks "which sound does Nova make". It builds an **event name** from the voice string on the pawn and posts it:

```
AudioEvent_  +  SVR_NOVA  +  _Grunt_Hurt_Light   →   AudioEvent_SVR_NOVA_Grunt_Hurt_Light
```

Wwise turns that name into an ID by hashing it. So if **your bank** contains an event with exactly that name, it plays. Events you don't make are simply silent.

### 9.1 Quick route: borrow a voice

Skip your own bank: in [Step 5](#step-5-the-two-pawns), **don't change the voice**: keep `SVR_F19` (Mikaela) in the bank import and the switch strings. Or replace `F19` with any other existing voice, e.g. `SVR_F05`; the bank asset `/Game/Audio/SoundBanks/SVR_F05` must exist in the game, and it does for every `SVR_*` voice. Done.

### 9.2 Your own bank: the events

Build a bank called **`SVR_NOVA`** following [Path C of the audio guide](../DBD-Audio-Modding/README.md#path-c-build-your-own-custom-sound-bank). Make Play events with these exact names (`AudioEvent_SVR_NOVA_` + suffix):

| Priority | Suffix | When |
| --- | --- | --- |
| **Core** | `Grunt_Effort_Light` | vaulting, small exertion |
| **Core** | `Grunt_Effort_Hard` | big exertion, pallet drop |
| **Core** | `Grunt_Hurt_Light` | injured pain loop |
| **Core** | `Grunt_Hurt_Hard` | dying-state pain |
| **Core** | `Grunt_Scream_Hit` | getting hit |
| **Core** | `Grunt_Falling` | falling |
| **Core** | `Grunt_Land_Hard` | hard landing |
| **Core** | `GameStart_NotControlled` | breathing loop (see 9.3) |
| Wanted | `Grunt_Scream_Long` | being hooked |
| Wanted | `Grunt_Hurt_Light_Hooked` | on the hook |
| Wanted | `Grunt_Hurt_Light_Wiggle` | wiggling on the killer's shoulder |
| Wanted | `Grunt_Land_Light` | light landing |
| Wanted | `Grunt_Cough` | coughing |
| Wanted | `Grunt_Scream_Scare`, `Grunt_Scream_Short_Hit` | scares, short hits |
| Wanted | `Dead` | death |
| Wanted | `Grunt_Stop` | cuts the current grunt |
| Optional | `Grunt_Insanity`, `Grunt_Insanity_SnapOfIt`, `Grunt_Scream_Hit_Mori`, `Grunt_Scream_Long_Mori`, `Grunt_Scream_Long_Mori_K28`, `Grunt_Scream_Mori_K25`, `Grunt_Scream_Qatar_Mori`, `Grunt_Scream_Scare_2d` | specific killers and moris |

**Bank settings:**

- Output bus **`Gameplay`** (inside `Sfx`). Any name not in the game's bus list makes the game drop the whole bank.
- **3D**, attenuation max distance about **1900**.
- Voice sounds about **+6 dB** louder than you think (the game's own voices carry that gain); breathing about **−11 dB**.
- **Embed** everything (don't tick *Stream*).
- After each Generate: `python bnktool.py info` → must say **version 140**, then `python bnktool.py fixheader SVR_NOVA.bnk <game>\SVR_F11.bnk`.

### 9.3 The breathing loop

`GameStart_NotControlled` plays one continuous loop that switches with the survivor's state. In Wwise:

1. *Game Syncs* tab → **Switches** → New **Switch Group** named `AudioSwitchStatesSurvivor`.
2. Add switches: `Normal`, `Running`, `Healing`, `Injured`, `Dying`, `Hooked_Part1`, `Hooked_Part2`, `Captured`, `Choked`, `Dead`.
3. Make a **Switch Container** using that group; put a looping breath sound under each state you care about (at least `Normal`, `Running`, `Injured`, `Dying`).
4. Play event `AudioEvent_SVR_NOVA_GameStart_NotControlled` → that container.

The names hash to the game's own IDs, so the game's switch changes drive your container.

### 9.4 Make the game load your bank

The game pawn loads its voice bank on BeginPlay through a **bank asset**. You renamed that reference to `SVR_NOVA` in [5.1](#51-game-pawn); now make the asset:

1. Copy `game\...\Content\Audio\SoundBanks\SVR_F19.uasset` + `.uexp` to `mod\...\Content\Audio\SoundBanks\` → rename to `SVR_NOVA`.
2. UAssetGUI → Name Map: `/Game/Audio/SoundBanks/SVR_F19` → `/Game/Audio/SoundBanks/SVR_NOVA`, `SVR_F19` → `SVR_NOVA`. Save.
3. Copy your `SVR_NOVA.bnk` to `mod\DeadByDaylight\Content\WwiseAudio\Windows\SVR_NOVA.bnk`.

The asset's ID is 0, which means "use my name", so it loads `SVR_NOVA.bnk`.

> [!CAUTION]
> **ID clashes.** Every object in your bank has a random 32-bit ID from Wwise. If one matches an object in any game bank, the game rejects your bank in match. Rare, but if the log says your bank failed to load, re-create the clashing object in Wwise (it gets a new ID) and regenerate.

### 9.5 (Optional) lobby voice lines

Lobby lines are **event assets** listed on the menu pawn.

1. In the bank, add events `AudioEvent_DIALOG_SVR_NOVA_MENU_C1_01`, `_C1_02`… (C1–C8 are the lobby situations) and `AudioEvent_DIALOG_SVR_NOVA_MENU_STOP`. Use bus `Menu`, 2D.
2. For each, clone an event asset: `Audio/AudioEvents/Dialog/Survivor/SVR_F19/DIALOG_SVR_F19_MENU_C1/AudioEvent_DIALOG_SVR_F19_MENU_C1_01` (pakchunk1). Rename every `SVR_F19` in the Name Map to `SVR_NOVA`, so its `RequiredBank` points at your `SVR_NOVA` bank asset. The menu pawn does **not** load the bank by itself; this is what loads it in the lobby.
3. In the menu pawn's `LobbyDialogueComponent_GEN_VARIABLE`, fill `C1`…`C8` with entries (`AudioEvent` → your asset, `Weight` 1, `HasSubtitles` False) and set `AudioStopEvent` to your STOP asset.

## Step 10: perks

A perk is a **Blueprint** (the logic), a **PerkDB row** (name, description, icon, unlock levels) and an **icon**.

### 10.1 Make the Blueprint (DBDModKit editor)

1. Content Browser → `Content/Blueprints/Perks/SurvivorPerks/` → right-click → *Blueprint Class* → search parent **Perk** → name it `BP_NovaP01`.
2. Build the logic in the Event Graph. The building blocks:

| You want | Use |
| --- | --- |
| React to something | **Event BeginPlay** → `Has Authority` → `Listen To Dispatcher Game Event` (tag) for each tag you need; then override **On Game Event Dispatched** (gives `GameplayTag` + `GameEventData` with `Instigator`/`Target`) |
| Know whose perk it is | `Get Owning Player`. Every event goes to **every** perk, so always compare `Instigator == Get Owning Player` |
| Tier (1/2/3) | `Get Perk Level` → 0, 1 or 2 |
| A timer | `Set Timer by Event` (`K2_SetTimer`) |
| Haste, Exhausted, Endurance… | `Get Owning Player` → `Get Perk Manager` → `Authority Impose Status Effect Of Class` (class, originating player, `customParam`, …, `lifetime`) |
| Remove an effect | `Authority Remove Status Effect` |
| Cooldown | `Authority Trigger Cooldown Timer` |
| Tokens | `Authority Set Token Count`, `Increment Token`, `Decrement Token`, `Get Token Count` |

**Status effect classes** are game Blueprints in `/Game/Blueprints/Perks/StatusEffects/`: `GeneralizedHasteEffect` (`customParam` 0.05 = +5 %), `ExhaustedEffect`, `BP_EnduranceEffect`, `BrokenStatusEffect`, `TimedRevealKiller`. To pick one in a node you need a **stand-in**: a Blueprint at exactly that path and name, with parent `StatusEffect`. Make it, reference it, **never ship it**.

**Useful event tags** (6.7.2 really sends these):

| Situation | Tag |
| --- | --- |
| You finished repairing a generator | `GameEvent.Camper.Generator.RepairFinish` |
| A generator got completed | `GameEvent.Generator.Fixed.BySurvivor` (arrives twice) |
| Healing | `GameEvent.SurvivorHealed`, `GameEvent.Camper.Heal.HealthState`, `HealEnd`, `HealOtherEnd` |
| Unhooking | `GameEvent.CamperWasUnhooked` |
| Pallets | `GameEvent.Camper.Pallet.Drop`, `GameEvent.Player.StunSlasher.WithPallet` |
| Vaults | `GameEvent.Camper.Vault.Window.Rushed`, `GameEvent.Camper.PreFastVault` |
| Other | `GameEvent.Camper.Chest.Opened`, `GameEvent.Camper.CleansedTotem`, `GameEvent.Camper.SkillCheck.Fail`, `GameEvent.ExitGatePowered` |

> [!WARNING]
> **Never fire:** `GameEvent.Generator.Fixed`, `HealFromInjured`, `HealFromDying`. A perk listening for them does nothing.

<details>
<summary><b>Worked example: "after you finish a generator, +5/6/7 % haste for 10 s"</b></summary>

1. **Event BeginPlay** → `Has Authority` (true) → `Listen To Dispatcher Game Event`, tag `GameEvent.Camper.Generator.RepairFinish`.
2. Override **On Game Event Dispatched**.
3. `Branch`: `GameEventData.Instigator` **==** `Get Owning Player`. False → stop.
4. `Get Perk Level` → `Select Float` (0.05 / 0.06 / 0.07).
5. `Get Owning Player` → `Get Perk Manager` → `Authority Impose New Status Effect Of Class Or Change Life Time`:
   class `GeneralizedHasteEffect` (stand-in), originating player = owning player, customParam = the select result, shouldDisplay True, lifetime 10.
6. Compile, save. Cook with `-cookdir=<DBDModKit>\DeadByDaylight\Content\Blueprints\Perks\SurvivorPerks`.
7. Copy only `BP_NovaP01.uasset` + `.uexp` to `mod\DeadByDaylight\Content\Blueprints\Perks\SurvivorPerks\`. **Not** the stand-in.

</details>

**Lit / dim icon:** by default the perk icon is always lit. To dim it while unusable, set Class Defaults → `PerkIconStrategyClass` to `ActiveWhenApplicableAndActivationAndCooldownPerkIconStrategy`, override `Authority On Instantiate Modifier Conditions` (call the parent first), and in it add the condition `IsPerkUsableCondition` via `Condition Factory → Create And Receive Condition For BP`. Then `Authority Set Is Usable` controls it.

**Key prompts** ("press E to …") are possible but advanced; they need a runtime-added interaction. Leave them for later.

### 10.2 The PerkDB row

Template: `Saturn\PerkDB.uasset`. Keep one `S35P…` row, delete the rest. One row per perk:

| Field | Value |
| --- | --- |
| Row name + `ItemId` | `NovaP01` |
| `Type` | `EInventoryItemType::CamperPerk` |
| `Role` | `VE_Camper` |
| `AssociatedPlayerIndex` | `200` |
| `PerkBlueprint` | `/Game/Blueprints/Perks/SurvivorPerks/BP_NovaP01.BP_NovaP01_C` |
| `MandatoryOnBloodweblevel` / `TeachableOnBloodweblevel` / `AtlantaTeachableLevel` | `5` / `30` / `20` (perk 2: `10`/`35`/`30`, perk 3: `15`/`40`/`40`) |
| `PerkLevelRarity` | `[Uncommon, Rare, VeryRare]` |
| `PerkLevelTunables[0..2].Tunables` | the number per tier as text: `["5"]`, `["6"]`, `["7"]` |
| `UIData.DisplayName` | `Second Breath` (culture-invariant) |
| `UIData.Description` | see below |
| `UIData.IconFilePathList[0]` | `UI/Icons/Perks/Nova/iconPerks_SecondBreath.png` |
| `Availability.DLCId` | `0` |
| `Inventory`, `Chest`, `Bloodweb`, `CanKeepInLoadout` | `True` |

**Description markup:** `{0}` is replaced by the tier's first tunable, `{1}` by the second (add a second value to each `Tunables` list to use it).

```html
When you finish repairing a generator, you gain a <span class="Highlight1">{0}%</span> Haste status effect for 10 seconds.<br><br><span class="FlavorText">"Not done yet."</span>
```

Save as `mod\...\Data\Dlc\Nova\PerkDB.uasset` and fix the package path.

### 10.3 Gameplay tags (only if needed)

Your perk listens only to tags the game has? Skip this. If you invented a tag, ship `mod\DeadByDaylight\Config\Tags\Nova.ini`:

```ini
[/Script/GameplayTags.GameplayTagsList]
GameplayTagList=(Tag="GameEvent.Nova.Something",DevComment="Nova perk")
```

Put the same file in the editor's `Config\Tags\` so the editor knows the tag.

## Step 11: private server files

The private server decides **what you own** and **what the store lists**. Without these entries the character is locked or hidden, cosmetics don't show, and perks equip as empty.

Files in `...\DeadByDaylight\Binaries\Win64\`. **Back them up first.** They are JSON: one missing comma breaks the whole file, so check with a JSON validator after editing.

### 11.1 `CDN\catalog.json` (store list)

A big array `[ … ]`. Add:

**The character** (`metaData.character` is the index **as text**):

```json
{"categories":["character"],"defaultCost":[{"currencyId":"Shards","price":9000},{"currencyId":"Cells","price":500}],
 "id":"Nova","metaData":{"character":"200","hiddenIfNotOwned":false,"role":"Camper"},
 "nonSecure":false,"purchasable":true,"unique":true}
```

**Every non-default part** (here `Nova_Torso02`; default `…01` parts don't go in the catalog):

```json
{"categories":["item"],"consumable":false,"defaultCost":[{"currencyId":"Cells","price":50},{"currencyId":"Shards","price":900}],
 "id":"Nova_Torso02","initialQuantity":0,
 "metaData":{"base_itemId":"Nova_Torso02","character":"Nova","kind":"Customization",
   "newStartDate":"2020-01-01T00:00:00","newEndDate":"2020-01-14T23:59:59",
   "outfitId":"Nova_outfit_01","quality":"V0","qualityName":"quality1","rarity":"Common","type":"Torso",
   "unbreakable":false,"version":{"steam":true}},
 "nonSecure":false,"premium":false,"purchasable":true,"unique":true}
```

- `type` = `Head`, `Torso` or `Legs`. `outfitId` only if it belongs to an outfit.
- **Keep `newStartDate` / `newEndDate`.** Without them the client drops the item.

**Every outfit:**

```json
{"categories":["outfit"],"consumable":false,"defaultCost":[],"id":"Nova_outfit_01",
 "metaData":{"character":"Nova","discountPercentage":0.1,"items":["Nova_Head02","Nova_Torso02","Nova_Legs02"],
   "newStartDate":"2020-01-01T00:00:00","newEndDate":"2020-01-14T23:59:59","unbreakable":false},
 "nonSecure":false,"purchasable":true,"unique":true}
```

### 11.2 `Progression\inventories.json` (what you own)

Inside `data.inventory` add one entry per thing: the character, **every** part (defaults too), every outfit, and each perk with quantity **3**:

```json
{"lastUpdatedAt":1797244317,"objectId":"Nova","quantity":1},
{"lastUpdatedAt":1797244317,"objectId":"Nova_Head01","quantity":1},
{"lastUpdatedAt":1797244317,"objectId":"Nova_Torso01","quantity":1},
{"lastUpdatedAt":1797244317,"objectId":"Nova_Legs01","quantity":1},
{"lastUpdatedAt":1797244317,"objectId":"Nova_outfit_01","quantity":1},
{"lastUpdatedAt":1797244317,"objectId":"NovaP01","quantity":3}
```

### 11.3 `Progression\get-all.json` (per-character progress)

1. In `list`, find the entry with `"characterName":"S35"` (Mikaela). Copy it whole.
2. Paste it as a new entry. Change `characterName` to `Nova`.
3. In its `characterItems`, add your perks: `{"itemId":"NovaP01","quantity":3}` (×3 perks).
4. **Teachables:** to give your perks to other survivors too, add the same 3 lines to every other survivor's `characterItems`.

> [!WARNING]
> **Perk shows as empty slot (`_EMPTY_`)?** The perk ID is missing from `inventories.json` or from the character's `characterItems`. Also: some test profiles keep loadouts in `characterLoadoutPresets`, which wins over `characterLoadoutData`.

## Step 12: pack, install, test

**1. Check the mod folder.** Full list for Nova with everything:

```
C:\DBDSurvivor\mod\DeadByDaylight\
  Config\Tags\Nova.ini                                   (only if you made tags)
  Content\Characters\Campers\Blueprints\BP_CamperFemaleNova_Character.uasset/.uexp
  Content\Characters\Campers\Blueprints\Menu\BP_Menu_CamperFemaleNova.uasset/.uexp
  Content\Characters\Campers\Nova\Models\      meshes + physics assets (.uasset/.uexp/.ubulk)
  Content\Characters\Campers\Nova\Materials\   your cloned MIs (NOT the editor placeholders)
  Content\Characters\Campers\Nova\Textures\    textures
  Content\UI\UMGAssets\Icons\CharPortraits\Nova\, CharPortraitsHUD\Nova\, StoreBackgrounds\Nova\,
                              Customization\Nova\, Perks\Nova\
  Content\Data\Dlc\Nova\      DlcDB, CharacterDescriptionDB, CustomizationItemDB, OutfitDB, PerkDB
  Content\Blueprints\Perks\SurvivorPerks\BP_NovaP01..03.uasset/.uexp
  Content\Audio\SoundBanks\SVR_NOVA.uasset/.uexp          (own voice only)
  Content\Audio\AudioEvents\Dialog\Survivor\SVR_NOVA\...   (lobby lines only)
  Content\WwiseAudio\Windows\SVR_NOVA.bnk                 (own voice only)
```

No stand-ins (skeletons, `MI_Camper_Cust`, status effects), no `.xml`, no `Init.bnk`.

**2. Pack** (PowerShell, in `C:\DBDSurvivor\tools`):

```powershell
.\repak.exe pack --version V11 C:\DBDSurvivor\mod "C:\DBDSurvivor\pakchunk9700(Nova)-WindowsNoEditor.pak"
```

Quote the output path (brackets). `V11` = UE 4.27's pak format; repak's default mount point is right.

**3. Install:** copy the pak to `...\Dead by Daylight\DeadByDaylight\Content\Paks\`. Close the game first.

**4. Test, in this order:**

| # | Do | Expect |
| --- | --- | --- |
| 1 | Open the survivor select screen | Nova's portrait in the list, owned |
| 2 | Select Nova | She stands in the lobby, in her default parts, playing Mikaela's idle |
| 3 | Open Customization | Your parts and outfits, with icons and names |
| 4 | Open the loadout | Your 3 perks with icons and descriptions; tiers show the right numbers |
| 5 | Start a match (custom game / KYF) | HUD portrait correct; she animates without stretching |
| 6 | Get hit, fall, vault | Your grunts play (or the borrowed voice) |
| 7 | Trigger each perk | It works, and only for Nova |

If anything fails, close the game and read the log: `%LOCALAPPDATA%\DeadByDaylight\Saved\Logs\DeadByDaylight.log`. Search for `Nova`, `Failed`, `Error`.

**Uninstall:** delete the pak and restore the 3 server JSON backups.

## Troubleshooting

| Problem | Most likely cause | Fix |
| --- | --- | --- |
| Nova not in the character list | Server files missing her, or `ChapterDlcId` has no DlcDB row | [Step 11](#step-11-private-server-files); check DlcDB row `Nova` and `ChapterDlcId = Nova` |
| In the list but locked | No `"objectId":"Nova"` in `inventories.json` | Add it |
| Game crashes on select | Pawn or table points at something missing; a name left over from Mikaela | Log → `Failed to load` / `Failed to find`; recheck [5](#step-5-the-two-pawns) Name Map search |
| Lobby shows Mikaela | `MenuPawn` path or `_characterIndex` wrong, or `DefaultItemId`s don't exist | Recheck [7.2](#72-characterdescriptiondb) and [7.3](#73-customizationitemdb) |
| Invisible parts | Material uses a new shader (changed static switch / blend mode), or the MI's texture paths are wrong | Re-clone the MI, change names only ([Step 4](#step-4-materials)) |
| Parts in T-pose / not moving | Mesh skeleton isn't `CamperMale_REF_Skeleton` | Re-import with the stand-in skeleton ([3.3](#33-meshes)) |
| Twisted fingers, bent toes, stretched limbs | Rest pose changed in Blender, or wrong weights | Re-rig to the untouched imported skeleton ([2.2](#22-build-your-parts)) |
| Gaps at neck or waist | Seam vertices differ between parts | Same position + same weights on both sides of the seam |
| Face frozen | No weights on face bones | Weight the face to `jaw`, `lips_*`, `eye_*` |
| Pink/black or flat lighting | sRGB wrong on `_N`/`_ORM`, or normal map green up | [3.1](#31-textures) settings; flip green |
| Walks like a man (or woman) | Wrong gender template pawn | Re-clone from the other template ([Step 1](#step-1-pick-your-ids)) |
| Cosmetic missing from Customization | Not in catalog/inventory, or `DLCId` empty | `DLCId = 0`, add server entries |
| Outfit missing | Outfit not in `catalog.json`, or its items aren't real rows | [11.1](#111-cdncatalogjson-store-list) |
| Perk slot empty / `_EMPTY_` | Perk ID not in `inventories.json` or `characterItems` | [11.2](#112-progressioninventoriesjson-what-you-own), [11.3](#113-progressionget-alljson-per-character-progress) |
| Perk equips but does nothing | Listening to a tag that never fires; forgot `Has Authority`; compared wrong player | [10.1](#101-make-the-blueprint-dbdmodkit-editor) tag table |
| Perk works for everyone | No `Instigator == Get Owning Player` check | Add the branch |
| Crash when the perk loads | Stand-in shipped in the pak, or parent class doesn't exist in 6.7.2 | Remove stand-ins; parent must be `Perk` |
| Name/description shows a code like `1E96…` | Text field still uses a localization key | HistoryType **None** + CultureInvariantString |
| No grunts | Bank not loaded (asset name ≠ file name), wrong bus, wrong version, ID clash | `bnktool info` = 140; bus `Gameplay`; log for `SVR_NOVA` |
| Grunts but no breathing | Switch group or switch names misspelled | Exactly `AudioSwitchStatesSurvivor` + names from [9.3](#93-the-breathing-loop) |
| Silent lobby | Normal if you emptied the lobby arrays | [9.5](#95-optional-lobby-voice-lines) |
| Mod does nothing at all | Pak name wrong or paths don't start with `DeadByDaylight/` | `repak list` your pak |

## Appendix

### IDs that must match

**The index (`200`), in 5 places:**

| Where | Field |
| --- | --- |
| CharacterDescriptionDB | row name + `CharacterIndex` |
| CustomizationItemDB | `AssociatedCharacter` of every part |
| PerkDB | `AssociatedPlayerIndex` of every perk |
| Game pawn + menu pawn | `_characterIndex` |
| `catalog.json` | character entry `metaData.character` (as text `"200"`) |

**The character ID (`Nova`):**

| Where | Field |
| --- | --- |
| CharacterDescriptionDB | `CharacterId` |
| `catalog.json` | character `id`; every item's and outfit's `metaData.character` |
| `inventories.json` | `objectId` |
| `get-all.json` | `characterName` |

**The DLC ID (`Nova`):** DlcDB row name + `ID` = CharacterDescriptionDB `ChapterDlcId`.

**The voice (`SVR_NOVA`):** pawn switch string (both pawns) = bank asset name = `.bnk` file name = event prefix `AudioEvent_SVR_NOVA_`.

### Template files

| What | Path in the game | Pak |
| --- | --- | --- |
| Game pawn (female / male) | `Characters/Campers/Blueprints/BP_CamperFemale19_Character` / `BP_CamperMale17_Character` | pakchunk141 (Mikaela) |
| Menu pawn | `Characters/Campers/Blueprints/Menu/BP_Menu_CamperFemale19` / `BP_Menu_CamperMale17` | pakchunk141 (Mikaela) |
| Driver bodies (used as-is) | `Characters/Campers/S35/Models/S35_DSkeleton_REF`, `S35_DSkeleton_menu_REF` | pakchunk141 |
| Anim BPs (used as-is) | `Characters/Campers/S35/Blueprints/AB_Survivor_35`, `AB_Menu_S35` | pakchunk141 |
| Survivor skeleton | `Characters/Campers/Models/CamperMale_REF_Skeleton` (318 bones, both genders) | pakchunk5 |
| Lobby skeleton | `Characters/Campers/Common/CamperMenu_REF_Skeleton` (330 bones) | pakchunk5 |
| Material template | `Characters/Campers/S35/Materials/Outfit01/MI_S35Torso01` (hair: `MI_S35Hair01`) | pakchunk141 |
| Tables | `Data/Dlc/Saturn/{DlcDB,CharacterDescriptionDB,CustomizationItemDB,PerkDB}` | pakchunk4 |
| Outfit table | `Data/Store/Campers/Ace/OutfitDB` | pakchunk4 |
| Voice bank asset | `Audio/SoundBanks/SVR_F19` | pakchunk1 |

Not sure which pak has a file? `.\repak.exe list "<pak>" | Select-String <name>` for each `pakchunk*-WindowsNoEditor.pak` without brackets in its name.

### Key bones

Exact spelling matters. `LT` = left, `RT` = right.

| Area | Bones |
| --- | --- |
| Root / body | `joint_Char`, `joint_Pelvis_01`, `joint_TorsoA_01`, `joint_TorsoB_01`, `joint_TorsoC_01`, `joint_NeckA_01`, `joint_Head_01` |
| Arms | `joint_ShoulderLT_01`, `joint_ElbowLT_01`, `joint_HandLT_01` (+ `RT`) |
| Fingers | `joint_ThumbA/B/C_LT_01`, `joint_IndexA/B/C…`, `joint_FingerA/B/C…`, `joint_RingA/B/C…`, `joint_PinkyA/B/C…` |
| Legs | `joint_HipLT_01`, `joint_KneeLT_01`, `joint_FootLT_01`, `joint_ToeLT_01` (+ `RT`) |
| Face | `joint_FacialGroup` + ~55 face bones (`jaw`, `eye_LT`, `eye_RT`, `lips_*`, brows, cheeks) |
| Gameplay (don't weight) | `joint_Cam_01..03`, `joint_CamperAttach_01`, `joint_SlasherAttach_01`, `joint_WeaponLT_01`, IK bones |

Check exact names on the skeleton you imported in [2.1](#21-get-the-skeleton-and-a-reference-body); it is the source of truth.
