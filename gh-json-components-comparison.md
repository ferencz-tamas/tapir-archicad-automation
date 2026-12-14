# Serialize / Deserialize JSON (jSwan) compared with Settings / Read Settings (Tapir)

Written for: the Grasshopper task force and anyone reviewing the JSON components proposal.
Sources: the jSwan repo (`jSwan/Serialize.cs`, `Deserialize.cs`, `LockableJSwanComponent.cs`, `Utilities.cs`) and the #4008 branch (`SettingsComponent.cs`, `ReadSettingsComponent.cs`, `ToolSettingsComponentBase.cs`).

## 1. At a glance

| | **Settings / Read Settings** (Tapir, #4008) | **Serialize / Deserialize JSON** (jSwan) |
|---|---|---|
| Purpose | Passes or reads **one panel** of an Archicad tool's settings dialog (Wall, Slab...) | Writes or reads **any JSON** |
| Shape | Fixed, from `ToolSettings/<Tool>.json` (25 tools x 4 panels) | Built from the data (Deserialize), or by the user (Serialize) |
| Inputs / outputs | One per setting, named as the **dialog label** | One per JSON property, named as the property |
| Types | Typed (number, story index, attribute Guid...), with error messages | Untyped: integer -> `Int64`, float -> `double`, text, boolean; anything else comes out as JSON text |
| Nested JSON | No (a panel is flat) | Yes: objects come out as JSON, and the next Deserialize splits them further |
| Add / remove inputs | No (they follow the panel) | Serialize: add and remove with the zoomable UI, each as item or list |
| Files | No | Deserialize also accepts the path of a `.json` file |
| Linking the pair | By hand: choose the same tool and panel on both components | **Sync**: Serialize takes the shape of the Deserialize |

## 2. The Sync option in detail

**What it is.** Deserialize's first output and Serialize's first input are both called `Sync`. No data goes through the wire, only the shape. On success Deserialize sends a `true` boolean (`DA.SetData(0, new GH_Boolean(true))`); Serialize only uses the wire to find out where it comes from.

**What it does.**
1. When a Deserialize `Sync` output is wired to a Serialize `Sync` input (`Params_ParameterSourcesChanged`), Serialize **removes its dynamic inputs** and creates one input for each Deserialize output, with the same name and the same item or list access (`SyncInputsWith`).
2. When Deserialize's outputs change later (other data, other properties), after rebuilding them it **syncs every Serialize wired to it** (`SyncDownstreamSerializeComponents`).
3. The wire may stay or be removed: the inputs stay either way.

**Use.** Deserialize -> change a value -> Serialize. This is the *read, change, write back* loop of the tool components, but **without choosing a tool or a panel**: the data gives the shape.

**Watch out (from the code).**
- Syncing **rebuilds Serialize's inputs**, so wires on them can be lost (`UnregisterInputParameter` removes all of the dynamic inputs). Tapir's Settings `Rebuild` keeps the wires of inputs that still exist.
- Inputs added or renamed by hand are overwritten by the next sync.
- Only a **direct** wire counts (`GetTopLevel.DocObject is Deserialize`); another component in between breaks it.
- Deserialize creates its outputs only when it has **data** on its first solution. A saved definition keeps its outputs, but a new shape needs fresh JSON from Archicad.
- `Lock Outputs` (Deserialize) stops the shape from changing. `Lock Structure` (Serialize) writes **null and empty properties as well**, which is risky towards Tapir: tool components write only the keys given, and a `null` could reach the Add-On. By default Serialize leaves null out, which matches Tapir's "only the keys given are written".

**Tapir has no Sync.** Settings and Read Settings are a twin pair, but each keeps its own tool and panel. Changing them on one does not change the other.

## 3. Where the JSON components are better

1. **General, not only dialogs.** Settings knows the 25 tools with a `ToolSettings` table and their 4 panels. Deserialize splits the JSON answer of any Tapir command (`GetDetailsOfElements`, the output of a `Command` component) and any other JSON.
2. **No label table needed.** Settings' keys are dialog labels, entered into the table by hand (a field without a label shows under the Add-On's name). Deserialize shows the keys the JSON really has, so a new Add-On field appears **at once**, without a plugin update.
3. **Sync instead of choosing twice.** Serialize takes the shape of Deserialize and follows it.
4. **Nested data.** Arrays come out as lists and objects as JSON that can be split again. Settings is flat, so composite layers, polygons or other arrays need more.
5. **Free shape.** Serialize has as many inputs as needed, each an item or a list, with names of the user's choice; points and vectors become `X/Y/Z` objects.
6. **Works outside Tapir.** Deserialize reads `.json` files, and Serialize's output can go to a web service or Python.
7. **Stable definitions.** The lock options fix the shape, so a finished definition does not change unexpectedly.

## 4. Where Settings / Read Settings are better

- **Typed and checked:** it knows whether a field is a number, a story index or an attribute Guid, and says so in an error (`The Height input has a value that is not a number`). The JSON pair does not check.
- **Options lists** (#4005): drop-downs go on Settings inputs because their kind is known.
- **Matching rule:** one value for all elements, or exactly as many as elements, else an error. Serialize uses Grasshopper's usual list matching, which can hide the mistake.
- **Only writable fields** in Settings; fields Archicad only reads in Read Settings.
- **Wires kept** when the tool or the panel changes.
- **Fixed shape:** the definition opens without Archicad, and the outputs do not depend on data.

## 5. Recommendation

They complement each other. Settings is the guided, checked way with dialog labels. The two JSON components are the general, data-driven way, and cover the loop that has no answer today: **Refresh -> Deserialize -> change -> Serialize (Sync) -> Execute** on any tool component and any panel.

Open points for the implementation:
- jSwan and Tapir are both **MIT** (jSwan: (c) 2024 Andrew Heumann). The code can be ported keeping jSwan's copyright notice and naming the author, or written again from the design. Asking the author first is the courteous way.
- A user with both plugins installed would see two `Serialize Json`: the Tapir components need **new GUIDs** and a name that tells them apart.
- jSwan's Serialize outputs a `JDictGoo`, not text. The Tapir version must give **text** that a tool component's `..._JSON` input accepts; to be tried in Rhino.
- jSwan targets .NET Framework 4.8; Tapir builds `net7.0-windows;net7.0;net48`, so the `dynamic` calls of Serialize should be replaced.

## 6. Which advantages of Settings can the JSON components take over?

Some can, as an **optional schema mode**; the free mode stays the default.

| Advantage of Settings / Read Settings | Take over? | How, and the cost |
|---|---|---|
| Tool and panel chosen in a menu, saved | Yes, as a *Schema* menu (`Free` / `<Tool> / <Panel>`) | Uses the existing `ToolSettings` tables; they need upkeep, but have a checker already |
| Unknown or read-only keys | Yes, as a warning | Settings drops them silently; a warning is better and cheap |
| Typed values and error messages | Yes, in schema mode only | Converts per the table's field type; free mode stays untyped |
| Matching rule (one value, or one per element) | Yes, in both modes | jSwan handles one document; it must work per element for the `..._JSON` inputs |
| Wires kept when the shape changes | Yes, in both modes | Fixes jSwan's Sync, which drops the wires |
| Allowed values of an enum field | Yes, as a tooltip | Not a drop-down, but no extra component |
| One typed input per setting | **No** | That is Settings itself, in 25 x 4 variants; a JSON component stays one wire per object |
| Options value list (#4005) | **No** | A general component; it stays one |
| `Lock Structure` writing `null` in schema mode | **No** | The `null` would reach the Add-On |

Suggested order: the general components with a wire-keeping Sync first, the schema mode as a second pull
request. Settings and Read Settings stay until the schema mode reaches parity, then are hidden for one
release and removed in the next, as the repository does for replaced components.
