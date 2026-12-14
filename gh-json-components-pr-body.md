## Proposal: Serialize JSON and Deserialize JSON components for the Grasshopper plugin

Adds `grasshopper-plugin/JSON_COMPONENTS.md`, a proposal for two general JSON components, for the
Grasshopper task force to review. No code yet: this PR opens the discussion, and the implementation
follows once it is agreed.

### Why

Settings and Read Settings (#4008) split a tool's panel JSON into plain inputs, but only for the 25 tools
with a `ToolSettings/<Tool>.json` table, only for one dialog panel, and the tool and panel are chosen on
each of the two components separately. Anything else (the answer of any command, a nested value, a file) has no
component that splits it, and a field the label table lacks is invisible until the plugin is updated.

### What

- **Deserialize JSON**: one output per property of the data, so the outputs follow the data; arrays come
  out as lists, objects as JSON text that the next Deserialize splits; reads a `.json` file too.
- **Serialize JSON**: inputs added by the user, one per property, item or list; empty inputs are left out,
  so only the keys given are written.
- **Sync**: Serialize JSON takes the shape of a Deserialize JSON wired to it, and follows it, keeping the
  wires of inputs that still exist. With it, *Refresh -> Deserialize -> change a value -> Serialize -> Execute*
  is a wire, on any tool component and panel.
- **Schema mode (a second pull request)**: an optional `<Tool> / <Panel>` menu that checks keys and types
  against the existing `ToolSettings` tables, warns about unknown or read-only keys instead of dropping them
  silently, and shows the allowed values of an enum field. The free mode stays the default. One typed
  input per setting, the options value list and `null` writing are deliberately not part of it.

The design follows [jSwan](https://github.com/andrewheumann/jSwan) (MIT), which many Grasshopper users know.
Settings and Read Settings stay: they are the typed, checked way with drop-downs; these two are the
general way. The proposal has a comparison and the open points (MIT credit or a rewrite, names that do not clash
with a user's jSwan, text output for the tool components' `..._JSON` inputs, .NET Framework only calls, wires
kept on sync).

### Questions for the task force

1. Port jSwan's code (with its copyright notice, after asking its author) or write the components from the design?
2. Which names for the two components, given that jSwan users have the same ones?
3. Should *Lock Structure* (writes `null`) be offered on a component that feeds the Add-On?
4. Is the schema mode wanted, and as a second pull request?

### Checks

Docs only (`**/*.md`): the add-on, installer and Grasshopper builds are skipped.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
