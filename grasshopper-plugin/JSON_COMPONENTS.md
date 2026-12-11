# Grasshopper plugin: Serialize JSON and Deserialize JSON components

Status: proposal, for the Grasshopper task force to review.

## The problem

The tool components (Walls, Slabs, ...) read and write their settings as JSON, one text input and output
per dialog panel (`GeometryAndPositioning_JSON`, ...). To change one setting of an element, a definition
has to split that JSON, change a value and put it back together.

**Settings** and **Read Settings** do this for the 25 tools that have a `ToolSettings/<Tool>.json` table:
one input or output per setting, named as in the dialog. They cannot do it for anything else:

- A JSON that is not one panel of a tool's dialog (the answer of any Tapir command, the `Command`
  component's output, a file, a web service) has no component to split it.
- A setting that the label table does not have yet is invisible until the plugin is updated.
- A value that is itself an object or an array (a composite's layers, a polygon) is not a plain input.
- The tool and the panel are chosen on each of the two components separately, so reading and writing
  the same panel means choosing them twice.

## The proposal

Two components, **Deserialize JSON** and **Serialize JSON**, in the `Utilities` panel, that work on any JSON.
The design follows [jSwan](https://github.com/andrewheumann/jSwan) (MIT, © 2024 Andrew Heumann), which
many Grasshopper users already know.

**Deserialize JSON**
- Input: JSON text, or the path of a `.json` file. With N items it runs once per item.
- One output per property found in the data, named as the property; the outputs follow the data, so a
  field the Add-On adds shows up without a plugin update. An array comes out as a list, an object as
  JSON text that another Deserialize JSON splits further.
- Numbers, text and booleans come out as plain values.
- *Lock Outputs* keeps the outputs as they are when the data changes; *Match outputs* rebuilds them.
- First output **Sync** (see below).

**Serialize JSON**
- Inputs are added and removed with the zoomable UI; an input's name is the JSON property. Each input is
  an item or a list (right-click).
- Output: the JSON text, one object per item (so it can be wired to a tool component's `..._JSON` input).
- An empty input is left out, like in Settings ("only the keys given are written"). *Lock Structure*
  writes them as `null`, so it must not be on when the output goes to a tool component.
- First input **Sync** (see below).

**Sync.** Deserialize JSON's first output and Serialize JSON's first input. Wire them together and the
Serialize JSON takes the same inputs, with the same names and item or list access, as the Deserialize JSON's
outputs, and follows it when its outputs change. No data goes through the wire; only the shape. This is what
makes *read, change one value, write back* a wire, without choosing a tool or a panel anywhere:

```
Walls (Refresh) --GeometryAndPositioning_JSON--> Deserialize JSON --Sync--> Serialize JSON --> Walls (Execute)
```

It works for every tool component and panel, and for tools added later.

## Settings / Read Settings and the JSON components

They complement each other; none is meant to replace the other.

| | Settings / Read Settings | Serialize / Deserialize JSON |
|---|---|---|
| Works on | one panel of a tool's dialog (25 tools x 4 panels) | any JSON |
| Shape | fixed, from the label table | follows the data |
| Names | the dialog's labels | the JSON properties |
| Values | typed and checked, options lists | plain values, nested JSON |
| Reading and writing the same panel | tool and panel chosen twice | **Sync** |
| New field in the Add-On | after a plugin update | at once |

Settings stays the guided way: typed, checked, with drop-downs. The JSON components are the general way
for the cases it does not cover.

## Schema mode (second step)

Some of what Settings does well can be offered by the JSON components too, as an **optional** mode, so the
free mode stays as described above.

A *Schema* menu on Serialize JSON (and Deserialize JSON), saved with the definition: `Free` (default) or
`<Tool> / <Panel>`, taken from the existing `ToolSettings/<Tool>.json` tables. In a schema mode:

- Keys are checked against the table. An unknown key, or one that Archicad only reads, gives a warning
  instead of being dropped silently (what Settings does today).
- Values are converted to the field's type (number, boolean, enum) and a wrong one is an error message.
- The allowed values of an enum field are shown in the input's tooltip.
- One value for all elements, or exactly as many as elements, else an error (the rule of the tool components).

Taken over in both modes: elements are handled one by one (a list or tree branch per element), and Sync keeps
the wires of an input that still exists when it rebuilds the inputs, as Settings' `Rebuild` does.

Not taken over, on purpose:

- One typed input per setting (`SettingKind`). That is Settings itself; a JSON component stays one wire per object.
- The options value list (#4005). It is a general component and stays one.
- *Lock Structure* writing `null` in a schema mode, because the `null` would reach the Add-On.

The cost is a second code path and the upkeep of the tables, which exist and have a checker already. When
the schema mode reaches parity, Settings and Read Settings could be hidden (`GH_Exposure.hidden`) for a
release and removed in the next, as the repository does for replaced components. That is a later decision.

## Things to decide

1. **Code or design.** jSwan and Tapir are both MIT. Either port the code, keeping jSwan's copyright
   notice (and ask its author first), or write the components from this design.
2. **Names and GUIDs.** A user who has jSwan installed would see two `Serialize Json`. The Tapir
   components need new GUIDs and a name that tells them apart.
3. **Text output.** jSwan's Serialize gives a JSON object type, not text. The Tapir version must give text
   a `..._JSON` input accepts; to be tried in Rhino.
4. **Frameworks.** jSwan is .NET Framework 4.8; the plugin also builds `net7.0` and `net7.0-windows`.
   The `dynamic` calls of its Serialize should be replaced.
5. **Sync and wires.** jSwan rebuilds the Serialize's inputs when it syncs, which drops their wires.
   Keeping the wires of an input that still exists (as Settings' `Rebuild` does) is better.
6. **Null.** Whether *Lock Structure* is offered at all on a component that feeds the Add-On.
7. **Schema mode.** Whether it is wanted at all, and whether it is a second pull request (proposed) or part
   of the first.

## Steps

1. The two components and their icons, in `Utilities`, with a test in `TapirGrasshopperPlugin.Tests`
   (round trip: Deserialize, Serialize with Sync, same JSON). Sync keeps the wires of inputs that still exist.
2. The Grasshopper guide (`docs/grasshopper/index.html`) with the workflow above.
3. An example definition: Refresh, Deserialize, change, Serialize, Execute on Walls.
4. Later, a separate pull request: the schema mode (menu, checks, typed values, tooltips).
