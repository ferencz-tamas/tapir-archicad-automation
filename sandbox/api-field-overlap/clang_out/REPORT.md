# Tapir commands that reach the same Archicad API fields

Compiler-based analysis (libclang, the real C++ AST, Archicad 30 DevKit) of `archicad-addon/Sources/*.cpp`. Made by `sandbox/api-field-overlap/clang/` (`run_all.py`, `merge.py`) and `report.js` (`MODE=clang node report.js`). **Nothing is left out of the data**: the CSV files hold every command, every field, every command pair that shares a field and every Archicad API call; this page prints every row of each table.

Files: `commands.csv` (all 846 commands, their fields and API calls), `fields.csv` (all 6876 fields with their readers, writers and writer functions), `pairs_all.csv` (all 74852 command pairs that share at least one field, split by shared / separate code), `acapi_calls.csv` (every `ACAPI_*` call and who makes it), `overlap.json` (raw), `report.json`.

## Method

- Every one of the 846 registered commands: its `Execute`, resolved for the command's own class (a virtual call such as `SetTypeSpecificParameters` goes to that class's override, not to every override), followed through every function it calls, also through function references and lambdas.
- The source is parsed by clang (libclang 18) with the compile flags CMake writes for Archicad 30, so every access is a resolved member of a resolved struct: aliases, references, casts, macros and overloads are what the compiler sees. A **write** is an assignment (`=`, `+=`, `++`), the first byte of the field marked by `ACAPI_ELEMENT_MASK_SET (mask, Type, member)`; anything else is a **read**, also passing the field by address or non-const reference to a function (an API call that may fill it; listed as `passedByAddressOrRef` in `overlap_clang.json`, not counted as a write). Fields are named by their declaring struct, so `element.wall.begC` and `wall.begC` are one field `API_WallType.begC`.
- Two commands **overlap** on a field when both access it. The overlap is **shared code** when a function that touches the field is reached by both (one `ApplyWallDetails` behind `CreateWalls` and `ModifyWalls`: by design), and **separate code** when each has its own function that writes it (the case that can drift apart or be merged).
- A field touched by more than 30 commands, a `header` member, or a basic type such as coordinates or colours is labelled **plumbing** (guid, index, typeID …). It is not removed: the tables count it in the "all fields" columns, and the sections for settings list only the fields that are not plumbing, because a guid written by 100 commands says nothing about a duplicated setting. Section 8 lists the plumbing fields themselves.
- The three generic commands (`GetElementFields`, `SetElementFields`, `GetElementFieldDefinitions`) reach every field through the field table (`ElementFieldTable.cpp`). They are analysed like all others and shown apart in section 4.
- Limits: the code is parsed for Archicad 30 on Windows, so code inside `#if` for other versions or for macOS is not seen (the compiler's AST holds only the active branch). Calls through a function pointer or `std::function` that is not a lambda written in place are not followed. Fields reached by offset through `ElementFieldTable.cpp` (the generic commands) are not struct member accesses. Three files report one harmless compile error each (a generated header, a platform function, a DevKit static assertion); their functions are still analysed. A getter that fills a struct only as the lookup key of an API call counts as a write of that field. Commands with no `API_*` access are in section 7.

## Numbers

|  |  |
|---|---|
| Commands analysed | 846 |
| …with at least one field access | 699 |
| …that write a field | 410 |
| …with no `API_*` field access found | 147 |
| Fields seen (all) | 6876 |
| …of which plumbing | 161 |
| …written at all | 4542 |
| Settings (not plumbing) written by 2+ commands | 1429 |
| Fields written by 2+ separate functions (all) | 1231 |
| Command pairs sharing at least one field | 74852 |
| …writing a common field in separate code (all fields) | 22213 |
| …writing a common setting in separate code | 1192 (different things: 1053, one thing in different verbs: 39, with a generic command: 100) |
| Archicad API calls (`ACAPI_*`) used | 2337 |

## 1. Different commands that write the same settings in separate code (1053 pairs)

Not Get/Set/Create/Modify of one thing, not a generic command. All pairs, most shared settings first.

| Command A | Command B | Settings (separate code) | All fields (separate code) | Fields (shared code) | Fields (first 4; full list in pairs_all.csv) |
|---|---|---|---|---|---|
| SetDetailsOfElements | ModifyHatches | 19 | 19 | 16 | `API_HatchType.poly`, `API_HatchType.hatchFlags`, `API_HatchType.fillBGPen`, `API_HatchType.foregroundRGB` … +15 |
| SetDetailsOfElements | CreateHatches | 18 | 21 | 15 | `API_HatchType.hatchFlags`, `API_HatchType.fillBGPen`, `API_HatchType.foregroundRGB`, `API_HatchType.backgroundRGB` … +14 |
| CreateAssociativeDimensionsOnSection | CreateWallThicknessDimensions | 13 | 13 | 81 | `API_DimensionType.nDimElem`, `API_ElementMemo.dimElems`, `API_DimElem.base.base.line`, `API_DimElem.base.base.inIndex` … +9 |
| CreateAssociativeDimensions | CreateWallThicknessDimensions | 13 | 14 | 81 | `API_DimensionType.nDimElem`, `API_ElementMemo.dimElems`, `API_DimElem.base.base.line`, `API_DimElem.base.base.inIndex` … +9 |
| SetGDLParametersOfElements | ChangeLibraryPartOfElements | 13 | 13 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` … +9 |
| CreateWindows | CreateSkylights | 13 | 16 | 4 | `API_ElementMemo.params`, `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen` … +9 |
| CreateDoors | CreateSkylights | 13 | 16 | 4 | `API_ElementMemo.params`, `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen` … +9 |
| SetDetailsOfElements | CreatePolylines | 12 | 16 | 3 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.ltypeInd` … +8 |
| ModifyWindows | ModifySkylights | 11 | 11 | 2 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| ModifyDoors | ModifySkylights | 11 | 11 | 2 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| CreateWindows | ModifySkylights | 11 | 12 | 1 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| CreateDoors | ModifySkylights | 11 | 12 | 1 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| ModifyWindows | CreateSkylights | 11 | 12 | 1 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| ModifyDoors | CreateSkylights | 11 | 12 | 1 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| SetDetailsOfElements | ModifyPolylines | 11 | 12 | 4 | `API_PolyLineType.poly`, `API_PolyLineType.ltypeInd`, `API_PolyLineType.roomSeparator`, `API_PolyLineType.determination` … +7 |
| SolveStairBaseline | ModifyStairs | 10 | 10 | 106 | `API_StairRulesData.treadDepthMinValue`, `API_StairRulesData.treadDepthMaxValue`, `API_StairRulesData.treadDepthMinApplied`, `API_StairRulesData.treadDepthMaxApplied` … +6 |
| CreateDrawings | SetDetailsOfElements | 10 | 13 | 0 | `API_DrawingType.anchorPoint`, `API_DrawingType.useOwnOrigoAsAnchor`, `API_DrawingType.pos`, `API_DrawingType.nameType` … +6 |
| ModifyBeams | ModifyColumns | 9 | 10 | 14 | `API_AssemblySegmentData.circleBased`, `API_AssemblySegmentData.modelElemStructureType`, `API_AssemblySegmentData.profileType`, `API_AssemblySegmentData.isHomogeneous` … +5 |
| ModifyColumns | CreateBeams | 9 | 11 | 11 | `API_AssemblySegmentData.isHomogeneous`, `API_AssemblySegmentData.endWidth`, `API_AssemblySegmentData.endHeight`, `API_AssemblySegmentData.isEndWidthAndHeightLinked` … +5 |
| SetDetailsOfElements | CreateWalls | 9 | 15 | 2 | `API_WallType.begC`, `API_WallType.endC`, `API_WallType.height`, `API_WallType.offset` … +5 |
| SetDetailsOfElements | ModifyWalls | 9 | 12 | 2 | `API_WallType.begC`, `API_WallType.endC`, `API_WallType.height`, `API_WallType.offset` … +5 |
| CreateWindows | ApplyFavoritesToElements | 8 | 10 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_WindowType.lower`, `API_WindowType.openingBase.reflected` … +4 |
| CreateDoors | ApplyFavoritesToElements | 8 | 10 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_WindowType.lower`, `API_WindowType.openingBase.reflected` … +4 |
| SetDetailsOfElements | CreateArcs | 8 | 10 | 2 | `API_LineType.determination`, `API_ArcType.angle`, `API_ArcType.ratio`, `API_ArcType.determination` … +4 |
| SetDetailsOfElements | SplitElements | 8 | 10 | 11 | `API_WallType.begC`, `API_WallType.endC`, `API_WallType.thickness`, `API_WallType.thickness1` … +4 |
| SetDetailsOfElements | CreateCircles | 8 | 10 | 2 | `API_LineType.determination`, `API_ArcType.angle`, `API_ArcType.ratio`, `API_ArcType.determination` … +4 |
| ChangeDrawingLink | SetDetailsOfElements | 8 | 13 | 0 | `API_DrawingType.nameType`, `API_DrawingType.anchorPoint`, `API_DrawingType.ratio`, `API_DrawingType.isCutWithFrame` … +4 |
| ModifyWindows | ApplyFavoritesToElements | 8 | 8 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_WindowType.lower`, `API_WindowType.openingBase.reflected` … +4 |
| ModifyDoors | ApplyFavoritesToElements | 8 | 8 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_WindowType.lower`, `API_WindowType.openingBase.reflected` … +4 |
| CreateObjects | CreateLabels | 7 | 8 | 14 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +3 |
| CreateLamps | CreateLabels | 7 | 8 | 14 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +3 |
| SplitElements | ModifyPolylines | 7 | 8 | 4 | `API_PolyLineType.poly`, `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` … +3 |
| SetDetailsOfElements | ModifyLabels | 7 | 9 | 33 | `API_TextType.just`, `API_LabelType.u.text.nLine`, `API_LabelType.u.text.useEolPos`, `API_LabelType.u.text.nonBreaking` … +3 |
| ChangeLibraryPartOfElements | CreateWindows | 7 | 8 | 0 | `API_ParamOwnerType.libInd`, `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_ElementMemo.params` … +3 |
| ChangeLibraryPartOfElements | CreateDoors | 7 | 8 | 0 | `API_ParamOwnerType.libInd`, `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_ElementMemo.params` … +3 |
| SetGDLParametersOfElements | CreateWindows | 7 | 9 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_ParamOwnerType.libInd`, `API_GetParamsType.params` … +3 |
| SetGDLParametersOfElements | CreateDoors | 7 | 9 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_ParamOwnerType.libInd`, `API_GetParamsType.params` … +3 |
| SplitElements | CreateWalls | 7 | 10 | 2 | `API_WallType.thickness`, `API_WallType.thickness1`, `API_WallType.begC`, `API_WallType.endC` … +3 |
| CreateHatches | CreateMeshes | 6 | 7 | 16 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyPolylines | ModifyHatches | 6 | 7 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| CreateDetailMarkers | CreateMeshes | 6 | 7 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| CreateWorksheetMarkers | CreateMeshes | 6 | 7 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyPolylines | ModifyDetailMarkers | 6 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| CreateLibraryParts | CreateLibraryPartFromElements | 6 | 8 | 0 | `API_LibPart.typeID`, `API_LibPart.isTemplate`, `API_LibPart.isPlaceable`, `API_LibPartSection.sectType` … +2 |
| ModifyObjects | ModifyLabels | 6 | 6 | 4 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +2 |
| ModifyLamps | ModifyLabels | 6 | 6 | 4 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +2 |
| ModifyZones | ModifyMeshes | 6 | 7 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyRoofs | CreateSlabs | 6 | 9 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims` … +2 |
| ModifyZones | ModifyPolylines | 6 | 8 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyMeshes | ModifyDetailMarkers | 6 | 9 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| GetDefaultDesignOption | ModifySlabs | 6 | 8 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims`, `API_ElementMemo.sideMaterials`, `API_ElementMemo.pends` … +2 |
| ModifyObjects | CreateLabels | 6 | 8 | 1 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +2 |
| ModifyLamps | CreateLabels | 6 | 8 | 1 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +2 |
| ModifyPolylines | CreateDetailMarkers | 6 | 7 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyPolylines | CreateWorksheetMarkers | 6 | 7 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyHatches | ModifyRoofs | 6 | 9 | 5 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyPolylines | ModifyMeshes | 6 | 7 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| SplitElements | ModifyWalls | 6 | 9 | 7 | `API_WallType.thickness`, `API_WallType.thickness1`, `API_WallType.begC`, `API_WallType.endC` … +2 |
| ModifyLabels | CreateObjects | 6 | 7 | 3 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +2 |
| ModifyLabels | CreateLamps | 6 | 7 | 3 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +2 |
| ModifyMeshes | CreateDetailMarkers | 6 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyMeshes | CreateWorksheetMarkers | 6 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyHatches | ModifyMeshes | 6 | 7 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyRoofs | CreateHatches | 6 | 8 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyPolylines | CreateHatches | 6 | 7 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifySlabs | CreateWalls | 6 | 11 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeIDs` … +2 |
| ModifyRoofs | ModifyDetailMarkers | 6 | 9 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyZones | ModifyRoofs | 6 | 7 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyPolylines | CreateMeshes | 6 | 7 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| GetDefaultDesignOption | ModifyRoofs | 6 | 8 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims`, `API_ElementMemo.sideMaterials`, `API_ElementMemo.pends` … +2 |
| ModifyHatches | CreateMeshes | 6 | 7 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyZones | CreateMeshes | 6 | 7 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyRoofs | CreateWalls | 6 | 11 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeIDs` … +2 |
| ModifyPolylines | ModifyRoofs | 6 | 7 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyRoofs | CreateDetailMarkers | 6 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyRoofs | CreateWorksheetMarkers | 6 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| ModifyDetailMarkers | CreateMeshes | 6 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| SetDetailsOfElements | CreateLineElements | 6 | 8 | 2 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.determination` … +2 |
| ModifyMeshes | CreateHatches | 6 | 8 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| SetDetailsOfElements | CreateSplines | 6 | 9 | 2 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.determination` … +2 |
| SetDetailsOfElements | ModifyRoofs | 6 | 8 | 5 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| SetDetailsOfElements | CreateMeshes | 6 | 9 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| SetDetailsOfElements | ModifyMeshes | 6 | 8 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_Polygon.nCoords` … +2 |
| RegularizePolygons | RegularizePolylines | 5 | 5 | 2 | `API_RegularizedPoly.needVertexAncestry`, `API_RegularizedPoly.needEdgeAncestry`, `API_RegularizedPoly.coords`, `API_RegularizedPoly.pends` … +1 |
| CreatePolylines | CreateHatches | 5 | 6 | 16 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs`, `API_ElementMemo.pends` … +1 |
| CreatePolylines | CreateMeshes | 5 | 6 | 16 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs`, `API_ElementMemo.pends` … +1 |
| CreateSlabs | CreateWalls | 5 | 9 | 16 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_StoryVisibility.showRelAbove` … +1 |
| CreateMeshes | CreateWalls | 5 | 8 | 16 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` … +1 |
| CreateDetailMarkers | CreatePolylines | 5 | 6 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| CreateWorksheetMarkers | CreatePolylines | 5 | 6 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| GetDefaultDesignOption | SplitElements | 5 | 6 | 5 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims`, `API_ElementMemo.sideMaterials`, `API_ElementMemo.pends` … +1 |
| CreateHotlinkNodes | MergeFile | 5 | 5 | 0 | `API_HotlinkNode.type`, `API_HotlinkNode.storyRangeType`, `API_HotlinkNode.refFloorInd`, `API_HotlinkNode.sourceLocation` … +1 |
| CreateRoofs | ModifyDetailMarkers | 5 | 8 | 2 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs`, `API_ElementMemo.pends` … +1 |
| ModifyWalls | ModifySlabs | 5 | 8 | 9 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeIDs`, `API_ElementMemo.pends`, `API_StoryVisibility.showRelAbove` … +1 |
| ModifyZones | CreateRoofs | 5 | 6 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyPolylines | CreateRoofs | 5 | 6 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| CreateRoofs | CreateDetailMarkers | 5 | 8 | 4 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs`, `API_ElementMemo.pends` … +1 |
| CreateRoofs | CreateWorksheetMarkers | 5 | 8 | 4 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs`, `API_ElementMemo.pends` … +1 |
| ModifyHatches | CreateRoofs | 5 | 7 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyWalls | ModifyMeshes | 5 | 8 | 4 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.parcs`, `API_ElementMemo.pends`, `API_StoryVisibility.showRelAbove` … +1 |
| SplitElements | CreateSlabs | 5 | 6 | 6 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims` … +1 |
| CreateRoofs | CreatePolylines | 5 | 8 | 5 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs`, `API_ElementMemo.pends` … +1 |
| CreateRoofs | CreateHatches | 5 | 8 | 5 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs`, `API_ElementMemo.pends` … +1 |
| ModifyHatches | CreatePolylines | 5 | 6 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyDetailMarkers | CreatePolylines | 5 | 9 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyWalls | ModifyRoofs | 5 | 8 | 9 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeIDs`, `API_ElementMemo.pends`, `API_StoryVisibility.showRelAbove` … +1 |
| SplitElements | CreatePolylines | 5 | 6 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyZones | CreatePolylines | 5 | 7 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyMeshes | CreateWalls | 5 | 10 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_StoryVisibility.showRelAbove` … +1 |
| ModifyRoofs | CreatePolylines | 5 | 7 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyMeshes | CreatePolylines | 5 | 7 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| ModifyWalls | CreateSlabs | 5 | 9 | 3 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.parcs`, `API_ElementMemo.pends`, `API_StoryVisibility.showRelAbove` … +1 |
| ModifyWalls | CreateMeshes | 5 | 9 | 3 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.parcs`, `API_ElementMemo.pends`, `API_StoryVisibility.showRelAbove` … +1 |
| SetDetailsOfElements | CreateRoofs | 5 | 9 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| CreateSections | CreateElevations | 4 | 5 | 79 | `API_CutPlaneType.segment.nMainCoord`, `API_CutPlaneType.segment.nDepthCoord`, `API_ElementMemo.sectionSegmentMainCoords`, `API_ElementMemo.sectionSegmentDepthCoords` |
| SetElementUserData | SetUserDataOfGroups | 4 | 4 | 0 | `API_UserData.dataVersion`, `API_UserData.platformSign`, `API_UserData.flags`, `API_UserData.dataHdl` |
| SetStories | ModifyStory | 4 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index`, `API_StoryCmdType.elevation`, `API_StoryCmdType.height` |
| InsertStory | ModifyStory | 4 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index`, `API_StoryCmdType.height`, `API_StoryCmdType.dispOnSections` |
| CreateColumns | CreateBeams | 4 | 5 | 19 | `API_AssemblySegmentData.circleBased`, `API_AssemblySegmentData.modelElemStructureType`, `API_AssemblySegmentData.profileAttr`, `API_AssemblySegmentData.buildingMaterial` |
| CreateCameras | Set3DProjectionSettings | 4 | 4 | 1 | `API_PerspPars.cameraZ`, `API_PerspPars.targetZ`, `API_PerspPars.azimuth`, `API_PerspPars.distance` |
| ModifyCameras | Set3DProjectionSettings | 4 | 4 | 1 | `API_PerspPars.cameraZ`, `API_PerspPars.targetZ`, `API_PerspPars.azimuth`, `API_PerspPars.distance` |
| ModifyObjects | CreateGridElements | 4 | 7 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_ObjectType.angle`, `API_AddParType.value.real` |
| ModifyLamps | CreateGridElements | 4 | 7 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_ObjectType.angle`, `API_AddParType.value.real` |
| ModifySlabs | ModifyMeshes | 4 | 6 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims.sideType` |
| ModifyCurtainWallFrames | ModifyCurtainWallClasses | 4 | 4 | 0 | `API_CWFrameType.a1`, `API_CWFrameType.a2`, `API_CWFrameType.b1`, `API_CWFrameType.b2` |
| CreateMorphs | CreateWalls | 4 | 5 | 8 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifyRoofs | ModifyMeshes | 4 | 6 | 11 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims.sideType` |
| ModifySections | RenameNavigatorItem | 4 | 4 | 0 | `API_CutPlaneType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlIdStr`, `API_ElevationType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr` |
| ModifySlabs | CreateMeshes | 4 | 6 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims.sideType` |
| ModifyRoofs | CreateMeshes | 4 | 6 | 10 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims.sideType` |
| ModifyBeams | CreateColumns | 4 | 6 | 6 | `API_AssemblySegmentData.circleBased`, `API_AssemblySegmentData.modelElemStructureType`, `API_AssemblySegmentData.profileAttr`, `API_AssemblySegmentData.buildingMaterial` |
| CreateMorphs | CreateStairs | 4 | 5 | 8 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| CreateMorphs | ModifyColumns | 4 | 7 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| CreateMorphs | ModifyBeams | 4 | 7 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifySections | CreateElevations | 4 | 6 | 2 | `API_CutPlaneType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlIdStr`, `API_ElevationType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr` |
| SetGDLParametersOfElements | CreateObjects | 4 | 6 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_ElementMemo.params`, `API_AddParType.value.real` |
| SetGDLParametersOfElements | CreateLamps | 4 | 6 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_ElementMemo.params`, `API_AddParType.value.real` |
| RecreateStairs | CreateMorphs | 4 | 8 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_OverriddenAttribute.overridden`, `API_OverriddenAttribute.attributeIndex` |
| CreateMorphs | ModifyWalls | 4 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ApplyFavoritesToElements | CreateWalls | 4 | 7 | 0 | `API_WallType.height`, `API_WallType.referenceLineLocation`, `API_WallType.topOffset`, `API_WallType.relativeTopStory` |
| SetGDLParametersOfElements | ApplyFavoritesToElements | 4 | 4 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ChangeLibraryPartOfElements | ApplyFavoritesToElements | 4 | 4 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ModifyStairs | CreateMorphs | 4 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_OverriddenAttribute.overridden`, `API_OverriddenAttribute.attributeIndex` |
| CreateSections | RenameNavigatorItem | 4 | 5 | 0 | `API_ElevationType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr`, `API_CutPlaneType.segment.cutPlIdStr` |
| CreateElevations | RenameNavigatorItem | 4 | 4 | 0 | `API_ElevationType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr`, `API_CutPlaneType.segment.cutPlIdStr` |
| ModifyWalls | ApplyFavoritesToElements | 4 | 4 | 0 | `API_WallType.referenceLineLocation`, `API_WallType.height`, `API_WallType.relativeTopStory`, `API_WallType.topOffset` |
| SetStories | InsertStory | 3 | 3 | 1 | `API_StoryCmdType.action`, `API_StoryCmdType.index`, `API_StoryCmdType.height` |
| CreateSlabs | CreateHatches | 3 | 4 | 17 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateSlabs | CreateMeshes | 3 | 4 | 22 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreatePolylines | CreateShells | 3 | 3 | 16 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateHatches | CreateWalls | 3 | 6 | 14 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateHatches | CreateShells | 3 | 3 | 16 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| SetUserDataOfAttributes | SetUserDataOfGroups | 3 | 3 | 0 | `API_UserData.dataVersion`, `API_UserData.platformSign`, `API_UserData.dataHdl` |
| CreateMeshes | CreateShells | 3 | 3 | 16 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| SetUserDataOfAttributes | SetElementUserData | 3 | 3 | 0 | `API_UserData.dataVersion`, `API_UserData.platformSign`, `API_UserData.dataHdl` |
| GetDefaultDesignOption | ModifyDetailMarkers | 3 | 6 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SetGDLParametersOfElements | CreateGridElements | 3 | 5 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_AddParType.value.real` |
| CreateDetailMarkers | CreateSlabs | 3 | 5 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateWorksheetMarkers | CreateSlabs | 3 | 5 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateMorphs | CreateSlabs | 3 | 4 | 10 | `API_HatchOrientation.type`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| DuplicateAttributes | CreateBuildingMaterials | 3 | 6 | 0 | `API_Attribute.buildingMaterial.id`, `API_Attribute.buildingMaterial.manufacturer`, `API_Attribute.buildingMaterial.description` |
| CreateDetailMarkers | CreateWalls | 3 | 7 | 6 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateWorksheetMarkers | CreateWalls | 3 | 7 | 6 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateMorphs | CreateObjects | 3 | 4 | 8 | `API_LinkToSettings.homeStoryDifference`, `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateMorphs | CreateLamps | 3 | 4 | 8 | `API_LinkToSettings.homeStoryDifference`, `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateDetailMarkers | CreateShells | 3 | 3 | 8 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateWorksheetMarkers | CreateShells | 3 | 3 | 8 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| GetDefaultDesignOption | ModifyPolylines | 3 | 5 | 3 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyColumns | ApplyFavoritesToElements | 3 | 4 | 0 | `API_ColumnType.height`, `API_ColumnType.relativeTopStory`, `API_ColumnType.topOffset` |
| GetBuildingMaterials | DuplicateAttributes | 3 | 5 | 0 | `API_Attribute.buildingMaterial.id`, `API_Attribute.buildingMaterial.manufacturer`, `API_Attribute.buildingMaterial.description` |
| ModifyRoofs | ModifyShells | 3 | 3 | 10 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| GetDefaultDesignOption | CreateDetailMarkers | 3 | 5 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| GetDefaultDesignOption | CreateWorksheetMarkers | 3 | 5 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SetMarkerLibraryPartOfElements | RecreateWindows | 3 | 5 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.pen`, `API_SubElement.subElem.object.useObjPens` |
| SetMarkerLibraryPartOfElements | RecreateDoors | 3 | 5 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.pen`, `API_SubElement.subElem.object.useObjPens` |
| ModifyObjects | ModifyMorphs | 3 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_LinkToSettings.homeStoryDifference` |
| ModifyLamps | ModifyMorphs | 3 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_LinkToSettings.homeStoryDifference` |
| GetDefaultDesignOption | ModifyZones | 3 | 5 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| GetDefaultDesignOption | ModifyMeshes | 3 | 5 | 4 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateMorphs | ModifySlabs | 3 | 5 | 3 | `API_HatchOrientation.type`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| GetDefaultDesignOption | ModifyHatches | 3 | 5 | 3 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyHatches | ModifySlabs | 3 | 6 | 5 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateRoofs | ModifySlabs | 3 | 6 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.edgeTrims.sideType` |
| ModifyHatches | CreateSlabs | 3 | 4 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyObjects | CreateMorphs | 3 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_LinkToSettings.homeStoryDifference` |
| ModifyLamps | CreateMorphs | 3 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_LinkToSettings.homeStoryDifference` |
| ModifyMeshes | CreateSlabs | 3 | 6 | 9 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyObjects | SetGDLParametersOfElements | 3 | 3 | 2 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_AddParType.value.real` |
| ModifyLamps | SetGDLParametersOfElements | 3 | 3 | 2 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_AddParType.value.real` |
| ModifySlabs | CreateHatches | 3 | 5 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifySlabs | ModifyDetailMarkers | 3 | 6 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateMorphs | ModifyRoofs | 3 | 5 | 3 | `API_HatchOrientation.type`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifyZones | ModifySlabs | 3 | 4 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateGridElements | CreateObjects | 3 | 5 | 3 | `API_ObjectType.angle`, `API_ObjectType.xRatio`, `API_ObjectType.yRatio` |
| CreateGridElements | CreateLamps | 3 | 5 | 3 | `API_ObjectType.angle`, `API_ObjectType.xRatio`, `API_ObjectType.yRatio` |
| ModifyPolylines | CreateSlabs | 3 | 4 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyWalls | ModifyDetailMarkers | 3 | 8 | 0 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.parcs`, `API_ElementMemo.pends` |
| CreateMorphs | ModifyShells | 3 | 4 | 4 | `API_HatchOrientation.type`, `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| GetDefaultDesignOption | CreateMeshes | 3 | 4 | 6 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyPolylines | ModifySlabs | 3 | 4 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyHatches | ModifyShells | 3 | 3 | 5 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyShells | ModifyMeshes | 3 | 3 | 8 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifySlabs | CreateDetailMarkers | 3 | 7 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifySlabs | CreateWorksheetMarkers | 3 | 7 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateFills | ModifyDetailMarkers | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyMorphs | CreateObjects | 3 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_LinkToSettings.homeStoryDifference` |
| ModifyMorphs | CreateLamps | 3 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow`, `API_LinkToSettings.homeStoryDifference` |
| GetDefaultDesignOption | ModifyWalls | 3 | 7 | 0 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateRoofs | CreateShells | 3 | 5 | 5 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyDetailMarkers | CreateSlabs | 3 | 7 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyZones | CreateSlabs | 3 | 4 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyPolylines | ModifyWalls | 3 | 6 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| SetMarkerLibraryPartOfElements | CreateWindows | 3 | 5 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.pen`, `API_SubElement.subElem.object.useObjPens` |
| SetMarkerLibraryPartOfElements | CreateDoors | 3 | 5 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.pen`, `API_SubElement.subElem.object.useObjPens` |
| GetDefaultDesignOption | CreateHatches | 3 | 4 | 4 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyWalls | CreateDetailMarkers | 3 | 8 | 0 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.parcs`, `API_ElementMemo.pends` |
| ModifyWalls | CreateWorksheetMarkers | 3 | 8 | 0 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.parcs`, `API_ElementMemo.pends` |
| ChangeLibraryPartOfElements | CreateObjects | 3 | 5 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_ElementMemo.params` |
| ChangeLibraryPartOfElements | CreateLamps | 3 | 5 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_ElementMemo.params` |
| ModifyPolylines | CreateWalls | 3 | 6 | 5 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyShells | CreateHatches | 3 | 4 | 5 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyHatches | CreateWalls | 3 | 6 | 5 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateRoofs | ModifyShells | 3 | 4 | 4 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| SetDetailsOfElements | CreateSlabs | 3 | 7 | 5 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyPolylines | CreateShells | 3 | 3 | 7 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyHatches | ModifyWalls | 3 | 8 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyHatches | CreateShells | 3 | 3 | 7 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyRoofs | CreateShells | 3 | 4 | 3 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyZones | ModifyWalls | 3 | 6 | 1 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| SetDetailsOfElements | ModifySlabs | 3 | 5 | 5 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateFills | ModifyPolylines | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyZones | ModifyShells | 3 | 3 | 3 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyShells | CreateMeshes | 3 | 4 | 8 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyDetailMarkers | CreateWalls | 3 | 9 | 0 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| CreateFills | ModifyHatches | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyZones | CreateWalls | 3 | 6 | 1 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs` |
| ModifyShells | ModifyDetailMarkers | 3 | 5 | 2 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| SplitElements | ModifyShells | 3 | 3 | 4 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | ModifyZones | 3 | 6 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyDetailMarkers | CreateShells | 3 | 6 | 2 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | CreateRoofs | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyPolylines | ModifyShells | 3 | 3 | 4 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyZones | CreateShells | 3 | 4 | 2 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | CreateDetailMarkers | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | CreateWorksheetMarkers | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | SplitElements | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| GetDefaultDesignOption | CreateWalls | 3 | 6 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SplitElements | CreateShells | 3 | 3 | 4 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyShells | CreatePolylines | 3 | 4 | 4 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyShells | CreateDetailMarkers | 3 | 5 | 2 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyShells | CreateWorksheetMarkers | 3 | 5 | 2 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyMeshes | CreateShells | 3 | 4 | 3 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | ModifyMeshes | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| SetDetailsOfElements | ModifyShells | 3 | 3 | 6 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| SetDetailsOfElements | CreateShells | 3 | 6 | 3 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| ModifyWalls | CreateHatches | 3 | 7 | 1 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.parcs`, `API_ElementMemo.pends` |
| GetDefaultDesignOption | SetDetailsOfElements | 3 | 5 | 2 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateFills | ModifyRoofs | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | CreatePolylines | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | ModifyShells | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | CreateHatches | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | CreateMeshes | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | CreateShells | 3 | 7 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| CreateFills | SetDetailsOfElements | 3 | 8 | 0 | `API_Polygon.nCoords`, `API_Polygon.nSubPolys`, `API_Polygon.nArcs` |
| GetDrawingPrimitivesOfElements | GetDetailsOfElements | 3 | 3 | 2 | `API_ShapePrimsParams.dontClip`, `API_ShapePrimsParams.allStories`, `API_ShapePrimsParams.polygon` |
| CreateArcs | CreateCircles | 2 | 2 | 20 | `API_ArcType.angle`, `API_ArcType.ratio` |
| CreateLayout | SetLayoutSettings | 2 | 3 | 3 | `API_LayoutInfo.showMasterBelow`, `API_LayoutInfo.customData` |
| GetModelViewOptions | GetViewOptions | 2 | 5 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| PublishPublisherSet | GetPublisherSets | 2 | 2 | 0 | `API_NavigatorSet.mapId`, `API_NavigatorSet.wantsExtraInfo` |
| SetCurrentTool | OpenSettingsDialog | 2 | 2 | 0 | `API_ToolBoxItem.typeID`, `API_ToolBoxItem.variationID` |
| CreateSlabs | CreatePolylines | 2 | 3 | 16 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateRailingsFromPolyline | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetUserDataOfGroups | CreateElementSets | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| CreateZones | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreatePolylines | CreateWalls | 2 | 5 | 14 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| InsertStory | DeleteStory | 2 | 2 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateSlabs | CreateObjects | 2 | 3 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateSlabs | CreateLamps | 2 | 3 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateObjects | CreateWalls | 2 | 3 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateLamps | CreateWalls | 2 | 3 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateObjects | CreateMeshes | 2 | 2 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateLamps | CreateMeshes | 2 | 2 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetStories | DeleteStory | 2 | 2 | 1 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| DeleteUserDataOfAttributes | CreateElementSets | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| SetElementUserData | CreateElementSets | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| CreateRailingsFromPolyline | DeleteStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| DeleteStory | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ShowNotificationBubble | ScreenToModel | 2 | 2 | 0 | `API_Point.h`, `API_Point.v` |
| GetGDLParametersOfElements | ChangeLibraryPartOfElements | 2 | 2 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.typeID` |
| SetUserDataOfAttributes | CreateElementSets | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| ModifySlabs | ModifyRoofs | 2 | 3 | 23 | `API_ElementMemo.edgeIDs`, `API_ElementMemo.contourIDs` |
| ChangeWindow | DeleteStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRailingsFromPolyline | SetStories | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetStories | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateSlabs | CreateStairs | 2 | 5 | 16 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateWalls | CreateStairs | 2 | 5 | 16 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateMeshes | CreateStairs | 2 | 4 | 16 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateObjects | CreateStairs | 2 | 3 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateLamps | CreateStairs | 2 | 3 | 14 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| DeleteUserDataOfAttributes | SetUserDataOfGroups | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| DeleteStory | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateLabels | CreateSkylights | 2 | 2 | 14 | `API_LibPart.typeID`, `API_ElementMemo.params` |
| GetDefaultDesignOption | CreateRoofs | 2 | 4 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateRailingsFromPolyline | InsertStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| InsertStory | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| DeleteUserDataOfAttributes | SetElementUserData | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| GetModelViewOptions | FindModelViewOption | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ChangeLibraryPartOfElements | CreateGridElements | 2 | 2 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio` |
| SetStories | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyStory | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateMorphs | CreateMeshes | 2 | 2 | 10 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifyLevelDimensions | ModifyAssociativeDimensions | 2 | 2 | 26 | `API_NoteType.contentType`, `API_NoteType.contentUStr` |
| ChangeWindow | SetStories | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeWindow | ModifyStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| FindModelViewOption | GetViewOptions | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| DeleteStory | IFCFileOperation | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetDetailsOfElements | ModifyTexts | 2 | 3 | 33 | `API_TextType.loc`, `API_TextType.just` |
| FindModelViewOption | GetModelViewOptionDetails | 2 | 2 | 1 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| RecreateZones | CreatePolylines | 2 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SetStories | IFCFileOperation | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyStory | IFCFileOperation | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateZones | CreateHatches | 2 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SetMarkerLibraryPartOfElements | CreateInteriorElevations | 2 | 4 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.useObjPens` |
| SaveProject | SaveCurrentWindowAsImage | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| RecreateZones | CreateSlabs | 2 | 11 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateMorphs | CreateBeams | 2 | 3 | 8 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ChangeWindow | InsertStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SaveProject | SaveProjectAsArchive | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| RecreateZones | CreateMeshes | 2 | 10 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SplitElements | CreateRoofs | 2 | 5 | 7 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| RecreateZones | CreateWalls | 2 | 11 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| InsertStory | IFCFileOperation | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeWindow | IFCFileOperation | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRailingsFromPolyline | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| InsertStory | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyStory | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRoofs | ModifyMeshes | 2 | 5 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ChangeWindow | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateZones | ModifyDetailMarkers | 2 | 6 | 0 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateViewsInViewMap | RenameNavigatorItem | 2 | 2 | 2 | `API_NavigatorItem.customName`, `API_NavigatorItem.customUiId` |
| ModifyObjects | ModifySlabs | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifySlabs | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| IFCFileOperation | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateWindows | CreateInteriorElevations | 2 | 5 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.useObjPens` |
| RecreateDoors | CreateInteriorElevations | 2 | 5 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.useObjPens` |
| ChangeLibraryPartOfElements | SetZoneStampOfDefaults | 2 | 3 | 2 | `API_ZoneType.libInd`, `API_ElementMemo.params` |
| GetDefaultDesignOption | RecreateZones | 2 | 5 | 1 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateRoofs | CreateSlabs | 2 | 5 | 8 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ChangeDrawingLink | RecreateRailings | 2 | 6 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRoofs | CreateMeshes | 2 | 4 | 11 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyAssociativeDimensions | CreateLevelDimensions | 2 | 2 | 26 | `API_NoteType.contentType`, `API_NoteType.contentUStr` |
| SplitElements | RecreateZones | 2 | 5 | 0 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateRailingsFromPolyline | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| IFCFileOperation | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifySlabs | ModifyCurtainWalls | 2 | 5 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | ModifyColumns | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyColumns | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ApplyFavoritesToElements | CreateColumns | 2 | 5 | 0 | `API_ColumnType.height`, `API_ColumnType.relativeTopStory` |
| ChangeWindow | ChangeDrawingLink | 2 | 2 | 3 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyObjects | ModifyMeshes | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyMeshes | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeWindow | CreateRailingsFromPolyline | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeWindow | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | CreateInteriorElevations | 2 | 3 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateZones | CreateDetailMarkers | 2 | 7 | 0 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| RecreateZones | CreateWorksheetMarkers | 2 | 7 | 0 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifySlabs | ModifyColumns | 2 | 3 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | ModifyRoofs | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyRoofs | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateRailingsFromPolyline | CreateInteriorElevations | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyColumns | ModifyMorphs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateInteriorElevations | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateRailings | InsertStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateZones | CreateRoofs | 2 | 8 | 1 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateWindows | RecreateDoors | 2 | 3 | 7 | `API_WindowType.objLoc`, `API_ElementMemo.params` |
| CreateDoors | RecreateWindows | 2 | 3 | 7 | `API_WindowType.objLoc`, `API_ElementMemo.params` |
| ModifyObjects | ModifyCurtainWalls | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyCurtainWalls | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyDetailMarkers | RenameNavigatorItem | 2 | 3 | 0 | `API_DetailType.detailName`, `API_DetailType.detailIdStr` |
| ModifyObjects | ModifyBeams | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyBeams | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyPolylines | RecreateZones | 2 | 4 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| RecreateStairs | CreateSlabs | 2 | 9 | 6 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateRailingsFromPolyline | RecreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateWindows | CreateInteriorElevations | 2 | 4 | 2 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.useObjPens` |
| CreateDoors | CreateInteriorElevations | 2 | 4 | 2 | `API_SubElement.memo.params`, `API_SubElement.subElem.object.useObjPens` |
| ModifyCurtainWalls | ModifyMorphs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | ModifySlabs | 2 | 3 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateAnalyticalLoads | CreateElementsFromAnalyticalMembers | 2 | 2 | 0 | `API_AnalyticalCurve.type`, `API_AnalyticalNode.nodeId` |
| RecreateStairs | CreateWalls | 2 | 9 | 6 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | CreateSlabs | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | CreateSlabs | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | ModifyMorphs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | CreateMeshes | 2 | 8 | 6 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateRailings | DeleteStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateZones | ModifyMeshes | 2 | 4 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyHatches | RecreateZones | 2 | 4 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyObjects | CreateWalls | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | CreateWalls | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| GetDefaultDesignOption | CreatePolylines | 2 | 3 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| RecreateRailings | CreateInteriorElevations | 2 | 4 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyObjects | CreateMeshes | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | CreateMeshes | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateZones | ModifySlabs | 2 | 4 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifySlabs | CreatePolylines | 2 | 4 | 3 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyCurtainWalls | ModifyRoofs | 2 | 5 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | CreateObjects | 2 | 7 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | CreateLamps | 2 | 7 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | ChangeLibraryPartOfElements | 2 | 2 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio` |
| ModifyLamps | ChangeLibraryPartOfElements | 2 | 2 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio` |
| CreateMorphs | ModifyMeshes | 2 | 4 | 3 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| SaveProject | IFCFileOperation | 2 | 3 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| CreateRoofs | CreateWalls | 2 | 7 | 4 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyRoofs | ModifyColumns | 2 | 3 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWalls | ModifyMeshes | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateRailings | SetStories | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SaveProjectAsArchive | SaveCurrentWindowAsImage | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| ModifyMorphs | CreateWalls | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyColumns | ModifyMeshes | 2 | 3 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWalls | CreateSlabs | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateMorphs | ModifyCurtainWalls | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | ModifyRoofs | 2 | 3 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifySlabs | CreateObjects | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifySlabs | CreateLamps | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| GetGDLParametersOfElements | CreateWindows | 2 | 2 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.typeID` |
| GetGDLParametersOfElements | CreateDoors | 2 | 2 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.typeID` |
| ChangeDrawingLink | CreateRailingsFromPolyline | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRoofs | ModifyWalls | 2 | 6 | 1 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyObjects | ModifyShells | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyShells | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWalls | CreateMeshes | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWalls | CreateObjects | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWalls | CreateLamps | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateWindows | CreateLabels | 2 | 4 | 5 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| CreateDoors | CreateLabels | 2 | 4 | 5 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| ModifyBeams | ModifyMeshes | 2 | 3 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | ModifyWalls | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyWalls | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyColumns | CreateSlabs | 2 | 4 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetGDLParametersOfElements | ModifyWindows | 2 | 2 | 2 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| SetGDLParametersOfElements | ModifyDoors | 2 | 2 | 2 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| RecreateZones | ModifyRoofs | 2 | 4 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SplitElements | ModifyBeams | 2 | 2 | 2 | `API_BeamType.begC`, `API_BeamType.endC` |
| RecreateRailings | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyColumns | CreateMeshes | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRoofs | CreateObjects | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRoofs | CreateLamps | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyWalls | ModifyMorphs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyColumns | CreateObjects | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyColumns | CreateLamps | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | CreateSlabs | 2 | 4 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyShells | CreateWalls | 2 | 5 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyWalls | ModifyShells | 2 | 4 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWallClasses | ModifyMeshes | 2 | 2 | 1 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| RecreateStairs | ModifyShells | 2 | 5 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SaveCurrentWindowAsImage | IFCFileOperation | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| ModifyBeams | CreateMeshes | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | ModifySlabs | 2 | 6 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWallClasses | ModifyColumns | 2 | 3 | 0 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifyBeams | CreateObjects | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | CreateLamps | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeLibraryPartOfElements | CreateSkylights | 2 | 4 | 0 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| ModifyShells | ModifyColumns | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyMeshes | CreateObjects | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyMeshes | CreateLamps | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifySlabs | ModifyCurtainWallClasses | 2 | 2 | 1 | `API_OverriddenAttribute.overridden`, `API_OverriddenAttribute.attributeIndex` |
| CreateInteriorElevations | SetStories | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateStairs | ModifyRoofs | 2 | 6 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | ModifyShells | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| GetModelViewOptions | GetModelViewOptionDetails | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ModifyObjects | RecreateStairs | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | RecreateStairs | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | ModifyCurtainWallClasses | 2 | 3 | 0 | `API_OverriddenAttribute.overridden`, `API_OverriddenAttribute.attributeIndex` |
| ModifyShells | CreateObjects | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyShells | CreateLamps | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetDetailsOfElements | RecreateZones | 2 | 7 | 1 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| CreateInteriorElevations | InsertStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetModelViewOptionDetails | GetViewOptions | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| RecreateStairs | ModifyMorphs | 2 | 4 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetZoneStampOfDefaults | CreateWindows | 2 | 5 | 0 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| SetZoneStampOfDefaults | CreateDoors | 2 | 5 | 0 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| ModifySlabs | CreateStairs | 2 | 6 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | SetStories | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateInteriorElevations | DeleteStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateZones | ModifyWalls | 2 | 5 | 0 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyObjects | CreateStairs | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | CreateStairs | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | ModifyMeshes | 2 | 6 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateRailings | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyCurtainWalls | ModifyShells | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWallClasses | CreateSlabs | 2 | 2 | 1 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ChangeDrawingLink | InsertStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyWalls | ModifyCurtainWallClasses | 2 | 2 | 1 | `API_OverriddenAttribute.overridden`, `API_OverriddenAttribute.attributeIndex` |
| ModifyRoofs | CreateStairs | 2 | 6 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | ModifyColumns | 2 | 4 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyWalls | CreatePolylines | 2 | 6 | 1 | `API_ElementMemo.parcs`, `API_ElementMemo.pends` |
| ModifyCurtainWallClasses | ModifyRoofs | 2 | 2 | 1 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| SolveStairBaseline | ModifySlabs | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | DeleteStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyCurtainWallClasses | CreateWalls | 2 | 2 | 1 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifyCurtainWallClasses | CreateMeshes | 2 | 2 | 1 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifyMorphs | CreateStairs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SaveProjectAsArchive | IFCFileOperation | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| RecreateStairs | ModifyBeams | 2 | 4 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeWindow | RecreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyCurtainWallClasses | ModifyShells | 2 | 2 | 1 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ModifyCurtainWallClasses | CreateBeams | 2 | 2 | 1 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| CreateInteriorElevations | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyMeshes | CreateStairs | 2 | 6 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyMeshes | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateRailings | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyShells | CreateStairs | 2 | 5 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWalls | CreateStairs | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | ModifyStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateStairs | ModifyCurtainWalls | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | ModifyStairs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyStairs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyWalls | CreateObjects | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyWalls | CreateLamps | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyColumns | CreateStairs | 2 | 4 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | SolveStairBaseline | 2 | 4 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | SolveStairBaseline | 2 | 4 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyColumns | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyBeams | CreateStairs | 2 | 4 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | ModifyRoofs | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | ModifyMorphs | 2 | 3 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | IFCFileOperation | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetZoneStampOfDefaults | CreateSkylights | 2 | 6 | 0 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| SolveStairBaseline | CreateSlabs | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | ModifyWalls | 2 | 5 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyBeams | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | CreateMorphs | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifySlabs | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyMorphs | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | CreateWalls | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | CreateMeshes | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | ModifyColumns | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyRoofs | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | ModifyCurtainWalls | 2 | 4 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateInteriorElevations | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeLibraryPartOfElements | CreateLabels | 2 | 4 | 0 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| SolveStairBaseline | ModifyBeams | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyShells | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyWalls | 2 | 2 | 4 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | ModifyRailings | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyRailings | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyCurtainWalls | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyMorphs | ModifyRailings | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | CreateObjects | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | CreateLamps | 2 | 3 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyWalls | CreateStairs | 2 | 5 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | ModifyMeshes | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateInteriorElevations | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetMissingAttributes | GetModelViewOptionDetails | 2 | 2 | 1 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ModifyStairs | ModifyCurtainWallClasses | 2 | 3 | 0 | `API_OverriddenAttribute.overridden`, `API_OverriddenAttribute.attributeIndex` |
| SolveStairBaseline | ModifyWalls | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRailings | CreateObjects | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRailings | CreateLamps | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeLibraryPartOfElements | ModifyWindows | 2 | 2 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| ChangeLibraryPartOfElements | ModifyDoors | 2 | 2 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| ModifyStairs | CreateSlabs | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | CreateWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | CreateMeshes | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifySlabs | ModifyRailings | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateMorphs | ModifyRailings | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRoofs | ModifyRailings | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRailings | CreateSlabs | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRailings | CreateMeshes | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | ModifyShells | 2 | 4 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | CreateObjects | 2 | 4 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | CreateLamps | 2 | 4 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| GetDetailsOfElements | CreateLevelDimensions | 2 | 3 | 6 | `API_LevelDimensionType.note1.contentUStr`, `API_LevelDimensionType.note2.contentUStr` |
| ModifyCurtainWallClasses | CreateStairs | 2 | 3 | 0 | `API_OverriddenAttribute.attributeIndex`, `API_OverriddenAttribute.overridden` |
| ChangeWindow | CreateInteriorElevations | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateStairs | ModifyCurtainWallClasses | 2 | 3 | 0 | `API_OverriddenAttribute.overridden`, `API_OverriddenAttribute.attributeIndex` |
| ModifyMeshes | ModifyRailings | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRailings | CreateStairs | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| RecreateStairs | ModifyRailings | 2 | 5 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetZoneStampOfDefaults | CreateLabels | 2 | 7 | 0 | `API_ElementMemo.params`, `API_LibPart.typeID` |
| ModifyShells | ModifyRailings | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| GetDetailsOfElements | ModifyLevelDimensions | 2 | 2 | 5 | `API_LevelDimensionType.note1.contentUStr`, `API_LevelDimensionType.note2.contentUStr` |
| ModifyStairs | ModifyRailings | 2 | 2 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SolveStairBaseline | ModifyRailings | 2 | 4 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetDetailsOfElements | RenameNavigatorItem | 2 | 2 | 0 | `API_DrawingType.nameType`, `API_DrawingType.name` |
| GetMissingAttributes | FindModelViewOption | 2 | 2 | 1 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| GetMissingAttributes | GetModelViewOptions | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| GetMissingAttributes | GetViewOptions | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| CreateLayoutSubset | GetLayoutSubsetSettings | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayout | GetLayoutSettings | 1 | 2 | 3 | `API_LayoutInfo.customData` |
| MoveNavigatorItem | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ReorderNavigatorItems | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ShowIFCExportSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetPointFromUser | GetElementFromUser | 1 | 1 | 3 | `API_GetPointType.enableQuickSelection` |
| RecreateZones | RecreateSkylights | 1 | 6 | 3 | `API_ElementMemo.params` |
| RecreateWindows | RecreateSkylights | 1 | 6 | 3 | `API_ElementMemo.params` |
| RecreateDoors | RecreateSkylights | 1 | 6 | 3 | `API_ElementMemo.params` |
| RecreateRailings | RecreateZones | 1 | 9 | 2 | `API_ElementMemo.parcs` |
| RecreateWindows | RecreateZones | 1 | 6 | 3 | `API_ElementMemo.params` |
| RecreateDoors | RecreateZones | 1 | 6 | 3 | `API_ElementMemo.params` |
| CreateViewsInViewMap | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CaptureElementState | GetElementChangesSince | 1 | 1 | 0 | `API_ElemDifferenceGeneratorState.stateType` |
| GetNavigatorItemTree | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateObjects | CreateSkylights | 1 | 1 | 14 | `API_ElementMemo.params` |
| CreateLamps | CreateSkylights | 1 | 1 | 14 | `API_ElementMemo.params` |
| CreateHotlinkInstances | MergeFile | 1 | 4 | 1 | `API_HotlinkType.type` |
| CreateAttributeFolders | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| DeleteAttributeFolders | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| RenameAttributeFolders | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| SetPropertyValuesOfElements | SearchProperties | 1 | 2 | 0 | `API_Property.isDefault` |
| DeleteNavigatorItems | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetZoneStampOfDefaults | CreateZoneCategories | 1 | 4 | 0 | `API_LibPart.typeID` |
| GetDatabaseIdFromNavigatorItemId | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CloneProjectMapItemToViewMap | ReorderNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetAllProperties | SetPropertyValuesOfElements | 1 | 2 | 0 | `API_Property.isDefault` |
| CreateWorksheetMarkers | ModifyDetailMarkers | 1 | 3 | 9 | `API_DetailType.constructionElementsOnly` |
| GetLineFromUser | GetArcFromUser | 1 | 1 | 3 | `API_GetLineType.changeFilter` |
| GetAttributesByType | MoveAttributesAndFolders | 1 | 3 | 0 | `API_AttributeFolder.typeID` |
| CreateViewsInViewMap | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetPens | CreatePenTables | 1 | 1 | 3 | `API_Pen.index` |
| RecreateZones | CreateChangeMarkers | 1 | 5 | 0 | `API_ElementMemo.pends` |
| GetAttributesByType | DuplicateAttributes | 1 | 4 | 0 | `API_AttributeFolder.typeID` |
| MoveNavigatorItem | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ReorderNavigatorItems | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetZoneStampOfDefaults | CreateZoneCategories | 1 | 4 | 0 | `API_LibPart.typeID` |
| SetViewSettings | SetViewRotation | 1 | 1 | 5 | `API_NavigatorView.tr.tmx` |
| ModifyCurtainWallPanels | ModifyCurtainWallClasses | 1 | 1 | 0 | `API_CWPanelType.thickness` |
| ShowIFCExportSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ShowIFCExportSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | MoveNavigatorItem | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | ReorderNavigatorItems | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| MoveAttributesAndFolders | DuplicateAttributes | 1 | 3 | 0 | `API_AttributeFolder.typeID` |
| ReindexLayers | DuplicateAttributes | 1 | 4 | 0 | `API_AttributeFolder.typeID` |
| ChangeWindow | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ReindexLayers | CreateLayerCombinations | 1 | 3 | 0 | `API_Attribute.layerComb.lNumb` |
| GetDatabaseIdFromNavigatorItemId | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CloneProjectMapItemToViewMap | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetGDLParametersOfElements | SetMarkerParametersOfElements | 1 | 1 | 1 | `API_GetParamsType.params` |
| RecreateRailings | CreatePolylines | 1 | 7 | 3 | `API_ElementMemo.parcs` |
| GetAttributesByType | ReindexLayers | 1 | 3 | 0 | `API_AttributeFolder.typeID` |
| DeleteNavigatorItems | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| MoveAttributesAndFolders | ReindexLayers | 1 | 2 | 0 | `API_AttributeFolder.typeID` |
| RecreateRailings | CreateHatches | 1 | 7 | 3 | `API_ElementMemo.parcs` |
| CheckPropertyValues | SearchProperties | 1 | 2 | 0 | `API_Property.isDefault` |
| CreateMorphs | CreateHatches | 1 | 1 | 8 | `API_HatchOrientation.type` |
| MoveAttributesAndFolders | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| CreateLayout | RenameNavigatorItem | 1 | 2 | 2 | `API_LayoutInfo.customData` |
| CreateLayoutSubset | DeleteNavigatorItems | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetLibraryPartSection | UpdateLibraryPartSections | 1 | 1 | 0 | `API_LibPartSection.subIdent` |
| GetPublisherSets | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateViewsInViewMap | CreateViewMapFolder | 1 | 2 | 0 | `API_NavigatorItem.customName` |
| SetLayoutSettings | RenameNavigatorItem | 1 | 2 | 2 | `API_LayoutInfo.customData` |
| RenameNavigatorItem | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetAllProperties | CheckPropertyValues | 1 | 2 | 0 | `API_Property.isDefault` |
| RecreateRailings | CreateSlabs | 1 | 8 | 3 | `API_ElementMemo.parcs` |
| ChangeHotlinkNodes | MergeFile | 1 | 1 | 0 | `API_HotlinkNode.sourceLocation` |
| GetLayoutSettings | RenameNavigatorItem | 1 | 2 | 2 | `API_LayoutInfo.customData` |
| ShowIFCExportSettings | CreateLayoutSubset | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetDatabaseIdFromNavigatorItemId | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ModifySlabs | ModifyMorphs | 1 | 1 | 4 | `API_HatchOrientation.type` |
| RecreateRailings | CreateWalls | 1 | 10 | 1 | `API_ElementMemo.parcs` |
| RecreateRailings | CreateMeshes | 1 | 7 | 3 | `API_ElementMemo.parcs` |
| CreateLayoutSubset | GetDatabaseIdFromNavigatorItemId | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetViewRotation | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| RecreateWindows | CreateObjects | 1 | 8 | 2 | `API_ElementMemo.params` |
| RecreateWindows | CreateLamps | 1 | 8 | 2 | `API_ElementMemo.params` |
| RecreateDoors | CreateObjects | 1 | 8 | 2 | `API_ElementMemo.params` |
| RecreateDoors | CreateLamps | 1 | 8 | 2 | `API_ElementMemo.params` |
| ChangeDrawingLink | ModifyDetailMarkers | 1 | 7 | 0 | `API_ElementMemo.pends` |
| CreateChangeMarkers | CreatePolylines | 1 | 6 | 2 | `API_ElementMemo.pends` |
| ModifyPolylines | CreateSplines | 1 | 2 | 9 | `API_PolyLineType.determination` |
| CreateChangeMarkers | CreateHatches | 1 | 6 | 2 | `API_ElementMemo.pends` |
| RecreateWindows | CreateSkylights | 1 | 7 | 2 | `API_ElementMemo.params` |
| RecreateDoors | CreateSkylights | 1 | 7 | 2 | `API_ElementMemo.params` |
| SetPropertyValueOfAttributes | SearchProperties | 1 | 2 | 0 | `API_Property.isDefault` |
| ChangeWindow | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | ModifyPolylines | 1 | 3 | 5 | `API_ElementMemo.pends` |
| ModifyPropertyValueOfElements | SearchProperties | 1 | 2 | 0 | `API_Property.isDefault` |
| CreateElevations | CreateInteriorElevations | 1 | 2 | 6 | `API_ElementMemo.sectionSegmentMainCoords` |
| ModifyPolylines | CreateLineElements | 1 | 1 | 9 | `API_PolyLineType.determination` |
| ModifyPolylines | CreateArcs | 1 | 1 | 9 | `API_PolyLineType.determination` |
| ChangeWindow | CreateLayoutSubset | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayout | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SplitElements | ModifyHatches | 1 | 3 | 11 | `API_HatchType.poly` |
| SetMarkerParametersOfElements | CreateGridElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| CreateLibraryParts | InterpretGDLScript3D | 1 | 3 | 0 | `API_LibPartSection.sectType` |
| PublishPublisherSet | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CloneProjectMapItemToViewMap | DeleteNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetAllProperties | SetPropertyValueOfAttributes | 1 | 2 | 0 | `API_Property.isDefault` |
| SetPropertyValuesOfElementDefaults | SearchProperties | 1 | 2 | 0 | `API_Property.isDefault` |
| CreateChangeMarkers | CreateSlabs | 1 | 5 | 3 | `API_ElementMemo.pends` |
| GetDefaultDesignOption | ChangeDrawingLink | 1 | 6 | 0 | `API_ElementMemo.pends` |
| ChangeLibraryPartOfElements | CreateLibraryParts | 1 | 3 | 0 | `API_LibPart.typeID` |
| CreateDetailMarkers | CreateChangeMarkers | 1 | 4 | 2 | `API_ElementMemo.pends` |
| CreateWorksheetMarkers | CreateChangeMarkers | 1 | 4 | 2 | `API_ElementMemo.pends` |
| GetAllProperties | ModifyPropertyValueOfElements | 1 | 2 | 0 | `API_Property.isDefault` |
| CreateWindows | CreateObjects | 1 | 3 | 5 | `API_ElementMemo.params` |
| CreateWindows | CreateLamps | 1 | 3 | 5 | `API_ElementMemo.params` |
| CreateDoors | CreateObjects | 1 | 3 | 5 | `API_ElementMemo.params` |
| CreateDoors | CreateLamps | 1 | 3 | 5 | `API_ElementMemo.params` |
| GetZoneStampOfDefaults | CreateLibraryParts | 1 | 3 | 0 | `API_LibPart.typeID` |
| SetZoneStampOfDefaults | CreateLibraryParts | 1 | 3 | 0 | `API_LibPart.typeID` |
| CreateSections | CreateInteriorElevations | 1 | 2 | 6 | `API_ElementMemo.sectionSegmentMainCoords` |
| SetLayoutSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ModifyDetailMarkers | CreateChangeMarkers | 1 | 4 | 0 | `API_ElementMemo.pends` |
| GetAllProperties | SetPropertyValuesOfElementDefaults | 1 | 2 | 0 | `API_Property.isDefault` |
| RecreateSkylights | CreateObjects | 1 | 7 | 2 | `API_ElementMemo.params` |
| RecreateSkylights | CreateLamps | 1 | 7 | 2 | `API_ElementMemo.params` |
| CreateChangeMarkers | CreateWalls | 1 | 5 | 3 | `API_ElementMemo.pends` |
| CreateChangeMarkers | CreateMeshes | 1 | 5 | 3 | `API_ElementMemo.pends` |
| ChangeDrawingLink | CreateDetailMarkers | 1 | 5 | 2 | `API_ElementMemo.pends` |
| ChangeDrawingLink | CreateWorksheetMarkers | 1 | 5 | 2 | `API_ElementMemo.pends` |
| ModifyRoofs | ModifyMorphs | 1 | 1 | 4 | `API_HatchOrientation.type` |
| SetDetailsOfElements | CreateTexts | 1 | 3 | 34 | `API_TextType.just` |
| CreateDrawings | ModifyDetailMarkers | 1 | 5 | 0 | `API_ElementMemo.pends` |
| ChangeDrawingLink | ModifyHatches | 1 | 7 | 3 | `API_ElementMemo.pends` |
| GetPublisherSets | MoveNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | ReorderNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| RecreateZones | CreateObjects | 1 | 7 | 2 | `API_ElementMemo.params` |
| RecreateZones | CreateLamps | 1 | 7 | 2 | `API_ElementMemo.params` |
| GetDefaultDesignOption | CreateChangeMarkers | 1 | 3 | 0 | `API_ElementMemo.pends` |
| GetLayoutSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetPropertyValuesOfElements | CreatePropertyDefinitions | 1 | 1 | 0 | `API_Variant.type` |
| ChangeDrawingLink | SplitElements | 1 | 8 | 0 | `API_ElementMemo.pends` |
| GetView2DTransformations | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ModifyZones | CreateChangeMarkers | 1 | 3 | 0 | `API_ElementMemo.pends` |
| RecreateZones | CreateSkylights | 1 | 6 | 2 | `API_ElementMemo.params` |
| RecreateRailings | CreateRoofs | 1 | 5 | 3 | `API_ElementMemo.parcs` |
| ShowIFCExportSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | ModifyPolylines | 1 | 3 | 3 | `API_ElementMemo.pends` |
| RenameNavigatorItem | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetDetailsOfElements | CreateLabels | 1 | 5 | 34 | `API_TextType.just` |
| ModifyObjects | ModifyChangeMarkers | 1 | 1 | 2 | `API_ObjectType.pos` |
| ModifyLamps | ModifyChangeMarkers | 1 | 1 | 2 | `API_ObjectType.pos` |
| SplitElements | CreateChangeMarkers | 1 | 6 | 0 | `API_ElementMemo.pends` |
| SetViewRotation | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetMarkerParametersOfElements | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| GetPublisherSets | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | CreateRoofs | 1 | 5 | 2 | `API_ElementMemo.pends` |
| SetPropertyValuesOfElements | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_Variant.type` |
| CreateLayout | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| RecreateRailings | ModifyDetailMarkers | 1 | 2 | 2 | `API_ElementMemo.parcs` |
| RecreateRailings | ModifySlabs | 1 | 3 | 2 | `API_ElementMemo.parcs` |
| CreateLayoutSubset | SetViewRotation | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | CreateViewsInViewMap | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | MoveNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | ReorderNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | GetDatabaseIdFromNavigatorItemId | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetPropertyValuesOfAttributes | SearchProperties | 1 | 2 | 0 | `API_Property.isDefault` |
| ChangeDrawingLink | ModifyZones | 1 | 3 | 2 | `API_ElementMemo.pends` |
| CreateDrawings | CreateDetailMarkers | 1 | 3 | 2 | `API_ElementMemo.pends` |
| CreateDrawings | CreateWorksheetMarkers | 1 | 3 | 2 | `API_ElementMemo.pends` |
| ModifyMorphs | CreateSlabs | 1 | 1 | 4 | `API_HatchOrientation.type` |
| ModifyShells | ModifyMorphs | 1 | 1 | 4 | `API_HatchOrientation.type` |
| CreateLayout | CreateLayoutSubset | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetLayoutSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ModifyPolylines | CreateChangeMarkers | 1 | 2 | 2 | `API_ElementMemo.pends` |
| CreateDrawings | CreateChangeMarkers | 1 | 5 | 2 | `API_ElementMemo.pends` |
| CreateLayoutSubset | SetLayoutSettings | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | RecreateZones | 1 | 4 | 2 | `API_ElementMemo.pends` |
| ModifyZones | RecreateRailings | 1 | 2 | 2 | `API_ElementMemo.parcs` |
| CreateDrawings | RenameNavigatorItem | 1 | 2 | 2 | `API_DrawingType.nameType` |
| GetAllProperties | SetPropertyValuesOfAttributes | 1 | 2 | 0 | `API_Property.isDefault` |
| SetBuiltInPropertyValuesOfAttributes | SearchProperties | 1 | 2 | 0 | `API_Property.isDefault` |
| ChangeDrawingLink | CreateChangeMarkers | 1 | 5 | 2 | `API_ElementMemo.pends` |
| GetZoneStampOfDefaults | CreateLibraryPartFromElements | 1 | 3 | 0 | `API_LibPart.typeID` |
| SetZoneStampOfDefaults | CreateLibraryPartFromElements | 1 | 3 | 0 | `API_LibPart.typeID` |
| ModifyPolylines | CreateCircles | 1 | 1 | 5 | `API_PolyLineType.determination` |
| CreateDrawings | ModifyHatches | 1 | 7 | 1 | `API_ElementMemo.pends` |
| GetAttributesByType | CreateAttributeFolders | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| GetAttributesByType | DeleteAttributeFolders | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| GetAttributesByType | RenameAttributeFolders | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| GetDefaultDesignOption | RecreateRailings | 1 | 2 | 2 | `API_ElementMemo.parcs` |
| ShowIFCExportSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateRoofs | CreateChangeMarkers | 1 | 3 | 3 | `API_ElementMemo.pends` |
| CloneProjectMapItemToViewMap | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | ModifySlabs | 1 | 6 | 2 | `API_ElementMemo.pends` |
| ModifyMeshes | CreateChangeMarkers | 1 | 4 | 0 | `API_ElementMemo.pends` |
| GetAllProperties | SetBuiltInPropertyValuesOfAttributes | 1 | 2 | 0 | `API_Property.isDefault` |
| GetDefaultDesignOption | CreateDrawings | 1 | 4 | 0 | `API_ElementMemo.pends` |
| CreateLayoutSubset | GetLayoutSettings | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ModifySlabs | CreateChangeMarkers | 1 | 6 | 0 | `API_ElementMemo.pends` |
| GetPens | CreatePenTables | 1 | 1 | 0 | `API_Pen.index` |
| ModifyHatches | ModifyMorphs | 1 | 1 | 2 | `API_HatchOrientation.type` |
| ChangeDrawingLink | ModifyMeshes | 1 | 4 | 2 | `API_ElementMemo.pends` |
| CreateDrawings | SplitElements | 1 | 6 | 0 | `API_ElementMemo.pends` |
| CreateGridElements | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| CreateLibraryPartFromElements | InterpretGDLScript3D | 1 | 3 | 0 | `API_LibPartSection.sectType` |
| ChangeWindow | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLibraryPartOfElements | CreateLibraryPartFromElements | 1 | 3 | 0 | `API_LibPart.typeID` |
| RecreateRailings | CreateDetailMarkers | 1 | 4 | 2 | `API_ElementMemo.parcs` |
| RecreateRailings | CreateWorksheetMarkers | 1 | 4 | 2 | `API_ElementMemo.parcs` |
| PublishPublisherSet | GetDatabaseIdFromNavigatorItemId | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetView2DTransformations | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetViewRotation | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ModifyMorphs | CreateHatches | 1 | 1 | 2 | `API_HatchOrientation.type` |
| ChangeDrawingLink | CreatePolylines | 1 | 6 | 3 | `API_ElementMemo.pends` |
| ChangeDrawingLink | RenameNavigatorItem | 1 | 2 | 2 | `API_DrawingType.nameType` |
| CreateLibraryParts | CreateZoneCategories | 1 | 1 | 0 | `API_LibPart.typeID` |
| ModifyHatches | CreateChangeMarkers | 1 | 6 | 0 | `API_ElementMemo.pends` |
| CreateLayoutSubset | GetView2DTransformations | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SplitElements | RecreateRailings | 1 | 2 | 2 | `API_ElementMemo.parcs` |
| ChangeDrawingLink | CreateHatches | 1 | 6 | 3 | `API_ElementMemo.pends` |
| ModifyObjects | ModifyDetailMarkers | 1 | 3 | 0 | `API_ObjectType.pen` |
| ModifyLamps | ModifyDetailMarkers | 1 | 3 | 0 | `API_ObjectType.pen` |
| GetPublisherSets | DeleteNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | CreateSlabs | 1 | 6 | 3 | `API_ElementMemo.pends` |
| RecreateRailings | ModifyRoofs | 1 | 3 | 2 | `API_ElementMemo.parcs` |
| GetAttributesByType | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| ChangeDrawingLink | ModifyWalls | 1 | 8 | 0 | `API_ElementMemo.pends` |
| CreateViewMapFolder | RenameNavigatorItem | 1 | 2 | 0 | `API_NavigatorItem.customName` |
| ChangeDrawingLink | CreateMeshes | 1 | 6 | 3 | `API_ElementMemo.pends` |
| RecreateZones | CreateLabels | 1 | 7 | 4 | `API_ElementMemo.params` |
| RecreateWindows | CreateLabels | 1 | 8 | 2 | `API_ElementMemo.params` |
| RecreateDoors | CreateLabels | 1 | 8 | 2 | `API_ElementMemo.params` |
| ModifyHatches | CreateMorphs | 1 | 2 | 2 | `API_HatchOrientation.type` |
| SetMarkerParametersOfElements | CreateWindows | 1 | 2 | 0 | `API_GetParamsType.params` |
| SetMarkerParametersOfElements | CreateDoors | 1 | 2 | 0 | `API_GetParamsType.params` |
| ChangeDrawingLink | ModifyRoofs | 1 | 6 | 2 | `API_ElementMemo.pends` |
| RecreateRailings | ModifyMeshes | 1 | 3 | 2 | `API_ElementMemo.parcs` |
| CreateDrawings | RecreateZones | 1 | 4 | 0 | `API_ElementMemo.pends` |
| ChangeDrawingLink | CreateWalls | 1 | 6 | 3 | `API_ElementMemo.pends` |
| CreateDrawings | ModifyZones | 1 | 3 | 0 | `API_ElementMemo.pends` |
| GetZoneStampOfDefaults | AddFilesToEmbeddedLibrary | 1 | 2 | 0 | `API_LibPart.typeID` |
| SetZoneStampOfDefaults | AddFilesToEmbeddedLibrary | 1 | 2 | 0 | `API_LibPart.typeID` |
| PublishPublisherSet | DeleteNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | CreateRoofs | 1 | 3 | 2 | `API_ElementMemo.pends` |
| SplitElements | RecreateWindows | 1 | 1 | 0 | `API_WindowType.objLoc` |
| SplitElements | RecreateDoors | 1 | 1 | 0 | `API_WindowType.objLoc` |
| ModifyRoofs | CreateChangeMarkers | 1 | 6 | 0 | `API_ElementMemo.pends` |
| SetGDLParametersOfElements | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| CreateDrawings | CreatePolylines | 1 | 4 | 3 | `API_ElementMemo.pends` |
| ModifyPolylines | RecreateRailings | 1 | 2 | 2 | `API_ElementMemo.parcs` |
| AddFilesToEmbeddedLibrary | CreateLibraryParts | 1 | 2 | 0 | `API_LibPart.typeID` |
| ModifyWalls | CreateChangeMarkers | 1 | 6 | 0 | `API_ElementMemo.pends` |
| CreateDrawings | ModifyMeshes | 1 | 4 | 0 | `API_ElementMemo.pends` |
| ModifyHatches | RecreateRailings | 1 | 2 | 2 | `API_ElementMemo.parcs` |
| CreateDrawings | CreateHatches | 1 | 4 | 3 | `API_ElementMemo.pends` |
| Get3DDocumentSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | Set3DProjectionSettings | 1 | 1 | 0 | `API_3DProjectionInfo.isPersp` |
| GetView2DTransformations | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| RecreateSkylights | CreateLabels | 1 | 7 | 2 | `API_ElementMemo.params` |
| CreateDrawings | ModifySlabs | 1 | 6 | 0 | `API_ElementMemo.pends` |
| CreateLayoutSubset | RenameNavigatorItem | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ModifyObjects | SetMarkerParametersOfElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| ModifyLamps | SetMarkerParametersOfElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| ChangeWindow | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | SetViewRotation | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | CreateViewsInViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ScaleElements | ModifyBeams | 1 | 4 | 0 | `API_BeamType.level` |
| CreateDrawings | CreateSlabs | 1 | 4 | 3 | `API_ElementMemo.pends` |
| ChangeLibraryPartOfElements | RecreateWindows | 1 | 1 | 0 | `API_ElementMemo.params` |
| ChangeLibraryPartOfElements | RecreateDoors | 1 | 1 | 0 | `API_ElementMemo.params` |
| CreateDrawings | ModifyWalls | 1 | 6 | 0 | `API_ElementMemo.pends` |
| CreateDrawings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | CreateWalls | 1 | 4 | 3 | `API_ElementMemo.pends` |
| CreateDrawings | CreateMeshes | 1 | 4 | 3 | `API_ElementMemo.pends` |
| ModifyTexts | CreateKeynoteLabels | 1 | 2 | 0 | `API_ElementMemo.textContent` |
| SetGDLParametersOfElements | SetZoneStampOfDefaults | 1 | 3 | 0 | `API_ElementMemo.params` |
| CreateLibraryPartFromElements | CreateZoneCategories | 1 | 1 | 0 | `API_LibPart.typeID` |
| Get3DDocumentSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ChangeWindow | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayout | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | SetViewRotation | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | CreateViewsInViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetViewSettings | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| Get3DDocumentSettings | CreateLayoutSubset | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ModifyCurtainWalls | ModifyCurtainWallFrames | 1 | 1 | 0 | `API_CWFrameType.objectType` |
| SetDetailsOfElements | CreateHotspots | 1 | 4 | 1 | `API_HotspotType.pen` |
| SetDetailsOfElements | CreateMorphs | 1 | 5 | 1 | `API_HatchOrientation.type` |
| SetDetailsOfElements | ModifyMorphs | 1 | 1 | 2 | `API_HatchOrientation.type` |
| SetGDLParametersOfElements | RecreateSkylights | 1 | 1 | 0 | `API_ElementMemo.params` |
| SetLayoutSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| AddFilesToEmbeddedLibrary | CreateZoneCategories | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateDrawings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SplitElements | ModifyWindows | 1 | 1 | 2 | `API_WindowType.objLoc` |
| SplitElements | ModifyDoors | 1 | 1 | 2 | `API_WindowType.objLoc` |
| CreateDrawings | ModifyRoofs | 1 | 6 | 0 | `API_ElementMemo.pends` |
| ModifyDetailMarkers | CreateObjects | 1 | 4 | 0 | `API_ObjectType.pen` |
| ModifyDetailMarkers | CreateLamps | 1 | 4 | 0 | `API_ObjectType.pen` |
| Set3DDocumentSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | CreateDrawings | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| DeleteAndReplaceAttributes | CreateObjects | 1 | 4 | 0 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | CreateLamps | 1 | 4 | 0 | `API_AddParType.value.real` |
| ModifyChangeMarkers | CreateObjects | 1 | 1 | 2 | `API_ObjectType.pos` |
| ModifyChangeMarkers | CreateLamps | 1 | 1 | 2 | `API_ObjectType.pos` |
| Set3DDocumentSettings | CreateLayoutSubset | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | GetSchedules | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetDetailsOfElements | ModifyOpenings | 1 | 1 | 2 | `API_OpeningType.extrusionGeometryData.parameters.anchorAltitude` |
| SetDetailsOfElements | RecreateRailings | 1 | 4 | 3 | `API_ElementMemo.parcs` |
| GetLayoutSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | GetView2DTransformations | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetMissingAttributes | CreateObjects | 1 | 2 | 0 | `API_AddParType.value.real` |
| GetMissingAttributes | CreateLamps | 1 | 2 | 0 | `API_AddParType.value.real` |
| SetGDLParametersOfElements | RecreateZones | 1 | 1 | 0 | `API_ElementMemo.params` |
| CreateKeynoteLabels | CreateTexts | 1 | 1 | 1 | `API_ElementMemo.textContent` |
| GetZoneStampOfDefaults | CreateWindows | 1 | 4 | 0 | `API_LibPart.typeID` |
| GetZoneStampOfDefaults | CreateDoors | 1 | 4 | 0 | `API_LibPart.typeID` |
| SetViewSettings | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| CreateWindows | RecreateSkylights | 1 | 3 | 2 | `API_ElementMemo.params` |
| CreateDoors | RecreateSkylights | 1 | 3 | 2 | `API_ElementMemo.params` |
| ReindexAttributes | CreateObjects | 1 | 3 | 0 | `API_AddParType.value.real` |
| ReindexAttributes | CreateLamps | 1 | 3 | 0 | `API_AddParType.value.real` |
| SetGDLParametersOfElements | RecreateWindows | 1 | 1 | 0 | `API_ElementMemo.params` |
| SetGDLParametersOfElements | RecreateDoors | 1 | 1 | 0 | `API_ElementMemo.params` |
| ChangeLibraryPartOfElements | CreateZoneCategories | 1 | 1 | 0 | `API_LibPart.typeID` |
| SetMarkerParametersOfElements | CreateObjects | 1 | 2 | 0 | `API_AddParType.value.real` |
| SetMarkerParametersOfElements | CreateLamps | 1 | 2 | 0 | `API_AddParType.value.real` |
| CreateLayoutSubset | SetViewSettings | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| RecreateRailings | ModifyWalls | 1 | 4 | 0 | `API_ElementMemo.parcs` |
| SetGDLParametersOfElements | CreateSkylights | 1 | 3 | 0 | `API_ElementMemo.params` |
| ScaleElements | CreateBeams | 1 | 2 | 2 | `API_BeamType.level` |
| ChangeDrawingLink | GetNavigatorItemTree | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| SetZoneStampOfDefaults | RecreateWindows | 1 | 2 | 0 | `API_ElementMemo.params` |
| SetZoneStampOfDefaults | RecreateDoors | 1 | 2 | 0 | `API_ElementMemo.params` |
| PublishPublisherSet | GetView2DTransformations | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateWindows | RecreateZones | 1 | 3 | 2 | `API_ElementMemo.params` |
| CreateDoors | RecreateZones | 1 | 3 | 2 | `API_ElementMemo.params` |
| CreateLayoutSubset | ChangeDrawingLink | 1 | 2 | 0 | `API_NavigatorSet.mapId` |
| GetUnusedAttributes | CreateObjects | 1 | 3 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | CreateLamps | 1 | 3 | 0 | `API_AddParType.value.real` |
| SplitElements | CreateWindows | 1 | 3 | 0 | `API_WindowType.objLoc` |
| SplitElements | CreateDoors | 1 | 3 | 0 | `API_WindowType.objLoc` |
| CreateLayout | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLibraryPartOfElements | RecreateSkylights | 1 | 1 | 0 | `API_ElementMemo.params` |
| ModifyLabels | CreateKeynoteLabels | 1 | 2 | 0 | `API_ElementMemo.textContent` |
| ReindexLayers | ReindexAttributes | 1 | 2 | 4 | `API_AttributeFolder.typeID` |
| SetLayoutSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateWindows | CreateLibraryParts | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateDoors | CreateLibraryParts | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateLayout | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateWindows | CreateZoneCategories | 1 | 3 | 0 | `API_LibPart.typeID` |
| CreateDoors | CreateZoneCategories | 1 | 3 | 0 | `API_LibPart.typeID` |
| GetLayoutSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetLayoutSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ModifyZones | SetZoneStampOfDefaults | 1 | 2 | 0 | `API_ZoneType.catInd` |
| ChangeLibraryPartOfElements | RecreateZones | 1 | 1 | 0 | `API_ElementMemo.params` |
| ModifyDetailMarkers | CreateLabels | 1 | 6 | 0 | `API_ObjectType.pen` |
| SetDetailsOfElements | CreateChangeMarkers | 1 | 5 | 0 | `API_ElementMemo.pends` |
| GetLayoutSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| DeleteAndReplaceAttributes | SetGDLParametersOfElements | 1 | 1 | 1 | `API_AddParType.value.real` |
| CreateWindows | CreateLibraryPartFromElements | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateDoors | CreateLibraryPartFromElements | 1 | 1 | 0 | `API_LibPart.typeID` |
| RecreateWindows | ModifyDoors | 1 | 1 | 0 | `API_WindowType.objLoc` |
| RecreateDoors | ModifyWindows | 1 | 1 | 0 | `API_WindowType.objLoc` |
| SetZoneStampOfDefaults | CreateObjects | 1 | 5 | 0 | `API_ElementMemo.params` |
| SetZoneStampOfDefaults | CreateLamps | 1 | 5 | 0 | `API_ElementMemo.params` |
| GetZoneStampOfDefaults | CreateSkylights | 1 | 5 | 0 | `API_LibPart.typeID` |
| CreateLibraryPartFromElements | CreateSkylights | 1 | 2 | 0 | `API_LibPart.typeID` |
| DeleteAndReplaceAttributes | ModifyObjects | 1 | 1 | 1 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | ModifyLamps | 1 | 1 | 1 | `API_AddParType.value.real` |
| ReindexAttributes | SetGDLParametersOfElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| AddFilesToEmbeddedLibrary | CreateLibraryPartFromElements | 1 | 2 | 0 | `API_LibPart.typeID` |
| CreateKeynoteLabels | CreateLabels | 1 | 2 | 1 | `API_ElementMemo.textContent` |
| GetMissingAttributes | ModifyObjects | 1 | 1 | 0 | `API_AddParType.value.real` |
| GetMissingAttributes | ModifyLamps | 1 | 1 | 0 | `API_AddParType.value.real` |
| CreateAttributeFolders | DuplicateAttributes | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| DeleteAttributeFolders | DuplicateAttributes | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| RenameAttributeFolders | DuplicateAttributes | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| ReindexAttributes | ModifyObjects | 1 | 2 | 0 | `API_AddParType.value.real` |
| ReindexAttributes | ModifyLamps | 1 | 2 | 0 | `API_AddParType.value.real` |
| ReindexAttributes | SetMarkerParametersOfElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| CreateLibraryParts | CreateObjects | 1 | 2 | 0 | `API_AddParType.value.real` |
| CreateLibraryParts | CreateLamps | 1 | 2 | 0 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | SetMarkerParametersOfElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| ModifyLabels | ModifyDetailMarkers | 1 | 3 | 0 | `API_ObjectType.pen` |
| GetUnusedAttributes | SetGDLParametersOfElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| CreateZoneCategories | CreateSkylights | 1 | 3 | 0 | `API_LibPart.typeID` |
| GetUnusedAttributes | SetMarkerParametersOfElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| SetZoneStampOfDefaults | RecreateSkylights | 1 | 2 | 0 | `API_ElementMemo.params` |
| CloneProjectMapItemToViewMap | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ReindexAttributes | CreateGridElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | ModifyObjects | 1 | 2 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | ModifyLamps | 1 | 2 | 0 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | CreateGridElements | 1 | 3 | 0 | `API_AddParType.value.real` |
| SetViewSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetGDLParametersOfElements | CreateLabels | 1 | 3 | 0 | `API_ElementMemo.params` |
| SetDetailsOfElements | CreateKeynoteLabels | 1 | 2 | 0 | `API_ElementMemo.textContent` |
| GetMissingAttributes | SetGDLParametersOfElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| GetMissingAttributes | CreateGridElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | CreateGridElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| ApplyFavoritesToElements | CreateStairs | 1 | 4 | 0 | `API_StairType.flightWidth` |
| CreateLibraryPartFromElements | CreateLabels | 1 | 2 | 0 | `API_LibPart.typeID` |
| GetAttributesByType | ReindexAttributes | 1 | 1 | 2 | `API_AttributeFolder.typeID` |
| CreateAttributeFolders | ReindexLayers | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| DeleteAttributeFolders | ReindexLayers | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| RenameAttributeFolders | ReindexLayers | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| DuplicateAttributes | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| ModifyObjects | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| ModifyLamps | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| SetZoneStampOfDefaults | RecreateZones | 1 | 2 | 0 | `API_ElementMemo.params` |
| Get3DDocumentSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLibraryPartOfElements | AddFilesToEmbeddedLibrary | 1 | 2 | 0 | `API_LibPart.typeID` |
| GetPublisherSets | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetMissingAttributes | SetMarkerParametersOfElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| GetPublisherSets | SetViewSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | SetViewSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Get3DDocumentSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ReindexLayers | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| ReindexAttributes | DuplicateAttributes | 1 | 4 | 0 | `API_AttributeFolder.typeID` |
| Get3DDocumentSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateZoneCategories | CreateLabels | 1 | 2 | 2 | `API_LibPart.typeID` |
| CreateDrawings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetZoneStampOfDefaults | CreateLabels | 1 | 6 | 0 | `API_LibPart.typeID` |
| Set3DDocumentSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| RecreateStairs | ApplyFavoritesToElements | 1 | 4 | 0 | `API_StairType.flightWidth` |
| CreateLibraryParts | CreateSkylights | 1 | 2 | 0 | `API_LibPart.typeID` |
| ModifyStairs | ApplyFavoritesToElements | 1 | 1 | 0 | `API_StairType.flightWidth` |
| MoveAttributesAndFolders | ReindexAttributes | 1 | 2 | 0 | `API_AttributeFolder.typeID` |
| SetDetailsOfElements | ApplyFavoritesToElements | 1 | 4 | 0 | `API_WallType.height` |
| SetDetailsOfElements | SetZoneStampOfDefaults | 1 | 4 | 0 | `API_ZoneType.catInd` |
| CreateWindows | AddFilesToEmbeddedLibrary | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateDoors | AddFilesToEmbeddedLibrary | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateLibraryParts | CreateLabels | 1 | 2 | 0 | `API_LibPart.typeID` |
| ReindexAttributes | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| AddFilesToEmbeddedLibrary | CreateSkylights | 1 | 1 | 0 | `API_LibPart.typeID` |
| GetMissingAttributes | CreateLibraryParts | 1 | 1 | 0 | `API_AddParType.value.real` |
| SolveStairBaseline | ApplyFavoritesToElements | 1 | 2 | 0 | `API_StairType.flightWidth` |
| AddFilesToEmbeddedLibrary | CreateLabels | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateAttributeFolders | ReindexAttributes | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| DeleteAttributeFolders | ReindexAttributes | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| RenameAttributeFolders | ReindexAttributes | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| ReindexAttributes | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |

## 2. Create / Modify / Set… of one thing with separate code (39 pairs)

The same thing written by two functions that have nothing in common: no shared `Apply…` function. All pairs.

| Command A | Command B | Settings (separate code) | All fields (separate code) | Fields (shared code) | Fields (first 4; full list in pairs_all.csv) |
|---|---|---|---|---|---|
| ModifyPictures | CreatePictures | 11 | 11 | 6 | `API_PictureType.destBox.xMin`, `API_PictureType.destBox.yMin`, `API_PictureType.destBox.xMax`, `API_PictureType.destBox.yMax` … +7 |
| ModifyColumns | CreateColumns | 11 | 13 | 19 | `API_AssemblySegmentData.circleBased`, `API_AssemblySegmentData.modelElemStructureType`, `API_ColumnType.bottomOffset`, `API_ColumnType.height` … +7 |
| ModifyStairs | RecreateStairs | 10 | 11 | 108 | `API_StairRulesData.treadDepthMinValue`, `API_StairRulesData.treadDepthMaxValue`, `API_StairRulesData.treadDepthMinApplied`, `API_StairRulesData.treadDepthMaxApplied` … +6 |
| ModifyStairs | CreateStairs | 10 | 11 | 109 | `API_StairRulesData.treadDepthMinValue`, `API_StairRulesData.treadDepthMaxValue`, `API_StairRulesData.treadDepthMinApplied`, `API_StairRulesData.treadDepthMaxApplied` … +6 |
| ModifyBeams | CreateBeams | 9 | 11 | 39 | `API_BeamType.level`, `API_BeamType.offset`, `API_BeamType.slantAngle`, `API_BeamType.isSlanted` … +5 |
| ModifyShells | CreateShells | 9 | 10 | 23 | `API_ShellContourData.id`, `API_ElementMemo.shellContours`, `API_ShellType.hasContour`, `API_ShellType.numHoles` … +5 |
| ModifySlabs | CreateSlabs | 8 | 11 | 33 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeTrims` … +4 |
| RecreateCurtainWalls | ModifyCurtainWalls | 6 | 8 | 13 | `API_CurtainWallType.planeOffset`, `API_CurtainWallType.storyRelLevel`, `API_CurtainWallType.height`, `API_CurtainWallType.flipped` … +2 |
| ModifyCurtainWalls | CreateCurtainWalls | 6 | 10 | 13 | `API_CurtainWallType.planeOffset`, `API_CurtainWallType.storyRelLevel`, `API_CurtainWallType.flipped`, `API_CurtainWallType.offset` … +2 |
| ModifyMeshes | CreateMeshes | 6 | 7 | 51 | `API_MeshType.skirt`, `API_MeshType.smoothRidges`, `API_MeshType.showLines`, `API_MeshType.contPen` … +2 |
| ModifyPolylines | CreatePolylines | 5 | 6 | 32 | `API_ElementMemo.pends`, `API_ElementMemo.parcs`, `API_Polygon.nCoords`, `API_Polygon.nSubPolys` … +1 |
| CreateRoofs | ModifyRoofs | 5 | 7 | 28 | `API_RoofType.u.polyRoof.fitSkylightToCurve`, `API_RoofType.u.planeRoof.angle`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` … +1 |
| CreateSections | ModifySections | 4 | 6 | 2 | `API_ElevationType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr`, `API_CutPlaneType.segment.cutPlIdStr` |
| GetBuildingMaterials | CreateBuildingMaterials | 3 | 5 | 0 | `API_Attribute.buildingMaterial.id`, `API_Attribute.buildingMaterial.manufacturer`, `API_Attribute.buildingMaterial.description` |
| ModifyLevelDimensions | CreateLevelDimensions | 3 | 3 | 49 | `API_LevelDimensionType.staticLevel`, `API_LevelDimensionType.level`, `API_LevelDimensionType.parentType` |
| RecreateSkylights | CreateSkylights | 3 | 8 | 2 | `API_SkylightType.vertexID`, `API_SkylightType.elevationAngle`, `API_ElementMemo.params` |
| CreateMorphs | ModifyMorphs | 3 | 3 | 44 | `API_MorphType.bodyType`, `API_MorphType.edgeType`, `API_MorphType.buildingMaterial` |
| SetUserDataOfAttributes | DeleteUserDataOfAttributes | 2 | 2 | 2 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| ModifyZones | RecreateZones | 2 | 3 | 2 | `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| ModifyTexts | CreateTexts | 2 | 3 | 42 | `API_TextType.loc.x`, `API_TextType.loc.y` |
| ModifyLabels | CreateLabels | 2 | 2 | 95 | `API_LabelType.u.text.angle`, `API_LabelType.u.text.anchor` |
| GetGDLParametersOfElements | SetGDLParametersOfElements | 2 | 2 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.typeID` |
| RecreateRailings | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateWindows | RecreateWindows | 2 | 3 | 7 | `API_WindowType.objLoc`, `API_ElementMemo.params` |
| CreateDoors | RecreateDoors | 2 | 3 | 7 | `API_WindowType.objLoc`, `API_ElementMemo.params` |
| DeleteStory | ModifyStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreatePropertyDefinitions | UpdatePropertyDefinitions | 2 | 2 | 7 | `API_SingleEnumerationVariant.displayVariant.type`, `API_SingleEnumerationVariant.keyVariant.type` |
| CreateCameras | ModifyCameras | 1 | 1 | 7 | `API_CameraType.perspCam.persp.isTwoPointPersp` |
| GetPens | SetPens | 1 | 1 | 0 | `API_Pen.index` |
| GetLayoutSettings | SetLayoutSettings | 1 | 1 | 4 | `API_LayoutInfo.customData` |
| RecreateRailings | ModifyRailings | 1 | 2 | 0 | `API_RailingType.bottomOffset` |
| RecreateWindows | ModifyWindows | 1 | 1 | 0 | `API_WindowType.objLoc` |
| RecreateDoors | ModifyDoors | 1 | 1 | 0 | `API_WindowType.objLoc` |
| RecreateSkylights | ModifySkylights | 1 | 1 | 0 | `API_SkylightType.elevationAngle` |
| CreateOpenings | ModifyOpenings | 1 | 3 | 0 | `API_OpeningExtrusionParameters.anchorAltitude` |
| CreateDetailMarkers | ModifyDetailMarkers | 1 | 3 | 9 | `API_DetailType.constructionElementsOnly` |
| CreateHotlinkNodes | ChangeHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.sourceLocation` |
| CreateHotlinkInstances | ChangeHotlinkInstances | 1 | 2 | 3 | `API_HotlinkType.floorDifference` |
| CreateChangeMarkers | ModifyChangeMarkers | 1 | 3 | 6 | `API_ChangeMarkerType.pos` |

## 3. Twins: same settings through shared code (61 pairs)

Different commands, at least half of their fields in common, written by a function both use. Not duplicates; candidates for one component.

| Command A | Command B | Shared fields | Written via shared code | Jaccard |
|---|---|---|---|---|
| SolveStairBaseline | RecreateStairs | 208 | 146 | 0.78 |
| SolveStairBaseline | CreateStairs | 208 | 146 | 0.67 |
| CreateAssociativeDimensions | CreateAssociativeDimensionsOnSection | 140 | 94 | 0.81 |
| CreateAssociativeDimensionsOnSection | ModifyAssociativeDimensions | 104 | 77 | 0.54 |
| CreateWallThicknessDimensions | ModifyAssociativeDimensions | 104 | 77 | 0.60 |
| CreateSections | SetInteriorElevationsDetails | 133 | 61 | 0.64 |
| CreateElevations | SetInteriorElevationsDetails | 133 | 61 | 0.68 |
| SetSectionsAndElevationsDetails | SetInteriorElevationsDetails | 130 | 61 | 0.83 |
| CreateObjects | CreateLamps | 148 | 57 | 1.00 |
| CreateWindows | CreateDoors | 110 | 50 | 1.00 |
| ModifyObjects | ModifyLamps | 78 | 43 | 1.00 |
| ModifyWindows | ModifyDoors | 72 | 35 | 1.00 |
| CreateLineElements | CreateArcs | 108 | 24 | 0.85 |
| CreateLineElements | CreateSplines | 108 | 24 | 0.88 |
| CreateArcs | CreateSplines | 108 | 24 | 0.87 |
| CreatePolylines | CreateLineElements | 106 | 22 | 0.73 |
| CreatePolylines | CreateArcs | 106 | 22 | 0.72 |
| CreateDrawings | ChangeDrawingLink | 52 | 21 | 0.85 |
| ModifyAngleDimensions | ModifyRadialDimensions | 34 | 21 | 0.52 |
| CreateLineElements | CreateCircles | 99 | 20 | 0.80 |
| CreateCircles | CreateSplines | 99 | 20 | 0.82 |
| CreateDetailMarkers | CreateWorksheetMarkers | 61 | 18 | 1.00 |
| CreatePolylines | CreateCircles | 97 | 18 | 0.67 |
| RecreateWindows | RecreateDoors | 57 | 15 | 1.00 |
| ReindexAttributes | DeleteAndReplaceAttributes | 264 | 8 | 0.98 |
| SetPropertyValuesOfAttributes | SetBuiltInPropertyValuesOfAttributes | 11 | 7 | 0.85 |
| SetPropertyValuesOfAttributes | SetPropertyValueOfAttributes | 10 | 7 | 0.77 |
| SetBuiltInPropertyValuesOfAttributes | SetPropertyValueOfAttributes | 10 | 7 | 0.67 |
| ReindexAttributes | GetUnusedAttributes | 263 | 6 | 0.94 |
| DeleteAndReplaceAttributes | GetUnusedAttributes | 263 | 6 | 0.93 |
| CreateLayoutSubset | ChangeLayoutSubsetSettings | 15 | 6 | 1.00 |
| SetAnalyticalReleases | GetLCSOfAnalyticalMembers | 11 | 5 | 0.61 |
| SetAnalyticalReleases | GetAnalyticalMemberPartGeometries | 11 | 5 | 0.52 |
| SetAnalyticalReleases | CreateAnalyticalSupports | 11 | 5 | 0.55 |
| GetLCSOfAnalyticalMembers | GetAnalyticalMemberPartGeometries | 11 | 5 | 0.55 |
| GetLCSOfAnalyticalMembers | CreateAnalyticalSupports | 11 | 5 | 0.58 |
| GetAnalyticalMemberPartGeometries | CreateAnalyticalSupports | 11 | 5 | 0.50 |
| SetPropertyValuesOfElementDefaults | SetPropertyValuesOfAttributes | 7 | 5 | 0.58 |
| SetPropertyValuesOfElementDefaults | SetBuiltInPropertyValuesOfAttributes | 7 | 5 | 0.50 |
| SetPropertyValuesOfElementDefaults | SetPropertyValueOfAttributes | 8 | 5 | 0.67 |
| SetPropertyValuesOfElementDefaults | ModifyPropertyValueOfElements | 8 | 5 | 0.62 |
| SetPropertyValuesOfElementDefaults | CheckPropertyValues | 8 | 5 | 0.80 |
| SetPropertyValuesOfAttributes | CheckPropertyValues | 7 | 5 | 0.50 |
| SetPropertyValueOfAttributes | ModifyPropertyValueOfElements | 9 | 5 | 0.56 |
| SetPropertyValueOfAttributes | CheckPropertyValues | 9 | 5 | 0.69 |
| ModifyPropertyValueOfElements | CheckPropertyValues | 9 | 5 | 0.64 |
| GetGraphicOverrideRules | GetGraphicOverrideRulesByName | 39 | 4 | 0.83 |
| GetGraphicOverrideRulesByName | CreateGraphicOverrideRules | 34 | 4 | 0.61 |
| GetGraphicOverrideRulesByName | ModifyGraphicOverrideRules | 33 | 4 | 0.59 |
| GetView2DTransformations | SetViewRotation | 14 | 4 | 0.67 |
| ReindexAttributes | GetMissingAttributes | 250 | 2 | 0.79 |
| DeleteAndReplaceAttributes | GetMissingAttributes | 251 | 2 | 0.79 |
| GetUnusedAttributes | GetMissingAttributes | 265 | 2 | 0.84 |
| ShowIFCExportSettings | MoveNavigatorItem | 4 | 2 | 0.57 |
| ShowIFCExportSettings | ReorderNavigatorItems | 4 | 2 | 0.57 |
| CreateRailingsFromPolyline | CreateRailings | 8 | 2 | 1.00 |
| GetDatabaseIdFromNavigatorItemId | MoveNavigatorItem | 4 | 2 | 0.50 |
| GetDatabaseIdFromNavigatorItemId | ReorderNavigatorItems | 4 | 2 | 0.50 |
| MoveNavigatorItem | DeleteNavigatorItems | 5 | 2 | 0.50 |
| MoveNavigatorItem | ReorderNavigatorItems | 5 | 2 | 1.00 |
| GetAllProperties | SearchProperties | 34 | 2 | 0.94 |

## 4. The generic field commands against the typed commands (100 pairs)

`SetElementFields` / `GetElementFields` reach any field of any element. Pairs where one of them and a typed command write the same setting in separate code.

| Command A | Command B | Settings (separate code) | All fields (separate code) | Fields (shared code) | Fields (first 4; full list in pairs_all.csv) |
|---|---|---|---|---|---|
| SetDetailsOfElements | SetElementFields | 115 | 115 | 2 | `API_WallType.height`, `API_WallType.offset`, `API_WallType.thickness`, `API_WallType.thickness1` … +111 |
| SetElementFields | ModifyRailings | 103 | 103 | 2 | `API_RailingType.defNode.visible`, `API_RailingType.defNode.unifyPatterns`, `API_RailingType.defNode.isStatic`, `API_RailingType.defNode.defPost.verticalPosition.bottomRailIndex` … +99 |
| SetElementFields | CreateLabels | 71 | 74 | 0 | `API_ObjectType.pen`, `API_ObjectType.sectFillPen`, `API_ObjectType.sectBGPen`, `API_ObjectType.sectContPen` … +67 |
| ModifyLabels | SetElementFields | 70 | 70 | 2 | `API_LabelType.u.text.width`, `API_LabelType.u.text.height`, `API_LabelType.u.text.nonBreaking`, `API_LabelType.u.text.useEolPos` … +66 |
| SetElementFields | CreateSections | 60 | 62 | 0 | `API_CutPlaneType.cutPlShow`, `API_CutPlaneType.storyToShowOn`, `API_CutPlaneType.segment.linePen`, `API_CutPlaneType.segment.textPen` … +56 |
| SetElementFields | CreateElevations | 60 | 62 | 0 | `API_CutPlaneType.cutPlShow`, `API_CutPlaneType.storyToShowOn`, `API_CutPlaneType.segment.linePen`, `API_CutPlaneType.segment.textPen` … +56 |
| SetElementFields | SetSectionsAndElevationsDetails | 56 | 56 | 2 | `API_CutPlaneType.cutPlShow`, `API_CutPlaneType.storyToShowOn`, `API_CutPlaneType.segment.linePen`, `API_CutPlaneType.segment.textPen` … +52 |
| SetElementFields | SetInteriorElevationsDetails | 56 | 57 | 0 | `API_CutPlaneType.segment.linePen`, `API_CutPlaneType.segment.textPen`, `API_CutPlaneType.segment.ltypeInd`, `API_CutPlaneType.segment.sectPen` … +52 |
| SetElementFields | ModifyWalls | 48 | 48 | 2 | `API_WallType.contPen`, `API_WallType.contPen3D`, `API_WallType.contLtype`, `API_WallType.belowViewLineType` … +44 |
| SetElementFields | CreateWalls | 48 | 50 | 0 | `API_WallType.contPen`, `API_WallType.contPen3D`, `API_WallType.contLtype`, `API_WallType.belowViewLineType` … +44 |
| SetElementFields | ModifyStairs | 46 | 46 | 2 | `API_StairType.totalHeight`, `API_StairType.topOffset`, `API_StairType.relativeTopStory`, `API_StairType.flightWidth` … +42 |
| SetElementFields | ModifyBeams | 42 | 42 | 2 | `API_BeamType.aboveViewLinePen`, `API_BeamType.aboveViewLineType`, `API_BeamType.refLtype`, `API_BeamType.refPen` … +38 |
| SetElementFields | ModifyColumns | 41 | 41 | 2 | `API_ColumnType.corePen`, `API_ColumnType.cutFillPen`, `API_ColumnType.cutFillBackgroundPen`, `API_ColumnType.belowViewLinePen` … +37 |
| SetElementFields | CreateStairs | 41 | 43 | 0 | `API_StairType.totalHeight`, `API_StairType.topOffset`, `API_StairType.relativeTopStory`, `API_StairType.flightWidth` … +37 |
| SetElementFields | RecreateStairs | 40 | 42 | 0 | `API_StairType.totalHeight`, `API_StairType.topOffset`, `API_StairType.relativeTopStory`, `API_StairType.flightWidth` … +36 |
| SetElementFields | SolveStairBaseline | 39 | 40 | 0 | `API_StairType.totalHeight`, `API_StairType.topOffset`, `API_StairType.relativeTopStory`, `API_StairType.flightWidth` … +35 |
| SetElementFields | CreateAssociativeDimensions | 38 | 40 | 0 | `API_DimensionType.linPen`, `API_DimensionType.textPos`, `API_DimensionType.textWay`, `API_DimensionType.dimAppear` … +34 |
| SetElementFields | CreateAssociativeDimensionsOnSection | 38 | 40 | 0 | `API_DimensionType.linPen`, `API_DimensionType.textPos`, `API_DimensionType.textWay`, `API_DimensionType.dimAppear` … +34 |
| SetElementFields | CreateWallThicknessDimensions | 38 | 40 | 0 | `API_DimensionType.linPen`, `API_DimensionType.textPos`, `API_DimensionType.textWay`, `API_DimensionType.dimAppear` … +34 |
| SetElementFields | ModifyAssociativeDimensions | 34 | 34 | 2 | `API_DimensionType.linPen`, `API_DimensionType.dimAppear`, `API_DimensionType.detailedHoleDim`, `API_DimensionType.nominalHoleDim` … +30 |
| SetElementFields | ModifyMeshes | 34 | 34 | 2 | `API_MeshType.contPen`, `API_MeshType.levelPen`, `API_MeshType.ltypeInd`, `API_MeshType.buildingMaterial` … +30 |
| SetElementFields | CreateMeshes | 32 | 34 | 0 | `API_MeshType.contPen`, `API_MeshType.levelPen`, `API_MeshType.ltypeInd`, `API_MeshType.buildingMaterial` … +28 |
| ModifyZones | SetElementFields | 30 | 31 | 0 | `API_ZoneType.roomTopOffset`, `API_ZoneType.roomName`, `API_ZoneType.roomNoStr`, `API_ZoneType.catInd` … +26 |
| SetElementFields | ModifyCurtainWalls | 30 | 30 | 2 | `API_CurtainWallType.zoneRel`, `API_CurtainWallType.pen`, `API_CurtainWallType.nominalWidth`, `API_CurtainWallType.flipped` … +26 |
| ModifyObjects | SetElementFields | 27 | 27 | 2 | `API_ObjectType.visibility.showOnHome`, `API_ObjectType.visibility.showAllAbove`, `API_ObjectType.visibility.showAllBelow`, `API_ObjectType.pos.x` … +23 |
| ModifyLamps | SetElementFields | 27 | 27 | 2 | `API_ObjectType.visibility.showOnHome`, `API_ObjectType.visibility.showAllAbove`, `API_ObjectType.visibility.showAllBelow`, `API_ObjectType.pos.x` … +23 |
| SetElementFields | CreateObjects | 27 | 30 | 0 | `API_ObjectType.pen`, `API_ObjectType.ltypeInd`, `API_ObjectType.mat`, `API_ObjectType.sectFill` … +23 |
| SetElementFields | CreateLamps | 27 | 30 | 0 | `API_ObjectType.pen`, `API_ObjectType.ltypeInd`, `API_ObjectType.mat`, `API_ObjectType.sectFill` … +23 |
| SetElementFields | ModifySlabs | 26 | 26 | 2 | `API_SlabType.pen`, `API_SlabType.ltypeInd`, `API_SlabType.modelElemStructureType`, `API_SlabType.buildingMaterial` … +22 |
| SetElementFields | CreateMorphs | 25 | 27 | 0 | `API_MorphType.isAutoOnStoryVisibility`, `API_MorphType.displayOption`, `API_MorphType.viewDepthLimitation`, `API_MorphType.buildingMaterial` … +21 |
| SetElementFields | ModifyMorphs | 25 | 25 | 2 | `API_MorphType.isAutoOnStoryVisibility`, `API_MorphType.displayOption`, `API_MorphType.viewDepthLimitation`, `API_MorphType.buildingMaterial` … +21 |
| SetElementFields | CreateSlabs | 25 | 27 | 0 | `API_SlabType.pen`, `API_SlabType.ltypeInd`, `API_SlabType.modelElemStructureType`, `API_SlabType.buildingMaterial` … +21 |
| ModifyLevelDimensions | SetElementFields | 24 | 24 | 2 | `API_LevelDimensionType.pen`, `API_LevelDimensionType.note1.noteSize`, `API_LevelDimensionType.note2.noteSize`, `API_LevelDimensionType.note1.notePen` … +20 |
| SetElementFields | CreateRadialDimensions | 24 | 26 | 0 | `API_RadialDimensionType.linPen`, `API_RadialDimensionType.textPos`, `API_RadialDimensionType.textWay`, `API_RadialDimensionType.showOrigo` … +20 |
| SetElementFields | CreateBeams | 24 | 26 | 0 | `API_BeamType.cutFillPen`, `API_BeamType.cutFillBackgroundPen`, `API_BeamType.holeType`, `API_BeamType.holeContureOn` … +20 |
| SetElementFields | CreateLevelDimensions | 23 | 25 | 0 | `API_LevelDimensionType.pen`, `API_LevelDimensionType.dimForm`, `API_LevelDimensionType.needPlus`, `API_LevelDimensionType.staticLevel` … +19 |
| SetElementFields | CreateColumns | 21 | 23 | 0 | `API_ColumnType.cutFillPen`, `API_ColumnType.cutFillBackgroundPen`, `API_ColumnType.zoneRel`, `API_ColumnType.coreAnchor` … +17 |
| SetElementFields | ApplyFavoritesToElements | 19 | 19 | 0 | `API_WallType.referenceLineLocation`, `API_WallType.height`, `API_WallType.topOffset`, `API_WallType.relativeTopStory` … +15 |
| SetElementFields | CreatePolylines | 19 | 21 | 0 | `API_LineType.determination`, `API_PolyLineType.linePen.penIndex`, `API_PolyLineType.linePen.colorOverridePenIndex`, `API_PolyLineType.ltypeInd` … +15 |
| SetElementFields | CreateWindows | 18 | 21 | 0 | `API_WindowType.openingBase.ltypeInd`, `API_WindowType.openingBase.mat`, `API_WindowType.openingBase.sectFill`, `API_WindowType.openingBase.cutLineType` … +14 |
| SetElementFields | CreateDoors | 18 | 21 | 0 | `API_WindowType.openingBase.ltypeInd`, `API_WindowType.openingBase.mat`, `API_WindowType.openingBase.sectFill`, `API_WindowType.openingBase.cutLineType` … +14 |
| SetElementFields | ModifyWindows | 18 | 18 | 2 | `API_WindowType.openingBase.ltypeInd`, `API_WindowType.openingBase.mat`, `API_WindowType.openingBase.sectFill`, `API_WindowType.openingBase.cutLineType` … +14 |
| SetElementFields | ModifyDoors | 18 | 18 | 2 | `API_WindowType.openingBase.ltypeInd`, `API_WindowType.openingBase.mat`, `API_WindowType.openingBase.sectFill`, `API_WindowType.openingBase.cutLineType` … +14 |
| ModifyHatches | SetElementFields | 17 | 17 | 2 | `API_HatchType.contPen.penIndex`, `API_HatchType.contPen.colorOverridePenIndex`, `API_HatchType.fillPen.penIndex`, `API_HatchType.fillPen.colorOverridePenIndex` … +13 |
| SetElementFields | RecreateAngleDimensions | 17 | 19 | 0 | `API_AngleDimensionType.linPen`, `API_AngleDimensionType.smallArc`, `API_AngleDimensionType.onlyDimensionText`, `API_AngleDimensionType.textPos` … +13 |
| SetElementFields | CreateHatches | 17 | 19 | 0 | `API_HatchType.contPen.penIndex`, `API_HatchType.contPen.colorOverridePenIndex`, `API_HatchType.hatchType`, `API_HatchType.hatchFlags` … +13 |
| ModifyPolylines | SetElementFields | 16 | 16 | 2 | `API_PolyLineType.linePen.penIndex`, `API_PolyLineType.linePen.colorOverridePenIndex`, `API_PolyLineType.penWeight`, `API_PolyLineType.ltypeInd` … +12 |
| ModifyTexts | SetElementFields | 16 | 16 | 2 | `API_TextType.width`, `API_TextType.height`, `API_TextType.nonBreaking`, `API_TextType.useEolPos` … +12 |
| SetElementFields | ModifyShells | 16 | 16 | 2 | `API_ShellType.shellBase.modelElemStructureType`, `API_ShellType.shellBase.buildingMaterial`, `API_ShellType.shellBase.composite`, `API_ShellType.shellBase.topMat` … +12 |
| SetElementFields | CreateTexts | 16 | 18 | 0 | `API_TextType.faceBits`, `API_TextType.font`, `API_TextType.anchor`, `API_TextType.just` … +12 |
| SetElementFields | ModifyRadialDimensions | 15 | 15 | 2 | `API_RadialDimensionType.linPen`, `API_RadialDimensionType.textPos`, `API_RadialDimensionType.textWay`, `API_RadialDimensionType.showOrigo` … +11 |
| SetElementFields | ModifyRoofs | 15 | 15 | 2 | `API_RoofType.shellBase.modelElemStructureType`, `API_RoofType.shellBase.buildingMaterial`, `API_RoofType.shellBase.composite`, `API_RoofType.shellBase.topMat` … +11 |
| ModifyCameras | SetElementFields | 13 | 13 | 0 | `API_CameraType.perspCam.persp.pos.x`, `API_CameraType.perspCam.persp.pos.y`, `API_CameraType.perspCam.persp.cameraZ`, `API_CameraType.perspCam.persp.target.x` … +9 |
| SetElementFields | CreatePictures | 13 | 15 | 0 | `API_PictureType.mirrored`, `API_PictureType.usePixelSize`, `API_PictureType.pixelSizeX`, `API_PictureType.pixelSizeY` … +9 |
| ModifyAngleDimensions | SetElementFields | 12 | 12 | 2 | `API_AngleDimensionType.linPen`, `API_AngleDimensionType.note.noteSize`, `API_AngleDimensionType.note.notePen`, `API_AngleDimensionType.witnessVal` … +8 |
| SetElementFields | CreateAngleDimensions | 12 | 14 | 0 | `API_AngleDimensionType.linPen`, `API_AngleDimensionType.smallArc`, `API_AngleDimensionType.onlyDimensionText`, `API_AngleDimensionType.textPos` … +8 |
| SetElementFields | CreateRoofs | 11 | 13 | 0 | `API_RoofType.shellBase.modelElemStructureType`, `API_RoofType.shellBase.buildingMaterial`, `API_RoofType.shellBase.composite`, `API_RoofType.shellBase.level` … +7 |
| SetElementFields | CreateSkylights | 11 | 14 | 0 | `API_SkylightType.openingBase.ltypeInd`, `API_SkylightType.openingBase.mat`, `API_SkylightType.openingBase.sectFill`, `API_SkylightType.openingBase.cutLineType` … +7 |
| ModifyPictures | SetElementFields | 10 | 10 | 0 | `API_PictureType.destBox.xMin`, `API_PictureType.destBox.yMin`, `API_PictureType.destBox.xMax`, `API_PictureType.destBox.yMax` … +6 |
| SetElementFields | ModifySkylights | 10 | 10 | 2 | `API_SkylightType.openingBase.ltypeInd`, `API_SkylightType.openingBase.mat`, `API_SkylightType.openingBase.sectFill`, `API_SkylightType.openingBase.cutLineType` … +6 |
| SetElementFields | RenameNavigatorItem | 10 | 10 | 0 | `API_CutPlaneType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlIdStr`, `API_ElevationType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr` … +6 |
| SetElementFields | ModifyDetailMarkers | 8 | 10 | 0 | `API_ObjectType.pen`, `API_DetailType.pen`, `API_DetailType.ltypeInd`, `API_DetailType.angle` … +4 |
| CreateDrawings | SetElementFields | 7 | 9 | 0 | `API_DrawingType.anchorPoint`, `API_DrawingType.useOwnOrigoAsAnchor`, `API_DrawingType.nameType`, `API_DrawingType.ratio` … +3 |
| SetElementFields | ChangeLibraryPartOfElements | 7 | 11 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_ObjectType.xRatio`, `API_ObjectType.yRatio` … +3 |
| SetElementFields | ModifyCurtainWallPanels | 7 | 9 | 0 | `API_CWPanelType.pen`, `API_CWPanelType.buildingMaterial`, `API_CWPanelType.cutLineType`, `API_CWPanelType.cutLinePen` … +3 |
| CreateCameraSets | SetElementFields | 6 | 6 | 0 | `API_CamSetType.perspPars.openedPath`, `API_CamSetType.perspPars.bezierPath`, `API_CamSetType.perspPars.smoothTarget`, `API_CamSetType.perspPars.pen` … +2 |
| ChangeDrawingLink | SetElementFields | 6 | 8 | 0 | `API_DrawingType.nameType`, `API_DrawingType.anchorPoint`, `API_DrawingType.ratio`, `API_DrawingType.isCutWithFrame` … +2 |
| GetDetailsOfElements | SetElementFields | 6 | 8 | 0 | `API_LevelDimensionType.note1.contentUStr`, `API_LevelDimensionType.note2.contentUStr`, `API_RadialDimensionType.prefixUStr`, `API_TextType.contourOffset` … +2 |
| SetElementFields | SetGDLParametersOfElements | 6 | 6 | 2 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_ObjectType.xRatio`, `API_ObjectType.yRatio` … +2 |
| SetElementFields | RecreateCurtainWalls | 6 | 6 | 0 | `API_CurtainWallType.flipped`, `API_CurtainWallType.offset`, `API_CurtainWallType.storyRelLevel`, `API_CurtainWallType.angle` … +2 |
| SetElementFields | ModifyCurtainWallFrames | 6 | 6 | 0 | `API_CWFrameType.a1`, `API_CWFrameType.a2`, `API_CWFrameType.b1`, `API_CWFrameType.b2` … +2 |
| SetElementFields | ChangeHotlinkInstances | 6 | 8 | 0 | `API_HotlinkType.floorDifference`, `API_HotlinkType.suspendFixAngle`, `API_HotlinkType.skipNested`, `API_HotlinkType.ignoreTopFloorLinks` … +2 |
| SetElementFields | CreateChangeMarkers | 6 | 8 | 0 | `API_ChangeMarkerType.linkType`, `API_ChangeMarkerType.markerComponent`, `API_ChangeMarkerType.changeId`, `API_ChangeMarkerType.changeName` … +2 |
| SetElementFields | ModifyChangeMarkers | 6 | 6 | 2 | `API_ChangeMarkerType.linkType`, `API_ChangeMarkerType.markerComponent`, `API_ChangeMarkerType.changeId`, `API_ChangeMarkerType.changeName` … +2 |
| SetElementFields | CreateArcs | 6 | 8 | 0 | `API_LineType.determination`, `API_PolyLineType.determination`, `API_ArcType.determination`, `API_ArcType.angle` … +2 |
| SetElementFields | CreateCircles | 6 | 8 | 0 | `API_LineType.determination`, `API_PolyLineType.determination`, `API_ArcType.determination`, `API_ArcType.angle` … +2 |
| SetElementFields | CreateCurtainWalls | 6 | 8 | 0 | `API_CurtainWallType.flipped`, `API_CurtainWallType.offset`, `API_CurtainWallType.storyRelLevel`, `API_CurtainWallType.angle` … +2 |
| SetElementFields | CreateShells | 6 | 8 | 0 | `API_ShellType.shellBase.compositionPriority`, `API_ShellType.hasContour`, `API_ShellType.numHoles`, `API_ShellType.defEdgeType` … +2 |
| SplitElements | SetElementFields | 5 | 5 | 2 | `API_WindowType.objLoc`, `API_WallType.thickness`, `API_WallType.thickness1`, `API_LineType.startArrowData.arrowVisibility` … +1 |
| SetElementFields | ModifyCurtainWallClasses | 5 | 6 | 0 | `API_CWFrameType.a1`, `API_CWFrameType.a2`, `API_CWFrameType.b1`, `API_CWFrameType.b2` … +1 |
| SetElementFields | CreateSplines | 5 | 7 | 0 | `API_LineType.determination`, `API_PolyLineType.determination`, `API_ArcType.determination`, `API_SplineType.determination` … +1 |
| SetElementFields | RecreateSkylights | 4 | 4 | 0 | `API_SkylightType.openingBase.lookId`, `API_SkylightType.vertexID`, `API_SkylightType.anchorLevel`, `API_SkylightType.elevationAngle` |
| SetElementFields | ModifySections | 4 | 6 | 0 | `API_CutPlaneType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlIdStr`, `API_ElevationType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr` |
| SetElementFields | CreateKeynoteLabels | 4 | 5 | 0 | `API_LabelType.midC.x`, `API_LabelType.midC.y`, `API_LabelType.endC.x`, `API_LabelType.endC.y` |
| SetElementFields | CreateLineElements | 4 | 6 | 0 | `API_LineType.determination`, `API_PolyLineType.determination`, `API_ArcType.determination`, `API_SplineType.determination` |
| CreateCameras | SetElementFields | 3 | 3 | 0 | `API_CameraType.perspCam.persp.isTwoPointPersp`, `API_CameraType.perspCam.pen`, `API_CameraType.perspCam.waitFrames` |
| SetElementFields | CreateGridElements | 3 | 5 | 0 | `API_ObjectType.angle`, `API_ObjectType.xRatio`, `API_ObjectType.yRatio` |
| ModifyCameraSets | SetElementFields | 2 | 2 | 0 | `API_CamSetType.name`, `API_CamSetType.active` |
| SetElementFields | SetZoneStampOfDefaults | 2 | 4 | 0 | `API_ZoneType.catInd`, `API_ZoneType.libInd` |
| SetElementFields | RecreateWindows | 2 | 2 | 0 | `API_WindowType.openingBase.lookId`, `API_WindowType.objLoc` |
| SetElementFields | RecreateDoors | 2 | 2 | 0 | `API_WindowType.openingBase.lookId`, `API_WindowType.objLoc` |
| SetElementFields | CreateInteriorElevations | 2 | 4 | 0 | `API_InteriorElevationType.segment.ieCreationSegmentHorizontalOffset`, `API_InteriorElevationType.segment.ieCreationSegmentDepth` |
| SetElementFields | CreateDetailMarkers | 2 | 4 | 0 | `API_DetailType.constructionElementsOnly`, `API_DetailType.linkData.sourceMarker` |
| SetElementFields | CreateWorksheetMarkers | 2 | 4 | 0 | `API_DetailType.constructionElementsOnly`, `API_DetailType.linkData.sourceMarker` |
| SetElementFields | CreateHotlinkInstances | 2 | 4 | 0 | `API_HotlinkType.type`, `API_HotlinkType.floorDifference` |
| ScaleElements | SetElementFields | 1 | 3 | 0 | `API_BeamType.level` |
| SetElementFields | RecreateRailings | 1 | 1 | 0 | `API_RailingType.bottomOffset` |
| SetElementFields | RecreateZones | 1 | 1 | 0 | `API_ZoneType.manual` |
| SetElementFields | MergeFile | 1 | 1 | 0 | `API_HotlinkType.type` |
| SetElementFields | CreateHotspots | 1 | 3 | 0 | `API_HotspotType.pen` |

## 4b. What SetElementFields can write of each command's settings (112 commands)

The table behind the generic commands ("writes 3564 of 3795" fields, newest Archicad) against the settings each typed command writes in the structs the table covers. "Only in the command" are written by the command but not by the table: no generic way to set them.

| Command | Settings written | Also in SetElementFields | Share | Only in the command | Those (first 4) |
|---|---|---|---|---|---|
| SetDetailsOfElements | 145 | 115 | 79% | 30 | `API_WallType.begC`, `API_WallType.endC`, `API_ZoneType.refPos`, `API_LineType.begC` … +26 |
| ModifyRailings | 122 | 103 | 84% | 19 | `API_RailingNodeType.defPost`, `API_RailingPostType.verticalPosition`, `API_RailingInnerPostType.verticalPosition`, `API_RailingInnerPostType.horizontalPosition` … +15 |
| ModifyMorphs | 42 | 25 | 60% | 17 | `API_MorphType.tranmat`, `API_MorphType.tranmat.tmx`, `API_MorphType.material.hasValue`, `API_MorphType.cutFillPen.hasValue` … +13 |
| CreateMorphs | 41 | 25 | 61% | 16 | `API_MorphType.material.hasValue`, `API_MorphType.cutFillPen.hasValue`, `API_MorphType.cutFillPen.value`, `API_MorphType.cutFillBackgroundPen.hasValue` … +12 |
| CreateBuildingMaterials | 14 | 0 | 0% | 14 | `API_Attribute.buildingMaterial.id`, `API_Attribute.buildingMaterial.manufacturer`, `API_Attribute.buildingMaterial.description`, `API_Attribute.buildingMaterial.cutFillPen` … +10 |
| CreateSurfaces | 13 | 0 | 0% | 13 | `API_Attribute.material.mtype`, `API_Attribute.material.ambientPc`, `API_Attribute.material.diffusePc`, `API_Attribute.material.specularPc` … +9 |
| ModifyLabels | 80 | 70 | 88% | 10 | `API_LabelType.u.text.nLine`, `API_LabelType.begC`, `API_LabelType.midC`, `API_LabelType.endC` … +6 |
| SplitElements | 15 | 5 | 33% | 10 | `API_WallType.begC`, `API_WallType.endC`, `API_BeamType.begC`, `API_BeamType.endC` … +6 |
| CreateFills | 10 | 0 | 0% | 10 | `API_Attribute.filltype.subType`, `API_Attribute.filltype.isPercentFill`, `API_Attribute.filltype.textureRotAng`, `API_Attribute.filltype.textureXSize` … +6 |
| RecreateStairs | 49 | 40 | 82% | 9 | `API_StairType.nFPDMarkers`, `API_StairType.nRCPDMarkers`, `API_StairType.tread.visible`, `API_StairType.riser.visible` … +5 |
| ModifyShells | 25 | 16 | 64% | 9 | `API_ShellType.u.extrudedShell.shellShape`, `API_ShellType.u.revolvedShell.shellShape`, `API_ShellType.u.ruledShell.shellShape1`, `API_ShellType.u.ruledShell.shellShape2` … +5 |
| ModifyWalls | 56 | 48 | 86% | 8 | `API_WallType.type`, `API_WallType.poly.nCoords`, `API_WallType.poly.nSubPolys`, `API_WallType.poly.nArcs` … +4 |
| CreateWalls | 56 | 48 | 86% | 8 | `API_WallType.type`, `API_WallType.poly.nCoords`, `API_WallType.poly.nSubPolys`, `API_WallType.poly.nArcs` … +4 |
| ModifyStairs | 54 | 46 | 85% | 8 | `API_StairType.tread[role].isCustom`, `API_StairType.tread[role].zOffset`, `API_StairType.tread[role].libId`, `API_StairType.riser[role].libId` … +4 |
| CreateStairs | 49 | 41 | 84% | 8 | `API_StairType.tread[role].isCustom`, `API_StairType.tread[role].zOffset`, `API_StairType.tread[role].libId`, `API_StairType.riser[role].libId` … +4 |
| CreateMEPSystems | 8 | 0 | 0% | 8 | `API_Attribute.mepSystem.domain`, `API_Attribute.mepSystem.isForDuctwork`, `API_Attribute.mepSystem.isForPipework`, `API_Attribute.mepSystem.isForCabling` … +4 |
| SolveStairBaseline | 46 | 39 | 85% | 7 | `API_StairType.tread.visible`, `API_StairType.riser.visible`, `API_StairStructureType.structType`, `API_StairType.tread[role].isCustom` … +3 |
| ModifyMeshes | 41 | 34 | 83% | 7 | `API_MeshType.levelLines`, `API_MeshType.levelLines.nCoords`, `API_MeshType.levelLines.nSubLines`, `API_MeshType.penOverride.cutFillPen` … +3 |
| ModifyRoofs | 22 | 15 | 68% | 7 | `API_RoofType.u.polyRoof.contourPolygon.nCoords`, `API_RoofType.u.polyRoof.contourPolygon.nSubPolys`, `API_RoofType.u.polyRoof.contourPolygon.nArcs`, `API_RoofType.u.planeRoof.baseLine` … +3 |
| CreateLabels | 77 | 71 | 92% | 6 | `API_LabelType.u.symbol.offset`, `API_TextType.nLine`, `API_LabelType.arrowData.begArrow`, `API_LabelType.arrowData.endArrow` … +2 |
| CreateMeshes | 38 | 32 | 84% | 6 | `API_MeshType.levelLines.nCoords`, `API_MeshType.levelLines.nSubLines`, `API_MeshType.penOverride.cutFillPen`, `API_MeshType.penOverride.overrideCutFillPen` … +2 |
| ModifyPolylines | 22 | 16 | 73% | 6 | `API_PolyLineType.poly`, `API_PolyLineType.arrowData.arrowType`, `API_PolyLineType.arrowData.begArrow`, `API_PolyLineType.arrowData.endArrow` … +2 |
| CreateSlabs | 30 | 25 | 83% | 5 | `API_SlabType.poly.nCoords`, `API_SlabType.poly.nSubPolys`, `API_SlabType.poly.nArcs`, `API_SlabType.hatchOrientation` … +1 |
| CreatePolylines | 24 | 19 | 79% | 5 | `API_PolyLineType.arrowData.arrowType`, `API_PolyLineType.arrowData.begArrow`, `API_PolyLineType.arrowData.endArrow`, `API_PolyLineType.arrowData.arrowPen` … +1 |
| CreateProfiles | 5 | 0 | 0% | 5 | `API_Attribute.profile.wallType`, `API_Attribute.profile.beamType`, `API_Attribute.profile.coluType`, `API_Attribute.profile.handrailType` … +1 |
| CreateBeams | 28 | 24 | 86% | 4 | `API_BeamType.nSegments`, `API_BeamType.nCuts`, `API_BeamType.nSchemes`, `API_BeamType.coverFillTransformation` |
| CreateRoofs | 15 | 11 | 73% | 4 | `API_RoofType.roofClass`, `API_RoofType.u.polyRoof.levelData.levelHeight`, `API_RoofType.u.polyRoof.levelData.levelAngle`, `API_RoofType.u.polyRoof.levelData` |
| CreateDrawings | 11 | 7 | 64% | 4 | `API_DrawingType.pos`, `API_DrawingType.poly.nSubPolys`, `API_DrawingType.poly.nCoords`, `API_DrawingType.poly.nArcs` |
| CreateChangeMarkers | 10 | 6 | 60% | 4 | `API_ChangeMarkerType.poly.nCoords`, `API_ChangeMarkerType.poly.nSubPolys`, `API_ChangeMarkerType.poly.nArcs`, `API_ChangeMarkerType.pos` |
| ModifyBeams | 45 | 42 | 93% | 3 | `API_BeamType.coverFillTransformation`, `API_BeamType.begC`, `API_BeamType.endC` |
| ModifyColumns | 44 | 41 | 93% | 3 | `API_ColumnType.nSegments`, `API_ColumnType.coverFillTransformation`, `API_ColumnType.origoPos` |
| ModifyZones | 33 | 30 | 91% | 3 | `API_ZoneType.poly`, `API_ZoneType.pos`, `API_ZoneType.linkToSettings` |
| ModifyObjects | 30 | 27 | 90% | 3 | `API_ObjectType.pos`, `API_ObjectType.offset`, `API_ObjectType.lightColor` |
| ModifyLamps | 30 | 27 | 90% | 3 | `API_ObjectType.pos`, `API_ObjectType.offset`, `API_ObjectType.lightColor` |
| CreateObjects | 30 | 27 | 90% | 3 | `API_ObjectType.pos`, `API_ObjectType.offset`, `API_ObjectType.lightColor` |
| CreateLamps | 30 | 27 | 90% | 3 | `API_ObjectType.pos`, `API_ObjectType.offset`, `API_ObjectType.lightColor` |
| ModifyHatches | 20 | 17 | 85% | 3 | `API_HatchType.poly`, `API_HatchType.foregroundRGB`, `API_HatchType.backgroundRGB` |
| ModifyTexts | 19 | 16 | 84% | 3 | `API_TextType.loc`, `API_TextType.nLine`, `API_TextType.charCode` |
| ChangeDrawingLink | 9 | 6 | 67% | 3 | `API_DrawingType.poly.nSubPolys`, `API_DrawingType.poly.nCoords`, `API_DrawingType.poly.nArcs` |
| CreateShells | 9 | 6 | 67% | 3 | `API_ShellType.u.extrudedShell.shapeDirection`, `API_ShellType.shellClass`, `API_ShellType.basePlane.tmx` |
| RecreateZones | 4 | 1 | 25% | 3 | `API_ZoneType.poly.nCoords`, `API_ZoneType.poly.nSubPolys`, `API_ZoneType.poly.nArcs` |
| GetBuildingMaterials | 3 | 0 | 0% | 3 | `API_Attribute.buildingMaterial.id`, `API_Attribute.buildingMaterial.manufacturer`, `API_Attribute.buildingMaterial.description` |
| DuplicateAttributes | 3 | 0 | 0% | 3 | `API_Attribute.buildingMaterial.id`, `API_Attribute.buildingMaterial.manufacturer`, `API_Attribute.buildingMaterial.description` |
| GetDefaultDesignOption | 3 | 0 | 0% | 3 | `API_SlabType.poly.nCoords`, `API_SlabType.poly.nSubPolys`, `API_SlabType.poly.nArcs` |
| CreateSections | 62 | 60 | 97% | 2 | `API_CutPlaneType.segment.nMainCoord`, `API_CutPlaneType.segment.nDepthCoord` |
| CreateElevations | 62 | 60 | 97% | 2 | `API_CutPlaneType.segment.nMainCoord`, `API_CutPlaneType.segment.nDepthCoord` |
| ModifySlabs | 28 | 26 | 93% | 2 | `API_SlabType.hatchOrientation`, `API_SlabType.linkToSettings` |
| ModifyLevelDimensions | 26 | 24 | 92% | 2 | `API_LevelDimensionType.loc`, `API_LevelDimensionType.parentType` |
| CreateHatches | 19 | 17 | 89% | 2 | `API_HatchType.foregroundRGB`, `API_HatchType.backgroundRGB` |
| CreateTexts | 18 | 16 | 89% | 2 | `API_TextType.nLine`, `API_TextType.charCode` |
| RecreateCurtainWalls | 8 | 6 | 75% | 2 | `API_CurtainWallType.nSegments`, `API_CurtainWallType.planeMatrix.tmx` |
| ChangeHotlinkInstances | 8 | 6 | 75% | 2 | `API_HotlinkType.transformation`, `API_HotlinkType.transformation.tmx` |
| ModifyChangeMarkers | 8 | 6 | 75% | 2 | `API_ChangeMarkerType.pos`, `API_ObjectType.pos` |
| CreateCurtainWalls | 8 | 6 | 75% | 2 | `API_CurtainWallType.nSegments`, `API_CurtainWallType.planeMatrix.tmx` |
| CreateComposites | 2 | 0 | 0% | 2 | `API_Attribute.compWall.nComps`, `API_Attribute.compWall.totalThick` |
| CreateLines | 2 | 0 | 0% | 2 | `API_Attribute.linetype.type`, `API_Attribute.linetype.nItems` |
| CreateAssociativeDimensions | 39 | 38 | 97% | 1 | `API_DimensionType.nDimElem` |
| CreateAssociativeDimensionsOnSection | 39 | 38 | 97% | 1 | `API_DimensionType.nDimElem` |
| CreateWallThicknessDimensions | 39 | 38 | 97% | 1 | `API_DimensionType.nDimElem` |
| ModifyCurtainWalls | 31 | 30 | 97% | 1 | `API_CurtainWallType.nSegments` |
| CreateRadialDimensions | 25 | 24 | 96% | 1 | `API_RadialDimensionType.base.base.typeID` |
| CreateLevelDimensions | 24 | 23 | 96% | 1 | `API_LevelDimensionType.parentType` |
| CreateColumns | 22 | 21 | 95% | 1 | `API_ColumnType.coverFillTransformation` |
| ApplyFavoritesToElements | 20 | 19 | 95% | 1 | `API_WindowType.openingBase` |
| CreateWindows | 19 | 18 | 95% | 1 | `API_WindowType.openingBase.verticalLink` |
| CreateDoors | 19 | 18 | 95% | 1 | `API_WindowType.openingBase.verticalLink` |
| ModifyWindows | 19 | 18 | 95% | 1 | `API_WindowType.openingBase.verticalLink` |
| ModifyDoors | 19 | 18 | 95% | 1 | `API_WindowType.openingBase.verticalLink` |
| CreateSkylights | 12 | 11 | 92% | 1 | `API_SkylightType.anchorPosition` |
| ModifySkylights | 11 | 10 | 91% | 1 | `API_SkylightType.anchorPosition` |
| ModifyDetailMarkers | 9 | 8 | 89% | 1 | `API_DetailType.poly` |
| CreateInteriorElevations | 3 | 2 | 67% | 1 | `API_InteriorElevationType.segment.nMainCoord` |
| RecreateRailings | 2 | 1 | 50% | 1 | `API_RailingType.nVertices` |
| ReindexLayers | 1 | 0 | 0% | 1 | `API_Attribute.layerComb.lNumb` |
| CreateLayerCombinations | 1 | 0 | 0% | 1 | `API_Attribute.layerComb.lNumb` |
| SetSectionsAndElevationsDetails | 56 | 56 | 100% | 0 |  |
| SetInteriorElevationsDetails | 56 | 56 | 100% | 0 |  |
| ModifyAssociativeDimensions | 34 | 34 | 100% | 0 |  |
| RecreateAngleDimensions | 17 | 17 | 100% | 0 |  |
| ModifyRadialDimensions | 15 | 15 | 100% | 0 |  |
| ModifyCameras | 13 | 13 | 100% | 0 |  |
| CreatePictures | 13 | 13 | 100% | 0 |  |
| ModifyAngleDimensions | 12 | 12 | 100% | 0 |  |
| CreateAngleDimensions | 12 | 12 | 100% | 0 |  |
| ModifyPictures | 10 | 10 | 100% | 0 |  |
| RenameNavigatorItem | 10 | 10 | 100% | 0 |  |
| ChangeLibraryPartOfElements | 7 | 7 | 100% | 0 |  |
| ModifyCurtainWallPanels | 7 | 7 | 100% | 0 |  |
| CreateCameraSets | 6 | 6 | 100% | 0 |  |
| GetDetailsOfElements | 6 | 6 | 100% | 0 |  |
| SetGDLParametersOfElements | 6 | 6 | 100% | 0 |  |
| ModifyCurtainWallFrames | 6 | 6 | 100% | 0 |  |
| CreateArcs | 6 | 6 | 100% | 0 |  |
| CreateCircles | 6 | 6 | 100% | 0 |  |
| ModifyCurtainWallClasses | 5 | 5 | 100% | 0 |  |
| CreateSplines | 5 | 5 | 100% | 0 |  |
| RecreateSkylights | 4 | 4 | 100% | 0 |  |
| ModifySections | 4 | 4 | 100% | 0 |  |
| CreateKeynoteLabels | 4 | 4 | 100% | 0 |  |
| CreateLineElements | 4 | 4 | 100% | 0 |  |
| CreateCameras | 3 | 3 | 100% | 0 |  |
| CreateGridElements | 3 | 3 | 100% | 0 |  |
| ModifyCameraSets | 2 | 2 | 100% | 0 |  |
| SetZoneStampOfDefaults | 2 | 2 | 100% | 0 |  |
| RecreateWindows | 2 | 2 | 100% | 0 |  |
| RecreateDoors | 2 | 2 | 100% | 0 |  |
| CreateDetailMarkers | 2 | 2 | 100% | 0 |  |
| CreateWorksheetMarkers | 2 | 2 | 100% | 0 |  |
| CreateHotlinkInstances | 2 | 2 | 100% | 0 |  |
| ScaleElements | 1 | 1 | 100% | 0 |  |
| MergeFile | 1 | 1 | 100% | 0 |  |
| CreateHotspots | 1 | 1 | 100% | 0 |  |

## 5. Settings written by two or more separate functions (1182)

Every setting (not plumbing) that has more than one writer function, most functions first. `fields.csv` has the function names.

| Field | Writer functions | Writer commands | Commands |
|---|---|---|---|
| `API_StoryCmdType.action` | 19 | 12 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories, InsertStory, DeleteStory, ModifyStory, IFCFileOperation, CreateZones, CreateRailings |
| `API_StoryCmdType.index` | 19 | 12 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories, InsertStory, DeleteStory, ModifyStory, IFCFileOperation, CreateZones, CreateRailings |
| `API_ElementMemo.pends` | 16 | 23 | GetDefaultDesignOption, CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SplitElements, ModifyZones, ModifyPolylines, ModifyHatches, RecreateZones, CreateRoofs, ModifyWalls, ModifySlabs, ModifyRoofs, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreateChangeMarkers, CreateSlabs, CreatePolylines, CreateHatches, CreateMeshes, CreateWalls |
| `API_ElementMemo.parcs` | 16 | 21 | GetDefaultDesignOption, SetDetailsOfElements, SplitElements, ModifyZones, ModifyPolylines, ModifyHatches, RecreateRailings, RecreateZones, CreateRoofs, ModifyWalls, ModifySlabs, ModifyRoofs, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreateSlabs, CreatePolylines, CreateHatches, CreateMeshes, CreateWalls |
| `API_NavigatorSet.mapId` | 14 | 26 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset, GetLayoutSubsetSettings, ChangeLayoutSubsetSettings, CreateDrawings, ChangeDrawingLink, GetLayoutSettings, SetLayoutSettings, PublishPublisherSet, GetPublisherSets, GetDatabaseIdFromNavigatorItemId, SetViewSettings, GetView2DTransformations, SetViewRotation, CloneProjectMapItemToViewMap, CreateViewsInViewMap, MoveNavigatorItem, RenameNavigatorItem, DeleteNavigatorItems, ReorderNavigatorItems, GetNavigatorItemTree, GetSchedules |
| `API_ElementMemo.params` | 11 | 13 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, SetZoneStampOfDefaults, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateZones, RecreateSkylights, CreateObjects, CreateLamps, CreateLabels, CreateSkylights |
| `API_ElementMemo.vertexIDs` | 10 | 17 | GetDefaultDesignOption, SetDetailsOfElements, SplitElements, ModifyZones, ModifyPolylines, ModifyHatches, ModifyWalls, ModifySlabs, ModifyRoofs, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreateSlabs, CreateHatches, CreateMeshes, CreateWalls |
| `API_LibPart.typeID` | 10 | 11 | ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults, CreateWindows, CreateDoors, AddFilesToEmbeddedLibrary, CreateLibraryParts, CreateLibraryPartFromElements, CreateZoneCategories, CreateLabels, CreateSkylights |
| `API_AttributeFolder.typeID` | 9 | 9 | GetAttributesByType, CreateAttributeFolders, DeleteAttributeFolders, RenameAttributeFolders, MoveAttributesAndFolders, ReindexLayers, ReindexAttributes, DuplicateAttributes, PickAttributeFolder |
| `API_AddParType.value.real` | 9 | 12 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, ModifyObjects, ModifyLamps, SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateGridElements, CreateLibraryParts, CreateObjects, CreateLamps |
| `API_WindowType.openingBase.width` | 8 | 8 | SetElementFields, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.height` | 8 | 8 | SetElementFields, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_ObjectType.xRatio` | 8 | 8 | ModifyObjects, ModifyLamps, SetElementFields, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateGridElements, CreateObjects, CreateLamps |
| `API_ObjectType.yRatio` | 8 | 8 | ModifyObjects, ModifyLamps, SetElementFields, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateGridElements, CreateObjects, CreateLamps |
| `API_ChangeParamType.realValue` | 8 | 4 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_Polygon.nCoords` | 7 | 17 | CreateFills, SetDetailsOfElements, SplitElements, ModifyZones, ModifyPolylines, ModifyHatches, CreateRoofs, ModifyRoofs, ModifyShells, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreatePolylines, CreateHatches, CreateMeshes, CreateShells |
| `API_Polygon.nSubPolys` | 7 | 17 | CreateFills, SetDetailsOfElements, SplitElements, ModifyZones, ModifyPolylines, ModifyHatches, CreateRoofs, ModifyRoofs, ModifyShells, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreatePolylines, CreateHatches, CreateMeshes, CreateShells |
| `API_Polygon.nArcs` | 7 | 17 | CreateFills, SetDetailsOfElements, SplitElements, ModifyZones, ModifyPolylines, ModifyHatches, CreateRoofs, ModifyRoofs, ModifyShells, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreatePolylines, CreateHatches, CreateMeshes, CreateShells |
| `API_Property.isDefault` | 7 | 9 | GetAllProperties, SetPropertyValuesOfElements, SetPropertyValuesOfElementDefaults, SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements, CheckPropertyValues, SearchProperties |
| `API_TextType.nonBreaking` | 7 | 6 | SetDetailsOfElements, ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.width` | 7 | 6 | SetDetailsOfElements, ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_AssemblySegmentData.modelElemStructureType` | 6 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_AssemblySegmentData.profileAttr` | 6 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_CurtainWallType.height` | 6 | 4 | SetElementFields, RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_MorphType.castShadow` | 6 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.receiveShadow` | 6 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_UserData.dataHdl` | 5 | 5 | SetUserDataOfAttributes, DeleteUserDataOfAttributes, SetElementUserData, SetUserDataOfGroups, CreateElementSets |
| `API_UserData.platformSign` | 5 | 5 | SetUserDataOfAttributes, DeleteUserDataOfAttributes, SetElementUserData, SetUserDataOfGroups, CreateElementSets |
| `API_ElementMemo.sideMaterials` | 5 | 5 | GetDefaultDesignOption, SplitElements, ModifySlabs, ModifyRoofs, CreateSlabs |
| `API_ModelViewOptionsType.head.index` | 5 | 5 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `API_ModelViewOptionsType.head.uniStringNamePtr` | 5 | 5 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `API_ElementMemo.edgeTrims` | 5 | 5 | GetDefaultDesignOption, SplitElements, ModifySlabs, ModifyRoofs, CreateSlabs |
| `API_DrawingType.anchorPoint` | 5 | 4 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SetElementFields |
| `API_DrawingType.nameType` | 5 | 5 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SetElementFields, RenameNavigatorItem |
| `API_Property.value.variantStatus` | 5 | 7 | SetPropertyValuesOfElements, SetPropertyValuesOfElementDefaults, SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements, CheckPropertyValues |
| `API_RadialDimensionType.prefixUStr` | 5 | 4 | GetDetailsOfElements, SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_WallType.thickness1` | 5 | 5 | SetDetailsOfElements, SplitElements, SetElementFields, ModifyWalls, CreateWalls |
| `API_BeamType.level` | 5 | 4 | ScaleElements, SetElementFields, ModifyBeams, CreateBeams |
| `API_AssemblySegmentData.circleBased` | 5 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_AssemblySegmentData.buildingMaterial` | 5 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_WindowType.objLoc` | 5 | 8 | SplitElements, SetElementFields, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, ModifyWindows, ModifyDoors |
| `API_TextType.just` | 5 | 6 | SetDetailsOfElements, ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_StoryVisibility.showRelAbove` | 5 | 22 | ModifyObjects, ModifyLamps, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateMorphs, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyRoofs, ModifyShells, ModifyColumns, ModifyMorphs, ModifyMeshes, ModifyRailings, CreateSlabs, CreateObjects, CreateLamps, CreateMeshes, CreateWalls, CreateStairs |
| `API_StoryVisibility.showRelBelow` | 5 | 22 | ModifyObjects, ModifyLamps, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateMorphs, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyRoofs, ModifyShells, ModifyColumns, ModifyMorphs, ModifyMeshes, ModifyRailings, CreateSlabs, CreateObjects, CreateLamps, CreateMeshes, CreateWalls, CreateStairs |
| `API_RoofType.u.polyRoof.overHangType` | 5 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_ObjectType.pen` | 5 | 8 | ModifyObjects, ModifyLamps, ModifyLabels, SetElementFields, ModifyDetailMarkers, CreateObjects, CreateLamps, CreateLabels |
| `API_TextType.height` | 5 | 6 | SetDetailsOfElements, ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_LabelType.contourOffset` | 5 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.pen` | 5 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.framed` | 5 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_TextType.useEolPos` | 5 | 6 | SetDetailsOfElements, ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_SkylightType.openingBase.width` | 5 | 4 | SetElementFields, SetGDLParametersOfElements, ChangeLibraryPartOfElements, ApplyFavoritesToElements |
| `API_SkylightType.openingBase.height` | 5 | 4 | SetElementFields, SetGDLParametersOfElements, ChangeLibraryPartOfElements, ApplyFavoritesToElements |
| `API_AssemblySegmentData.profileType` | 5 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_CameraType.perspCam.persp.isTwoPointPersp` | 4 | 3 | CreateCameras, ModifyCameras, SetElementFields |
| `API_WallType.modelElemStructureType` | 4 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_RoofType.shellBase.sidMat` | 4 | 2 | SetElementFields, ModifyRoofs |
| `API_MorphType.buildingMaterial` | 4 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MeshType.ltypeInd` | 4 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_HatchType.fillInd` | 4 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.buildingMaterial` | 4 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.ltypeInd` | 4 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_LayoutInfo.customData` | 4 | 4 | CreateLayout, GetLayoutSettings, SetLayoutSettings, RenameNavigatorItem |
| `API_DrawingType.useOwnOrigoAsAnchor` | 4 | 3 | CreateDrawings, SetDetailsOfElements, SetElementFields |
| `API_DrawingType.isCutWithFrame` | 4 | 4 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SetElementFields |
| `API_WallType.type` | 4 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.begC` | 4 | 4 | SetDetailsOfElements, SplitElements, ModifyWalls, CreateWalls |
| `API_WallType.endC` | 4 | 4 | SetDetailsOfElements, SplitElements, ModifyWalls, CreateWalls |
| `API_WallType.height` | 4 | 5 | SetDetailsOfElements, SetElementFields, ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_WallType.offset` | 4 | 4 | SetDetailsOfElements, SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.thickness` | 4 | 5 | SetDetailsOfElements, SplitElements, SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.referenceLineLocation` | 4 | 4 | SetElementFields, ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_WallType.profileType` | 4 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_ColumnType.height` | 4 | 4 | SetElementFields, ModifyColumns, ApplyFavoritesToElements, CreateColumns |
| `API_ColumnType.relativeTopStory` | 4 | 4 | SetElementFields, ModifyColumns, ApplyFavoritesToElements, CreateColumns |
| `API_DetailType.constructionElementsOnly` | 4 | 4 | SetElementFields, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers |
| `API_PolyLineType.determination` | 4 | 8 | SetDetailsOfElements, ModifyPolylines, SetElementFields, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_HatchType.hatchFlags` | 4 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.roomSpecial` | 4 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_ArcType.angle` | 4 | 4 | SetDetailsOfElements, SetElementFields, CreateArcs, CreateCircles |
| `API_ArcType.ratio` | 4 | 4 | SetDetailsOfElements, SetElementFields, CreateArcs, CreateCircles |
| `API_HotspotType.pen` | 4 | 3 | SetDetailsOfElements, SetElementFields, CreateHotspots |
| `API_RailingType.bottomOffset` | 4 | 3 | SetElementFields, RecreateRailings, ModifyRailings |
| `API_CurtainWallType.storyRelLevel` | 4 | 4 | SetElementFields, RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_MeshType.skirt` | 4 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.smoothRidges` | 4 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.showLines` | 4 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.contPen` | 4 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.levelPen` | 4 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_ShellType.isFlipped` | 4 | 2 | SetElementFields, ModifyShells |
| `API_HotlinkType.floorDifference` | 4 | 3 | SetElementFields, CreateHotlinkInstances, ChangeHotlinkInstances |
| `API_StairType.flightWidth` | 4 | 6 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, ApplyFavoritesToElements, CreateStairs |
| `API_CutPlaneType.segment.cutPlName` | 4 | 5 | SetElementFields, CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_CutPlaneType.segment.cutPlIdStr` | 4 | 5 | SetElementFields, CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_CutPlaneType.linkData.sourceMarker` | 4 | 4 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_RoofType.u.polyRoof.fitSkylightToCurve` | 4 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_MorphType.bodyType` | 4 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.edgeType` | 4 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_DimensionType.dimAppear` | 4 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defStaticDim` | 4 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.ed_arrowFill` | 4 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.ed_arrowUp` | 4 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_HatchType.hatchType` | 4 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_TextType.charCode` | 4 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_ElementMemo.edgeIDs` | 4 | 4 | ModifyWalls, ModifySlabs, ModifyRoofs, CreateWalls |
| `API_LabelType.u.text.angle` | 4 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.text.anchor` | 4 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_RadialDimensionType.note.contentUStr` | 4 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_ElevationType.segment.cutPlName` | 4 | 5 | SetElementFields, CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_ElevationType.segment.cutPlIdStr` | 4 | 5 | SetElementFields, CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_CurtainWallType.planeOffset` | 4 | 4 | SetElementFields, RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_ParamOwnerType.libInd` | 4 | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_ParamOwnerType.typeID` | 4 | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_GetParamsType.params` | 4 | 4 | SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateWindows, CreateDoors |
| `API_SubElement.memo.params` | 4 | 6 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, CreateInteriorElevations |
| `API_LibPartSection.sectType` | 4 | 3 | CreateLibraryParts, CreateLibraryPartFromElements, InterpretGDLScript3D |
| `API_StoryCmdType.height` | 4 | 3 | SetStories, InsertStory, ModifyStory |
| `API_FileSavePars.fileTypeID` | 4 | 4 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `API_FileSavePars.file` | 4 | 4 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `API_3DProjectionInfo.isPersp` | 3 | 2 | Set3DDocumentSettings, Set3DProjectionSettings |
| `API_CamSetType.active` | 3 | 3 | CreateCameraSets, ModifyCameraSets, SetElementFields |
| `API_CameraType.perspCam.pen` | 3 | 3 | CreateCameras, ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.waitFrames` | 3 | 3 | CreateCameras, ModifyCameras, SetElementFields |
| `API_Pen.index` | 3 | 3 | GetPens, SetPens, CreatePenTables |
| `API_Attribute.buildingMaterial.id` | 3 | 3 | GetBuildingMaterials, DuplicateAttributes, CreateBuildingMaterials |
| `API_Attribute.buildingMaterial.manufacturer` | 3 | 3 | GetBuildingMaterials, DuplicateAttributes, CreateBuildingMaterials |
| `API_Attribute.buildingMaterial.description` | 3 | 3 | GetBuildingMaterials, DuplicateAttributes, CreateBuildingMaterials |
| `API_UserData.dataVersion` | 3 | 3 | SetUserDataOfAttributes, SetElementUserData, SetUserDataOfGroups |
| `API_WallType.profileAttr` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_SlabType.sideMat` | 3 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_RoofType.shellBase.topMat` | 3 | 2 | SetElementFields, ModifyRoofs |
| `API_RoofType.shellBase.botMat` | 3 | 2 | SetElementFields, ModifyRoofs |
| `API_MorphType.material` | 3 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_ZoneType.catInd` | 3 | 4 | SetDetailsOfElements, ModifyZones, SetElementFields, SetZoneStampOfDefaults |
| `API_PolyLineType.ltypeInd` | 3 | 4 | SetDetailsOfElements, ModifyPolylines, SetElementFields, CreatePolylines |
| `API_DrawingType.borderLineType` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DetailType.ltypeInd` | 3 | 2 | SetElementFields, ModifyDetailMarkers |
| `API_WallType.composite` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_DrawingType.penTableIndex` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.pos` | 3 | 2 | CreateDrawings, SetDetailsOfElements |
| `API_DrawingType.ratio` | 3 | 4 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SetElementFields |
| `API_DrawingType.name` | 3 | 3 | SetDetailsOfElements, SetElementFields, RenameNavigatorItem |
| `API_ZoneType.libInd` | 3 | 3 | SetElementFields, ChangeLibraryPartOfElements, SetZoneStampOfDefaults |
| `API_LevelDimensionType.note1.contentUStr` | 3 | 4 | GetDetailsOfElements, ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note2.contentUStr` | 3 | 4 | GetDetailsOfElements, ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_WallType.angle` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.bottomOffset` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.flipped` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.topOffset` | 3 | 4 | SetElementFields, ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_WallType.relativeTopStory` | 3 | 4 | SetElementFields, ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_WallType.isAutoOnStoryVisibility` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.polyCanChange` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.logHeight` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.beamFlags` | 3 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_BeamType.offset` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.slantAngle` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.curveAngle` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.verticalCurveHeight` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.beamShape` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.isSlanted` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.profileAngle` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.anchorPoint` | 3 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_SlabType.level` | 3 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.referencePlaneLocation` | 3 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_ZoneType.manual` | 3 | 2 | SetElementFields, RecreateZones |
| `API_ZoneType.roomTopOffset` | 3 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ColumnType.coreAnchor` | 3 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.bottomOffset` | 3 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.isSlanted` | 3 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.slantAngle` | 3 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.slantDirectionAngle` | 3 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.topOffset` | 3 | 3 | SetElementFields, ModifyColumns, ApplyFavoritesToElements |
| `API_WindowType.lower` | 3 | 6 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.reflected` | 3 | 6 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.refSide` | 3 | 6 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.oSide` | 3 | 6 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.reveal` | 3 | 6 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.revealDepthOffset` | 3 | 6 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_OpeningBaseType.displayOption` | 3 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_ChangeMarkerType.linkType` | 3 | 3 | SetElementFields, CreateChangeMarkers, ModifyChangeMarkers |
| `API_ChangeMarkerType.markerComponent` | 3 | 3 | SetElementFields, CreateChangeMarkers, ModifyChangeMarkers |
| `API_ChangeMarkerType.changeId` | 3 | 3 | SetElementFields, CreateChangeMarkers, ModifyChangeMarkers |
| `API_LevelDimensionType.level` | 3 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.staticLevel` | 3 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_DetailType.angle` | 3 | 2 | SetElementFields, ModifyDetailMarkers |
| `API_DetailType.horizontalMarker` | 3 | 2 | SetElementFields, ModifyDetailMarkers |
| `API_PolyLineType.roomSeparator` | 3 | 4 | SetDetailsOfElements, ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.drawSegmentMode` | 3 | 4 | SetDetailsOfElements, ModifyPolylines, SetElementFields, CreatePolylines |
| `API_HatchType.contPen.penIndex` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.fillPen.penIndex` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.fillBGPen` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.showArea` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.note.notePen` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.note.noteSize` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.note.useLeaderLine` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.determination` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_LineType.determination` | 3 | 7 | SetDetailsOfElements, SetElementFields, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_ArcType.determination` | 3 | 7 | SetDetailsOfElements, SetElementFields, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_PictureType.destBox.xMax` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.destBox.xMin` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.destBox.yMax` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.destBox.yMin` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.mirrored` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.rotAngle` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.transparent` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.anchorPoint` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_SplineType.determination` | 3 | 7 | SetDetailsOfElements, SetElementFields, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_RailingType.defSegment.height` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.isAutoOnStoryVisibility` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.referenceLinePen` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.contourPen` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingHandrailType.visible` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingHandrailType.doubleHandrail` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingHandrailType.horizontalOffset` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingHandrailType.height` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailType.visible` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailType.relative` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailType.horizontalOffset` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailType.height` | 3 | 2 | SetElementFields, ModifyRailings |
| `API_CurtainWallType.angle` | 3 | 3 | SetElementFields, RecreateCurtainWalls, CreateCurtainWalls |
| `API_CurtainWallType.flipped` | 3 | 4 | SetElementFields, RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_CurtainWallType.offset` | 3 | 4 | SetElementFields, RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_CWFrameType.a1` | 3 | 3 | SetElementFields, ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CWFrameType.a2` | 3 | 3 | SetElementFields, ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CWFrameType.b1` | 3 | 3 | SetElementFields, ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CWFrameType.b2` | 3 | 3 | SetElementFields, ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CWFrameType.objectType` | 3 | 3 | SetElementFields, ModifyCurtainWalls, ModifyCurtainWallFrames |
| `API_DrawingType.numberingType` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.borderPen` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.font` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.faceBits` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.textPen` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.pen` | 3 | 2 | SetDetailsOfElements, SetElementFields |
| `API_HotlinkType.type` | 3 | 3 | SetElementFields, CreateHotlinkInstances, MergeFile |
| `API_StairType.finishVisible` | 3 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_ElementMemo.sectionSegmentMainCoords` | 3 | 3 | CreateSections, CreateElevations, CreateInteriorElevations |
| `API_CutPlaneType.linkData.referToDrawing` | 3 | 4 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_ShellType.hasContour` | 3 | 3 | SetElementFields, ModifyShells, CreateShells |
| `API_ShellType.numHoles` | 3 | 3 | SetElementFields, ModifyShells, CreateShells |
| `API_HatchOrientation.type` | 3 | 9 | SetDetailsOfElements, ModifyHatches, CreateMorphs, ModifySlabs, ModifyRoofs, ModifyShells, ModifyMorphs, CreateSlabs, CreateHatches |
| `API_ElementMemo.roofEdgeTypes` | 3 | 3 | SplitElements, ModifySlabs, ModifyRoofs |
| `API_RoofType.u.planeRoof.angle` | 3 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_MorphType.isAutoOnStoryVisibility` | 3 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_CWPanelType.thickness` | 3 | 3 | SetElementFields, ModifyCurtainWallPanels, ModifyCurtainWallClasses |
| `API_DetailType.detailName` | 3 | 3 | SetElementFields, ModifyDetailMarkers, RenameNavigatorItem |
| `API_DetailType.detailIdStr` | 3 | 3 | SetElementFields, ModifyDetailMarkers, RenameNavigatorItem |
| `API_ObjectType.angle` | 3 | 6 | ModifyObjects, ModifyLamps, SetElementFields, CreateGridElements, CreateObjects, CreateLamps |
| `API_ObjectType.sectFillPen` | 3 | 7 | ModifyObjects, ModifyLamps, ModifyLabels, SetElementFields, CreateObjects, CreateLamps, CreateLabels |
| `API_ObjectType.sectBGPen` | 3 | 7 | ModifyObjects, ModifyLamps, ModifyLabels, SetElementFields, CreateObjects, CreateLamps, CreateLabels |
| `API_ObjectType.sectContPen` | 3 | 7 | ModifyObjects, ModifyLamps, ModifyLabels, SetElementFields, CreateObjects, CreateLamps, CreateLabels |
| `API_ObjectType.useXYFixSize` | 3 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.fixPoint` | 3 | 7 | ModifyObjects, ModifyLamps, ModifyLabels, SetElementFields, CreateObjects, CreateLamps, CreateLabels |
| `API_ObjectType.fixedAngle` | 3 | 7 | ModifyObjects, ModifyLamps, ModifyLabels, SetElementFields, CreateObjects, CreateLamps, CreateLabels |
| `API_ObjectType.visibility.showOnHome` | 3 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.visibility.showAllAbove` | 3 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.visibility.showAllBelow` | 3 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_DimensionType.compAutoThick` | 3 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_ElementMemo.textContent` | 3 | 6 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateKeynoteLabels, CreateLabels, CreateTexts |
| `API_TextType.nLine` | 3 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_LabelType.textWay` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.anchorPoint` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_SkylightType.azimuthAngle` | 3 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.elevationAngle` | 3 | 4 | SetElementFields, RecreateSkylights, ModifySkylights, CreateSkylights |
| `API_OverriddenAttribute.overridden` | 3 | 16 | ModifyStairs, RecreateStairs, CreateMorphs, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWallClasses, ModifyRoofs, ModifyShells, ModifyColumns, ModifyMeshes, CreateSlabs, CreateMeshes, CreateWalls, CreateBeams, CreateStairs |
| `API_OverriddenAttribute.attributeIndex` | 3 | 16 | ModifyStairs, RecreateStairs, CreateMorphs, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWallClasses, ModifyRoofs, ModifyShells, ModifyColumns, ModifyMeshes, CreateSlabs, CreateMeshes, CreateWalls, CreateBeams, CreateStairs |
| `API_LabelType.u.text.useEolPos` | 3 | 3 | SetDetailsOfElements, ModifyLabels, SetElementFields |
| `API_LabelType.u.text.nonBreaking` | 3 | 3 | SetDetailsOfElements, ModifyLabels, SetElementFields |
| `API_LabelType.u.text.width` | 3 | 3 | SetDetailsOfElements, ModifyLabels, SetElementFields |
| `API_LabelType.u.text.height` | 3 | 3 | SetDetailsOfElements, ModifyLabels, SetElementFields |
| `API_PolyLineType.poly` | 3 | 3 | SetDetailsOfElements, SplitElements, ModifyPolylines |
| `API_HatchType.poly` | 3 | 3 | SetDetailsOfElements, SplitElements, ModifyHatches |
| `API_HatchType.contPen.colorOverridePenIndex` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.fillPen.colorOverridePenIndex` | 3 | 4 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches |
| `API_TextType.multiStyle` | 3 | 6 | SetDetailsOfElements, ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.loc.x` | 3 | 3 | ModifyTexts, SetElementFields, CreateTexts |
| `API_TextType.loc.y` | 3 | 3 | ModifyTexts, SetElementFields, CreateTexts |
| `API_PictureType.usePixelSize` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_PictureType.directCreate` | 3 | 3 | ModifyPictures, SetElementFields, CreatePictures |
| `API_LabelType.u.symbol.reflected` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.useXYFixSize` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.angle` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.level` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.xRatio` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.yRatio` | 3 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_DimensionType.textPos` | 3 | 4 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimensionType.textWay` | 3 | 4 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimensionType.usedIn3D` | 3 | 4 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimensionType.horizontalText` | 3 | 4 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_AngleDimensionType.note.contentUStr` | 3 | 2 | SetElementFields, RecreateAngleDimensions |
| `API_DetailType.pen` | 3 | 2 | SetElementFields, ModifyDetailMarkers |
| `API_ShellType.shellBase.thickness` | 3 | 2 | SetElementFields, ModifyShells |
| `API_SkylightType.vertexID` | 3 | 3 | SetElementFields, RecreateSkylights, CreateSkylights |
| `API_StairType.rules.treadDepthMinValue` | 3 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.basePlane.basePoint.z` | 3 | 4 | SetElementFields, SolveStairBaseline, RecreateStairs, CreateStairs |
| `API_ChangeParamType.ind1` | 3 | 2 | SetGDLParametersOfElements, ChangeLibraryPartOfElements |
| `API_ChangeParamType.ind2` | 3 | 2 | SetGDLParametersOfElements, ChangeLibraryPartOfElements |
| `API_ChangeParamType.uStrValue` | 3 | 2 | SetGDLParametersOfElements, ChangeLibraryPartOfElements |
| `API_SubElement.subElem.object.useObjPens` | 3 | 6 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, CreateInteriorElevations |
| `API_NavigatorItem.customName` | 3 | 3 | CreateViewsInViewMap, CreateViewMapFolder, RenameNavigatorItem |
| `API_HotlinkNode.sourceLocation` | 3 | 3 | CreateHotlinkNodes, ChangeHotlinkNodes, MergeFile |
| `API_PerspPars.cameraZ` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.targetZ` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.distance` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.azimuth` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_CamSetType.name` | 2 | 2 | ModifyCameraSets, SetElementFields |
| `API_CamSetType.perspPars.openedPath` | 2 | 2 | CreateCameraSets, SetElementFields |
| `API_CamSetType.perspPars.bezierPath` | 2 | 2 | CreateCameraSets, SetElementFields |
| `API_CamSetType.perspPars.smoothTarget` | 2 | 2 | CreateCameraSets, SetElementFields |
| `API_CamSetType.perspPars.pen` | 2 | 2 | CreateCameraSets, SetElementFields |
| `API_CamSetType.perspPars.inFrames` | 2 | 2 | CreateCameraSets, SetElementFields |
| `API_CameraType.perspCam.persp.pos.x` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.pos.y` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.cameraZ` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.target.x` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.target.y` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.targetZ` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.azimuth` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.distance` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.viewCone` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_CameraType.perspCam.persp.rollAngle` | 2 | 2 | ModifyCameras, SetElementFields |
| `API_3DWindowInfo.setWindowSize` | 2 | 1 | Set3DWindowSettings |
| `API_3DWindowInfo.setZoom` | 2 | 1 | Set3DWindowSettings |
| `API_AnalyticalNode.nodeId` | 2 | 2 | CreateAnalyticalLoads, CreateElementsFromAnalyticalMembers |
| `API_AnalyticalCurve.type` | 2 | 2 | CreateAnalyticalLoads, CreateElementsFromAnalyticalMembers |
| `API_Point.h` | 2 | 2 | ShowNotificationBubble, ScreenToModel |
| `API_Point.v` | 2 | 2 | ShowNotificationBubble, ScreenToModel |
| `API_GetPointType.enableQuickSelection` | 2 | 2 | GetPointFromUser, GetElementFromUser |
| `API_GetLineType.changeFilter` | 2 | 2 | GetLineFromUser, GetArcFromUser |
| `API_ToolBoxItem.typeID` | 2 | 2 | SetCurrentTool, OpenSettingsDialog |
| `API_ToolBoxItem.variationID` | 2 | 2 | SetCurrentTool, OpenSettingsDialog |
| `API_LayerStat.conClassId` | 2 | 1 | CreateLayerCombinations |
| `API_Attribute.layerComb.lNumb` | 2 | 2 | ReindexLayers, CreateLayerCombinations |
| `API_FontType.head.uniStringNamePtr` | 2 | 19 | GetFontsByName, GetDetailsOfElements, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, GetDimensionData, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, CreateLabels, CreateTexts, CreateLevelDimensions |
| `API_WallType.contLtype` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.belowViewLineType` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.aboveViewLineType` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.buildingMaterial` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.refMat` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.oppMat` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.sidMat` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_CurtainWallType.overheadLineType` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.uncutLineType` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.frameCutLineType` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.panelCutLineType` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CWPanelType.buildingMaterial` | 2 | 2 | SetElementFields, ModifyCurtainWallPanels |
| `API_CWPanelType.cutLineType` | 2 | 2 | SetElementFields, ModifyCurtainWallPanels |
| `API_ColumnType.belowViewLineType` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.contLtype` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.venLineType` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.hiddenLineType` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.aboveViewLineType` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.coverFillType` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnSegmentType.venBuildingMaterial` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_BeamType.aboveViewLineType` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.refLtype` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.cutContourLineType` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.hiddenLineType` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.belowViewLineType` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.coverFillType` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_ObjectType.ltypeInd` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.mat` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.sectFill` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_SlabType.ltypeInd` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.hiddenContourLineType` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.sectContLtype` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.buildingMaterial` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.topMat` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.botMat` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.floorFillInd` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_RoofType.shellBase.buildingMaterial` | 2 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_ShellType.shellBase.buildingMaterial` | 2 | 2 | SetElementFields, ModifyShells |
| `API_ShellType.shellBase.topMat` | 2 | 2 | SetElementFields, ModifyShells |
| `API_ShellType.shellBase.sidMat` | 2 | 2 | SetElementFields, ModifyShells |
| `API_ShellType.shellBase.botMat` | 2 | 2 | SetElementFields, ModifyShells |
| `API_MorphType.cutLineType` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.uncutLineType` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.overheadLineType` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.coverFillType` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MeshType.buildingMaterial` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.topMat` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.sideMat` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.botMat` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.floorFillInd` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_LabelType.ltypeInd` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.ltypeInd` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.mat` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.sectFill` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_ZoneType.material` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.floorFillInd` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.floorContLType` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_LineType.ltypeInd` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ArcType.ltypeInd` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_SplineType.ltypeInd` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_CutPlaneType.segment.ltypeInd` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.limitLtypeInd` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shLineType` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.boundaryLineType` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shadFill` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_WindowType.openingBase.ltypeInd` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_WindowType.openingBase.cutLineType` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_WindowType.openingBase.aboveViewLineType` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_WindowType.openingBase.belowViewLineType` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_WindowType.openingBase.mat` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_WindowType.openingBase.sectFill` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_SkylightType.openingBase.ltypeInd` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.cutLineType` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.aboveViewLineType` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.belowViewLineType` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.mat` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.sectFill` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SlabType.modelElemStructureType` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.composite` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_RoofType.shellBase.modelElemStructureType` | 2 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_RoofType.shellBase.composite` | 2 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_ShellType.shellBase.modelElemStructureType` | 2 | 2 | SetElementFields, ModifyShells |
| `API_ShellType.shellBase.composite` | 2 | 2 | SetElementFields, ModifyShells |
| `API_DrawingType.penTableUsageMode` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ModelViewOptions_Head.index` | 2 | 3 | GetMissingAttributes, FindModelViewOption, GetModelViewOptionDetails |
| `API_UserData.flags` | 2 | 2 | SetElementUserData, SetUserDataOfGroups |
| `API_ElementMemo.edgeTrims.sideType` | 2 | 8 | GetDefaultDesignOption, SplitElements, CreateRoofs, ModifySlabs, ModifyRoofs, ModifyMeshes, CreateSlabs, CreateMeshes |
| `API_ElementMemo.meshPolyZ` | 2 | 3 | SplitElements, ModifyMeshes, CreateMeshes |
| `API_LayoutInfo.sizeX` | 2 | 1 | CreateLayout |
| `API_LayoutInfo.sizeY` | 2 | 1 | CreateLayout |
| `API_LayoutInfo.showMasterBelow` | 2 | 2 | CreateLayout, SetLayoutSettings |
| `API_DrawingType.poly.nSubPolys` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.poly.nCoords` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.poly.nArcs` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.pos.x` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetElementFields |
| `API_DrawingType.pos.y` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetElementFields |
| `API_DrawingType.angle` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.drawingScale` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.manualUpdate` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_NavigatorView.saveZoom` | 2 | 2 | SetViewSettings, SetViewRotation |
| `API_ShapePrimsParams.dontClip` | 2 | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_ShapePrimsParams.allStories` | 2 | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_ShapePrimsParams.polygon` | 2 | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_ElemDifferenceGeneratorState.stateType` | 2 | 2 | CaptureElementState, GetElementChangesSince |
| `API_TextType.contourOffset` | 2 | 2 | GetDetailsOfElements, SetElementFields |
| `API_TextType.contourPen` | 2 | 2 | GetDetailsOfElements, SetElementFields |
| `API_TextType.usedContour` | 2 | 2 | GetDetailsOfElements, SetElementFields |
| `API_WallType.slantAlpha` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.slantBeta` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.zoneRel` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.cutFillPen` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.cutFillBackgroundPen` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.contPen` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.contPen3D` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.aboveViewLinePen` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.displayOption` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.viewDepthLimitation` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.useCompositePriority` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.sequence` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.linkToSettings.homeStoryDifference` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.linkToSettings.newCreationMode` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.inheritEndSurface` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.alignTexture` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.materialsChained` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_BeamType.begC` | 2 | 2 | SplitElements, ModifyBeams |
| `API_BeamType.endC` | 2 | 2 | SplitElements, ModifyBeams |
| `API_BeamType.isFlipped` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.isAutoOnStoryVisibility` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.displayOption` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.viewDepthLimitation` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.uncutProjectionMode` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.overheadProjectionMode` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.showContourLines` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.showReferenceAxis` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.cutContourLinePen` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.belowViewLinePen` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.aboveViewLinePen` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.hiddenLinePen` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.refPen` | 2 | 2 | SetElementFields, ModifyBeams |
| `API_BeamType.cutFillPen` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.cutFillBackgroundPen` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.useCoverFill` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.useCoverFillFromSurface` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.coverFillOrientationComesFrom3D` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.coverFillForegroundPen` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.coverFillBackgroundPen` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.coverFillTransformationType` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_AssemblySegmentData.nominalWidth` | 2 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_AssemblySegmentData.nominalHeight` | 2 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_AssemblySegmentData.isWidthAndHeightLinked` | 2 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_AssemblySegmentData.isHomogeneous` | 2 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_AssemblySegmentData.endWidth` | 2 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_AssemblySegmentData.endHeight` | 2 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_AssemblySegmentData.isEndWidthAndHeightLinked` | 2 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_SlabType.thickness` | 2 | 2 | SetElementFields, ModifySlabs |
| `API_SlabType.cutFillPen` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.cutFillBackgroundPen` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.useFloorFill` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.floorFillPen` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.floorFillBGPen` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.use3DHatching` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.materialsChained` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.pen` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.sectContPen` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.hiddenContourLinePen` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.isAutoOnStoryVisibility` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.linkToSettings.homeStoryDifference` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_SlabType.linkToSettings.newCreationMode` | 2 | 3 | SetElementFields, ModifySlabs, CreateSlabs |
| `API_ZoneType.roomName` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.roomNoStr` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.stampAngle` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.fixedAngle` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.roomBaseLev` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.roomHeight` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.relativeTopStory` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.roomFlThick` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.roomLSize` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ColumnType.axisRotationAngle` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.isFlipped` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.wrapping` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.zoneRel` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.isAutoOnStoryVisibility` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.displayOption` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.viewDepthLimitation` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.corePen` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.venLinePen` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.coreSymbolPen` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.coreSymbolType` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.coreSymbolPar1` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.coreSymbolPar2` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.belowViewLinePen` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.aboveViewLinePen` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.hiddenLinePen` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_ColumnType.cutFillPen` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.cutFillBackgroundPen` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.useCoverFill` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.useCoverFillFromSurface` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.coverFillOrientationComesFrom3D` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.coverFillForegroundPen` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.coverFillBackgroundPen` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnType.coverFillTransformationType` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_OpeningBaseType.pen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.sectFillPen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.sectBGPen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.sectContPen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.aboveViewLinePen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.belowViewLinePen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjPens` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjLtypes` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjSectAttrs` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_LabelType.begC` | 2 | 1 | ModifyLabels |
| `API_LabelType.midC` | 2 | 1 | ModifyLabels |
| `API_LabelType.hasLeaderLine` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_TextType.loc` | 2 | 2 | SetDetailsOfElements, ModifyTexts |
| `API_TextType.angle` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_TextType.size` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ChangeMarkerType.changeName` | 2 | 3 | SetElementFields, CreateChangeMarkers, ModifyChangeMarkers |
| `API_ChangeMarkerType.pos` | 2 | 2 | CreateChangeMarkers, ModifyChangeMarkers |
| `API_ChangeMarkerType.angle` | 2 | 3 | SetElementFields, CreateChangeMarkers, ModifyChangeMarkers |
| `API_ChangeMarkerType.horizontalMarker` | 2 | 3 | SetElementFields, CreateChangeMarkers, ModifyChangeMarkers |
| `API_LevelDimensionType.parentType` | 2 | 2 | ModifyLevelDimensions, CreateLevelDimensions |
| `API_LevelDimensionType.parentGuid` | 2 | 2 | ModifyLevelDimensions, SetElementFields |
| `API_LevelDimensionType.dimForm` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.needPlus` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.pen` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note1.noteSize` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note1.notePen` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.markerSize` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.angle` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.origin` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note1.noteFont` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note1.faceBits` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.hideWithBaseElem` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note1.contentType` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note2.contentType` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_AngleDimensionType.radius` | 2 | 2 | SetElementFields, RecreateAngleDimensions |
| `API_AngleDimensionType.dimVal` | 2 | 2 | SetElementFields, RecreateAngleDimensions |
| `API_AngleDimensionType.smallArc` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.linPen` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.note.noteSize` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.note.notePen` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_DetailType.linkData.sourceMarker` | 2 | 3 | SetElementFields, CreateDetailMarkers, CreateWorksheetMarkers |
| `API_HatchType.penWeight` | 2 | 3 | ModifyHatches, SetElementFields, CreateHatches |
| `API_HatchType.foregroundRGB` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.backgroundRGB` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_LineType.begC` | 2 | 2 | SetDetailsOfElements, SplitElements |
| `API_LineType.endC` | 2 | 2 | SetDetailsOfElements, SplitElements |
| `API_LineType.roomSeparator` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ArcType.r` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ArcType.begAng` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ArcType.endAng` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ArcType.reflected` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_ArcType.roomSeparator` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_HotspotType.height` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_PictureType.pixelSizeX` | 2 | 2 | SetElementFields, CreatePictures |
| `API_PictureType.pixelSizeY` | 2 | 2 | SetElementFields, CreatePictures |
| `API_SplineType.roomSeparator` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_RailingInnerPostType.symbID` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingInnerPostType.doublePostOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingInnerPostType.postNum` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingToprailType.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.defBaluster.symbID` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.symbID` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_CurtainWallType.nominalWidth` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.zoneRel` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.distanceInside` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.distanceOutside` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.displayOption` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.viewDepthLimitation` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.isAutoOnStoryVisibility` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.cutProjectionMode` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.uncutProjectionMode` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.overheadProjectionMode` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.frameCutLinePen` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.panelCutLinePen` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.useFrameTypesAttributes` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.usePanelTypesAttributes` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.pen` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.uncutLinePen` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CurtainWallType.overheadLinePen` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CWPanelType.classID` | 2 | 2 | SetElementFields, ModifyCurtainWallPanels |
| `API_CWFrameType.classID` | 2 | 2 | SetElementFields, ModifyCurtainWallFrames |
| `API_MeshType.level` | 2 | 2 | SetElementFields, ModifyMeshes |
| `API_MeshType.skirtLevel` | 2 | 2 | SetElementFields, ModifyMeshes |
| `API_MeshType.materialsChained` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.cutFillPen` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.cutFillBackgroundPen` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.sectContPen` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.useFloorFill` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.floorFillPen` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.floorFillBGPen` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.useLocalOrigo` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.fillAngle` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.levelLines.nSubLines` | 2 | 2 | ModifyMeshes, CreateMeshes |
| `API_ElementMemo.meshLevelCoords` | 2 | 2 | ModifyMeshes, CreateMeshes |
| `API_ElementMemo.meshLevelEnds` | 2 | 2 | ModifyMeshes, CreateMeshes |
| `API_DrawingType.customNumber` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.isInNumbering` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.includeInAutoTextsAndIES` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.hasBorderLine` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.borderSize` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.colorMode` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.isTransparentBk` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.rasterizeDPI` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.libInd` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.previewMode` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.useUniformTextFormat` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.textSize` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.flipped` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_DrawingType.title.useUniformSymbolPens` | 2 | 2 | SetDetailsOfElements, SetElementFields |
| `API_HotlinkType.skipNested` | 2 | 2 | SetElementFields, ChangeHotlinkInstances |
| `API_HotlinkType.suspendFixAngle` | 2 | 2 | SetElementFields, ChangeHotlinkInstances |
| `API_HotlinkType.ignoreTopFloorLinks` | 2 | 2 | SetElementFields, ChangeHotlinkInstances |
| `API_HotlinkType.relinkWallOpenings` | 2 | 2 | SetElementFields, ChangeHotlinkInstances |
| `API_HotlinkType.adjustLevelDiffs` | 2 | 2 | SetElementFields, ChangeHotlinkInstances |
| `API_StairTreadType.nosingType` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairTreadType.nosingValue` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairTreadType.nosingSlant` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairTreadType.offset` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairTreadType.thickness` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairTreadType.zOffset` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRiserType.riserPosition` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRiserType.crossSect` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRiserType.angle` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRiserType.offset` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRiserType.thickness` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.stepNum` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.riserHeight` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.totalHeight` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.topOffset` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.treadDepthLocked` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.totalHeightLocked` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.extraTopTread` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.extraBottomTread` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.walkingLinePosition` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.walkingLineOffset` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.walkLineSymbPos` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.numberingType` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.uniformFinish` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.uniformMonolithAttributes` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.uniformDrainings` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.baselinePosition` | 2 | 4 | SetElementFields, SolveStairBaseline, RecreateStairs, CreateStairs |
| `API_StairType.baselineOffset` | 2 | 4 | SetElementFields, SolveStairBaseline, RecreateStairs, CreateStairs |
| `API_StairType.inputDirection` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_CutPlaneType.segment.nMainCoord` | 2 | 2 | CreateSections, CreateElevations |
| `API_CutPlaneType.segment.nDepthCoord` | 2 | 2 | CreateSections, CreateElevations |
| `API_InteriorElevationType.cutPlShow` | 2 | 2 | SetElementFields, SetInteriorElevationsDetails |
| `API_InteriorElevationType.storyToShowOn` | 2 | 2 | SetElementFields, SetInteriorElevationsDetails |
| `API_InteriorElevationType.useCommonMarker` | 2 | 2 | SetElementFields, SetInteriorElevationsDetails |
| `API_InteriorElevationType.markerPen` | 2 | 2 | SetElementFields, SetInteriorElevationsDetails |
| `API_InteriorElevationType.markerFont` | 2 | 2 | SetElementFields, SetInteriorElevationsDetails |
| `API_InteriorElevationType.markerSize` | 2 | 2 | SetElementFields, SetInteriorElevationsDetails |
| `API_InteriorElevationType.markerTextSize` | 2 | 2 | SetElementFields, SetInteriorElevationsDetails |
| `API_ElementMemo.sectionSegmentDepthCoords` | 2 | 2 | CreateSections, CreateElevations |
| `API_SectionSegment.horizRange` | 2 | 4 | CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.cutPlShow` | 2 | 4 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_CutPlaneType.storyToShowOn` | 2 | 4 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_CutPlaneType.markerShow` | 2 | 4 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_CutPlaneType.linkData.customMarker` | 2 | 4 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_CutPlaneType.linkData.referringLevel` | 2 | 4 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_StairStructureType.bottomType` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairStructureType.thickness` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairStructureType.horizontalThickness` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.stairDisplayType` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.structureVisibility` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.treadDepthMinValue` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.treadDepthMinApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.treadDepthMaxValue` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.treadDepthMaxApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.ruleMinApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.ruleMaxApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.riserPlusGoingMinApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.riserPlusGoingMaxApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.riserGoingRatioMinApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData.riserGoingRatioMaxApplied` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.treadNum` | 2 | 2 | SetElementFields, RecreateStairs |
| `API_ShellType.defEdgeType` | 2 | 3 | SetElementFields, ModifyShells, CreateShells |
| `API_ShellShapeData.coords` | 2 | 2 | ModifyShells, CreateShells |
| `API_ShellShapeData.pends` | 2 | 2 | ModifyShells, CreateShells |
| `API_ShellShapeData.bodyFlags` | 2 | 2 | ModifyShells, CreateShells |
| `API_ShellShapeData.parcs` | 2 | 2 | ModifyShells, CreateShells |
| `API_RuledShellData.morphingRule` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.revolutionAngle` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.distortionAngle` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.segmentType` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.segmentsByCircle` | 2 | 2 | ModifyShells, CreateShells |
| `API_ElementMemo.shellContours` | 2 | 2 | ModifyShells, CreateShells |
| `API_ShellBaseType.materialsChained` | 2 | 2 | ModifyRoofs, ModifyShells |
| `API_RoofType.u.polyRoof.eavesOverHang` | 2 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_RoofType.u.polyRoof.levelNum` | 2 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_LinkToSettings.homeStoryDifference` | 2 | 6 | ModifyObjects, ModifyLamps, CreateMorphs, ModifyMorphs, CreateObjects, CreateLamps |
| `API_MorphType.displayOption` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.viewDepthLimitation` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.cutLinePen` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.uncutLinePen` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.overheadLinePen` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.useCoverFillType` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.outlineContourDisplay` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.coverFillPen` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.coverFillBGPen` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.use3DHatching` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.useDistortedCoverFill` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.textureProjectionType` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_CurtainWallType.nSegments` | 2 | 3 | RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_CWPanelType.objectType` | 2 | 2 | SetElementFields, ModifyCurtainWallPanels |
| `API_CWFrameType.cutLinePen` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CWFrameType.useOwnMaterial` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_CWFrameType.connPriority` | 2 | 2 | SetElementFields, ModifyCurtainWalls |
| `API_RailingRailConnectionType.type` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailConnectionType.baseConnection` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.type` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.fixtureConnection` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.secondExtrusionMode` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.baseConnection` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.firstExtrusionOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.firstExtrusionLength` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.filletRadius` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.arcAngleMode` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.arcAngle` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.arcRadius` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.secondExtrusionLength` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingRailEndType.thirdExtrusionLength` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.height` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.yOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.refLineLocation` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.zOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defToprail.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.unifyPatterns` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.isStatic` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.postOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.elevation` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.tiltedPost` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.autoConnectionOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.connectionOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.endingOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.visiblePostNum` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.nVertices` | 2 | 1 | RecreateRailings |
| `API_RailingNodeType.postOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.elevation` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.unifyPatterns` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.tiltedPost` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.autoConnectionOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.connectionOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingNodeType.endingOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_ExtendedPenType.penIndex` | 2 | 5 | SetDetailsOfElements, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_ObjectType.pos.x` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.pos.y` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.level` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.useObjPens` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.useObjLtypes` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.useObjMaterials` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.useObjSectAttrs` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.reflected` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.isAutoOnStoryVisibility` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.lightIsOn` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_ObjectType.visibility.showRelAbove` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_ObjectType.visibility.showRelBelow` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_ObjectType.linkToSettings.homeStoryDifference` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_ObjectType.linkToSettings.newCreationMode` | 2 | 5 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps |
| `API_AngleDimensionType.onlyDimensionText` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.textPos` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.textWay` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.witnessForm` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.witnessVal` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.markerData.markerType` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.markerData.markerPen` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_AngleDimensionType.markerData.markerSize` | 2 | 4 | ModifyAngleDimensions, SetElementFields, RecreateAngleDimensions, CreateAngleDimensions |
| `API_NoteType.just` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.rowAnchor` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.anchorPoint` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.useLeaderLine` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.anchorAtTextEnd` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.leaderPen` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.leaderLineType` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.leaderShape` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.noteAngle` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.opaque` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.frame` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.backgroundPen` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.framePen` | 2 | 11 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_NoteType.contentUStr` | 2 | 3 | ModifyLevelDimensions, ModifyAssociativeDimensions, CreateLevelDimensions |
| `API_RadialDimensionType.base.base.inIndex` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.base.base.line` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.linPen` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.markerData.markerType` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.markerData.markerPen` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.markerData.markerSize` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.note.noteSize` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.note.notePen` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.textPos` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.textWay` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.note.contentType` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.showOrigo` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.onlyDimensionText` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.prefix` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_DimensionType.ed_origin` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.nDimElem` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimensionType.linPen` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defNote.noteSize` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defNote.notePen` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defNote.frame` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defWitnessForm` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defWitnessVal` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.onlyDimensionText` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.detailedHoleDim` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.nominalHoleDim` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.textFillOrder` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.clipDimensionLine` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.clipWitnessLine` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_ElementMemo.dimElems` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_NoteType.contentType` | 2 | 3 | ModifyLevelDimensions, ModifyAssociativeDimensions, CreateLevelDimensions |
| `API_DimensionType.defWitnessOverrideExtension` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defWitnessExtensionLinePen` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defWitnessExtensionLineType` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defWitnessExtensionGap` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.defWitnessExtensionGapSize` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.dimLayout` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.placeUnderEnabled` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.pushNeighborEnabled` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.advanced` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.markerData.markerType` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.markerData.markerPen` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.markerData.markerSize` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.ed_dimForm` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.ed_arrowAng` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.ed_needPlus` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimensionType.ed_circleLevelDimensionFill` | 2 | 5 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_ElementMemo.paragraphs` | 2 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_TextType.font` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.faceBits` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.spacing` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.effectsBits` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.widthFactor` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.charSpaceFactor` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.anchor` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_TextType.textFrame.shapeType` | 2 | 5 | ModifyTexts, ModifyLabels, SetElementFields, CreateLabels, CreateTexts |
| `API_LabelType.font` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.faceBits` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.flipEnabled` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.nonBreaking` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.textSize` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.useBgFill` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.fillBgPen` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.effectsBits` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.leaderShape` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.squareRootAngle` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.arrowData.arrowType` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.arrowData.arrowPen` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.arrowData.arrowSize` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.hideWithBaseElem` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.arrowData.arrowVisibility` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_SkylightType.anchorPoint` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.fixMode` | 2 | 3 | SetElementFields, ModifySkylights, CreateSkylights |
| `API_SkylightType.anchorLevel` | 2 | 2 | SetElementFields, RecreateSkylights |
| `API_OpeningBaseType.reflected` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.oSide` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.refSide` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjMaterials` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_WindowType.revealDepthLocation` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_WindowType.directionType` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_WindowType.fixPoint` | 2 | 5 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_AssemblySegmentSchemeData.lengthType` | 2 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_AssemblySegmentSchemeData.fixedLength` | 2 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_AssemblySegmentSchemeData.lengthProportion` | 2 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_ColumnSegmentType.venType` | 2 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_ColumnSegmentType.materialsChained` | 2 | 2 | SetElementFields, ModifyColumns |
| `API_AssemblySegmentCutData.cutType` | 2 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_AssemblySegmentCutData.customAngle` | 2 | 4 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_ZoneType.show_found_poly` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.useStampPens` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.pen` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.reducePercent` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.oneMat` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.useContourLine` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.floorContLPen` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.useFloorFill` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.floorFillPen` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.floorFillBGPen` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.use3DHatching` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.useLocalOrigo` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.fillAngle` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_BeamSegmentType.materialsChained` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.holeType` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.holeContureOn` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.holeWidth` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.holeHeight` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_BeamType.holeLevel` | 2 | 3 | SetElementFields, ModifyBeams, CreateBeams |
| `API_LabelType.u.text.nLine` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_ExtendedPenType.colorOverridePenIndex` | 2 | 5 | SetDetailsOfElements, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_ParagraphType.just` | 2 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_ParagraphType.spacing` | 2 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_ParagraphType.eolPos` | 2 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_ZoneType.linkToSettings.homeStoryDifference` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.locOrigo.x` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_ZoneType.locOrigo.y` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetElementFields |
| `API_OpeningType.extrusionGeometryData.parameters.anchorAltitude` | 2 | 2 | SetDetailsOfElements, ModifyOpenings |
| `API_LabelType.u.text.charCode` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_OpeningExtrusionParameters.anchorAltitude` | 2 | 2 | CreateOpenings, ModifyOpenings |
| `API_LineType.startArrowData.arrowVisibility` | 2 | 2 | SplitElements, SetElementFields |
| `API_LineType.endArrowData.arrowVisibility` | 2 | 2 | SplitElements, SetElementFields |
| `API_QuantityPar.minOpeningSize` | 2 | 1 | GetQuantitiesOfElements |
| `API_Quantities.elements` | 2 | 1 | GetQuantitiesOfElements |
| `API_Quantities.composites` | 2 | 1 | GetQuantitiesOfElements |
| `API_PolyLineType.linePen.penIndex` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.linePen.colorOverridePenIndex` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.penWeight` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.startArrowData.arrowType` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.startArrowData.arrowVisibility` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.startArrowData.arrowPen` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.startArrowData.arrowSize` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.endArrowData.arrowType` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.endArrowData.arrowVisibility` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.endArrowData.arrowPen` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.endArrowData.arrowSize` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_PolyLineType.linkedArrowAttributes` | 2 | 3 | ModifyPolylines, SetElementFields, CreatePolylines |
| `API_ObjectType.pos` | 2 | 5 | ModifyObjects, ModifyLamps, ModifyChangeMarkers, CreateObjects, CreateLamps |
| `API_ElementMemo.pictHdl` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_LabelType.u.symbol.useObjPens` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.useObjLtypes` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.useObjMaterials` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.useObjSectAttrs` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.visibility.showOnHome` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.visibility.showAllAbove` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.visibility.showAllBelow` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.isAutoOnStoryVisibility` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.linkToSettings.newCreationMode` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.lightIsOn` | 2 | 3 | ModifyLabels, SetElementFields, CreateLabels |
| `API_LabelType.begC.x` | 2 | 2 | SetElementFields, CreateLabels |
| `API_LabelType.begC.y` | 2 | 2 | SetElementFields, CreateLabels |
| `API_LabelType.endC.x` | 2 | 2 | SetElementFields, CreateKeynoteLabels |
| `API_LabelType.endC.y` | 2 | 2 | SetElementFields, CreateKeynoteLabels |
| `API_LabelType.u.symbol.fixPoint` | 2 | 2 | SetElementFields, CreateLabels |
| `API_LabelType.u.symbol.fixedAngle` | 2 | 2 | SetElementFields, CreateLabels |
| `API_LevelDimensionType.note2.noteSize` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note2.notePen` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note2.noteFont` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note2.faceBits` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note1.content` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_LevelDimensionType.note2.content` | 2 | 3 | ModifyLevelDimensions, SetElementFields, CreateLevelDimensions |
| `API_WallType.rLinInd` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.rLinEndInd` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.refInd` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.refEndInd` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.oppInd` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_WallType.oppEndInd` | 2 | 3 | SetElementFields, ModifyWalls, CreateWalls |
| `API_ColumnType.origoPos.x` | 2 | 2 | SetElementFields, CreateColumns |
| `API_ColumnType.origoPos.y` | 2 | 2 | SetElementFields, CreateColumns |
| `API_WindowType.openingBase.subFloorThickness` | 2 | 2 | SetElementFields, ApplyFavoritesToElements |
| `API_WindowType.openingBase.lookId` | 2 | 3 | SetElementFields, RecreateWindows, RecreateDoors |
| `API_RoofType.shellBase.materialsChained` | 2 | 2 | SetElementFields, ModifyRoofs |
| `API_RoofType.shellBase.level` | 2 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_RoofType.shellBase.thickness` | 2 | 3 | SetElementFields, CreateRoofs, ModifyRoofs |
| `API_RoofType.shellBase.cutBodyType` | 2 | 2 | SetElementFields, ModifyRoofs |
| `API_RoofType.u.planeRoof.posSign` | 2 | 2 | SetElementFields, CreateRoofs |
| `API_MeshType.visibilityCont.showOnHome` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityCont.showAllAbove` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityCont.showAllBelow` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityCont.showRelAbove` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityCont.showRelBelow` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityFill.showOnHome` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityFill.showAllAbove` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityFill.showAllBelow` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityFill.showRelAbove` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.visibilityFill.showRelBelow` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.levelLines.nCoords` | 2 | 2 | ModifyMeshes, CreateMeshes |
| `API_MeshType.locOrigo.x` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_MeshType.locOrigo.y` | 2 | 3 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_RadialDimensionType.note.content` | 2 | 3 | SetElementFields, ModifyRadialDimensions, CreateRadialDimensions |
| `API_RadialDimensionType.base.base.special` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.base.base.node_id` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.base.base.node_status` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.base.base.node_typ` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.base.loc3D.x` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.base.loc3D.y` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_RadialDimensionType.base.loc3D.z` | 2 | 2 | SetElementFields, CreateRadialDimensions |
| `API_AngleDimensionType.note.fixPos` | 2 | 2 | SetElementFields, RecreateAngleDimensions |
| `API_AngleDimensionType.note.useLeaderLine` | 2 | 2 | SetElementFields, RecreateAngleDimensions |
| `API_LabelType.midC.x` | 2 | 2 | SetElementFields, CreateKeynoteLabels |
| `API_LabelType.midC.y` | 2 | 2 | SetElementFields, CreateKeynoteLabels |
| `API_LabelType.createAtDefaultPosition` | 2 | 2 | SetElementFields, CreateLabels |
| `API_SplineType.autoSmooth` | 2 | 2 | SetElementFields, CreateSplines |
| `API_PictureType.storageFormat` | 2 | 2 | SetElementFields, CreatePictures |
| `API_CutPlaneType.segment.linePen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.textPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.sectPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.sectFillPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.sectFillBGPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.markerSize` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.begMark` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.endMark` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.relativeToStory` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.useElemPens` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.begLine` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.middleLine` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.endLine` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.lineLength` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.vertMin` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.vertMax` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.textSize` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shadFillPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shadFillBGPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.limitLinePen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.continuous` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.sunAngXY` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.sunAngZ` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.modelUseElemPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.distAreaUseElemPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.modelElemPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.distAreaElemPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.distAreaUncutSurfBGPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.distAreaUseUncutSurfFill` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.markedDistArea` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.modelUncutSurfBGPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.modelUseUncutSurfFill` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.transparency` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shLinePen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shMarkerPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shUseSymbolPens` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shLeftMarkerOn` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shRightMarkerOn` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shLineOn` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shLeftMarkerOffset` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shRightMarkerOffset` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shMarkerTextSize` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.shMarkerSize` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_CutPlaneType.segment.boundaryPen` | 2 | 5 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails |
| `API_InteriorElevationType.segment.ieCreationSegmentHorizontalOffset` | 2 | 2 | SetElementFields, CreateInteriorElevations |
| `API_InteriorElevationType.segment.ieCreationSegmentDepth` | 2 | 2 | SetElementFields, CreateInteriorElevations |
| `API_WorksheetType.detailName` | 2 | 2 | SetElementFields, RenameNavigatorItem |
| `API_WorksheetType.detailIdStr` | 2 | 2 | SetElementFields, RenameNavigatorItem |
| `API_CWPanelType.pen` | 2 | 2 | SetElementFields, ModifyCurtainWallPanels |
| `API_CWPanelType.cutLinePen` | 2 | 2 | SetElementFields, ModifyCurtainWallPanels |
| `API_ShellType.shellBase.materialsChained` | 2 | 2 | SetElementFields, ModifyShells |
| `API_ShellType.shellBase.cutBodyType` | 2 | 2 | SetElementFields, ModifyShells |
| `API_ShellType.shellBase.compositionPriority` | 2 | 3 | SetElementFields, ModifyShells, CreateShells |
| `API_ShellType.u.extrudedShell.shapeDirection.x` | 2 | 3 | SetElementFields, ModifyShells, CreateShells |
| `API_ShellType.u.extrudedShell.shapeDirection.y` | 2 | 3 | SetElementFields, ModifyShells, CreateShells |
| `API_MorphType.cutFillPen` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MorphType.cutFillBackgroundPen` | 2 | 3 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_SkylightType.openingBase.lookId` | 2 | 2 | SetElementFields, RecreateSkylights |
| `API_StairType.relativeTopStory` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.treadDepth` | 2 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.rules.treadDepthMaxValue` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.treadDepthMinApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.treadDepthMaxApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.ruleMinApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.ruleMaxApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.riserGoingRatioMinApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.riserGoingRatioMaxApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.riserPlusGoingMinApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rules.riserPlusGoingMaxApplied` | 2 | 2 | SetElementFields, ModifyStairs |
| `API_StairType.rcpdLayout.showNumbering` | 2 | 2 | SetElementFields, CreateStairs |
| `API_StairType.rcpdLayout.showUpDownText` | 2 | 2 | SetElementFields, CreateStairs |
| `API_RailingType.defNode.defPost.verticalPosition.bottomRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.defPost.verticalPosition.topRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defNode.visiblePostNum` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defSegment.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defSegment.relativeSkewingAngle` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defSegment.refLineLocation` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defSegment.yOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defSegment.zOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defSegment.slantAngle` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingType.defSegment.skewAngle` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPostType.verticalPosition.bottomRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPostType.verticalPosition.topRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingInnerPostType.verticalPosition.bottomRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingInnerPostType.verticalPosition.topRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingInnerPostType.horizontalPosition.position` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingInnerPostType.horizontalPosition.isStretchable` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.frame.yOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.frame.zTopOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.frame.zBottomOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.frame.xBeginOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.frame.xEndOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.frame.verticalPosition.bottomRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.frame.verticalPosition.topRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.distribution.type` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.distribution.alignment` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.distribution.length` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.distribution.patternAmount` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.defBaluster.horizontalPosition.position` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingBalusterSetType.defBaluster.horizontalPosition.isStretchable` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.frame.yOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.frame.zTopOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.frame.zBottomOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.frame.xBeginOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.frame.xEndOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.frame.verticalPosition.bottomRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType.frame.verticalPosition.topRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defPanel.visible` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defBalusterSet.defBaluster.horizontalPosition.position` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defBalusterSet.defBaluster.horizontalPosition.isStretchable` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defInnerPost.doublePostOffset` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defInnerPost.verticalPosition.bottomRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defInnerPost.verticalPosition.topRailIndex` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defInnerPost.horizontalPosition.position` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defInnerPost.horizontalPosition.isStretchable` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType.defPattern.defInnerPost.postNum` | 2 | 2 | SetElementFields, ModifyRailings |
| `API_SubElement.subElem.object.pen` | 2 | 5 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors |
| `API_StairType.tread[role].isCustom` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.tread[role].libId` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.riser[role].libId` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairType.structure[role][side].libId` | 2 | 4 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_ElementMemo.polyZCoords` | 2 | 1 | RecreateRailings |
| `API_MorphType.tranmat` | 2 | 2 | CreateMorphs, ModifyMorphs |
| `API_DimElem.witnessForm` | 2 | 4 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimElem.witnessVal` | 2 | 4 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimElem.witnessOverrideExtension` | 2 | 4 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimElem.witnessExtensionLinePen` | 2 | 4 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimElem.witnessExtensionGap` | 2 | 4 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimElem.witnessExtensionGapSize` | 2 | 4 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DimElem.base.base.line` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimElem.base.base.inIndex` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimElem.base.base.special` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimElem.base.base.node_typ` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimElem.base.base.node_status` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimElem.base.base.node_id` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimElem.base.base.typeID` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_ElementMemo.contourIDs` | 2 | 2 | ModifySlabs, ModifyRoofs |
| `API_ShellContourData.id` | 2 | 2 | ModifyShells, CreateShells |
| `API_LibPart.isTemplate` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPart.isPlaceable` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPartDetails.object.autoHotspot` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPart.platformSign` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPartSection.subIdent` | 2 | 2 | GetLibraryPartSection, UpdateLibraryPartSections |
| `API_NavigatorSet.wantsExtraInfo` | 2 | 2 | PublishPublisherSet, GetPublisherSets |
| `API_NavigatorView.tr.tmx` | 2 | 2 | SetViewSettings, SetViewRotation |
| `API_NavigatorItem.customUiId` | 2 | 2 | CreateViewsInViewMap, RenameNavigatorItem |
| `API_RegularizedPoly.needVertexAncestry` | 2 | 2 | RegularizePolygons, RegularizePolylines |
| `API_RegularizedPoly.needEdgeAncestry` | 2 | 2 | RegularizePolygons, RegularizePolylines |
| `API_RegularizedPoly.coords` | 2 | 2 | RegularizePolygons, RegularizePolylines |
| `API_RegularizedPoly.pends` | 2 | 2 | RegularizePolygons, RegularizePolylines |
| `API_RegularizedPoly.parcs` | 2 | 2 | RegularizePolygons, RegularizePolylines |
| `API_HotlinkNode.name` | 2 | 2 | CreateHotlinkNodes, MergeFile |
| `API_HotlinkNode.type` | 2 | 2 | CreateHotlinkNodes, MergeFile |
| `API_StoryCmdType.elevation` | 2 | 2 | SetStories, ModifyStory |
| `API_StoryCmdType.dispOnSections` | 2 | 2 | InsertStory, ModifyStory |
| `API_HotlinkNode.storyRangeType` | 2 | 2 | CreateHotlinkNodes, MergeFile |
| `API_HotlinkNode.refFloorInd` | 2 | 2 | CreateHotlinkNodes, MergeFile |
| `API_PropertyDefinition.defaultValue.hasExpression` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_PropertyDefinition.defaultValue.basicValue.variantStatus` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_Variant.type` | 2 | 3 | SetPropertyValuesOfElements, CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_SingleEnumerationVariant.displayVariant.type` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_SingleEnumerationVariant.keyVariant.type` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_PropertyDefinition.defaultValue.basicValue.singleVariant.variant.type` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |

## 6. Every struct: fields, writers, readers (407)

| Struct | Fields | Written by (commands) | Read only by (commands) | Fields with 2+ writer functions | Writer commands |
|---|---|---|---|---|---|
| `API_Attribute` | 95 | 192 | 2 | 8 | Set3DCutPlanes, Get3DCutPlanes, Get3DDocumentSettings, Set3DDocumentSettings, GetAttributesByType, ImportAttributesFromProject, GetBuildingMaterialPhysicalProperties, GetLayerCombinations, GetCurrentLayerCombination, ActivateLayerCombination, GetLines, GetFills, GetZoneCategories, GetMEPSystems, GetPenTables, GetCurrentPenTable, GetProfiles, GetComposites, GetSurfaces, GetLayers, GetBuildingMaterials, DeleteAttributes, MoveAttributesAndFolders, CreateFills, CreatePenTables, ModifyPens, ModifyLayers, CreateProfiles, CreateComposites, GetFontsByName, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetLayerOfElementDefaults, SetLayerOfElementDefaults, RenameAttributes, DuplicateAttributes, GetProfileValuesOfElements, SetClassificationsOfElements, GetDefaultDesignOption, PickAttribute, CreateDrawings, ChangeDrawingLink, GetDrawingPrimitivesOfElements, GetStoryControlPrimitives, GetShapePrimitivesOfElements, GetModelSummary, GetElementTable, GetDetailsOfElements, SetDetailsOfElements, UpdateZones, MoveElements, CopyElementsToDatabase, ElevateElements, RotateElements, MirrorElements, CopyElements, RotateCopyElements, SplitElements, ScaleElements, AlignElements, DistributeElements, Get3DGeometryOfElements, GetRoofPlanes, DeleteElements, GetQuantitiesOfElements, GetSurfaceQuantitiesOfElements, ModifyZones, ModifyPolylines, ModifyHatches, ModifyObjects, ModifyLamps, ModifyTexts, ModifyLabels, ModifyAngleDimensions, ModifyLevelDimensions, MeasureTexts, SetElementFields, SetGDLParametersOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults, ModifyRadialDimensions, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateWindows, CreateDoors, RecreateAngleDimensions, CreateOpenings, GetOpeningDetails, SetOpeningDetails, CreateMorphs, CreateRoofs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyCurtainWallClasses, ModifyRoofs, ModifyShells, GetDimensionData, ModifyColumns, ModifyWindows, ModifyDoors, ModifySkylights, ModifyOpenings, ModifyMorphs, CreateSections, ModifySections, CreateElevations, GetSectionsAndElevationsDetails, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails, CreateInteriorElevations, ModifyMeshes, GetOpeningFloorPlanParameters, SetOpeningFloorPlanParameters, GetOpeningDefault, SetOpeningDefault, PlaceOpenings, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, ModifyRailings, GetGraphicalOverrideStyleOfElements, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, CreateGridElements, CreateKeynoteLabels, GetMEPRoutingElements, GetMEPPorts, GetMEPDistributionSystems, CreateMEPRoutingElements, ModifyMEPRoutingElements, GetMEPSystemGroups, CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems, GetMEPToolDefaults, RebuildMEPRoutingElements, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, ResolveNames, GetModelViewOptions, GetViewOptions, GetViewSettings, SetViewSettings, SetElementNotificationClient, GetProjectPreferences, SetProjectPreferences, CreateHotlinkInstances, ChangeHotlinkInstances, CreateChangeMarkers, ModifyChangeMarkers, CreateBuildingMaterials, CreateLayers, CreateLayerCombinations, CreateLines, CreateZoneCategories, CreateMEPSystems, CreateSurfaces, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, GetAttributeIndexes |
| `API_WindowInfo` | 9 | 101 | 34 | 1 | ChangeWindow, CloseWindows, DeleteGhostRecords, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetDefaultDesignOption, CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout, CreateDrawings, ChangeDrawingLink, GetLayoutSettings, SetLayoutSettings, GetStoryControlPrimitives, GetModelSummary, GetPropertyValueSummary, GetElementTable, GetSectionElements, GetElementsInDrawOrder, GetElementsByType, GetAllElements, GetElementsInCreationOrder, GetDetailsOfElements, MoveElements, CopyElementsToDatabase, ElevateElements, RotateElements, MirrorElements, Get3DGeometryOfElements, DeleteElements, GetModelExtent, GetElementsByCriteria, ModifyPolylines, ModifyHatches, ModifyPictures, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateZones, RecreateSkylights, CreateMorphs, CreateSections, ModifyDetailMarkers, GetUnusedLibraryParts, CreateMEPRoutingElements, CreateMEPElements, CreateElectricalPanels, CreateElectricalDevices, CreateMEPFlexibleSegments, CreateMEPTakeOffs, GetElementConnections, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements, GetDatabases, GetGhostStorySettings, SetGhostStorySettings, GetView2DTransformations, RenameNavigatorItem, SetMasterLayoutContext, SetStories, InsertStory, DeleteStory, ModifyStory, SaveProject, SaveAsModuleFile, IFCFileOperation, MergeFile, CreateSolidElementLinks, RemoveSolidElementLinks, GetSolidElementLinks, GetTeamworkOwnersOfDatabases, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights |
| `API_Elem_Head` | 17 | 88 | 199 | 6 | CreateCameraSets, CreateCameras, GetLayerOfElementDefaults, SetLayerOfElementDefaults, ExecuteCommands, GetClassificationItemVisibility, CreateDrawings, ChangeDrawingLink, GetFieldsOfElementDefaults, SetFieldsOfElementDefaults, SetMarkerLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults, RecreateStairs, RecreateRailings, RecreateCurtainWalls, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateZones, RecreateAngleDimensions, RecreateSkylights, CreateOpenings, CreateMorphs, CreateRoofs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, CreateSections, CreateElevations, CreateInteriorElevations, CreateDetailMarkers, CreateWorksheetMarkers, CreateHotlinkInstances, MergeFile, GetLinkedPropertyObjectsOfElements, SetLinkedPropertyObjectsOfElements, CreateChangeMarkers, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, ReindexLayers, DeleteAndReplaceAttributes, SetDetailsOfElements, ApplyFavoritesToElements, CreateGridElements, CreateMEPRoutingElements, RebuildMEPRoutingElements, ChangeHotlinkInstances, ScaleElements, ModifyObjects, ModifyLamps, ModifyTexts, SolveStairBaseline, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyRoofs, ModifyColumns, ModifyMeshes, ModifyRailings, ModifyMEPRoutingElements, InsertStory, DeleteStory, CreateFavoritesFromElements, UpdateFavoritesFromElements |
| `API_ElementMemo` | 152 | 74 | 36 | 23 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, CreateBeams, SetGDLParametersOfElements, ChangeLibraryPartOfElements, SetZoneStampOfDefaults, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateZones, RecreateSkylights, CreateObjects, CreateLamps, CreateLabels, CreateSkylights, GetDefaultDesignOption, SplitElements, ModifySlabs, ModifyRoofs, CreateSlabs, CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, ModifyZones, ModifyPolylines, ModifyHatches, RecreateRailings, RecreateCurtainWalls, CreateRoofs, ModifyWalls, ModifyCurtainWalls, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreateChangeMarkers, CreatePolylines, CreateHatches, CreateSplines, CreateMeshes, CreateCurtainWalls, CreateWalls, ModifyPictures, RecreateStairs, RecreateAngleDimensions, CreateMorphs, ModifyShells, ApplyFavoritesToElements, RebuildMEPRoutingElements, CreateColumns, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateStairs, CreateShells, CreateInteriorElevations, CreateSections, CreateElevations, SolveStairBaseline, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyTexts, ModifyLabels, CreateKeynoteLabels, ModifyBeams |
| `API_LibPart` | 11 | 73 | 3 | 6 | PickLibraryPart, GetDetailsOfElements, GetRailingSegmentPatterns, GetMarkerParametersOfElements, GetGDLParametersOfLibraryParts, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults, CreateSections, CreateElevations, CreateInteriorElevations, CreateDetailMarkers, CreateWorksheetMarkers, ModifyRailings, GetFavoriteSettings, GetFavoriteDefaults, GetGridElementDefaults, GetGridElements, CreateLibraryParts, GetAvailableLibraryParts, GetLibrariesOfLibParts, GetLibraryPartTypeDetails, IsLibraryPartSubtypeOf, GetUnusedLibraryParts, GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, GetLibraryPartScripts, CopyLibraryParts, GetLibraryPartIdentities, GetLibraryPartParameterValues, SetLibraryPartPictureImages, OpenLibraryPartInEditor, CreateLibraryPart, CreateLibraryPartFromElements, InterpretGDLScript3D, UpdateLibraryPartSections, GetModelViewOptionDetails, GetPropertyObjectsOfElements, GetDescriptorsOfElements, GetLinkedPropertyObjectsOfElements, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, SetMarkerLibraryPartOfElements, AddFilesToEmbeddedLibrary, SearchLibraryParts, CreateWindows, CreateDoors, CreateZoneCategories |
| `API_NavigatorItem` | 14 | 58 | 1 | 4 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout, CreateLayoutSubset, GetLayoutSubsetSettings, ChangeLayoutSubsetSettings, CreateDrawings, ChangeDrawingLink, GetLayoutSettings, SetLayoutSettings, GetStoryControlPrimitives, GetSectionElements, CopyElementsToDatabase, ModifyPolylines, ModifyHatches, ModifyPictures, GetDatabaseIdFromNavigatorItemId, GetViewSettings, SetViewSettings, GetView2DTransformations, SetViewRotation, CreateViewsInViewMap, CreateViewMapFolder, MoveNavigatorItem, RenameNavigatorItem, DeleteNavigatorItems, ReorderNavigatorItems, GetNavigatorItemTree, GetSchedules, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights |
| `API_SubElement` | 15 | 37 | 10 | 4 | GetMarkerParametersOfElements, SetMarkerParametersOfElements, SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, CreateSections, CreateElevations, CreateInteriorElevations, CreateDetailMarkers, CreateWorksheetMarkers, CreateChangeMarkers, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights |
| `API_Attr_Head` | 6 | 35 | 5 | 3 | DeleteAttributes, ModifyLayers, GetFontsByName, GetUserDataOfAttributes, SetUserDataOfAttributes, DeleteUserDataOfAttributes, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, RenameAttributes, DuplicateAttributes, GetClassificationsOfAttributes, SetClassificationsOfAttributes, GetClassificationOfAttributesInSystem, GetClassificationItemVisibility, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, GetPropertyValuesOfAttributes, SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes, SetPropertyValueOfAttributes, GetPropertyDefinitionsOfAttributes, AddPropertyToAttributes, RemovePropertyFromAttributes, CreateLabels, CreateTexts, CreateLevelDimensions, ImportAttributesFromProject |
| `API_PolyArc` | 3 | 34 | 3 | 2 | CreateFills, GetDefaultDesignOption, ChangeDrawingLink, GetDetailsOfElements, SetDetailsOfElements, GetZoneReductions, SplitElements, GetRoofPlanes, ModifyZones, ModifyPolylines, ModifyHatches, SolveStairBaseline, RecreateStairs, RecreateRailings, RecreateZones, CreateRoofs, ModifyWalls, ModifySlabs, ModifyRoofs, ModifyShells, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, RegularizePolygons, RegularizePolylines, CreateSlabs, CreatePolylines, CreateHatches, CreateMeshes, CreateLabels, CreateWalls, CreateStairs, CreateShells |
| `API_NotifyElementType` | 3 | 34 | 1 | 1 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones, RecreateAngleDimensions, RecreateSkylights, PlaceOpenings, CreateChangeMarkers, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights |
| `API_NavigatorSet` | 8 | 26 | 0 | 2 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset, GetLayoutSubsetSettings, ChangeLayoutSubsetSettings, CreateDrawings, ChangeDrawingLink, GetLayoutSettings, SetLayoutSettings, PublishPublisherSet, GetPublisherSets, GetDatabaseIdFromNavigatorItemId, SetViewSettings, GetView2DTransformations, SetViewRotation, CloneProjectMapItemToViewMap, CreateViewsInViewMap, MoveNavigatorItem, RenameNavigatorItem, DeleteNavigatorItems, ReorderNavigatorItems, GetNavigatorItemTree, GetSchedules |
| `API_StoryVisibility` | 5 | 22 | 4 | 2 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs, ModifyObjects, ModifyLamps, CreateMorphs, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyRoofs, ModifyShells, ModifyColumns, ModifyMorphs, ModifyMeshes, ModifyRailings, CreateSlabs, CreateObjects, CreateLamps, CreateMeshes, CreateWalls |
| `API_Coord` | 2 | 21 | 99 | 2 | ShowNotificationBubble, CreateDrawings, ChangeDrawingLink, GetDetailsOfElements, SplitElements, ModifyHatches, ModifyPictures, ModifyLabels, RecreateAngleDimensions, ModifyWalls, ModifySlabs, ModifyRoofs, CreateSections, ModifySections, CreateElevations, CreateLibraryPartFromElements, CreateChangeMarkers, CreatePictures, CreateAngleDimensions, CreateRadialDimensions, ModifyCurtainWalls |
| `API_RGBColor` | 3 | 20 | 7 | 0 | Create3DStyles, Change3DStyles, SetPens, CreatePenTables, ModifyPens, SetDetailsOfElements, GetRoomImage, ModifyHatches, ModifyObjects, ModifyLamps, CreateGraphicalOverrideRule, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, SetGhostStorySettings, SetProjectPreferences, CreateZoneCategories, CreateSurfaces, CreateHatches, CreateObjects, CreateLamps |
| `API_FontType` | 2 | 19 | 0 | 1 | GetFontsByName, GetDetailsOfElements, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, GetDimensionData, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, CreateLabels, CreateTexts, CreateLevelDimensions |
| `API_EditPars` | 9 | 17 | 0 | 3 | SetDetailsOfElements, MoveElements, CopyElementsToDatabase, ElevateElements, RotateElements, MirrorElements, CopyElements, RotateCopyElements, SplitElements, ScaleElements, AlignElements, DistributeElements, ModifyObjects, ModifyLamps, ModifyLabels, CreateObjects, CreateLamps |
| `API_Polygon` | 3 | 17 | 4 | 3 | CreateFills, SetDetailsOfElements, SplitElements, ModifyZones, ModifyPolylines, ModifyHatches, CreateRoofs, ModifyRoofs, ModifyShells, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, CreatePolylines, CreateHatches, CreateMeshes, CreateShells |
| `API_OverriddenAttribute` | 2 | 16 | 3 | 2 | ModifyStairs, RecreateStairs, CreateMorphs, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWallClasses, ModifyRoofs, ModifyShells, ModifyColumns, ModifyMeshes, CreateSlabs, CreateMeshes, CreateWalls, CreateBeams, CreateStairs |
| `API_ObjectType` | 48 | 12 | 47 | 32 | ModifyObjects, ModifyLamps, SetElementFields, CreateObjects, CreateLamps, ChangeLibraryPartOfElements, CreateGridElements, ModifyLabels, ModifyDetailMarkers, CreateLabels, SetGDLParametersOfElements, ModifyChangeMarkers |
| `API_AddParType` | 13 | 12 | 17 | 1 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, ModifyObjects, ModifyLamps, SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateGridElements, CreateLibraryParts, CreateObjects, CreateLamps |
| `API_StoryCmdType` | 6 | 12 | 0 | 5 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories, InsertStory, DeleteStory, ModifyStory, IFCFileOperation, CreateZones, CreateRailings |
| `API_Coord3D` | 3 | 12 | 103 | 3 | GetArcFromUser, GetDetailsOfElements, CopyElementsToDatabase, ModifyLabels, ModifyShells, GetMEPRoutingElements, GetElementConnections, ChangeHotlinkInstances, ModifyObjects, ModifyLamps, CreateObjects, CreateLamps |
| `API_WindowType` | 50 | 11 | 48 | 21 | SetElementFields, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ChangeLibraryPartOfElements, SetGDLParametersOfElements, ApplyFavoritesToElements, SplitElements, RecreateWindows, RecreateDoors |
| `API_NoteType` | 38 | 11 | 3 | 15 | ModifyAngleDimensions, ModifyLevelDimensions, ModifyRadialDimensions, RecreateAngleDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions |
| `API_PolyLineType` | 26 | 9 | 7 | 17 | SetDetailsOfElements, ModifyPolylines, SetElementFields, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines, SplitElements |
| `API_Property` | 20 | 9 | 27 | 3 | GetAllProperties, SetPropertyValuesOfElements, SetPropertyValuesOfElementDefaults, SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements, CheckPropertyValues, SearchProperties |
| `API_HatchOrientation` | 10 | 9 | 2 | 1 | SetDetailsOfElements, ModifyHatches, CreateMorphs, ModifySlabs, ModifyRoofs, ModifyShells, ModifyMorphs, CreateSlabs, CreateHatches |
| `API_AttributeFolder` | 3 | 9 | 0 | 1 | GetAttributesByType, CreateAttributeFolders, DeleteAttributeFolders, RenameAttributeFolders, MoveAttributesAndFolders, ReindexLayers, ReindexAttributes, DuplicateAttributes, PickAttributeFolder |
| `API_Tranmat` | 1 | 9 | 12 | 1 | Set3DProjectionSettings, RecreateCurtainWalls, SetOpeningDetails, ModifyShells, CreateHotlinkInstances, ChangeHotlinkInstances, MergeFile, CreateCurtainWalls, CreateShells |
| `API_LineType` | 24 | 8 | 8 | 7 | SetDetailsOfElements, SetElementFields, SplitElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_Component3D` | 23 | 8 | 0 | 2 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements, Get3DModelCounts, GetTextureCoordinates |
| `API_CutPlaneType` | 100 | 7 | 12 | 60 | SetElementFields, CreateSections, CreateElevations, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails, ModifySections, RenameNavigatorItem |
| `API_SkylightType` | 40 | 7 | 46 | 16 | SetElementFields, ModifySkylights, CreateSkylights, ChangeLibraryPartOfElements, RecreateSkylights, SetGDLParametersOfElements, ApplyFavoritesToElements |
| `API_TextType` | 34 | 7 | 3 | 24 | GetDetailsOfElements, SetElementFields, SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_NavigatorView` | 31 | 7 | 0 | 2 | CreateDrawings, ChangeDrawingLink, GetViewSettings, SetViewSettings, GetView2DTransformations, SetViewRotation, CreateViewsInViewMap |
| `API_ArcType` | 26 | 7 | 9 | 9 | SetDetailsOfElements, SetElementFields, CreateArcs, CreateCircles, CreatePolylines, CreateLineElements, CreateSplines |
| `API_SplineType` | 18 | 7 | 7 | 4 | SetDetailsOfElements, SetElementFields, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_StairType` | 887 | 6 | 9 | 42 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs, ApplyFavoritesToElements |
| `API_LabelType` | 119 | 6 | 42 | 62 | ModifyLabels, SetElementFields, CreateLabels, CreateKeynoteLabels, ChangeLibraryPartOfElements, SetDetailsOfElements |
| `API_WallType` | 70 | 6 | 13 | 51 | SetElementFields, ModifyWalls, CreateWalls, SetDetailsOfElements, SplitElements, ApplyFavoritesToElements |
| `API_ZoneType` | 51 | 6 | 17 | 32 | SetDetailsOfElements, ModifyZones, SetElementFields, SetZoneStampOfDefaults, ChangeLibraryPartOfElements, RecreateZones |
| `API_OpeningBaseType` | 27 | 6 | 1 | 14 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_AnalyticalMemberPartRef` | 9 | 6 | 6 | 0 | SetAnalyticalReleases, GetLCSOfAnalyticalMembers, GetAnalyticalMemberPartGeometries, CreateAnalyticalSupports, CreateAnalyticalLinks, CreateAnalyticalLoads |
| `API_LinkToSettings` | 2 | 6 | 2 | 1 | ModifyObjects, ModifyLamps, CreateMorphs, ModifyMorphs, CreateObjects, CreateLamps |
| `API_DimensionType` | 109 | 5 | 17 | 39 | SetElementFields, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_ElevationType` | 99 | 5 | 2 | 2 | SetElementFields, CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_HatchType` | 78 | 5 | 8 | 20 | SetDetailsOfElements, ModifyHatches, SetElementFields, CreateHatches, SplitElements |
| `API_BeamType` | 69 | 5 | 8 | 43 | CreateBeams, SetElementFields, ModifyBeams, ScaleElements, SplitElements |
| `API_DrawingType` | 62 | 5 | 10 | 38 | SetDetailsOfElements, SetElementFields, CreateDrawings, ChangeDrawingLink, RenameNavigatorItem |
| `API_StairStructureType` | 52 | 5 | 9 | 3 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs, SetElementFields |
| `API_DetailType` | 25 | 5 | 8 | 8 | SetElementFields, ModifyDetailMarkers, CreateDetailMarkers, CreateWorksheetMarkers, RenameNavigatorItem |
| `API_ParagraphType` | 17 | 5 | 1 | 3 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_StairTreadType` | 13 | 5 | 3 | 6 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRiserType` | 11 | 5 | 3 | 5 | SetElementFields, SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_ModelViewOptionsType` | 6 | 5 | 0 | 2 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `API_Box3D` | 6 | 5 | 3 | 6 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, CreateLabels |
| `API_UserData` | 4 | 5 | 4 | 4 | SetUserDataOfAttributes, DeleteUserDataOfAttributes, SetElementUserData, SetUserDataOfGroups, CreateElementSets |
| `API_ArrowData` | 4 | 5 | 0 | 0 | ModifyPolylines, CreatePolylines, CreateLineElements, CreateArcs, CreateSplines |
| `API_ParamOwnerType` | 4 | 5 | 0 | 2 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_ConstraintPars` | 3 | 5 | 0 | 0 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `API_ExtendedPenType` | 2 | 5 | 3 | 2 | SetDetailsOfElements, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_LibPartSection` | 2 | 5 | 1 | 2 | CreateLibraryParts, CreateLibraryPartFromElements, InterpretGDLScript3D, GetLibraryPartSection, UpdateLibraryPartSections |
| `API_CurtainWallType` | 194 | 4 | 38 | 28 | SetElementFields, ModifyCurtainWalls, RecreateCurtainWalls, CreateCurtainWalls |
| `API_AngleDimensionType` | 123 | 4 | 7 | 17 | SetElementFields, RecreateAngleDimensions, ModifyAngleDimensions, CreateAngleDimensions |
| `API_LevelDimensionType` | 93 | 4 | 15 | 25 | SetElementFields, GetDetailsOfElements, ModifyLevelDimensions, CreateLevelDimensions |
| `API_SectionSegment` | 81 | 4 | 7 | 1 | SetInteriorElevationsDetails, CreateSections, CreateElevations, SetSectionsAndElevationsDetails |
| `API_RadialDimensionType` | 70 | 4 | 6 | 24 | SetElementFields, GetDetailsOfElements, ModifyRadialDimensions, CreateRadialDimensions |
| `API_ColumnType` | 62 | 4 | 7 | 40 | ModifyColumns, SetElementFields, CreateColumns, ApplyFavoritesToElements |
| `API_SlabType` | 55 | 4 | 9 | 26 | SetElementFields, ModifySlabs, CreateSlabs, GetDefaultDesignOption |
| `API_CWFrameType` | 49 | 4 | 43 | 9 | SetElementFields, ModifyCurtainWallFrames, ModifyCurtainWallClasses, ModifyCurtainWalls |
| `API_DimElem` | 40 | 4 | 1 | 13 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_StairLayoutData` | 34 | 4 | 1 | 0 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairRulesData` | 30 | 4 | 1 | 10 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_MonolithStairStructData` | 25 | 4 | 1 | 0 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_HotlinkType` | 23 | 4 | 5 | 7 | ChangeHotlinkInstances, SetElementFields, CreateHotlinkInstances, MergeFile |
| `API_AttributeDefExt` | 18 | 4 | 12 | 0 | CreateComposites, CreateProfiles, CreateFills, CreatePenTables |
| `API_AssemblySegmentData` | 13 | 4 | 4 | 12 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_LayoutInfo` | 12 | 4 | 0 | 4 | CreateLayout, SetLayoutSettings, GetLayoutSettings, RenameNavigatorItem |
| `API_StairStructureDrainingData` | 7 | 4 | 1 | 0 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_ChangeParamType` | 5 | 4 | 0 | 4 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_StairHeadroomData` | 4 | 4 | 1 | 0 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_SideStairStructData` | 3 | 4 | 1 | 0 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_StairStructureComponentSettingsVisibilityOnStory` | 3 | 4 | 1 | 0 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_GetParamsType` | 3 | 4 | 2 | 1 | SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateWindows, CreateDoors |
| `API_StairStructureComponentSettingsVisibility` | 2 | 4 | 1 | 0 | SolveStairBaseline, ModifyStairs, RecreateStairs, CreateStairs |
| `API_AssemblySegmentCutData` | 2 | 4 | 1 | 2 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_VerticalLink` | 2 | 4 | 0 | 0 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_FileSavePars` | 2 | 4 | 0 | 2 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `API_RailingType` | 234 | 3 | 3 | 25 | SetElementFields, RecreateRailings, ModifyRailings |
| `API_ShellType` | 216 | 3 | 10 | 16 | SetElementFields, ModifyShells, CreateShells |
| `API_RoofType` | 118 | 3 | 12 | 16 | CreateRoofs, SetElementFields, ModifyRoofs |
| `API_InteriorElevationType` | 103 | 3 | 7 | 9 | SetElementFields, SetInteriorElevationsDetails, CreateInteriorElevations |
| `API_MorphType` | 93 | 3 | 7 | 26 | SetElementFields, CreateMorphs, ModifyMorphs |
| `API_MeshType` | 52 | 3 | 8 | 36 | SetElementFields, ModifyMeshes, CreateMeshes |
| `API_CameraType` | 34 | 3 | 3 | 13 | SetElementFields, CreateCameras, ModifyCameras |
| `API_CWPanelType` | 26 | 3 | 42 | 9 | SetElementFields, ModifyCurtainWallPanels, ModifyCurtainWallClasses |
| `API_BeamSegmentType` | 23 | 3 | 7 | 1 | SetElementFields, ModifyBeams, CreateBeams |
| `API_ColumnSegmentType` | 21 | 3 | 7 | 3 | SetElementFields, ModifyColumns, CreateColumns |
| `API_PictureType` | 20 | 3 | 3 | 13 | SetElementFields, ModifyPictures, CreatePictures |
| `API_StairPolylineVertexData` | 15 | 3 | 1 | 0 | SolveStairBaseline, RecreateStairs, CreateStairs |
| `API_PerspPars` | 14 | 3 | 4 | 4 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_ChangeMarkerType` | 13 | 3 | 7 | 7 | SetElementFields, CreateChangeMarkers, ModifyChangeMarkers |
| `API_CamSetType` | 11 | 3 | 4 | 7 | ModifyCameraSets, SetElementFields, CreateCameraSets |
| `API_SunAngleSettings` | 10 | 3 | 2 | 0 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_CWSegmentPatternData` | 8 | 3 | 1 | 0 | RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_Pen` | 7 | 3 | 2 | 1 | GetPens, SetPens, CreatePenTables |
| `API_HotlinkNode` | 6 | 3 | 7 | 5 | CreateHotlinkNodes, MergeFile, ChangeHotlinkNodes |
| `API_CWSegmentPatternCellData` | 6 | 3 | 1 | 0 | RecreateCurtainWalls, ModifyCurtainWalls, CreateCurtainWalls |
| `API_Variant` | 6 | 3 | 5 | 1 | CreatePropertyDefinitions, UpdatePropertyDefinitions, SetPropertyValuesOfElements |
| `API_HotspotType` | 5 | 3 | 4 | 2 | SetDetailsOfElements, SetElementFields, CreateHotspots |
| `API_AttributeDef` | 4 | 3 | 3 | 0 | CreateLayerCombinations, CreateLines, CreateZoneCategories |
| `API_ModelViewOptions_Head` | 3 | 3 | 0 | 1 | GetMissingAttributes, FindModelViewOption, GetModelViewOptionDetails |
| `API_AssemblySegmentSchemeData` | 3 | 3 | 1 | 3 | ModifyBeams, ModifyColumns, CreateBeams |
| `API_StairPolylineEdgeData` | 3 | 3 | 0 | 0 | SolveStairBaseline, RecreateStairs, CreateStairs |
| `API_RailingNodeType` | 144 | 2 | 3 | 9 | SetElementFields, ModifyRailings |
| `API_RailingSegmentType` | 109 | 2 | 4 | 15 | SetElementFields, ModifyRailings |
| `API_ShellBaseType` | 40 | 2 | 4 | 1 | ModifyRoofs, ModifyShells |
| `API_RailingBalusterSetType` | 24 | 2 | 3 | 14 | ModifyRailings, SetElementFields |
| `API_3DStyle` | 22 | 2 | 1 | 0 | Create3DStyles, Change3DStyles |
| `API_PropertyDefinition` | 22 | 2 | 32 | 3 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_WorksheetType` | 22 | 2 | 2 | 2 | SetElementFields, RenameNavigatorItem |
| `API_RailingRailEndType` | 18 | 2 | 3 | 12 | SetElementFields, ModifyRailings |
| `API_OpeningType` | 14 | 2 | 5 | 1 | SetDetailsOfElements, ModifyOpenings |
| `API_ShellContourData` | 14 | 2 | 1 | 1 | ModifyShells, CreateShells |
| `API_RailingRailConnectionType` | 14 | 2 | 3 | 2 | SetElementFields, ModifyRailings |
| `API_RailingPanelType` | 13 | 2 | 3 | 9 | SetElementFields, ModifyRailings |
| `API_RevolvedShellData` | 13 | 2 | 1 | 4 | ModifyShells, CreateShells |
| `API_PivotPolyEdgeData` | 11 | 2 | 6 | 0 | ModifyRoofs, CreateRoofs |
| `API_3DProjectionInfo` | 10 | 2 | 4 | 1 | Set3DDocumentSettings, Set3DProjectionSettings |
| `API_SubSet` | 10 | 2 | 1 | 0 | CreateLayoutSubset, ChangeLayoutSubsetSettings |
| `API_RailingInnerPostType` | 10 | 2 | 3 | 7 | SetElementFields, ModifyRailings |
| `API_LibPartDetails` | 8 | 2 | 1 | 1 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_GetPointType` | 7 | 2 | 3 | 1 | GetPointFromUser, GetElementFromUser |
| `API_GetLineType` | 7 | 2 | 0 | 1 | GetLineFromUser, GetArcFromUser |
| `API_RoofSegmentData` | 7 | 2 | 6 | 0 | CreateRoofs, ModifyRoofs |
| `API_RailingHandrailType` | 7 | 2 | 3 | 4 | SetElementFields, ModifyRailings |
| `API_RailingRailType` | 7 | 2 | 3 | 4 | SetElementFields, ModifyRailings |
| `API_Beam_Hole` | 7 | 2 | 1 | 0 | ModifyBeams, CreateBeams |
| `API_NavigatorAddOnViewPointData` | 7 | 2 | 2 | 0 | CreateAddOnViewpoints, ChangeAddOnViewpoints |
| `API_RegularizedPoly` | 7 | 2 | 0 | 5 | RegularizePolygons, RegularizePolylines |
| `API_ToolBoxItem` | 6 | 2 | 7 | 2 | SetCurrentTool, OpenSettingsDialog |
| `API_RailingPostType` | 6 | 2 | 3 | 2 | SetElementFields, ModifyRailings |
| `API_ShellShapeData` | 6 | 2 | 1 | 4 | ModifyShells, CreateShells |
| `API_LibraryInfo` | 6 | 2 | 2 | 0 | SetLibraries, AddLibraries |
| `API_SingleEnumerationVariant` | 5 | 2 | 15 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_RuledShellData` | 5 | 2 | 1 | 1 | ModifyShells, CreateShells |
| `API_OpeningExtrusionParameters` | 5 | 2 | 1 | 1 | CreateOpenings, ModifyOpenings |
| `API_AnalyticalCurve` | 4 | 2 | 4 | 1 | CreateAnalyticalLoads, CreateElementsFromAnalyticalMembers |
| `API_RailingToprailType` | 4 | 2 | 3 | 1 | SetElementFields, ModifyRailings |
| `API_ShapePrimsParams` | 3 | 2 | 0 | 3 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_OverriddenFillType` | 3 | 2 | 2 | 0 | CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `API_AnalyticalNode` | 2 | 2 | 4 | 1 | CreateAnalyticalLoads, CreateElementsFromAnalyticalMembers |
| `API_Point` | 2 | 2 | 1 | 2 | ShowNotificationBubble, ScreenToModel |
| `API_ElemDifferenceGeneratorState` | 2 | 2 | 0 | 1 | CaptureElementState, GetElementChangesSince |
| `API_EdgeTrim` | 2 | 2 | 1 | 0 | ModifySlabs, ModifyRoofs |
| `API_OverriddenSurfaceType` | 2 | 2 | 2 | 0 | CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `API_ViewOptions` | 1 | 2 | 0 | 0 | GetViewOptions, SetViewOptions |
| `API_RailingPatternType` | 56 | 1 | 5 | 0 | SetElementFields |
| `API_CWSegmentType` | 29 | 1 | 4 | 0 | SetElementFields |
| `API_OverrideRuleStyle` | 29 | 1 | 4 | 0 | CreateGraphicalOverrideRule |
| `API_Favorite` | 28 | 1 | 42 | 0 | ApplyFavoritesToElements |
| `API_GhostRecord` | 16 | 1 | 1 | 0 | SetGhostStorySettings |
| `API_PlaceInfo` | 15 | 1 | 2 | 0 | GetSunSettings |
| `API_DocumentFrom3DDefaults` | 13 | 1 | 1 | 0 | SetDocumentFrom3DDefaults |
| `API_IFCProperty` | 13 | 1 | 2 | 0 | SetIFCPropertiesOfElements |
| `API_3DCutPlanesInfo` | 12 | 1 | 1 | 0 | Set3DCutPlanes |
| `API_ExtrudedShellData` | 12 | 1 | 1 | 0 | CreateShells |
| `API_CWJunctionType` | 10 | 1 | 9 | 0 | SetElementFields |
| `MEPElementChanges` | 10 | 1 | 0 | 0 | ModifyMEPElements |
| `API_RubberArcType` | 9 | 1 | 0 | 0 | GetArcFromUser |
| `API_RailingFrameData` | 9 | 1 | 2 | 0 | ModifyRailings |
| `API_TextLinePars` | 9 | 1 | 0 | 0 | MeasureTexts |
| `API_ImagingAndCalcPrefs` | 9 | 1 | 1 | 0 | SetProjectPreferences |
| `API_3DWindowInfo` | 8 | 1 | 1 | 2 | Set3DWindowSettings |
| `API_GetArcType` | 8 | 1 | 0 | 0 | GetArcFromUser |
| `API_LineItems` | 8 | 1 | 1 | 0 | CreateLines |
| `API_CWAccessoryType` | 8 | 1 | 9 | 0 | SetElementFields |
| `API_CWContourData` | 8 | 1 | 0 | 0 | ModifyCurtainWalls |
| `API_GetPolyType` | 7 | 1 | 0 | 0 | GetPolygonFromUser |
| `API_SectElemType` | 7 | 1 | 10 | 0 | SetElementFields |
| `API_PenType` | 7 | 1 | 2 | 0 | CreatePenTables |
| `API_RunType` | 7 | 1 | 4 | 0 | CreateLabels |
| `API_SelectionInfo` | 7 | 1 | 7 | 0 | SetMarquee |
| `API_LengthDimFormat` | 7 | 1 | 2 | 0 | SetProjectPreferences |
| `API_IOParams` | 7 | 1 | 0 | 0 | IFCFileOperation |
| `API_3DCutShapeType` | 6 | 1 | 0 | 0 | Set3DCutPlanes |
| `API_AxonoPars` | 6 | 1 | 1 | 0 | Set3DProjectionSettings |
| `API_RubberLineType` | 6 | 1 | 0 | 0 | GetLineFromUser |
| `API_MimePicture` | 6 | 1 | 0 | 0 | ConvertImages |
| `API_FillLine` | 6 | 1 | 1 | 0 | CreateFills |
| `API_RoomImage` | 6 | 1 | 0 | 0 | GetRoomImage |
| `API_TexCoordPars` | 6 | 1 | 0 | 0 | GetTextureCoordinates |
| `API_GetParamValuesType` | 6 | 1 | 0 | 0 | GetGDLParametersOfElements |
| `API_TestSplineFit` | 6 | 1 | 0 | 0 | GetSplineMaxDistances |
| `API_LegacyPrefs` | 6 | 1 | 1 | 0 | SetProjectPreferences |
| `API_ObjectSettingsPars` | 5 | 1 | 0 | 0 | PickLibraryPart |
| `API_AttributePickerParams` | 5 | 1 | 0 | 0 | PickAttribute |
| `API_RailingBalusterType` | 5 | 1 | 4 | 0 | SetElementFields |
| `API_ElemSearchPars` | 5 | 1 | 0 | 0 | GetElementAtCoordinate |
| `API_ContentPars` | 5 | 1 | 0 | 0 | ChangeTextContent |
| `API_IFCPropertyAnyValue` | 5 | 1 | 0 | 0 | SetIFCPropertiesOfElements |
| `API_FileOpenPars` | 5 | 1 | 0 | 0 | OpenProject |
| `API_SavePars_Archive` | 5 | 1 | 0 | 0 | SaveProjectAsArchive |
| `API_SavePars_Ifc` | 5 | 1 | 0 | 0 | IFCFileOperation |
| `API_PrintPars` | 4 | 1 | 1 | 0 | PrintView |
| `API_Box` | 4 | 1 | 8 | 0 | SetZoom |
| `API_CWallComponent` | 4 | 1 | 5 | 0 | CreateComposites |
| `API_AttributeFolderPickerParams` | 4 | 1 | 0 | 0 | PickAttributeFolder |
| `API_RailingDistributionData` | 4 | 1 | 2 | 0 | ModifyRailings |
| `API_SavePars_Picture` | 4 | 1 | 0 | 0 | SaveCurrentWindowAsImage |
| `API_RendImage` | 4 | 1 | 0 | 0 | PhotoRender |
| `API_DimensionStandards_Head` | 4 | 1 | 0 | 0 | FindDimensionStandard |
| `API_LayerStat` | 3 | 1 | 3 | 1 | CreateLayerCombinations |
| `API_ContourEdgeData` | 3 | 1 | 2 | 0 | CreateShells |
| `API_CollisionDetectionSettings` | 3 | 1 | 0 | 0 | GetCollisions |
| `API_VisualOverriddenImage` | 3 | 1 | 0 | 0 | GetElementPreviewImage |
| `API_PolyRoofData` | 3 | 1 | 0 | 0 | ModifyRoofs |
| `API_OpenLibPartInfo` | 3 | 1 | 0 | 0 | OpenLibraryPartInEditor |
| `API_DimensionStandardsType` | 3 | 1 | 0 | 0 | GetDimensionStandards |
| `API_ZonePrefs` | 3 | 1 | 1 | 0 | SetProjectPreferences |
| `API_ModulData` | 3 | 1 | 1 | 0 | StoreModulData |
| `API_PhotoRenderPars` | 3 | 1 | 0 | 0 | PhotoRender |
| `API_GridType` | 3 | 1 | 1 | 0 | SetGridSettings |
| `API_PictureHandle` | 2 | 1 | 0 | 0 | ConvertImages |
| `API_CWallLineComponent` | 2 | 1 | 2 | 0 | CreateComposites |
| `API_IFCTranslatorIdentifier` | 2 | 1 | 3 | 0 | ImportIssuesFromBCF |
| `API_RailingFinishType` | 2 | 1 | 3 | 0 | SetElementFields |
| `API_Quantities` | 2 | 1 | 0 | 2 | GetQuantitiesOfElements |
| `API_PublishPars` | 2 | 1 | 0 | 0 | PublishPublisherSet |
| `API_UIStructureDisplay` | 2 | 1 | 1 | 0 | SetStructureDisplay |
| `API_NewProjectPars` | 2 | 1 | 0 | 0 | NewProject |
| `API_RoofRelation` | 1 | 1 | 0 | 0 | GetRelationsOfElements |
| `API_QuantityPar` | 1 | 1 | 0 | 1 | GetQuantitiesOfElements |
| `API_ExternalElemType` | 1 | 1 | 2 | 0 | SetElementFields |
| `API_Element` | 52 | 0 | 140 | 0 |  |
| `API_WallQuantity` | 23 | 0 | 1 | 0 |  |
| `API_RoofQuantity` | 22 | 0 | 1 | 0 |  |
| `API_DocumentFrom3DType` | 21 | 0 | 5 | 0 |  |
| `API_OverrideStyle` | 20 | 0 | 1 | 0 |  |
| `API_PrimElement` | 19 | 0 | 5 | 0 |  |
| `API_UniformAttributeOptions` | 18 | 0 | 4 | 0 |  |
| `ACAPI` | 17 | 0 | 167 | 0 |  |
| `API_GeoLocation` | 17 | 0 | 2 | 0 |  |
| `API_BeamQuantity` | 16 | 0 | 1 | 0 |  |
| `API_DimensionPrefs` | 16 | 0 | 3 | 0 |  |
| `API_ShellQuantity` | 15 | 0 | 1 | 0 |  |
| `API_RVMDocumentRevision` | 15 | 0 | 2 | 0 |  |
| `API_PerspCamPars` | 14 | 0 | 1 | 0 |  |
| `API_AnalyticalSurfaceMember` | 14 | 0 | 2 | 0 |  |
| `API_ColumnQuantity` | 14 | 0 | 1 | 0 |  |
| `API_SlabQuantity` | 14 | 0 | 1 | 0 |  |
| `API_AnalyticalCurveMember` | 13 | 0 | 2 | 0 |  |
| `API_StairMonolithStructureSymbolData` | 13 | 0 | 1 | 0 |  |
| `API_ElementQuantity` | 13 | 0 | 1 | 0 |  |
| `API_ColumnSegmentQuantity` | 13 | 0 | 1 | 0 |  |
| `API_ProjectNoteInfo` | 13 | 0 | 2 | 0 |  |
| `API_OverrideRule` | 12 | 0 | 12 | 0 |  |
| `API_PrimArc` | 12 | 0 | 3 | 0 |  |
| `API_PrimPoly` | 12 | 0 | 3 | 0 |  |
| `API_Plane3D` | 12 | 0 | 3 | 0 |  |
| `API_CalcUnitPrefs` | 12 | 0 | 3 | 0 |  |
| `API_PrimText` | 11 | 0 | 3 | 0 |  |
| `API_ZoneAllQuantity` | 11 | 0 | 1 | 0 |  |
| `API_BeamSegmentQuantity` | 11 | 0 | 1 | 0 |  |
| `API_StairStructureSymbolData` | 10 | 0 | 1 | 0 |  |
| `API_WallRelation` | 10 | 0 | 1 | 0 |  |
| `API_ActTranPars` | 10 | 0 | 35 | 0 |  |
| `API_GhostStoryType` | 10 | 0 | 2 | 0 |  |
| `API_WorkingUnitPrefs` | 10 | 0 | 2 | 0 |  |
| `API_RVMIssue` | 10 | 0 | 5 | 0 |  |
| `API_StoryInfo` | 9 | 0 | 73 | 0 |  |
| `API_ClassificationSystem` | 9 | 0 | 10 | 0 |  |
| `API_RoomReductionPolyType` | 9 | 0 | 1 | 0 |  |
| `API_IFCClassificationReference` | 9 | 0 | 3 | 0 |  |
| `API_AnalyticalCrossSection` | 8 | 0 | 2 | 0 |  |
| `API_ProjectInfo` | 8 | 0 | 59 | 0 |  |
| `API_ElemCategoryValue` | 8 | 0 | 49 | 0 |  |
| `API_Region` | 8 | 0 | 1 | 0 |  |
| `API_MarkUpType` | 8 | 0 | 5 | 0 |  |
| `API_SunInfo` | 8 | 0 | 1 | 0 |  |
| `API_AnalyticalLoadCase` | 7 | 0 | 3 | 0 |  |
| `API_AnalyticalLoadCombination` | 7 | 0 | 3 | 0 |  |
| `API_AnalyticalLink_Settings` | 7 | 0 | 3 | 0 |  |
| `API_StairPolylineData` | 7 | 0 | 1 | 0 |  |
| `API_StairQuantity` | 7 | 0 | 1 | 0 |  |
| `API_VLNumType` | 7 | 0 | 1 | 0 |  |
| `API_RVMChange` | 7 | 0 | 6 | 0 |  |
| `API_AnalyticalSurface` | 6 | 0 | 2 | 0 |  |
| `API_AnalyticalEdgeLoad_Settings` | 6 | 0 | 2 | 0 |  |
| `API_AnalyticalPointLoad_Settings` | 6 | 0 | 2 | 0 |  |
| `API_PrimPLine` | 6 | 0 | 3 | 0 |  |
| `API_StairBoundaryData` | 6 | 0 | 1 | 0 |  |
| `API_IFCPropertyValue` | 6 | 0 | 1 | 0 |  |
| `API_LayoutsPrefs` | 6 | 0 | 2 | 0 |  |
| `API_FloorPlanCutDefinition` | 6 | 0 | 2 | 0 |  |
| `API_AnalyticalLoadGroup` | 5 | 0 | 2 | 0 |  |
| `API_AnalyticalSurfaceLoad_Settings` | 5 | 0 | 2 | 0 |  |
| `API_MagicWandInfo` | 5 | 0 | 1 | 0 |  |
| `API_AttributeCreationInfo` | 5 | 0 | 1 | 0 |  |
| `API_Texture` | 5 | 0 | 1 | 0 |  |
| `API_StoryType` | 5 | 0 | 8 | 0 |  |
| `API_PrimLine` | 5 | 0 | 3 | 0 |  |
| `API_PrimTri` | 5 | 0 | 3 | 0 |  |
| `API_PrimPict` | 5 | 0 | 3 | 0 |  |
| `API_PrimHatchBorder` | 5 | 0 | 4 | 0 |  |
| `API_Prim_Head` | 5 | 0 | 3 | 0 |  |
| `API_MonolithPartsVisibilityData` | 5 | 0 | 1 | 0 |  |
| `API_CoverFillTransformation` | 5 | 0 | 10 | 0 |  |
| `API_BeamSegmentRelation` | 5 | 0 | 1 | 0 |  |
| `API_BeamRelation` | 5 | 0 | 1 | 0 |  |
| `API_BodyType` | 5 | 0 | 4 | 0 |  |
| `API_SyTran` | 5 | 0 | 1 | 0 |  |
| `API_CompositeQuantity` | 5 | 0 | 1 | 0 |  |
| `API_MorphQuantity` | 5 | 0 | 1 | 0 |  |
| `API_IFCClassification` | 5 | 0 | 1 | 0 |  |
| `API_MarkUpCommentType` | 5 | 0 | 1 | 0 |  |
| `API_CalcRulesPrefs` | 5 | 0 | 2 | 0 |  |
| `API_UnitConversionData` | 5 | 0 | 1 | 0 |  |
| `API_AnalyticalEdgeLoadType` | 4 | 0 | 2 | 0 |  |
| `API_AnalyticalSurfaceLoadType` | 4 | 0 | 2 | 0 |  |
| `API_SymbolHatchDef` | 4 | 0 | 1 | 0 |  |
| `API_GDLModelViewOptions` | 4 | 0 | 2 | 0 |  |
| `API_ClassificationItem` | 4 | 0 | 15 | 0 |  |
| `API_NumberingGridLine` | 4 | 0 | 1 | 0 |  |
| `API_PrimElemRef` | 4 | 0 | 3 | 0 |  |
| `API_PropertyGroup` | 4 | 0 | 14 | 0 |  |
| `API_DrawingLinkInfo` | 4 | 0 | 2 | 0 |  |
| `API_GridMesh` | 4 | 0 | 1 | 0 |  |
| `API_WallPart` | 4 | 0 | 1 | 0 |  |
| `API_PolygonExt` | 4 | 0 | 1 | 0 |  |
| `API_RefLevelsPrefs` | 4 | 0 | 2 | 0 |  |
| `API_DescriptorRefType` | 4 | 0 | 1 | 0 |  |
| `API_UserInfo` | 4 | 0 | 1 | 0 |  |
| `API_RGBAColor` | 4 | 0 | 2 | 0 |  |
| `API_AnalyticalModelVariation` | 3 | 0 | 2 | 0 |  |
| `API_AnalyticalLoadFactor` | 3 | 0 | 3 | 0 |  |
| `API_AnalyticalElemPartId` | 3 | 0 | 2 | 0 |  |
| `API_InternalAnalyticalMemberPartId` | 3 | 0 | 7 | 0 |  |
| `API_AnalyticalVaryingSegment` | 3 | 0 | 2 | 0 |  |
| `API_AnalyticalSupport_Settings` | 3 | 0 | 2 | 0 |  |
| `API_AnalyticalLinkType` | 3 | 0 | 3 | 0 |  |
| `API_AnalyticalPointLoadType` | 3 | 0 | 2 | 0 |  |
| `API_ServerApplicationInfo` | 3 | 0 | 1 | 0 |  |
| `API_RubberLineInfo` | 3 | 0 | 2 | 0 |  |
| `API_ToolBoxInfo` | 3 | 0 | 1 | 0 |  |
| `API_SFill_Arc` | 3 | 0 | 2 | 0 |  |
| `API_ModelViewOptions` | 3 | 0 | 1 | 0 |  |
| `API_StairModelViewOptions` | 3 | 0 | 1 | 0 |  |
| `API_RailingModelViewOptions` | 3 | 0 | 1 | 0 |  |
| `API_AssemblySegmentProfileData` | 3 | 0 | 1 | 0 |  |
| `API_ElemCategory` | 3 | 0 | 5 | 0 |  |
| `API_ElemDifference` | 3 | 0 | 1 | 0 |  |
| `API_Neig` | 3 | 0 | 14 | 0 |  |
| `API_RoomRelation` | 3 | 0 | 1 | 0 |  |
| `API_BeamPart` | 3 | 0 | 1 | 0 |  |
| `API_RoomUpdateParams` | 3 | 0 | 1 | 0 |  |
| `API_PgonType` | 3 | 0 | 2 | 0 |  |
| `API_ElemPartSurfaceQuantity` | 3 | 0 | 1 | 0 |  |
| `API_IFCAttribute` | 3 | 0 | 2 | 0 |  |
| `API_NotifyViewEventType` | 3 | 0 | 1 | 0 |  |
| `API_ConditionalElementRule` | 3 | 0 | 2 | 0 |  |
| `API_AreaDimFormat` | 3 | 0 | 2 | 0 |  |
| `API_AngleDimFormat` | 3 | 0 | 2 | 0 |  |
| `API_3DFilterAndCutSettings` | 2 | 0 | 4 | 0 |  |
| `API_AM_VisibilitySettings` | 2 | 0 | 2 | 0 |  |
| `API_ExportIdMappingType` | 2 | 0 | 1 | 0 |  |
| `API_AnalyticalReleaseType` | 2 | 0 | 2 | 0 |  |
| `API_AnalyticalReleaseDescription` | 2 | 0 | 2 | 0 |  |
| `API_CoordinateSystem` | 2 | 0 | 1 | 0 |  |
| `API_AnalyticalSupportType` | 2 | 0 | 2 | 0 |  |
| `API_ImportIdMappingType` | 2 | 0 | 1 | 0 |  |
| `API_MiscPrinterInfo` | 2 | 0 | 1 | 0 |  |
| `API_MiscPlotterInfo` | 2 | 0 | 1 | 0 |  |
| `API_AttributeFolderContent` | 2 | 0 | 5 | 0 |  |
| `API_DashItems` | 2 | 0 | 2 | 0 |  |
| `API_SFill_Line` | 2 | 0 | 2 | 0 |  |
| `API_ElemType` | 2 | 0 | 52 | 0 |  |
| `API_GridMeshPolygon` | 2 | 0 | 1 | 0 |  |
| `API_GridMeshEdge` | 2 | 0 | 1 | 0 |  |
| `API_GridMeshVertex` | 2 | 0 | 1 | 0 |  |
| `API_GridEdgeInfo` | 2 | 0 | 1 | 0 |  |
| `API_RailingVerticalPosData` | 2 | 0 | 2 | 0 |  |
| `API_RailingHorizontalPosData` | 2 | 0 | 2 | 0 |  |
| `API_CWPanelRelation` | 2 | 0 | 1 | 0 |  |
| `API_ConnectionGuidItem` | 2 | 0 | 1 | 0 |  |
| `API_ElemInfo3D` | 2 | 0 | 8 | 0 |  |
| `API_UVCoord` | 2 | 0 | 1 | 0 |  |
| `API_ElemURLRef` | 2 | 0 | 2 | 0 |  |
| `API_OverrideRuleGroup` | 2 | 0 | 14 | 0 |  |
| `API_OverrideCombination` | 2 | 0 | 6 | 0 |  |
| `API_IFCPropertyTableValue` | 2 | 0 | 1 | 0 |  |
| `API_IFCPropertyBoundedValue` | 2 | 0 | 1 | 0 |  |
| `API_ElemComponentID` | 2 | 0 | 3 | 0 |  |
| `API_PropertyObjectRefType` | 2 | 0 | 1 | 0 |  |
| `API_SharingInfo` | 2 | 0 | 1 | 0 |  |
| `API_3DImageInfo` | 1 | 0 | 2 | 0 |  |
| `API_AnalyticalLinkGeometry` | 1 | 0 | 1 | 0 |  |
| `API_AnalyticalPointLoadGeometry` | 1 | 0 | 1 | 0 |  |
| `API_EdgeLoadCustomData` | 1 | 0 | 2 | 0 |  |
| `API_SurfaceLoadCustomData` | 1 | 0 | 2 | 0 |  |
| `API_MiscAppInfo` | 1 | 0 | 1 | 0 |  |
| `API_ProtectionInfo` | 1 | 0 | 1 | 0 |  |
| `API_LayoutBook` | 1 | 0 | 3 | 0 |  |
| `API_MeshLevelCoord` | 1 | 0 | 1 | 0 |  |
| `API_PrimHotspot` | 1 | 0 | 1 | 0 |  |
| `API_SafetyPrefs` | 1 | 0 | 1 | 0 |  |
| `API_DatabaseUnId` | 1 | 0 | 1 | 0 |  |

## 7. Commands with no `API_*` field access found (147)

Mostly commands that only call an API function with ids or JSON, work on files, or reach fields through the generic table. Listed so that nothing is silently missing from the analysis.

| Command | File | Archicad API calls |
|---|---|---|
| Get3DStyles | 3DProjectionCommands.cpp | ACAPI_Environment, ACAPI_View_Get3DStyleList |
| SetCurrent3DStyle | 3DProjectionCommands.cpp | ACAPI_Environment, ACAPI_View_Get3DStyleList |
| StoreViewSettings | 3DProjectionCommands.cpp | ACAPI_Database, ACAPI_View_StoreViewSettings |
| GetCurrentAnalyticalModel | AnalyticalCommands.cpp | ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_GetToken |
| UpdateAnalyticalModel | AnalyticalCommands.cpp | ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_Analytical_UpdateAnalyticalModel, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| SetAnalyticalGenerationSettingsToNoRule | AnalyticalCommands.cpp | ACAPI_Analytical_SetGenerationSettingsToNoRule, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| GetAnalyticalModelCheckTypeId | AnalyticalCommands.cpp | ACAPI_Analytical_GetModelCheckTypeId, ACAPI_GetToken |
| DeleteAnalyticalLoadGroups | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_DeleteAnalyticalLoadGroup, ACAPI_Analytical_DeleteAnalyticalLoadGroup, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| DeleteAnalyticalLoadCases | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_DeleteAnalyticalLoadCase, ACAPI_Analytical_DeleteAnalyticalLoadCase, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| DeleteAnalyticalLoadCombinations | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_DeleteAnalyticalLoadCombination, ACAPI_Analytical_DeleteAnalyticalLoadCombination, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| GetAnalyticalMembers | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetCurveElements, ACAPI_AnalyticalModel_GetSurfaceElements, ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_Analytical_GetCurveElements, ACAPI_Analytical_GetSurfaceElements … +1 |
| GetCustomCurveMemberStretch | AnalyticalCommands.cpp | ACAPI_Analytical_GetCustomCurveMemberStretchValues, ACAPI_GetToken |
| SetCustomCurveMemberStretch | AnalyticalCommands.cpp | ACAPI_Analytical_SetCustomCurveMember, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| GetAppCommands | AppCommandCommands.cpp | - |
| GetAddOnVersion | ApplicationCommands.cpp | - |
| GetArchicadLocation | ApplicationCommands.cpp | - |
| QuitArchicad | ApplicationCommands.cpp | ACAPI_Automate, ACAPI_ProjectOperation_Quit |
| GetCurrentWindowDrawingScale | ApplicationCommands.cpp | ACAPI_Database, ACAPI_Drawing_GetDrawingScale |
| RebuildCurrentDatabase | ApplicationCommands.cpp | ACAPI_Database_RebuildCurrentDatabase |
| ShowAlert | ApplicationCommands.cpp | - |
| GetUserGSID | ApplicationCommands.cpp | ACAPI::CreateGSIDObject, ACAPI::GSID::GetOrganizationIds, ACAPI::GSID::GetUserId, ACAPI::v1::CreateGSIDObject, ACAPI::v1::GSID::GetOrganizationIds … +1 |
| GetEditModeState | ApplicationCommands.cpp | ACAPI_HierarchicalEditing_IsInBeamEditMode, ACAPI_HierarchicalEditing_IsInColumnEditMode, ACAPI_HierarchicalEditing_IsInCurtainWallEditMode, ACAPI_HierarchicalEditing_IsInEditMode, ACAPI_HierarchicalEditing_IsInStairEditMode |
| GetArchicadVisibility | ApplicationCommands.cpp | ACAPI_Environment, ACAPI_View_GetShowHideState |
| SetArchicadVisibility | ApplicationCommands.cpp | ACAPI_Environment, ACAPI_View_ChangeShowHideState |
| RunActionCenterChecks | ApplicationCommands.cpp | ACAPI_ActionCenter_Check, ACAPI_Window_Check |
| RedrawCurrentDatabase | ApplicationCommands.cpp | ACAPI_Database, ACAPI_Database_RedrawCurrentDatabase |
| GetDialogAutoClose | ApplicationCommands.cpp | - |
| SetDialogAutoClose | ApplicationCommands.cpp | - |
| GetUsedAttributes | AttributeCommands.cpp | ACAPI_Database_JsonQuery |
| GetElementsByClassification | ClassificationCommands.cpp | ACAPI_Element_GetElementsWithClassification |
| GetClassificationsOfToolDefaults | ClassificationCommands.cpp | ACAPI_Element_GetClassificationItemsDefault |
| GenerateDocumentation | DeveloperTools.cpp | ACAPI_GetOwnResModule |
| GetCommands | DeveloperTools.cpp | - |
| GetAddOnStartupStatistics | DeveloperTools.cpp | ACAPI_GetOwnResModule, ACAPI_WriteReport |
| TestProgressRing | DeveloperTools.cpp | ACAPI_GetOwnLocation, ACAPI_GetOwnResModule |
| PickLibraryPartFile | DialogCommands.cpp | ACAPI_Dialog_OpenLibPartFileDialog, ACAPI_Interface |
| PickPictureFile | DialogCommands.cpp | ACAPI_Dialog_OpenPictureDialog, ACAPI_Interface |
| PickZoneStampOrLabelFile | DialogCommands.cpp | ACAPI_Dialog_OpenOtherObjectDialog, ACAPI_Interface |
| PickLibraryPartSaveLocation | DialogCommands.cpp | ACAPI_Dialog_SaveLibPartFileDialog, ACAPI_Environment, ACAPI_Interface, ACAPI_ProjectSettings_GetSpecFolder |
| PickLibraryFolder | DialogCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_NewLibDial |
| ReleaseElementState | ElementChangeTrackingCommands.cpp | - |
| GetElementTypeNames | ElementCommands.cpp | ACAPI_Element_GetElemTypeName |
| DeselectAll | ElementCommands.cpp | ACAPI_Element_DeselectAll, ACAPI_Selection_DeselectAll |
| EditHierarchicalElement | ElementCommands.cpp | ACAPI_HierarchicalEditing_EditHierarchicalElem |
| FinishHierarchicalEditing | ElementCommands.cpp | ACAPI_HierarchicalEditing_CancelHierarchicalElem, ACAPI_HierarchicalEditing_OkHierarchicalElem |
| GetHierarchicalElementOwners | ElementCommands.cpp | ACAPI_Goodies, ACAPI_HierarchicalEditing_GetHierarchicalElementOwner |
| GetZoneLabelingSettings | ElementCommands.cpp | ACAPI::CreateZoneLabelingSettings, ACAPI::ZoneLabelingSettings::GetSelectedFavoriteName, ACAPI::ZoneLabelingSettings::IsAutomaticLabelingOn, ACAPI::v1::CreateZoneLabelingSettings, ACAPI::v1::ZoneLabelingSettings::GetSelectedFavoriteName … +1 |
| HighlightElements | ElementCommands.cpp | ACAPI_Automate, ACAPI_Interface, ACAPI_Interface_ClearElementHighlight, ACAPI_Interface_SetElementHighlight, ACAPI_UserInput_ClearElementHighlight … +2 |
| GetGroupsOfElements | ElementGroupingCommands.cpp | ACAPI_ElementGroup_GetGroup, ACAPI_Grouping_GetGroup |
| GetElementsOfGroups | ElementGroupingCommands.cpp | ACAPI_ElementGroup_GetAllGroupedElems, ACAPI_ElementGroup_GetGroup, ACAPI_ElementGroup_GetGroupedElems, ACAPI_Grouping_GetAllGroupedElems, ACAPI_Grouping_GetGroup … +1 |
| GetMainGroups | ElementGroupingCommands.cpp | ACAPI_ElementGroup_GetGroupedElems, ACAPI_ElementGroup_GetRootGroup, ACAPI_Grouping_GetGroupedElems, ACAPI_Grouping_GetRootGroup |
| GetAllElementsOfGroups | ElementGroupingCommands.cpp | ACAPI_ElementGroup_GetAllGroupedElems, ACAPI_Grouping_GetAllGroupedElems |
| GetAutoGroupMode | ElementGroupingCommands.cpp | ACAPI_Environment, ACAPI_View_IsAutoGroupOn |
| GetSuspendGroupsMode | ElementGroupingCommands.cpp | ACAPI_Environment, ACAPI_View_IsSuspendGroupOn |
| SetSuspendGroupsMode | ElementGroupingCommands.cpp | ACAPI_Element_Tool, ACAPI_Environment, ACAPI_Grouping_ChangeSuspendGroup |
| DeleteElementSets | ElementGroupingCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ElementSet_Delete, ACAPI_ElementSet_GetData |
| GetElementSetsOfElements | ElementGroupingCommands.cpp | ACAPI_ElementSet_Identify |
| GetFavoritesByType | FavoritesCommands.cpp | ACAPI_Favorite_GetNum |
| GetFavoritePreviewImage | FavoritesCommands.cpp | ACAPI_Favorite_GetPreviewImage |
| RenameFavorites | FavoritesCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Favorite_Rename |
| DeleteFavorites | FavoritesCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Favorite_Delete |
| SearchFavorites | FavoritesCommands.cpp | ACAPI_Favorite_GetNum |
| DeleteGraphicOverrideCombinations | GraphicOverrideCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_GraphicalOverride_DeleteOverrideCombination |
| GetElementsByIFCIds | IFCCommands.cpp | ACAPI_Element_GetElemListByIFCIdentifier, ACAPI_Goodies, ACAPI_IFC_IFCGuidToAPIGuid, IFCAPI::GetObjectAccessor, IFCAPI::ObjectAccessor::FindElementsByGlobalId … +4 |
| AddCommentToIssue | IssueCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_MarkUp_AddComment, ACAPI_Markup_AddComment |
| AttachElementsToIssue | IssueCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_MarkUp_AttachElements, ACAPI_Markup_AttachElements |
| DetachElementsFromIssue | IssueCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_MarkUp_DetachElements, ACAPI_Markup_DetachElements |
| GetElementsAttachedToIssue | IssueCommands.cpp | ACAPI_MarkUp_GetAttachedElements, ACAPI_Markup_GetAttachedElements |
| DeleteEmbeddedLibraryItems | LibraryCommands.cpp | ACAPI_LibraryManagement_DeleteEmbeddedLibItem, ACAPI_ProjectOperation_ReloadLibraries, ACAPI_ProjectSettings_GetSpecFolder |
| CreateFolderInEmbeddedLibrary | LibraryCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_CreateFolderInLibrary, ACAPI_ProjectSettings_GetSpecFolder |
| CopyFilesIntoEmbeddedLibrary | LibraryCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_CopyFilesIntoLibrary, ACAPI_LibraryManagement_CreateFolderInLibrary, ACAPI_ProjectSettings_GetSpecFolder |
| ReloadLibraries | LibraryCommands.cpp | ACAPI_Automate, ACAPI_ProjectOperation_ReloadLibraries |
| GetGDLDate | LibraryCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_GetGDLDate |
| SetGDLDate | LibraryCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_ChangeGDLDate |
| CheckLibraries | LibraryCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_CheckLibraries |
| ResetLibraries | LibraryCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_ResetLibraries |
| GetLibraryPartOriginalLocations | LibraryCommands.cpp | ACAPI_LibraryManagement_GetLibPartOrigLocation, ACAPI_LibraryPart_GetNum |
| IsUsableGDLString | LibraryCommands.cpp | ACAPI_Goodies, ACAPI_LibraryManagement_UsableGDLString |
| CompareLibraryPartUnIds | LibraryCommands.cpp | ACAPI_Goodies, ACAPI_LibraryPart_CompareLibPartUnIds |
| GetLastValidEmbeddedLibraryPartName | LibraryCommands.cpp | ACAPI_Interface, ACAPI_LibraryPart_GetLastValidEmbeddedLPName |
| GetLibraryPartPictures | LibraryPartCommands.cpp | - |
| SetLibraryPartPictures | LibraryPartCommands.cpp | ACAPI::Library::GSMObject::Modifier::Delete2DVectorImage, ACAPI::Library::GSMObject::Modifier::DeleteDarkGDLPictures, ACAPI::Library::GSMObject::Modifier::DeleteDarkPreviewPicture, ACAPI::Library::GSMObject::Modifier::DeleteGDLPictures, ACAPI::Library::GSMObject::Modifier::DeletePreviewPicture … +5 |
| GetGDLUserGlobals | LibraryPartCreationCommands.cpp | ACAPI_LibraryManagement_CreateCopyOfGdlUserGlobalsHandle, ACAPI_LibraryManagement_DestroyCopyOfGdlUserGlobalsHandle |
| GetMEPPreferenceTables | MEPCommands.cpp | ACAPI::MEP::AngleSetBase::Exists, ACAPI::MEP::AngleSetBase::GetAngle, ACAPI::MEP::AngleSetBase::GetName, ACAPI::MEP::AngleSetBase::GetSize, ACAPI::MEP::AngleSetBase::IsAngleDefined … +43 |
| ModifyElectricalPanels | MEPCommands.cpp | ACAPI::MEP::ElectricalPanel::Modifier::SetCircuitIdStyle, ACAPI::MEP::ElectricalPanel::Modifier::SetCircuitNamePrefix, ACAPI::MEP::ElectricalPanel::Modifier::SetPanelName |
| ModifyElectricalDevices | MEPCommands.cpp | ACAPI::MEP::ElectricalDevice::Modifier::SetApparentPower, ACAPI::MEP::ElectricalDevice::Modifier::SetApparentPowerEnabled, ACAPI::MEP::ElectricalDevice::Modifier::SetLoadClassificationName, ACAPI::MEP::ElectricalProjectSettings::GetLoadClassificationNames, ACAPI::MEP::GetElectricalProjectSettings … +1 |
| GetMEPPreferenceTableContainers | MEPPreferenceTableRowCommands.cpp | ACAPI::MEP::v1::PreferenceTableBase::Get |
| GetMEPRoutingParameters | MEPRoutingParameterCommands.cpp | ACAPI::MEP::Adapter::UniqueID::UniqueID, ACAPI::MEP::ElbowDefault::GetFactorRadius, ACAPI::MEP::ElbowDefault::GetPreferenceTable, ACAPI::MEP::RoutingElement::Get, ACAPI::MEP::RoutingElement::GetRoutingNodeDefaultParameters … +50 |
| UpdateDrawings | NavigatorCommands.cpp | ACAPI_Drawing_Update_Drawings |
| GetRenovationFilters | NavigatorCommands.cpp | ACAPI_Database, ACAPI_Goodies, ACAPI_Renovation_GetActualRenovationFilter, ACAPI_Renovation_GetRenovationFilterName, ACAPI_Renovation_GetRenovationFilters |
| FitInWindow | NavigatorCommands.cpp | ACAPI_Automate, ACAPI_View_Zoom, ACAPI_View_ZoomToElements |
| ResetZoom | NavigatorCommands.cpp | ACAPI_Database, ACAPI_View_ResetZoom |
| GetAddOnViewpointRoots | NavigatorCommands.cpp | ACAPI_Navigator_GetNavigatorVPRootGroups |
| GetAddOnViewpointChildren | NavigatorCommands.cpp | ACAPI_Navigator_GetNavigatorVPItemChildren |
| GetProjectInfoFields | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts, ACAPI_Goodies |
| SetProjectInfoField | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts, ACAPI_AutoText_SetAnAutoText, ACAPI_Goodies |
| GetAutoTextKeys | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts, ACAPI_AutoText_GetPropertyAutoTextKeyTable, ACAPI_Goodies |
| GetAllAutoTextKeys | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTextKeys, ACAPI_Goodies |
| InterpretAutoTexts | ProjectCommands.cpp | ACAPI_AutoText_InterpretAutoText, ACAPI_Goodies |
| GetNoteAutoTextKeywords | ProjectCommands.cpp | ACAPI_AutoText_GetNoteKeywordForAutotextID, ACAPI_Element_GetNoteKeywordForAutotextID |
| CreateProjectInfoFields | ProjectCommands.cpp | ACAPI_AutoText_CreateAnAutoText, ACAPI_AutoText_GetAutoTexts, ACAPI_AutoText_SetAnAutoText, ACAPI_CallUndoableCommand, ACAPI_Goodies … +4 |
| DeleteProjectInfoFields | ProjectCommands.cpp | ACAPI_AutoText_DeleteAnAutoText, ACAPI_AutoText_GetAutoTexts, ACAPI_CallUndoableCommand, ACAPI_Goodies, ACAPI_ProjectInfo_DeleteField … +3 |
| RenameProjectInfoFields | ProjectCommands.cpp | ACAPI_ProjectInfo_RenameField |
| MoveProjectInfoFields | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_MoveField |
| GetProjectInfoGroups | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts, ACAPI_ProjectInfo_GetField, ACAPI_ProjectInfo_GetFields, ACAPI_ProjectInfo_GetGroupName, ACAPI_ProjectInfo_GetGroups |
| CreateProjectInfoGroups | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_CreateGroup, ACAPI_ProjectInfo_MoveGroup |
| RenameProjectInfoGroups | ProjectCommands.cpp | ACAPI_ProjectInfo_RenameGroup |
| DeleteProjectInfoGroups | ProjectCommands.cpp | ACAPI_ProjectInfo_DeleteGroup |
| MoveProjectInfoGroups | ProjectCommands.cpp | ACAPI_ProjectInfo_MoveGroup |
| GetCurrentViewImage | ProjectCommands.cpp | ACAPI_View_GetCurrentImage |
| GetExportTolerance | ProjectCommands.cpp | ACAPI_Environment, ACAPI_ProjectSetting_GetExportTolerance |
| GetLast3DDefaultLevels | ProjectCommands.cpp | ACAPI_Database, ACAPI_Database_GetLast3DDefLevels, ACAPI_ProjectSetting_GetLast3DDefLevels |
| SetLast3DDefaultLevels | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Database, ACAPI_Database_SetLast3DDefLevels, ACAPI_ProjectSetting_SetLast3DDefLevels |
| RebuildView | ProjectCommands.cpp | ACAPI_Automate, ACAPI_View_Rebuild |
| GetAutoIntersect | ProjectCommands.cpp | ACAPI_Environment, ACAPI_View_IsAutoIntersectOn |
| SetAutoIntersect | ProjectCommands.cpp | ACAPI_Environment, ACAPI_View_ChangeAutoIntersect, ACAPI_View_IsAutoIntersectOn |
| GetHotlinkSourceStatus | ProjectCommands.cpp | ACAPI_Hotlink_GetHotlinkSourceStatus |
| GetRenovationStatusNames | ProjectCommands.cpp | ACAPI_Renovation_GetRenovationStatusName |
| GetProjectDataKeys | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectContent, ACAPI_AddOnObject_GetObjectList, ACAPI_AddOnObject_GetTeamworkOwnerId, ACAPI_TeamworkControl_GetUsernameFromId … +1 |
| GetProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectContent, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName |
| SetProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_CreateClientOnlyObject, ACAPI_AddOnObject_CreateObject, ACAPI_AddOnObject_CreateUniqueObjectMore, ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName … +4 |
| DeleteProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_DeleteObject, ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_CallUndoableCommand |
| ReserveProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_ReserveObjects, ACAPI_TeamworkControl_GetUsernameFromId … +1 |
| ReleaseProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_ReleaseObjects |
| RequestProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_RequestObjects |
| GrantProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_GrantObjects |
| DeleteModulData | ProjectDataCommands.cpp | ACAPI_ModulData_Delete |
| GetRenderingScenes | RenderingCommands.cpp | ACAPI_Environment, ACAPI_Rendering_GetRenderingSceneNames |
| SetCurrentRenderingScene | RenderingCommands.cpp | ACAPI_Environment, ACAPI_Rendering_GetRenderingSceneNames, ACAPI_Rendering_SetCurrentRenderingScene |
| GetRevisionChangeCustomScheme | RevisionCommands.cpp | ACAPI_Database, ACAPI_Revision_GetRVMChangeCustomScheme |
| ShowScriptUI | ScriptUICommands.cpp | ACAPI_GetOwnResModule |
| GetScriptUIResult | ScriptUICommands.cpp | ACAPI_GetOwnResModule |
| ShowScriptProgress | ScriptUICommands.cpp | ACAPI_GetOwnLocation, ACAPI_GetOwnResModule |
| GetElementTrims | SolidElementOperationCommands.cpp | ACAPI_Element_Trim_GetTrimType, ACAPI_Element_Trim_GetTrimmedElements, ACAPI_Element_Trim_GetTrimmingElements |
| GetMergedElements | SolidElementOperationCommands.cpp | ACAPI_Element_Merge_GetMergedElements |
| TeamworkSend | TeamworkCommands.cpp | ACAPI_TeamworkControl_SendChanges, ACAPI_Teamwork_SendChanges |
| TeamworkReceive | TeamworkCommands.cpp | ACAPI_TeamworkControl_ReceiveChanges, ACAPI_Teamwork_ReceiveChanges |
| ReserveLockableObjectSet | TeamworkCommands.cpp | ACAPI_TeamworkControl_FindLockableObjectSet, ACAPI_TeamworkControl_GetUsernameFromId, ACAPI_TeamworkControl_ReserveLockable, ACAPI_Teamwork_FindLockableObjectSet, ACAPI_Teamwork_GetUsernameFromId … +1 |
| ReleaseLockableObjectSet | TeamworkCommands.cpp | ACAPI_TeamworkControl_FindLockableObjectSet, ACAPI_TeamworkControl_ReleaseLockable, ACAPI_Teamwork_FindLockableObjectSet, ACAPI_Teamwork_ReleaseLockable |
| GetLockableObjectSetStatus | TeamworkCommands.cpp | ACAPI_TeamworkControl_FindLockableObjectSet, ACAPI_TeamworkControl_GetLockableStatus, ACAPI_TeamworkControl_GetUsernameFromId, ACAPI_Teamwork_FindLockableObjectSet, ACAPI_Teamwork_GetLockableStatus … +1 |
| ReserveHotlinkCacheManagement | TeamworkCommands.cpp | ACAPI_TeamworkControl_GetUsernameFromId, ACAPI_TeamworkControl_ReserveHotlinkCacheManagement, ACAPI_Teamwork_GetUsernameFromId, ACAPI_Teamwork_ReserveHotlinkCacheManagement |
| ReleaseHotlinkCacheManagement | TeamworkCommands.cpp | ACAPI_TeamworkControl_ReleaseHotlinkCacheManagement, ACAPI_Teamwork_ReleaseHotlinkCacheManagement |
| UploadLibrariesToBIMcloud | TeamworkCommands.cpp | ACAPI_Teamwork_UploadLibraries |
| RemoveLibrariesFromBIMcloud | TeamworkCommands.cpp | ACAPI_Teamwork_RemoveLibraries |
| GetTeamworkAccessRights | TeamworkCommands.cpp | ACAPI_Environment, ACAPI_Teamwork_GetTWAccessRight |
| ConsolidateLines | AttributeCommands.cpp | ACAPI_Database_JsonQuery |
| ConsolidateFills | AttributeCommands.cpp | ACAPI_Database_JsonQuery |

## 8. Plumbing fields (161)

Touched by more than 30 commands or part of a `header`/basic type. Overlap on these is expected.

| Field | Commands writing | Commands reading only |
|---|---|---|
| `API_Elem_Head.guid` | 0 | 274 |
| `API_Elem_Head.type.typeID` | 0 | 214 |
| `API_Elem_Head.typeID` | 63 | 134 |
| `API_Attribute.header.typeID` | 191 | 3 |
| `API_Attribute.header.index` | 145 | 46 |
| `ACAPI::Error.kind` | 0 | 164 |
| `API_Attribute.material.texture.fileLoc` | 1 | 147 |
| `API_Attribute.header.guid` | 0 | 145 |
| `API_Element.header` | 0 | 139 |
| `API_WindowInfo.typeID` | 101 | 34 |
| `API_Elem_Head.layer` | 51 | 73 |
| `API_Coord.x` | 20 | 100 |
| `API_Coord.y` | 21 | 99 |
| `API_Coord3D.x` | 8 | 107 |
| `API_Coord3D.y` | 8 | 107 |
| `API_Coord3D.z` | 9 | 104 |
| `API_Elem_Head.floorInd` | 52 | 48 |
| `API_Attribute.header.flags` | 8 | 88 |
| `API_WindowInfo.databaseUnId.elemSetId` | 0 | 81 |
| `API_Elem_Head.type` | 0 | 78 |
| `API_LibPart.location` | 31 | 45 |
| `API_LibPart.index` | 67 | 8 |
| `API_StoryInfo.data` | 0 | 73 |
| `API_StoryInfo.firstStory` | 0 | 67 |
| `API_StoryInfo.lastStory` | 0 | 67 |
| `API_Elem_Head.modiStamp` | 0 | 65 |
| `API_Attribute.header.uniStringNamePtr` | 64 | 0 |
| `API_NavigatorItem.guid` | 0 | 59 |
| `API_StoryInfo.data.level` | 0 | 59 |
| `API_NavigatorItem.mapId` | 58 | 0 |
| `API_ProjectInfo.teamwork` | 0 | 58 |
| `API_StoryInfo.data.index` | 0 | 58 |
| `API_WindowInfo.databaseUnId` | 0 | 55 |
| `API_NavigatorItem.itemType` | 39 | 13 |
| `API_ObjectType.libInd` | 4 | 46 |
| `API_LibPart.docu_UName` | 0 | 50 |
| `API_SubElement.memo` | 0 | 47 |
| `API_WindowType.openingBase.libInd` | 4 | 40 |
| `API_ElementMemo.elemInfoString` | 41 | 3 |
| `API_ElemCategoryValue.category` | 0 | 43 |
| `API_Favorite.element.header` | 0 | 42 |
| `API_Favorite.element` | 0 | 42 |
| `API_Favorite.name` | 0 | 42 |
| `API_LabelType.labelClass` | 2 | 40 |
| `API_NavigatorItem.db.databaseUnId` | 0 | 41 |
| `API_ElemType.typeID` | 0 | 41 |
| `API_SkylightType.openingBase.libInd` | 3 | 38 |
| `API_SubElement.subElem` | 0 | 40 |
| `API_CWFrameType.libInd` | 1 | 39 |
| `API_Attr_Head.index` | 17 | 22 |
| `API_ElemType.classID` | 0 | 39 |
| `API_Elem_Head.variationID` | 31 | 8 |
| `API_Elem_Head.renovationStatus` | 37 | 2 |
| `API_CWPanelType.libInd` | 2 | 37 |
| `API_SubElement.subType` | 37 | 2 |
| `API_Attr_Head.typeID` | 34 | 4 |
| `API_ElementMemo.cWallPanelDefaults` | 0 | 38 |
| `API_Elem_Head.drwIndex` | 36 | 2 |
| `API_PolyArc.begIndex` | 34 | 3 |
| `API_PolyArc.endIndex` | 34 | 3 |
| `API_ElementMemo.cWallFrameDefaults` | 0 | 37 |
| `API_LabelType.u.symbol.libInd` | 3 | 34 |
| `API_Favorite.properties` | 0 | 37 |
| `API_PolyArc.arcAngle` | 2 | 33 |
| `API_ElementMemo.coords` | 28 | 7 |
| `API_NotifyElementType.notifID` | 34 | 1 |
| `API_NotifyElementType.elemHead` | 0 | 35 |
| `API_NotifyElementType.elemHead.guid` | 0 | 35 |
| `API_ActTranPars.typeID` | 0 | 35 |
| `API_ActTranPars.theDisp.x` | 0 | 35 |
| `API_ActTranPars.theDisp.y` | 0 | 35 |
| `API_ActTranPars.theDispZ` | 0 | 35 |
| `API_ActTranPars.theOrigo` | 0 | 35 |
| `API_ActTranPars.theSinA` | 0 | 35 |
| `API_ActTranPars.theCosA` | 0 | 35 |
| `API_ActTranPars.theAxeVect.x` | 0 | 35 |
| `API_ActTranPars.theAxeVect.y` | 0 | 35 |
| `API_ActTranPars.theRatio` | 0 | 35 |
| `API_Favorite.elemCategoryValues` | 0 | 35 |
| `API_Favorite.classifications` | 0 | 35 |
| `API_Property.status` | 9 | 25 |
| `API_CWFrameType.hasSymbol` | 1 | 32 |
| `API_CWPanelType.hasSymbol` | 2 | 31 |
| `API_SubElement.subElem.object.libInd` | 1 | 32 |
| `API_Element.curtainWall` | 0 | 32 |
| `API_CurtainWallType.cornerFrameData.hasSymbol` | 1 | 31 |
| `API_CurtainWallType.cornerFrameData.libInd` | 1 | 31 |
| `API_CurtainWallType.boundaryFrameData.hasSymbol` | 1 | 31 |
| `API_CurtainWallType.boundaryFrameData.libInd` | 1 | 31 |
| `API_CurtainWallType.junctionData.hasSymbol` | 1 | 31 |
| `API_CurtainWallType.junctionData.libInd` | 1 | 31 |
| `API_CurtainWallType.accessoryData.hasSymbol` | 1 | 31 |
| `API_CurtainWallType.accessoryData.libInd` | 1 | 31 |
| `API_Favorite.element.header.type.typeID` | 0 | 31 |
| `API_Favorite.element.header.typeID` | 0 | 31 |
| `API_Favorite.element.header.layer` | 0 | 29 |
| `API_Favorite.element.header.drwIndex` | 0 | 28 |
| `API_Favorite.element.header.renovationStatus` | 0 | 28 |
| `API_RGBColor.f_red` | 20 | 7 |
| `API_RGBColor.f_green` | 20 | 7 |
| `API_RGBColor.f_blue` | 20 | 7 |
| `API_Attr_Head.guid` | 0 | 25 |
| `API_Tranmat.tmx` | 9 | 12 |
| `API_Attr_Head.uniStringNamePtr` | 17 | 0 |
| `API_EditPars.typeID` | 17 | 0 |
| `API_EditPars.withDelete` | 17 | 0 |
| `API_EditPars.endC` | 0 | 15 |
| `API_StoryInfo.actStory` | 0 | 12 |
| `API_Elem_Head.hotlinkGuid` | 0 | 10 |
| `API_Elem_Head.type.classID` | 0 | 9 |
| `API_Box.xMin` | 1 | 8 |
| `API_Box.xMax` | 1 | 8 |
| `API_Elem_Head.renovationFilterGuid` | 0 | 9 |
| `API_Component3D.header.typeID` | 8 | 0 |
| `API_Component3D.header.index` | 8 | 0 |
| `API_Box3D.xMin` | 5 | 3 |
| `API_Box3D.xMax` | 5 | 3 |
| `API_Box3D.yMin` | 5 | 3 |
| `API_Box3D.yMax` | 5 | 3 |
| `API_Box.yMin` | 1 | 6 |
| `API_Box.yMax` | 1 | 6 |
| `API_Attribute.header` | 0 | 7 |
| `API_Attr_Head.name` | 0 | 7 |
| `API_ProjectInfo.location_team` | 0 | 5 |
| `API_ProjectInfo.location` | 0 | 5 |
| `API_ProjectInfo.untitled` | 0 | 5 |
| `API_PrimElement.header.typeID` | 0 | 5 |
| `API_Elem_Head.hasMemo` | 0 | 5 |
| `API_Box3D.zMin` | 4 | 1 |
| `API_Box3D.zMax` | 4 | 1 |
| `API_SubElement.subElem.header` | 0 | 4 |
| `API_SubElement.subElem.header.guid` | 0 | 4 |
| `API_EditPars.begC` | 0 | 4 |
| `API_Elem_Head.type.variationID` | 2 | 2 |
| `API_PrimElement.header` | 0 | 3 |
| `API_Favorite.element.header.type` | 0 | 3 |
| `API_EditPars.endC.z` | 2 | 0 |
| `API_EditPars.origC` | 0 | 2 |
| `API_Elem_Head.groupGuid` | 0 | 2 |
| `API_Favorite.element.header.guid` | 0 | 2 |
| `API_StoryInfo.data.floorId` | 0 | 2 |
| `API_ProjectInfo.userId` | 0 | 2 |
| `API_Attribute.header.modiTime` | 0 | 1 |
| `API_Attr_Head.modiTime` | 0 | 1 |
| `API_Attribute.header.name` | 0 | 1 |
| `API_SubElement.subElem.header.layer` | 0 | 1 |
| `API_ObjectSettingsPars.elemDef.header.typeID` | 1 | 0 |
| `API_ObjectSettingsPars.elemDef.header.type` | 0 | 1 |
| `API_EditPars.endC.x` | 1 | 0 |
| `API_EditPars.endC.y` | 1 | 0 |
| `API_EditPars.endC2` | 0 | 1 |
| `API_SubElement.subElem.header.floorInd` | 1 | 0 |
| `API_SubElement.subElem.header.typeID` | 1 | 0 |
| `API_SubElement.subElem.header.type` | 0 | 1 |
| `API_Favorite.element.header.floorInd` | 1 | 0 |
| `API_ProjectInfo.projectPath` | 0 | 1 |
| `API_ProjectInfo.projectName` | 0 | 1 |
| `API_StoryInfo.skipNullFloor` | 0 | 1 |
| `API_StoryInfo.data.dispOnSections` | 0 | 1 |
| `API_ProjectInfo.modiStamp` | 0 | 1 |
| `API_Elem_Head.userId` | 0 | 1 |

## 9. Shared Archicad API calls (2337)

Every `ACAPI_*` call and how many commands make it (names in `acapi_calls.csv`).

| Call | Commands | First 6 |
|---|---|---|
| `ACAPI_CallUndoableCommand` | 261 | Set3DCutPlanes, CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `ACAPI_Element_GetHeader` | 207 | ShowElementsIn3D, GetAnalyticalMemberTypesOfElements, GetLCSOfAnalyticalMembers, CreateAnalyticalLoads, GetElementFromUser, ReindexLayers |
| `ACAPI_Attribute_Get` | 191 | Set3DCutPlanes, Get3DCutPlanes, Get3DDocumentSettings, Set3DDocumentSettings, GetAttributesByType, ImportAttributesFromProject |
| `ACAPI_Environment` | 181 | Set3DCutPlanes, Get3DCutPlanes, Get3DDocumentSettings, Set3DDocumentSettings, Get3DProjectionSettings, CreateCameraSets |
| `ACAPI_Database` | 164 | StoreViewSettings, ExecuteAppCommand, GetCurrentWindowType, GetCurrentWindowDrawingScale, SetCurrentWindowDrawingScale, ChangeWindow |
| `ACAPI_Element_Get` | 142 | GetCameras, CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, GetAnalyticalSupports |
| `ACAPI_DisposeElemMemoHdls` | 125 | GetAnalyticalLoads, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetProfileValuesOfElements |
| `ACAPI_CreateAttributeIndex` | 122 | Set3DCutPlanes, Set3DDocumentSettings, GetAnalyticalModel, CreateElementsFromAnalyticalMembers, ImportAttributesFromProject, GetCurrentLayerCombination |
| `ACAPI_Window_GetDatabaseInfo` | 115 | ChangeWindow, GetContainingDatabases, CloseWindows, DeleteGhostRecords, ReindexLayers, ReindexAttributes |
| `ACAPI_Database_GetCurrentDatabase` | 109 | ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, ExecuteCommands |
| `ACAPI_Element_GetMemo` | 107 | GetAnalyticalLoads, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetProfileValuesOfElements |
| `ACAPI_Goodies` | 97 | ChangeWindow, GetElementFromUser, ConvertImages, GetBuildingMaterials, GetDetailsOfElements, SetDetailsOfElements |
| `ACAPI_Database_ChangeCurrentDatabase` | 96 | ChangeWindow, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes |
| `ACAPI_ProjectSetting_GetStorySettings` | 73 | ChangeWindow, GetMissingAttributes, ChangeDrawingLink, GetModelSummary, GetElementTable, GetDetailsOfElements |
| `ACAPI_Element_Change` | 72 | ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, CreateDrawings, SetDetailsOfElements |
| `ACAPI_Element_GetDefaults` | 69 | CreateCameraSets, CreateCameras, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes |
| `ACAPI_LibraryPart_Get` | 68 | PickLibraryPart, GetDetailsOfElements, GetRailingSegmentPatterns, GetMarkerParametersOfElements, GetGDLParametersOfLibraryParts, SetMarkerLibraryPartOfElements |
| `ACAPI_GetToken` | 61 | GetCurrentAnalyticalModel, UpdateAnalyticalModel, SetAnalyticalGenerationSettingsToNoRule, GetAnalyticalModelCheckTypeId, GetAnalyticalModelVariation, GetAnalyticalModel |
| `ACAPI_ProjectOperation_Project` | 59 | GetSpecialFolders, GetProductVersionInfo, DeleteAndReplaceAttributes, SetClassificationsOfElements, GetDesignOptionSets, SetDetailsOfElements |
| `ACAPI_LibraryPart_GetNum` | 58 | GetDetailsOfElements, GetRailingSegmentPatterns, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults, CreateSections |
| `ACAPI::Favorite::GetFavoriteManager` | 57 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, RecreateRailings, CreateWindows |
| `ACAPI_Element_Filter` | 57 | DeleteAndReplaceAttributes, SetClassificationsOfElements, SetElementUserData, SetDetailsOfElements, UpdateZones, GetCollisions |
| `ACAPI_Element_Delete` | 56 | CreateCameras, GetDefaultDesignOption, ChangeDrawingLink, SplitElements, DeleteElements, ModifyPictures |
| `ACAPI_Automate` | 54 | ShowElementsIn3D, QuitArchicad, ChangeWindow, CreateDrawings, ChangeDrawingLink, GetStoryControlPrimitives |
| `ACAPI_Element_Create` | 53 | CreateCameraSets, CreateCameras, GetDefaultDesignOption, CreateDrawings, ChangeDrawingLink, CopyElementsToDatabase |
| `ACAPI_LibPart_Get` | 53 | PickLibraryPart, GetDetailsOfElements, GetRailingSegmentPatterns, GetMarkerParametersOfElements, GetGDLParametersOfLibraryParts, SetMarkerLibraryPartOfElements |
| `ACAPI::Favorite::FavoriteManager::GetFavoriteByName` | 48 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, RecreateRailings, CreateWindows |
| `ACAPI_Window_GetCurrentWindow` | 46 | ExecuteAppCommand, GetCurrentWindowType, SetCurrentWindowDrawingScale, GetArcFromUser, ChangeDrawingLink, GetStoryControlPrimitives |
| `ACAPI_Element_ChangeMemo` | 46 | SetDetailsOfElements, SplitElements, ModifyPictures, RecreateStairs, RecreateRailings, RecreateCurtainWalls |
| `ACAPI_LibPart_GetNum` | 44 | GetDetailsOfElements, GetRailingSegmentPatterns, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults, CreateSections |
| `ACAPI_Element_GetElementInfoString` | 42 | GetElementTable, GetDetailsOfElements, SetDetailsOfElements, ModifyPictures, RecreateStairs, RecreateRailings |
| `ACAPI_Element_ChangeDefaults` | 41 | ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, SetLayerOfElementDefaults, ExecuteCommands |
| `ACAPI_Element_ChangeElementInfoString` | 41 | SetDetailsOfElements, SetElementInfoStrings, ModifyPictures, RecreateStairs, RecreateRailings, RecreateCurtainWalls |
| `ACAPI::Favorite::Favorite::GetElementType` | 40 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateWindows, CreateDoors |
| `ACAPI_Element_GetElemList` | 39 | GetCameras, CreateCameraSets, ModifyCameraSets, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes |
| `ACAPI_Window_ChangeWindow` | 39 | ChangeWindow, CreateDrawings, ChangeDrawingLink, GetStoryControlPrimitives, GetSectionElements, CopyElementsToDatabase |
| `ACAPI_Favorite_Get` | 39 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateWindows, CreateDoors |
| `ACAPI_Navigator_SearchNavigatorItem` | 38 | ChangeWindow, CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout, GetLayoutSettings |
| `ACAPI_Element_AttachObserver` | 36 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_GetDefaultsExt` | 35 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, CreateSections |
| `ACAPI_Notification_GetTranParams` | 35 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Notify_GetTranParams` | 34 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_AddClassificationItemDefault` | 33 | SetClassificationsOfElementDefaults, CreateWindows, CreateDoors, CreateMorphs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection |
| `ACAPI_Category_SetCategoryValueDefault` | 33 | SetCategoryValuesOfDefaults, CreateWindows, CreateDoors, CreateMorphs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection |
| `ACAPI_Element_SetCategoryValueDefault` | 33 | SetCategoryValuesOfDefaults, CreateWindows, CreateDoors, CreateMorphs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection |
| `ACAPI_AutoText_ChangeAutoTextFlag` | 33 | GetDetailsOfElements, SetDetailsOfElements, CopyElementsToDatabase, ModifyTexts, ModifyLabels, ModifyLevelDimensions |
| `ACAPI_AutoText_GetAutoTextFlag` | 33 | GetDetailsOfElements, SetDetailsOfElements, CopyElementsToDatabase, ModifyTexts, ModifyLabels, ModifyLevelDimensions |
| `ACAPI_View_GoToView` | 32 | ChangeWindow, ChangeDrawingLink, GetStoryControlPrimitives, GetSectionElements, CopyElementsToDatabase, ModifyPolylines |
| `ACAPI_Element_SetPropertiesOfDefaultElem` | 32 | CreateWindows, CreateDoors, CreateMorphs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `ACAPI_DisposeAddParHdl` | 31 | PickLibraryPart, GetDetailsOfElements, ModifyObjects, ModifyLamps, GetGDLParametersOfElements, SetGDLParametersOfElements |
| `ACAPI::MEP::Adapter::UniqueID::UniqueID` | 31 | GetDetailsOfElements, Get3DBoundingBoxes, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPRoutingElements, GetMEPPorts |
| `ACAPI::UniqueID::GetGuid` | 31 | GetDetailsOfElements, SetDetailsOfElements, Get3DBoundingBoxes, CreateOpenings, GetOpeningDetails, GetOpeningFloorPlanParameters |
| `ACAPI_Navigator` | 30 | Get3DDocumentSettings, Set3DDocumentSettings, CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout |
| `ACAPI_Attribute_Search` | 30 | ModifyLayers, GetFontsByName, GetUserDataOfAttributes, SetUserDataOfAttributes, DeleteUserDataOfAttributes, RenameAttributes |
| `ACAPI_Element_Tool` | 29 | SetDetailsOfElements, LockElements, UnlockElements, UngroupElements, SetSuspendGroupsMode, CreateColumns |
| `ACAPI_LibraryPart_GetParams` | 28 | PickLibraryPart, GetDetailsOfElements, ModifyObjects, ModifyLamps, GetGDLParametersOfElements, GetMarkerParametersOfElements |
| `ACAPI_Grouping_Tool` | 28 | SetDetailsOfElements, LockElements, UnlockElements, UngroupElements, CreateColumns, CreateSlabs |
| `ACAPI::ElementDefault::SetAsArchicadDefault` | 28 | RecreateRailings, SetOpeningDefault, ApplyFavoritesToElementDefaults, ApplyFavoriteToToolDefault, CreateColumns, CreateSlabs |
| `ACAPI_Attribute_GetAttributesByType` | 27 | GetAttributesByType, CreatePenTables, ModifyPens, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes |
| `ACAPI::Favorite::Favorite::GetElementDefault` | 27 | RecreateRailings, ApplyFavoritesToElementDefaults, ApplyFavoriteToToolDefault, CreateColumns, CreateSlabs, CreatePolylines |
| `ACAPI_Navigator_GetNavigatorSet` | 26 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset |
| `ACAPI_Database_GetContainingDatabase` | 26 | GetContainingDatabases, GetDetailsOfElements, SetDetailsOfElements, UpdateZones, GetCollisions, MoveElements |
| `ACAPI_LibPart_GetParams` | 26 | PickLibraryPart, GetDetailsOfElements, ModifyObjects, ModifyLamps, GetGDLParametersOfElements, GetMarkerParametersOfElements |
| `ACAPI_Favorite_Create` | 26 | RecreateRailings, CreateFavoritesFromElements, CreateColumns, CreateSlabs, CreatePolylines, CreateLineElements |
| `ACAPI_Element_ChangeParameters` | 24 | CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, ModifyHatches, ModifyLabels |
| `ACAPI_Navigator_GetNavigatorChildrenItems` | 23 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset |
| `ACAPI_Navigator_GetNavigatorItem` | 23 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset |
| `ACAPI_Navigator_GetNavigatorSetNum` | 23 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, GetLayoutSubsetSettings |
| `ACAPI_LibPart_Search` | 22 | GetDetailsOfElements, GetGDLParametersOfLibraryParts, SetMarkerLibraryPartOfElements, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults |
| `ACAPI_LibraryPart_Search` | 22 | GetDetailsOfElements, GetGDLParametersOfLibraryParts, SetMarkerLibraryPartOfElements, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults |
| `ACAPI_Property_GetPropertyDefinition` | 21 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetElementsByCriteria, GetAutoTextName, SetPropertyValuesOfElementDefaults |
| `ACAPI_Attribute_GetNum` | 20 | GetAttributesByType, CreatePenTables, ModifyPens, GetFontsByName, SetDetailsOfElements, ModifyTexts |
| `ACAPI_DisposeAttrDefsHdlsExt` | 19 | GetAttributesFromProject, ImportAttributesFromProject, GetFills, GetPenTables, GetCurrentPenTable, GetProfiles |
| `ACAPI_Font_GetFont` | 19 | GetFontsByName, GetDetailsOfElements, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions |
| `ACAPI_GetOwnResModule` | 19 | ExecuteCommands, GetClassificationsOfElements, SetClassificationsOfElements, GenerateDocumentation, GetAddOnStartupStatistics, TestProgressRing |
| `ACAPI_Attribute_GetDefExt` | 17 | GetFills, GetPenTables, GetCurrentPenTable, GetProfiles, GetComposites, CreateFills |
| `ACAPI_Font_GetFontNum` | 17 | GetFontsByName, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts |
| `ACAPI_Font_SearchFont` | 17 | GetFontsByName, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts |
| `ACAPI_Element_Edit` | 17 | SetDetailsOfElements, MoveElements, CopyElementsToDatabase, ElevateElements, RotateElements, MirrorElements |
| `ACAPI::Library::GetLibraryManager` | 17 | GetLibraries, GetAvailableLibraryParts, GetLibrariesOfLibParts, FindLibraryParts, GetLibraryPartDetails, ModifyLibraryList |
| `ACAPI_Interface` | 16 | Set3DCutPlanes, Get3DCutawayStatus, Set3DCutawayStatus, GetPointFromUser, GetLineFromUser, GetArcFromUser |
| `ACAPI::v1::UniqueID::GetGuid` | 16 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, GetMEPPorts, GetMEPDistributionSystems, CreateMEPRoutingElements |
| `ACAPI::Library::v1::GetLibraryManager` | 16 | GetLibraries, GetAvailableLibraryParts, FindLibraryParts, GetLibraryPartDetails, ModifyLibraryList, GetLibraryPartMetadata |
| `ACAPI::Favorite::Favorite::GetName` | 15 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetAllFavorites, ImportFavorites |
| `ACAPI::UniqueID::UniqueID` | 15 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetDetailsOfElements, Get3DBoundingBoxes |
| `ACAPI::DesignOptions::CreateDesignOptionManager` | 15 | GetDesignOptions, GetDesignOptionSets, GetDesignOptionCombinations, GetElementsOfDesignOptions, GetDesignOptionForElements, CreateDesignOptionSets |
| `ACAPI::Favorite::FavoriteFolder::GetName` | 15 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, CreateFavoritesFromElements, ImportFavorites, GetFavoriteFolders, GetFavoriteContents |
| `ACAPI::Favorite::FavoriteFolder::GetSubFolders` | 15 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, CreateFavoritesFromElements, ImportFavorites, GetFavoriteFolders, GetFavoriteContents |
| `ACAPI::Favorite::FavoriteManager::GetRootFolder` | 15 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, CreateFavoritesFromElements, ImportFavorites, GetFavoriteFolders, GetFavoriteContents |
| `ACAPI::Element::Opening::Get` | 14 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetDetailsOfElements, Get3DBoundingBoxes |
| `ACAPI_Category_GetElementCategories` | 14 | GetElementCategories, GetCategoryValuesOfElements, GetCategoryValuesOfDefaults, SetCategoryValuesOfDefaults, SetCategoryValuesOfElements, RecreateStairs |
| `ACAPI_Property_GetPropertyValueString` | 14 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetElementsByCriteria, GetFavoriteDetails, GetFavoriteContents |
| `ACAPI::MEP::RoutingElement::Get` | 14 | GetDetailsOfElements, Get3DBoundingBoxes, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPRoutingElements, CreateMEPRoutingElements |
| `ACAPI::MEP::UniqueID::UniqueID` | 14 | GetDetailsOfElements, GetMEPElementDetails, CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPPorts, CheckMEPPortConnectability |
| `ACAPI_Analytical_GetCurrentAnalyticalModel` | 13 | GetCurrentAnalyticalModel, UpdateAnalyticalModel, GetAnalyticalModelVariation, GetAnalyticalMembers, GetAnalyticalMemberDetails, GetAnalyticalReleases |
| `ACAPI_Attribute_Modify` | 13 | ModifyLayers, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, RenameAttributes |
| `ACAPI_FreeGDLModelViewOptionsPtr` | 13 | GetMissingAttributes, CreateDrawings, ChangeDrawingLink, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails |
| `ACAPI::DesignOptions::DesignOptionManager::GetAllDesignOptions` | 13 | GetDesignOptions, GetElementsOfDesignOptions, CreateDesignOptionCombinations, DeactivateDesignOptionsInCombinations, SetActiveDesignOptionsInCombinations, ActivateDesignOptionsInCombinations |
| `ACAPI_Element_GetClassificationItems` | 13 | GetModelSummary, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI_Element_GetPropertyDefinitions` | 13 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_GraphicalOverride_GetOverrideRuleGroup` | 13 | CreateGraphicalOverrideRule, GetGraphicalOverrideRules, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `ACAPI_GraphicalOverride_GetOverrideRuleGroupList` | 13 | CreateGraphicalOverrideRule, GetGraphicalOverrideRules, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `ACAPI_ProjectSetting_ChangeStorySettings` | 12 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories |
| `ACAPI_GetOwnLocation` | 12 | GetClassificationsOfElements, SetClassificationsOfElements, TestProgressRing, GetDetailsOfElements, SetDetailsOfElements, FilterElements |
| `ACAPI_Element_AddClassificationItem` | 12 | SetClassificationsOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI_Element_GetConnectedElements` | 12 | GetConnectedElements, SplitElements, GetQuantitiesOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls |
| `ACAPI_Grouping_GetConnectedElements` | 12 | GetConnectedElements, SplitElements, GetQuantitiesOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls |
| `ACAPI_Element_GetPropertyValues` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SetProperties` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetOperators` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_Trim_GetTrimmingElements` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI::Library::LibraryManager::GetLibPartByName` | 12 | GetAvailableLibraryParts, GetLibrariesOfLibParts, GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata |
| `ACAPI_TeamworkControl_GetUsernameFromId` | 12 | SetElementNotificationClient, GetProjectDataKeys, ReserveProjectData, GetDocumentRevisions, GetTeamworkProjectInfo, ReserveElements |
| `ACAPI_Teamwork_GetUsernameFromId` | 12 | SetElementNotificationClient, GetProjectDataKeys, ReserveProjectData, GetDocumentRevisions, GetTeamworkProjectInfo, ReserveElements |
| `ACAPI_DisposeAttrDefsHdls` | 11 | GetLayerCombinations, GetLines, ModifyLayers, ReindexLayers, CreateBuildingMaterials, CreateLayers |
| `ACAPI_GraphicalOverride_GetOverrideRuleList` | 11 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateGraphicalOverrideRule, GetGraphicalOverrideRules |
| `ACAPI_Category_GetCategoryValue` | 11 | GetCategoryValuesOfElements, SetCategoryValuesOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows |
| `ACAPI_Element_GetCategoryValue` | 11 | GetCategoryValuesOfElements, SetCategoryValuesOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows |
| `ACAPI_Category_SetCategoryValue` | 11 | SetCategoryValuesOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI_Element_SetCategoryValue` | 11 | SetCategoryValuesOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI_Property_GetPropertyGroups` | 11 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetElementsByCriteria, CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `ACAPI::MEP::RoutingSegment::Get` | 11 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, GetMEPSystemGroups |
| `ACAPI_Element_SolidLink_Create` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetFlags` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetOperation` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetTargets` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_Trim_ElementsWith` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_Trim_GetTrimType` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `IFCAPI::GetObjectAccessor` | 11 | GetElementsByIFCIds, GetIFCIdsOfElements, GetIFCTypeOfElements, GetIFCPropertiesOfElements, GetIFCAttributesOfElements, GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::GetObjectAccessor` | 11 | GetElementsByIFCIds, GetIFCIdsOfElements, GetIFCTypeOfElements, GetIFCPropertiesOfElements, GetIFCAttributesOfElements, GetIFCClassificationReferencesOfElements |
| `ACAPI::Library::v1::LibraryManager::GetLibPartByName` | 11 | GetAvailableLibraryParts, GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters |
| `ACAPI::Library::LibraryManager::GetLibPartByLibInd` | 11 | GetLibrariesOfLibParts, GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters |
| `ACAPI_Attribute_ModifyExt` | 10 | ImportAttributesFromProject, CreateFills, CreatePenTables, ModifyPens, CreateProfiles, CreateComposites |
| `ACAPI_GraphicalOverride_GetOverrideRuleById` | 10 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateGraphicalOverrideRule, GetGraphicalOverrideRules |
| `ACAPI_Element_RemoveClassificationItem` | 10 | SetClassificationsOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI::DesignOptions::DesignOption::GetGuid` | 10 | GetDesignOptions, GetDesignOptionSets, GetDesignOptionCombinations, GetElementsOfDesignOptions, GetDesignOptionForElements, CreateDesignOptions |
| `ACAPI_Hotlink_GetHotlinkNode` | 10 | GetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails, GetHotlinks, CreateHotlinkNodes, CreateHotlinkInstances, UpdateHotlinks |
| `ACAPI_Property_GetPropertyDefinitions` | 10 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetElementsByCriteria, CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `ACAPI::MEP::RoutingNode::Get` | 10 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements |
| `ACAPI::MEP::v1::RoutingElement::Get` | 10 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements |
| `ACAPI_Element_CreateExt` | 10 | CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, CreateSections, CreateElevations |
| `ACAPI::Library::LibraryManager::GetGSMObjectOfLibPart` | 10 | GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, GetLibraryPartScripts |
| `ACAPI::Library::v1::LibraryManager::GetGSMObjectOfLibPart` | 10 | GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, GetLibraryPartScripts |
| `ACAPI::Library::v1::LibraryManager::GetLibPartByLibInd` | 10 | GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, GetLibraryPartScripts |
| `ACAPI_Attribute_Create` | 9 | ReindexLayers, DuplicateAttributes, CreateBuildingMaterials, CreateLayers, CreateLayerCombinations, CreateLines |
| `ACAPI::Element::Opening::Modify` | 9 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetDetailsOfElements, CreateOpenings |
| `ACAPI::DesignOptions::DesignOptionManager::GetDesignOptionCombinations` | 9 | GetDesignOptionCombinations, DeactivateDesignOptionsInCombinations, SetActiveDesignOptionsInCombinations, ActivateDesignOptionsInCombinations, DuplicateDesignOptionCombinations, RenameDesignOptionCombinations |
| `ACAPI::MEP::v1::RoutingNode::Get` | 9 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements |
| `ACAPI::MEP::v1::RoutingSegment::Get` | 9 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, CreateMEPTakeOffs |
| `ACAPI::Keynote::CreateKeynoteManager` | 9 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, ModifyKeynoteItems |
| `ACAPI::Keynote::KeynoteFolder::GetDirectSubFolders` | 9 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, ModifyKeynoteItems |
| `ACAPI::Keynote::KeynoteManager::GetRootFolder` | 9 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, ModifyKeynoteItems |
| `ACAPI::Keynote::v1::CreateKeynoteManager` | 9 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, ModifyKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteFolder::GetDirectSubFolders` | 9 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, ModifyKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteManager::GetRootFolder` | 9 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, ModifyKeynoteItems |
| `ACAPI_ProjectOperation_ReloadLibraries` | 9 | DeleteEmbeddedLibraryItems, ReloadLibraries, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, CopyLibraryParts |
| `ACAPI::types::Err::Err` | 9 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections, CreateElectricalPanels |
| `ACAPI_ProjectSettings_GetSpecFolder` | 8 | GetSpecialFolders, PickLibraryPartSaveLocation, AddFilesToEmbeddedLibrary, DeleteEmbeddedLibraryItems, CreateLibraryParts, CreateFolderInEmbeddedLibrary |
| `ACAPI_Attribute_GetFolder` | 8 | GetAttributesByType, DeleteAttributeFolders, RenameAttributeFolders, MoveAttributesAndFolders, ReindexLayers, ReindexAttributes |
| `ACAPI_Attribute_CreateExt` | 8 | ImportAttributesFromProject, CreateFills, CreatePenTables, CreateProfiles, CreateComposites, ReindexAttributes |
| `ACAPI::Element::CreateOpeningDefault` | 8 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateOpenings, GetOpeningDefault |
| `ACAPI::DesignOptions::DesignOptionManager::GetDesignOptionSets` | 8 | GetDesignOptionSets, CreateDesignOptions, CreateDesignOptionCombinations, SetActiveDesignOptionsInCombinations, MoveDesignOptionsToAnotherSet, RenameDesignOptionSets |
| `ACAPI_Element_GetPropertyValuesByGuid` | 8 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetElementsByCriteria, GetPropertyValuesOfElements, GetTypedPropertyValuesOfElements |
| `ACAPI::MEP::RoutingElement::GetRoutingNodeIds` | 8 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements |
| `ACAPI::MEP::v1::RoutingElement::GetRoutingNodeIds` | 8 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements |
| `ACAPI_Element_Get3DInfo` | 8 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements |
| `ACAPI_ModelAccess_Get3DInfo` | 8 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements |
| `ACAPI_ModelAccess_GetComponent` | 8 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements |
| `ACAPI_AutoText_GetAutoTexts` | 8 | GetProjectInfoFields, SetProjectInfoField, GetAutoTextKeys, GetAutoTextName, CreateProjectInfoFields, DeleteProjectInfoFields |
| `ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName` | 8 | GetProjectDataKeys, GetProjectData, SetProjectData, DeleteProjectData, ReserveProjectData, ReleaseProjectData |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCoverFillsIndex` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningFloorPlanParameters, SetOpeningDefault |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCutSurfacesLineIndex` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningFloorPlanParameters, SetOpeningDefault |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetOutlinesOverheadLineIndex` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningFloorPlanParameters, SetOpeningDefault |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetOutlinesUncutLineIndex` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningFloorPlanParameters, SetOpeningDefault |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetReferenceAxisLineTypeIndex` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningFloorPlanParameters, SetOpeningDefault |
| `ACAPI::Element::Opening::GetFloorPlanParameters` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetOpeningFloorPlanParameters, GetOpeningSymbolParameters |
| `ACAPI::Favorite::Favorite::IsValid` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetAllFavorites, ImportFavorites |
| `ACAPI::Favorite::FavoriteManager::GetAllFavorites` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetAllFavorites, ImportFavorites |
| `ACAPI_Favorite_GetNum` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetFavoritesByType, ImportFavorites |
| `ACAPI::DesignOptions::DesignOption::GetName` | 7 | GetDesignOptions, GetDesignOptionForElements, CreateDesignOptionCombinations, SetActiveDesignOptionsInCombinations, DeleteDesignOptions, DeleteDesignOptionSets |
| `ACAPI_Navigator_GetNavigatorView` | 7 | CreateDrawings, ChangeDrawingLink, GetViewSettings, SetViewSettings, GetView2DTransformations, SetViewRotation |
| `ACAPI::MEP::Element::Get` | 7 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts, CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements |
| `ACAPI::MEP::ElementBase::GetAnchorPoint` | 7 | GetDetailsOfElements, GetMEPElementDetails, CreateMEPRoutingElements, ModifyMEPRoutingElements, GetElectricalPanels, GetElectricalDevices |
| `ACAPI::MEP::ElementBase::GetObjectXSize` | 7 | GetDetailsOfElements, GetMEPElementDetails, GetElectricalPanels, GetElectricalDevices, CreateElectricalPanels, CreateElectricalDevices |
| `ACAPI::MEP::ElementBase::GetObjectYSize` | 7 | GetDetailsOfElements, GetMEPElementDetails, GetElectricalPanels, GetElectricalDevices, CreateElectricalPanels, CreateElectricalDevices |
| `ACAPI::MEP::Port::Get` | 7 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts, ModifyMEPRoutingElements, ModifyMEPPorts, CheckMEPPortConnectability |
| `ACAPI::MEP::RoutingElement::GetRoutingSegmentIds` | 7 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::GetPosition` | 7 | GetDetailsOfElements, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, CreateMEPTakeOffs |
| `ACAPI::MEP::v1::Element::Get` | 7 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts, CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements |
| `ACAPI::MEP::v1::Port::Get` | 7 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts, ModifyMEPRoutingElements, ModifyMEPPorts, CheckMEPPortConnectability |
| `ACAPI::MEP::v1::RoutingElement::GetRoutingSegmentIds` | 7 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::GetPosition` | 7 | GetDetailsOfElements, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, CreateMEPTakeOffs |
| `ACAPI_Selection_Get` | 7 | GetSelectedElements, ChangeSelectionOfElements, GetMarquee, UpdateZones, DeleteSelectedElements, ZoomToElements |
| `ACAPI_3D_GetComponent` | 7 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements |
| `ACAPI_Element_CalcBounds` | 7 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, CreateAssociativeDimensionsOnSection, CreateLibraryPartFromElements |
| `ACAPI::Favorite::Favorite::GetParentFolder` | 7 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, UpdateFavoritesFromElements, GetFavoriteSettings, CreateFavorite, ChangeFavorite |
| `ACAPI::Library::Library::IsPackage` | 7 | GetLibraries, GetLibrariesOfLibParts, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages |
| `ACAPI::Library::LibraryManager::GetLibraryOfLibPart` | 7 | GetLibrariesOfLibParts, GetLibraryPartDetails, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages |
| `ACAPI::Library::LibPart::GetLocation` | 7 | FindLibraryParts, GetLibraryPartDetails, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages |
| `ACAPI::Library::v1::LibPart::GetLocation` | 7 | FindLibraryParts, GetLibraryPartDetails, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages |
| `ACAPI::Library::LibraryManager::LoadGSMObjectFromFile` | 7 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, GetLibraryPartFileInfo, CopyLibraryParts, SetLibraryPartPictureImages |
| `ACAPI::Library::v1::LibraryManager::LoadGSMObjectFromFile` | 7 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, GetLibraryPartFileInfo, CopyLibraryParts, SetLibraryPartPictureImages |
| `ACAPI_AddOnObject_GetObjectGuidFromName` | 7 | GetProjectData, SetProjectData, DeleteProjectData, ReserveProjectData, ReleaseProjectData, RequestProjectData |
| `ACAPI_AddOnObject_GetUniqueObjectGuidFromName` | 7 | GetProjectData, SetProjectData, DeleteProjectData, ReserveProjectData, ReleaseProjectData, RequestProjectData |
| `ACAPI_Property_SetPropertyValueFromString` | 7 | SetPropertyValuesOfElements, SetPropertyValuesOfElementDefaults, SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements |
| `ACAPI::IsDomainAvailable` | 6 | GetProductVersionInfo, CreateMEPRoutingElements, ModifyMEPPreferenceTables, CreateElectricalPanels, CreateElectricalDevices, CreateMEPFlexibleSegments |
| `ACAPI_Attribute_GetDef` | 6 | GetLayerCombinations, GetLines, ReindexLayers, CreateLayerCombinations, CreateLines, CreateZoneCategories |
| `ACAPI::Element::Opening::Modifier::GetFloorPlanParameters` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningFloorPlanParameters, SetOpeningSymbolParameters |
| `ACAPI::Element::OpeningDefault::Modifier::GetFloorPlanParameters` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::OpeningDefault::Modify` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCoverFillsIndex` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCutSurfacesLineIndex` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetOutlinesOverheadLineIndex` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetOutlinesUncutLineIndex` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetReferenceAxisLineTypeIndex` | 6 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::MEP::IsAccessory` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsBranch` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsCableCarrier` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsElbow` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsElectricalCircuit` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsElectricalDevice` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsElectricalPanel` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsEquipment` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsFitting` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsFlexibleSegment` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsPiping` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsRigidSegment` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsRoutingElement` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsTakeOff` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsTerminal` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsTransition` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::IsVentilation` | 6 | GetDetailsOfElements, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::ModifiableElement::Get` | 6 | GetDetailsOfElements, GetMEPElementDetails, CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RigidSegment::Get` | 6 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPElementDetails, GetMEPSystemGroups, ModifyMEPPhysicalSystems, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::GetElbowIds` | 6 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::GetTransitionIds` | 6 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetRigidSegmentIds` | 6 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::ModifiableElement::Get` | 6 | GetDetailsOfElements, GetMEPElementDetails, CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::GetBendIds` | 6 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::GetTransitionIds` | 6 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetRigidSegmentIds` | 6 | GetDetailsOfElements, Get3DBoundingBoxes, GetMEPRoutingElements, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::Favorite::FavoriteFolder::GetParentFolder` | 6 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, GetFavoriteSettings, CreateFavorite, MoveFavoriteFolder, GetFavoriteDefaults |
| `ACAPI::Favorite::FavoriteFolder::GetPath` | 6 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, GetFavoriteSettings, CreateFavorite, MoveFavoriteFolder, GetFavoriteDefaults |
| `ACAPI::Favorite::FavoriteFolder::IsRoot` | 6 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, GetFavoriteSettings, CreateFavorite, MoveFavoriteFolder, GetFavoriteDefaults |
| `ACAPI::MEP::RoutingElement::GetRoutingNodeDefaultParameters` | 6 | CreateFavoritesFromElements, UpdateFavoritesFromElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingElement::GetRoutingSegmentDefaultParameters` | 6 | CreateFavoritesFromElements, UpdateFavoritesFromElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::Favorite::FavoriteFolder::GetFavorites` | 6 | GetFavoriteFolders, GetFavoriteContents, DeleteFavoritesWithManager, CreateFavoriteFolder, RenameFavoriteFolder, DeleteFavoriteFolder |
| `IFCAPI::ObjectAccessor::CreateElementObjectID` | 6 | GetIFCIdsOfElements, GetIFCTypeOfElements, GetIFCPropertiesOfElements, GetIFCAttributesOfElements, GetIFCClassificationReferencesOfElements, GetIFCSpatialStructure |
| `IFCAPI::ObjectAccessor::GetGlobalId` | 6 | GetIFCIdsOfElements, GetIFCSpatialStructure, GetIFCAssignments, GetStories, InsertStory, ModifyStory |
| `IFCAPI::v1::ObjectAccessor::CreateElementObjectID` | 6 | GetIFCIdsOfElements, GetIFCTypeOfElements, GetIFCPropertiesOfElements, GetIFCAttributesOfElements, GetIFCClassificationReferencesOfElements, GetIFCSpatialStructure |
| `IFCAPI::v1::ObjectAccessor::GetGlobalId` | 6 | GetIFCIdsOfElements, GetIFCSpatialStructure, GetIFCAssignments, GetStories, InsertStory, ModifyStory |
| `ACAPI::Keynote::KeynoteItem::GetId` | 6 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteItems, ModifyKeynoteItems, DeleteKeynoteItems, CreateKeynoteLabels |
| `ACAPI::Keynote::v1::KeynoteItem::GetId` | 6 | GetKeynoteTree, GetKeynoteAutoTexts, CreateKeynoteItems, ModifyKeynoteItems, DeleteKeynoteItems, CreateKeynoteLabels |
| `ACAPI_LibraryManagement_CopyFilesIntoLibrary` | 6 | CopyFilesIntoEmbeddedLibrary, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::Library::IsPackage` | 6 | GetLibraries, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::Library::IsBuiltIn` | 6 | GetLibrariesOfLibParts, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::Library::IsEmbedded` | 6 | GetLibrariesOfLibParts, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::Library::IsLocal` | 6 | GetLibrariesOfLibParts, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::Library::IsServer` | 6 | GetLibraryPartDetails, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::Library::IsServer` | 6 | GetLibraryPartDetails, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::LibraryManager::GetLibraryOfLibPart` | 6 | GetLibraryPartDetails, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::CopyTo` | 6 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, CopyLibraryParts, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::CopyTo` | 6 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, CopyLibraryParts, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::MEP::ElectricalPanel::Get` | 6 | GetElectricalPanels, GetElectricalCircuits, CreateElectricalPanels, CreateElectricalCircuits, DeleteElectricalCircuits, ConnectToElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Get` | 6 | GetElectricalCircuits, CreateElectricalDevices, CreateElectricalCircuits, DeleteElectricalCircuits, ModifyElectricalCircuits, ConnectToElectricalCircuits |
| `ACAPI::MEP::GetElectricalProjectSettings` | 6 | GetElectricalProjectSettings, CreateElectricalDevices, CreateElectricalCircuits, ModifyElectricalCircuits, ModifyElectricalDevices, ModifyElectricalProjectSettings |
| `ACAPI_Hotlink_GetHotlinkInstances` | 6 | GetHotlinks, UpdateHotlinks, ChangeHotlinkNodes, BreakHotlinkNodes, DeleteHotlinkNodes, MergeFile |
| `ACAPI_View_GetDocumentFrom3DSettings` | 5 | Get3DDocumentSettings, Set3DDocumentSettings, GetCollisions, DeleteElements, SetActiveRenovationFilter |
| `ACAPI_UserInput_ClearNeigFilter` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_UserInput_GetPoint` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_UserInput_InitNeigFilter` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_UserInput_SetConstraint` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_UserInput_SetNeigFilter` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_Attribute_GetFolderContent` | 5 | GetAttributesByType, MoveAttributesAndFolders, ReindexLayers, ReindexAttributes, DuplicateAttributes |
| `ACAPI::Element::OpeningDefault::GetFloorPlanParameters` | 5 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetOpeningDefault |
| `ACAPI_GraphicalOverride_ChangeOverrideRule` | 5 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, CreateGraphicalOverrideRule, ModifyGraphicOverrideRules |
| `ACAPI_HierarchicalEditing_GetHierarchicalElementOwner` | 5 | GetMissingAttributes, GetDetailsOfElements, GetHierarchicalElementOwners, GetElementsByCriteria, ModifyRailings |
| `ACAPI_Navigator_ModelViewOptions_Get` | 5 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `ACAPI_Classification_GetClassificationSystems` | 5 | GetAllClassificationSystems, ImportClassificationsXml, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames |
| `ACAPI_Classification_GetClassificationSystemRootItems` | 5 | GetClassificationItemParents, ImportClassificationsXml, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames |
| `ACAPI::DesignOptions::DesignOptionSet::GetName` | 5 | GetDesignOptionSets, CreateDesignOptions, CreateDesignOptionCombinations, SetActiveDesignOptionsInCombinations, MoveDesignOptionsToAnotherSet |
| `ACAPI::MEP::ElementBase::GetObjectId` | 5 | GetDetailsOfElements, GetMEPElementDetails, GetElectricalPanels, GetElectricalDevices, ModifyMEPElements |
| `ACAPI::MEP::RoutingElement::GetDomain` | 5 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, CreateMEPTakeOffs |
| `ACAPI::MEP::RoutingSegment::GetPreferenceTableId` | 5 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegment::GetRoutingElementId` | 5 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPSystemGroups, ModifyMEPPhysicalSystems, CreateMEPTakeOffs |
| `ACAPI::MEP::v1::ElementBase::GetAnchorPoint` | 5 | GetDetailsOfElements, GetMEPElementDetails, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::GetDomain` | 5 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, CreateMEPTakeOffs |
| `ACAPI::MEP::v1::RoutingSegment::GetPreferenceTableId` | 5 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetAnchorAltitude` | 5 | SetDetailsOfElements, CreateOpenings, SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::Opening::GetExtrusionParameters` | 5 | SetDetailsOfElements, Get3DBoundingBoxes, CreateOpenings, GetOpeningDetails, SetOpeningDetails |
| `ACAPI_DisposeParagraphsHdl` | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `ACAPI_Renovation_GetRenovationFilters` | 5 | GetCollisions, DeleteElements, SetViewSettings, GetRenovationFilters, SetActiveRenovationFilter |
| `ACAPI_LibraryPart_CloseParameters` | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_LibraryPart_GetActParameters` | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_LibraryPart_OpenParameters` | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_Goodies_GetMarkerParent` | 5 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors |
| `ACAPI_LibraryPart_GetMarkerParent` | 5 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors |
| `ACAPI::Element::OpeningExtrusionParameters::GetLinkedStatus` | 5 | GetOpeningDetails, SetOpeningDetails, GetOpeningDefault, SetOpeningDefault, PlaceOpenings |
| `ACAPI::MEP::RoutingElementDefault::Modifier::SetRoutingNodeDefault` | 5 | CreateFavoritesFromElements, UpdateFavoritesFromElements, CreateMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingElementDefault::Modifier::SetRoutingSegmentDefault` | 5 | CreateFavoritesFromElements, UpdateFavoritesFromElements, CreateMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingElementDefault::Modify` | 5 | CreateFavoritesFromElements, UpdateFavoritesFromElements, CreateMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI_GraphicalOverride_CreateOverrideRuleGroup` | 5 | CreateGraphicalOverrideRule, CreateGraphicOverrideRules, CreateGraphicOverrideRuleGroups, DeleteGraphicOverrideRuleGroups, MoveGraphicOverrideRules |
| `ACAPI_GraphicalOverride_GetOverrideCombination` | 5 | CreateGraphicalOverrideCombination, GetGraphicOverrideCombinations, ModifyGraphicOverrideCombinations, GetActiveGraphicalOverrideCombination, SetActiveGraphicalOverrideCombination |
| `IFCAPI::ObjectID::ObjectID` | 5 | GetIFCIdsOfElements, GetIFCTypeOfElements, GetStories, InsertStory, ModifyStory |
| `IFCAPI::v1::ObjectID::ObjectID` | 5 | GetIFCIdsOfElements, GetIFCTypeOfElements, GetStories, InsertStory, ModifyStory |
| `ACAPI_Markup_GetList` | 5 | CreateIssue, DeleteIssue, GetIssues, ExportIssuesToBCF, ImportMarkupsFromPDF |
| `ACAPI::Keynote::KeynoteFolder::GetDirectItems` | 5 | GetKeynoteTree, GetKeynoteAutoTexts, ModifyKeynoteItems, DeleteKeynoteItems, CreateKeynoteLabels |
| `ACAPI::Keynote::KeynoteFolder::GetId` | 5 | GetKeynoteTree, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, DeleteKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::GetDirectItems` | 5 | GetKeynoteTree, GetKeynoteAutoTexts, ModifyKeynoteItems, DeleteKeynoteItems, CreateKeynoteLabels |
| `ACAPI::Keynote::v1::KeynoteFolder::GetId` | 5 | GetKeynoteTree, CreateKeynoteFolders, CreateKeynoteItems, ModifyKeynoteFolders, DeleteKeynoteFolders |
| `ACAPI::Library::Library::GetLocation` | 5 | GetLibraries, GetLibrariesOfLibParts, GetLibraryPartDetails, ModifyLibraryList, CopyLibraryParts |
| `ACAPI::Error::Error` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::IsEditable` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modify` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::IsEditable` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modify` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::Library::IsBuiltIn` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::Library::IsEmbedded` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::Library::v1::Library::IsLocal` | 5 | SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, SetLibraryPartPictureImages, UpdateLibraryPartSections |
| `ACAPI::MEP::SystemGroup::Get` | 5 | GetMEPDistributionSystems, GetMEPSystemGroups, CreateMEPPhysicalSystems, ModifyMEPSystemGroups, DeleteMEPPhysicalSystems |
| `ACAPI::MEP::RoutingNode::Modify` | 5 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNodeDefault::GetElbowDefault` | 5 | CreateMEPRoutingElements, ModifyMEPRoutingElements, GetMEPToolDefaults, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNodeDefault::GetTransitionDefault` | 5 | CreateMEPRoutingElements, ModifyMEPRoutingElements, GetMEPToolDefaults, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI_Hotlink_GetHotlinkNodes` | 5 | GetHotlinks, CreateHotlinkNodes, UpdateHotlinks, ChangeHotlinkNodes, MergeFile |
| `ACAPI_View_Get3DProjectionSets` | 4 | Get3DProjectionSettings, CreateCameraSets, ModifyCameraSets, Set3DProjectionSettings |
| `ACAPI_Element_Select` | 4 | ShowElementsIn3D, ChangeSelectionOfElements, UpdateZones, ZoomToElements |
| `ACAPI_Selection_Select` | 4 | ShowElementsIn3D, ChangeSelectionOfElements, UpdateZones, ZoomToElements |
| `ACAPI_Analytical_GetCurveElements` | 4 | GetAnalyticalMembers, GetAnalyticalMemberDetails, GetLCSOfAnalyticalMembers, CreateAnalyticalLoads |
| `ACAPI_Analytical_GetSurfaceElements` | 4 | GetAnalyticalMembers, GetAnalyticalMemberDetails, GetLCSOfAnalyticalMembers, CreateAnalyticalLoads |
| `ACAPI_Database_RedrawCurrentDatabase` | 4 | RedrawCurrentDatabase, CreateLayout, RenameNavigatorItem, DeleteNavigatorItems |
| `ACAPI_Attribute_Delete` | 4 | DeleteAttributes, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes |
| `ACAPI_Attribute_Move` | 4 | MoveAttributesAndFolders, ReindexLayers, ReindexAttributes, DuplicateAttributes |
| `ACAPI_Database_JsonQuery` | 4 | GetUsedAttributes, GetUnusedAttributes, ConsolidateLines, ConsolidateFills |
| `ACAPI_Favorite_Change` | 4 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, UpdateFavoritesFromElements |
| `ACAPI_Navigator_ModelViewOptions_GetNum` | 4 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails |
| `ACAPI_Classification_GetClassificationItem` | 4 | DeleteClassificationItems, UpdateClassificationItems, GetClassificationItemParents, GetClassificationItemVisibility |
| `ACAPI_Classification_GetClassificationItemChildren` | 4 | ImportClassificationsXml, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames |
| `ACAPI::DesignOptions::DesignOptionManager::GetDesignOptionsOfSet` | 4 | GetDesignOptionSets, CreateDesignOptionCombinations, SetActiveDesignOptionsInCombinations, DeleteDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionCombination::GetGuid` | 4 | GetDesignOptionCombinations, CreateDesignOptionCombinations, DuplicateDesignOptionCombinations, GetDesignOptionCombinationOfViews |
| `ACAPI_IFC_GetIFCExportTranslatorsList` | 4 | ShowIFCExportSettings, GetIFCExportTranslators, ImportIssuesFromBCF, IFCFileOperation |
| `ACAPI_Database_NewDatabase` | 4 | CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout |
| `ACAPI_Database_GetMasterLayoutDatabases` | 4 | CreateLayout, SetLayoutSettings, GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Navigator_GetLayoutSets` | 4 | CreateLayout, GetLayoutSettings, SetLayoutSettings, RenameNavigatorItem |
| `ACAPI_Navigator_SetNavigatorItemPosition` | 4 | CreateLayout, ChangeLayoutSubsetSettings, MoveNavigatorItem, ReorderNavigatorItems |
| `ACAPI_Navigator_GetNavigatorParentItem` | 4 | ChangeLayoutSubsetSettings, RenameNavigatorItem, ReorderNavigatorItems, GetNavigatorParentItems |
| `ACAPI_Category_GetCategoryValueDefault` | 4 | GetCategoryValuesOfDefaults, SetCategoryValuesOfDefaults, CreateWindows, CreateDoors |
| `ACAPI_Element_GetCategoryValueDefault` | 4 | GetCategoryValuesOfDefaults, SetCategoryValuesOfDefaults, CreateWindows, CreateDoors |
| `ACAPI::MEP::Branch::Get` | 4 | GetDetailsOfElements, GetMEPElementDetails, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::ElementBase::GetOrientation` | 4 | GetDetailsOfElements, GetMEPElementDetails, GetElectricalPanels, GetElectricalDevices |
| `ACAPI::MEP::IsBend` | 4 | GetDetailsOfElements, GetMEPElements, GetMEPElementDetails, TransferMEPSettings |
| `ACAPI::MEP::RigidSegment::GetRoutingSegmentId` | 4 | GetDetailsOfElements, GetMEPElementDetails, GetMEPSystemGroups, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::RoutingElement::GetLogicallyConnectedPortIdAtRouteBegin` | 4 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::GetLogicallyConnectedPortIdAtRouteEnd` | 4 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetBeginNodeId` | 4 | GetDetailsOfElements, GetMEPRoutingElements, CreateMEPTakeOffs, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetCrossSectionShape` | 4 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetEndNodeId` | 4 | GetDetailsOfElements, GetMEPRoutingElements, CreateMEPTakeOffs, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::Branch::Get` | 4 | GetDetailsOfElements, GetMEPElementDetails, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RigidSegment::Get` | 4 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPElementDetails, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::GetLogicallyConnectedPortIdAtRouteBegin` | 4 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::GetLogicallyConnectedPortIdAtRouteEnd` | 4 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetBeginNodeId` | 4 | GetDetailsOfElements, GetMEPRoutingElements, CreateMEPTakeOffs, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetCrossSectionShape` | 4 | GetDetailsOfElements, GetMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetEndNodeId` | 4 | GetDetailsOfElements, GetMEPRoutingElements, CreateMEPTakeOffs, RebuildMEPRoutingElements |
| `ACAPI_AutoText_GetNoteKeywordForAutotextID` | 4 | GetDetailsOfElements, ModifyAssociativeDimensions, GetDimensionData, GetNoteAutoTextKeywords |
| `ACAPI_Element_GetNoteKeywordForAutotextID` | 4 | GetDetailsOfElements, ModifyAssociativeDimensions, GetDimensionData, GetNoteAutoTextKeywords |
| `ACAPI::Element::OpeningExtrusionParameters::GetAnchorAltitude` | 4 | SetDetailsOfElements, CreateOpenings, GetOpeningDetails, GetOpeningDefault |
| `ACAPI_Renovation_GetActualRenovationFilter` | 4 | GetCollisions, DeleteElements, GetRenovationFilters, SetActiveRenovationFilter |
| `ACAPI_Polygon_DeletePolyNode` | 4 | SplitElements, ModifyWalls, ModifySlabs, ModifyRoofs |
| `ACAPI_Polygon_InsertPolyNode` | 4 | SplitElements, ModifyWalls, ModifySlabs, ModifyRoofs |
| `ACAPI::Element::OpeningExtrusionParameters::GetAnchor` | 4 | Get3DBoundingBoxes, CreateOpenings, GetOpeningDetails, GetOpeningDefault |
| `ACAPI_LibraryPart_ChangeAParameter` | 4 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_LibraryPart_GetLibPartToolVariation` | 4 | ChangeLibraryPartOfElements, GetAvailableLibraryParts, GetLibraryPartTypeDetails, GetUnusedLibraryParts |
| `ACAPI_ElementGroup_GetGroup` | 4 | CreateGroups, UngroupElements, GetGroupsOfElements, GetElementsOfGroups |
| `ACAPI_Grouping_GetGroup` | 4 | CreateGroups, UngroupElements, GetGroupsOfElements, GetElementsOfGroups |
| `ACAPI::Favorite::Favorite::GetClassifications` | 4 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, GetFavoriteContents, GetFavoriteSettings |
| `ACAPI::Favorite::Favorite::GetElemCategoryValues` | 4 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, GetFavoriteContents, GetFavoriteSettings |
| `ACAPI::Favorite::Favorite::GetProperties` | 4 | GetFavoriteDetails, ApplyFavoritesToElementDefaults, GetFavoriteContents, GetFavoriteSettings |
| `ACAPI::Favorite::FavoriteManager::CreateFavorite` | 4 | CreateFavoritesFromElements, UpdateFavoritesFromElements, CreateFavorite, ChangeFavorite |
| `ACAPI::MEP::RoutingElement::PickUpDefault` | 4 | CreateFavoritesFromElements, UpdateFavoritesFromElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::Favorite::FavoriteManager::DeleteFavorite` | 4 | UpdateFavoritesFromElements, DeleteFavoritesWithManager, CreateFavorite, ChangeFavorite |
| `IFCAPI::ObjectAccessor::CreateIfcBuildingStoreyObjectID` | 4 | GetIFCSpatialStructure, GetStories, InsertStory, ModifyStory |
| `IFCAPI::v1::ObjectAccessor::CreateIfcBuildingStoreyObjectID` | 4 | GetIFCSpatialStructure, GetStories, InsertStory, ModifyStory |
| `ACAPI_MarkUp_GetList` | 4 | CreateIssue, DeleteIssue, GetIssues, ExportIssuesToBCF |
| `ACAPI_LibraryManagement_GetLibraries` | 4 | SetLibraries, AddLibraries, GetLibraries, CreateLibraryPartFromElements |
| `ACAPI::Library::v1::Library::GetLocation` | 4 | GetLibraries, GetLibraryPartDetails, ModifyLibraryList, CopyLibraryParts |
| `ACAPI::Library::LibPart::GetName` | 4 | FindLibraryParts, GetLibraryPartDetails, GetLibraryPartScripts, CopyLibraryParts |
| `ACAPI::Library::v1::LibPart::GetName` | 4 | FindLibraryParts, GetLibraryPartDetails, GetLibraryPartScripts, CopyLibraryParts |
| `ACAPI::Library::GSMObject::GetUnID` | 4 | GetLibraryPartDetails, GetLibraryPartScripts, GetLibraryPartFileInfo, CopyLibraryParts |
| `ACAPI::Library::v1::GSMObject::GetUnID` | 4 | GetLibraryPartDetails, GetLibraryPartScripts, GetLibraryPartFileInfo, CopyLibraryParts |
| `ACAPI_LibPart_GetSection` | 4 | GetLibraryPartSections, GetLibraryPartSection, InterpretGDLScript3D, UpdateLibraryPartSections |
| `ACAPI_LibraryPart_GetSection` | 4 | GetLibraryPartSections, GetLibraryPartSection, InterpretGDLScript3D, UpdateLibraryPartSections |
| `ACAPI::MEP::PortBase::GetMEPElementId` | 4 | GetMEPPorts, ModifyMEPRoutingElements, ModifyMEPPorts, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::PortBase::GetMEPElementId` | 4 | GetMEPPorts, ModifyMEPRoutingElements, ModifyMEPPorts, RebuildMEPRoutingElements |
| `ACAPI::MEP::CreateDistributionSystemsGraph` | 4 | GetMEPDistributionSystems, CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems, GetMEPPhysicalSystemsOfElements |
| `ACAPI::MEP::GetSystemGroupIDs` | 4 | GetMEPDistributionSystems, GetMEPSystemGroups, CreateMEPSystemGroups, DeleteMEPPhysicalSystems |
| `ACAPI::MEP::PhysicalSystem::Get` | 4 | GetMEPDistributionSystems, GetMEPSystemGroups, CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::PhysicalSystem::GetRootElementId` | 4 | GetMEPDistributionSystems, GetMEPSystemGroups, CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::ModifiableElementBase::Modifier::SetAnchorPoint` | 4 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::ModifiableElementBase::Modify` | 4 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::Modifier::SetPosition` | 4 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::ModifiableElementBase::Modifier::SetAnchorPoint` | 4 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::ModifiableElementBase::Modify` | 4 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ModifyMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::Modifier::SetPosition` | 4 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::Modify` | 4 | CreateMEPRoutingElements, ModifyMEPRoutingElements, ConnectMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modify` | 4 | ModifyMEPRoutingElements, ConnectMEPElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNode::GetElbowDefaultParameters` | 4 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNode::GetTransitionDefaultParameters` | 4 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElement::GetRoutingNodeDefaultParameters` | 4 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElement::GetRoutingSegmentDefaultParameters` | 4 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElement::Modify` | 4 | ModifyMEPRoutingElements, ConnectMEPElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::ElectricalProjectSettings::GetLoadClassificationNames` | 4 | GetElectricalProjectSettings, CreateElectricalDevices, ModifyElectricalDevices, ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::GetWiringTypeNames` | 4 | GetElectricalProjectSettings, CreateElectricalCircuits, ModifyElectricalCircuits, ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalPanel::Modify` | 4 | CreateElectricalPanels, CreateElectricalCircuits, DeleteElectricalCircuits, ConnectToElectricalCircuits |
| `ACAPI::MEP::Orientation::Orientation` | 4 | CreateElectricalPanels, CreateElectricalDevices, CreateMEPFlexibleSegments, ModifyMEPElements |
| `ACAPI_ModelAccess_GenerateModelWithSeparateComponents` | 4 | GetElementConnections, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements |
| `ACAPI_Sight_CreateSight` | 4 | GetElementConnections, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements |
| `ACAPI_Sight_DeleteSight` | 4 | GetElementConnections, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements |
| `ACAPI_Sight_SelectSight` | 4 | GetElementConnections, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements |
| `ACAPI_Renovation_GetRenovationFilterName` | 4 | GetViewSettings, SetViewSettings, GetRenovationFilters, SetActiveRenovationFilter |
| `ACAPI_TeamworkControl_FindLockableObjectSet` | 4 | SetElementNotificationClient, ReserveLockableObjectSet, ReleaseLockableObjectSet, GetLockableObjectSetStatus |
| `ACAPI_Teamwork_FindLockableObjectSet` | 4 | SetElementNotificationClient, ReserveLockableObjectSet, ReleaseLockableObjectSet, GetLockableObjectSetStatus |
| `ACAPI_ProjectOperation_Save` | 4 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `ACAPI::Cutaway::GetCuttingPlane` | 3 | Set3DCutPlanes, Get3DCutawayStatus, Set3DCutawayStatus |
| `ACAPI::Cutaway::v1::GetCuttingPlane` | 3 | Set3DCutPlanes, Get3DCutawayStatus, Set3DCutawayStatus |
| `ACAPI_View_Change3DProjectionSets` | 3 | CreateCameraSets, ModifyCameraSets, Set3DProjectionSettings |
| `ACAPI_Element_DeselectAll` | 3 | ShowElementsIn3D, DeselectAll, UpdateZones |
| `ACAPI_Selection_DeselectAll` | 3 | ShowElementsIn3D, DeselectAll, UpdateZones |
| `ACAPI_View_Get3DStyle` | 3 | Get3DStyleDetails, Create3DStyles, Change3DStyles |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadCombination` | 3 | GetAnalyticalLoadCombinations, CreateAnalyticalLoadCombinations, AddLoadCasesToLoadCombination |
| `ACAPI_Analytical_GetAnalyticalLoadCombination` | 3 | GetAnalyticalLoadCombinations, CreateAnalyticalLoadCombinations, AddLoadCasesToLoadCombination |
| `ACAPI_View_GetZoom` | 3 | ShowNotificationBubble, SetZoom, SaveCurrentWindowAsImage |
| `ACAPI_Attribute_GetPenNum` | 3 | GetCurrentPenTable, GetPens, SetPens |
| `ACAPI_Navigator_ModelViewOptions_Search` | 3 | GetMissingAttributes, FindModelViewOption, GetModelViewOptionDetails |
| `ACAPI_Attribute_GetClassificationItems` | 3 | DuplicateAttributes, GetClassificationsOfAttributes, SetClassificationsOfAttributes |
| `ACAPI_Element_GetClassificationItemsDefault` | 3 | GetClassificationsOfToolDefaults, CreateWindows, CreateDoors |
| `ACAPI::DesignOptions::DesignOption::GetId` | 3 | GetDesignOptions, GetDesignOptionForElements, GetDefaultDesignOption |
| `ACAPI::DesignOptions::DesignOption::GetOwnerSetName` | 3 | GetDesignOptions, GetDesignOptionForElements, GetDefaultDesignOption |
| `ACAPI::DesignOptions::v2::CreateDesignOptionManager` | 3 | GetDesignOptionCombinations, GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::v2::CreateDesignOptionManager` | 3 | GetDesignOptionCombinations, GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::DesignOptionManager::GetElementsOfDesignOption` | 3 | GetElementsOfDesignOptions, DeleteDesignOptions, DeleteDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionsManipulationRightsChecker::CheckProjectExistanceAndWindowType` | 3 | CreateDesignOptionSets, CreateDesignOptions, GetDefaultDesignOption |
| `ACAPI_Database_GetLayoutDatabases` | 3 | CreateLayout, GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Navigator_ChangeLayoutSets` | 3 | CreateLayout, SetLayoutSettings, RenameNavigatorItem |
| `ACAPI_Navigator_GetLayoutBook` | 3 | GetLayoutSettings, SetLayoutSettings, GetLayoutCustomScheme |
| `ACAPI_Category_GetElementCategoryValues` | 3 | GetElementCategories, SetCategoryValuesOfDefaults, SetCategoryValuesOfElements |
| `ACAPI::MEP::ElementBase::GetPortIDs` | 3 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts |
| `ACAPI::MEP::FlexibleSegment::Get` | 3 | GetDetailsOfElements, GetMEPElementDetails, ModifyMEPElements |
| `ACAPI::MEP::PortBase::GetPosition` | 3 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts |
| `ACAPI::MEP::RigidSegment::GetInsulationThickness` | 3 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPElementDetails |
| `ACAPI::MEP::RoutingElement::GetMEPSystem` | 3 | GetDetailsOfElements, GetMEPRoutingElements, ConnectMEPElements |
| `ACAPI::MEP::RoutingElement::GetPolyLine` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::GetPreferredTransitionPlacement` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetAnchor` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetConnectionStyle` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetCrossSectionHeight` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetCrossSectionReferenceId` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetCrossSectionWidth` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetFlangeSize` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetReferenceLineOffsetX` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetReferenceLineOffsetY` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetWallThickness` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::ElementBase::GetObjectId` | 3 | GetDetailsOfElements, GetMEPElementDetails, ModifyMEPElements |
| `ACAPI::MEP::v1::ElementBase::GetPortIDs` | 3 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts |
| `ACAPI::MEP::v1::FlexibleSegment::Get` | 3 | GetDetailsOfElements, GetMEPElementDetails, ModifyMEPElements |
| `ACAPI::MEP::v1::PortBase::GetPosition` | 3 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPPorts |
| `ACAPI::MEP::v1::RigidSegment::GetInsulationThickness` | 3 | GetDetailsOfElements, GetMEPRoutingElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::RoutingElement::GetMEPSystem` | 3 | GetDetailsOfElements, GetMEPRoutingElements, ConnectMEPElements |
| `ACAPI::MEP::v1::RoutingElement::GetPolyLine` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::GetPreferredTransitionPlacement` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetAnchor` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetConnectionStyle` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetCrossSectionHeight` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetCrossSectionReferenceId` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetCrossSectionWidth` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetFlangeSize` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetReferenceLineOffsetX` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetReferenceLineOffsetY` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::GetRoutingElementId` | 3 | GetDetailsOfElements, GetMEPRoutingElements, CreateMEPTakeOffs |
| `ACAPI::MEP::v1::RoutingSegment::GetWallThickness` | 3 | GetDetailsOfElements, GetMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::Element::Opening::Modifier::GetExtrusionParameters` | 3 | SetDetailsOfElements, CreateOpenings, SetOpeningDetails |
| `ACAPI_Renovation_SetActualRenovationFilter` | 3 | GetCollisions, DeleteElements, SetActiveRenovationFilter |
| `ACAPI_Polygon_DeleteSubPoly` | 3 | SplitElements, ModifySlabs, ModifyRoofs |
| `ACAPI_Polygon_InsertSubPoly` | 3 | SplitElements, ModifySlabs, ModifyRoofs |
| `ACAPI::Element::Opening::GetOpeningGeometry` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningTransformations |
| `ACAPI::Element::OpeningExtrusionParameters::GetExtrusionStartOffset` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetFiniteBodyLength` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetHeight` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetLimitType` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetWidth` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningGeometry::GetAnchorPoint` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningTransformations |
| `ACAPI::Element::OpeningGeometry::GetExtrusionDirection` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningTransformations |
| `ACAPI::Element::OpeningGeometry::GetVectorX` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningTransformations |
| `ACAPI::Element::OpeningGeometry::GetVectorY` | 3 | Get3DBoundingBoxes, GetOpeningDetails, GetOpeningTransformations |
| `ACAPI_Element_ChangeExt` | 3 | SetMarkerParametersOfElements, SetMarkerLibraryPartOfElements, SetInteriorElevationsDetails |
| `ACAPI_ElementGroup_GetAllGroupedElems` | 3 | CreateGroups, GetElementsOfGroups, GetAllElementsOfGroups |
| `ACAPI_Grouping_GetAllGroupedElems` | 3 | CreateGroups, GetElementsOfGroups, GetAllElementsOfGroups |
| `ACAPI_ElementGroup_GetGroupedElems` | 3 | UngroupElements, GetElementsOfGroups, GetMainGroups |
| `ACAPI_Grouping_GetGroupedElems` | 3 | UngroupElements, GetElementsOfGroups, GetMainGroups |
| `ACAPI_Element_ChangeDefaultsExt` | 3 | CreateWindows, CreateDoors, CreateSections |
| `ACAPI_Element_GetPropertyValuesOfDefaultElemByGuid` | 3 | CreateWindows, CreateDoors, GetPropertyValuesOfElementDefaults |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetAnchor` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetConstraint` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetEndSurfaceAttributeOverridden` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetExtrusionStartOffset` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetExtrusionSurfaceAttributeOverridden` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetFiniteBodyLength` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetHeight` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetLimitType` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetLinkedStatus` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetOverriddenEndSurfaceAttributeIndex` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetOverriddenExtrusionSurfaceAttributeIndex` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetOverriddenSurfaceAttributesLinked` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetShapeType` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningExtrusionParameters::SetWidth` | 3 | SetOpeningDetails, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::ClearCutSymbol` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::ClearUnCutSymbol` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCoverFillOrientation` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCoverFillTransformation` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCoverFillsBackgroundPenIndex` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCoverFillsPenIndex` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCutSurfacesLinePenIndex` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCutSymbol` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetDividedOpeningMode` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetFloorPlanDisplayMode` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetOpenEdgeStyle` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetOutlinesOverheadLinePenIndex` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetOutlinesUncutLinePenIndex` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetReferenceAxisOverhang` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetReferenceAxisPenIndex` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetUnCutSymbol` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::ShowReferenceAxisOff` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::ShowReferenceAxisOn` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseCoverFillsOfCutElementsOff` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseCoverFillsOfCutElementsOn` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseCoverFillsOff` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseCoverFillsOn` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseCutSurfacesLineOfCutElementsOff` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseCutSurfacesLineOfCutElementsOn` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseOutlinesLineOfCutElementsOff` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::UseOutlinesLineOfCutElementsOn` | 3 | SetOpeningFloorPlanParameters, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Element::OpeningDefault::GetExtrusionParameters` | 3 | GetOpeningDefault, SetOpeningDefault, PlaceOpenings |
| `ACAPI::Favorite::FavoriteManager::RenameFavorite` | 3 | UpdateFavoritesFromElements, CreateFavorite, ChangeFavorite |
| `ACAPI_CallCommand` | 3 | CreateFavoriteFolder, RenameFavoriteFolder, DeleteFavoriteFolder |
| `ACAPI_GraphicalOverride_GetOverrideCombinationList` | 3 | CreateGraphicalOverrideCombination, GetGraphicOverrideCombinations, SetActiveGraphicalOverrideCombination |
| `IFCAPI::ObjectAccessor::GetAPIElementID` | 3 | GetElementsByIFCIds, GetIFCSpatialStructure, GetIFCAssignments |
| `IFCAPI::v1::ObjectAccessor::GetAPIElementID` | 3 | GetElementsByIFCIds, GetIFCSpatialStructure, GetIFCAssignments |
| `IFCAPI::ObjectAccessor::GetIFCType` | 3 | GetIFCTypeOfElements, GetIFCSpatialStructure, GetIFCAssignments |
| `IFCAPI::v1::ObjectAccessor::GetIFCType` | 3 | GetIFCTypeOfElements, GetIFCSpatialStructure, GetIFCAssignments |
| `IFCAPI::PropertyAccessor::PropertyAccessor` | 3 | GetIFCPropertiesOfElements, GetIFCAttributesOfElements, GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::PropertyAccessor::PropertyAccessor` | 3 | GetIFCPropertiesOfElements, GetIFCAttributesOfElements, GetIFCClassificationReferencesOfElements |
| `ACAPI_LibraryManagement_DeleteEmbeddedLibItem` | 3 | AddFilesToEmbeddedLibrary, DeleteEmbeddedLibraryItems, CreateLibraryParts |
| `ACAPI::Library::GSMObject::Modifier::Set2DScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::Set3DScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetAuthor` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetBackwardMigrationScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetForwardMigrationScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetInterfaceScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetKeywords` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetLicense` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetLicenseVersion` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetMasterScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetParameterScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetPassword` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::SetPropertiesScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::Set2DScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::Set3DScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetAuthor` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetBackwardMigrationScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetForwardMigrationScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetInterfaceScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetKeywords` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetLicense` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetLicenseVersion` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetMasterScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetParameterScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetPassword` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetPropertiesScript` | 3 | SetLibraryPartScripts, SetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::GetParameterDescriptions` | 3 | SetLibraryPartParameters, GetLibraryPartFileInfo, GetLibraryPartParameterValues |
| `ACAPI::Library::GSMObject::GetParameters` | 3 | SetLibraryPartParameters, GetLibraryPartFileInfo, GetLibraryPartParameterValues |
| `ACAPI::Library::v1::GSMObject::GetParameterDescriptions` | 3 | SetLibraryPartParameters, GetLibraryPartFileInfo, GetLibraryPartParameterValues |
| `ACAPI::Library::v1::GSMObject::GetParameters` | 3 | SetLibraryPartParameters, GetLibraryPartFileInfo, GetLibraryPartParameterValues |
| `ACAPI::MEP::PortBase::GetDomain` | 3 | GetMEPPorts, ModifyMEPPorts, CheckMEPPortConnectability |
| `ACAPI::MEP::v1::PortBase::GetDomain` | 3 | GetMEPPorts, ModifyMEPPorts, CheckMEPPortConnectability |
| `ACAPI::MEP::SystemGroup::GetSystemIDs` | 3 | GetMEPDistributionSystems, GetMEPSystemGroups, DeleteMEPPhysicalSystems |
| `ACAPI::MEP::RoutingNodeDefault::Modifier::SetElbowDefault` | 3 | CreateMEPRoutingElements, ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNodeDefault::Modifier::SetTransitionDefault` | 3 | CreateMEPRoutingElements, ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNodeDefault::Modify` | 3 | CreateMEPRoutingElements, ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetCrossSectionShape` | 3 | CreateMEPRoutingElements, GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetPreferenceTableId` | 3 | CreateMEPRoutingElements, GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::Modify` | 3 | CreateMEPRoutingElements, ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElementDefault::Modifier::SetRoutingSegmentDefault` | 3 | CreateMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElementDefault::Modify` | 3 | CreateMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetCrossSectionShape` | 3 | CreateMEPRoutingElements, GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetPreferenceTableId` | 3 | CreateMEPRoutingElements, GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::Modify` | 3 | CreateMEPRoutingElements, ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNode::Modifier::SetElbowDefaultParameters` | 3 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNode::Modifier::SetTransitionDefaultParameters` | 3 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegment::Modify` | 3 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingNode::GetTransitionDefaultParameters` | 3 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingNodeDefault::GetTransitionDefault` | 3 | ModifyMEPRoutingElements, GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegment::GetRigidSegmentDefaultParameters` | 3 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegment::Modify` | 3 | ModifyMEPRoutingElements, RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::ElectricalDevice::Get` | 3 | GetElectricalDevices, CreateElectricalDevices, ConnectToElectricalCircuits |
| `ACAPI::MEP::ElementDefault::GetObjectId` | 3 | CreateElectricalPanels, CreateElectricalDevices, GetMEPToolDefaults |
| `ACAPI::MEP::PhysicalSystem::FindSystemIdsFromElementIds` | 3 | CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems, GetMEPPhysicalSystemsOfElements |
| `ACAPI::MEP::SystemGroup::Modify` | 3 | CreateMEPPhysicalSystems, ModifyMEPSystemGroups, DeleteMEPPhysicalSystems |
| `ACAPI::MEP::ElbowDefault::GetFactorRadius` | 3 | GetMEPToolDefaults, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::ElbowDefault::GetPreferenceTable` | 3 | GetMEPToolDefaults, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI::MEP::TransitionDefault::GetPreferenceTable` | 3 | GetMEPToolDefaults, GetMEPRoutingParameters, SetMEPRoutingParameters |
| `ACAPI_Sight_GetSelectedSightModel` | 3 | GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements |
| `ACAPI_Navigator_ChangeNavigatorView` | 3 | SetViewSettings, SetViewRotation, CreateViewsInViewMap |
| `ACAPI_Navigator_GetNavigatorVPItem` | 3 | DeleteNavigatorItems, GetAddOnViewpoints, ChangeAddOnViewpoints |
| `ACAPI_AutoText_SetAnAutoText` | 3 | SetProjectInfoField, CreateProjectInfoFields, SetProjectNotes |
| `ACAPI_ProjectInfo_GetGroups` | 3 | CreateProjectInfoFields, DeleteProjectInfoFields, GetProjectInfoGroups |
| `ACAPI_GeoLocation_GetPlaceSets` | 3 | GetSunSettings, CalculateSunPosition, SetPlaceSettings |
| `ACAPI_ProjectSetting_GetPreferences` | 3 | GetCalculationUnits, GetProjectPreferences, SetProjectPreferences |
| `ACAPI_Hotlink_DeleteHotlinkNode` | 3 | CreateHotlinkNodes, BreakHotlinkNodes, DeleteHotlinkNodes |
| `ACAPI_Hotlink_BreakHotlinkNode` | 3 | BreakHotlinkNodes, DeleteHotlinkNodes, MergeFile |
| `ACAPI_Rendering_GetRenderingSceneNames` | 3 | GetRenderingScenes, SetCurrentRenderingScene, PhotoRender |
| `ACAPI_Revision_GetRVMChangeFirstIssue` | 3 | GetRevisionChanges, GetCurrentRevisionChangesOfLayouts, GetRevisionChangesOfElements |
| `ACAPI_Revision_GetRVMChanges` | 3 | GetRevisionChanges, CreateChangeMarkers, ModifyChangeMarkers |
| `ACAPI_TeamworkControl_HasConnection` | 3 | GetTeamworkProjectInfo, GetTeamworkOwnersOfDatabases, GetTeamworkRightsOfObjects |
| `ACAPI_Teamwork_HasConnection` | 3 | GetTeamworkProjectInfo, GetTeamworkOwnersOfDatabases, GetTeamworkRightsOfObjects |
| `ACAPI::Cutaway::CuttingPlane::Set3DCutawayStatus` | 2 | Set3DCutPlanes, Set3DCutawayStatus |
| `ACAPI::Cutaway::v1::CuttingPlane::Set3DCutawayStatus` | 2 | Set3DCutPlanes, Set3DCutawayStatus |
| `ACAPI_CuttingPlane_Set3DCutawayStatus` | 2 | Set3DCutPlanes, Set3DCutawayStatus |
| `ACAPI_View_Get3DCuttingPlanes` | 2 | Set3DCutPlanes, Get3DCutPlanes |
| `ACAPI_View_Get3DStyleList` | 2 | Get3DStyles, SetCurrent3DStyle |
| `ACAPI_View_Get3DWindowSets` | 2 | Get3DWindowSettings, Set3DWindowSettings |
| `ACAPI_AnalyticalModel_GetVisibilitySettings` | 2 | GetAnalyticalVisibilitySettings, SetAnalyticalVisibilitySettings |
| `ACAPI_Analytical_GetVisibilitySettings` | 2 | GetAnalyticalVisibilitySettings, SetAnalyticalVisibilitySettings |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadCase` | 2 | GetAnalyticalLoadCases, CreateAnalyticalLoadCombinations |
| `ACAPI_Analytical_GetAnalyticalLoadCase` | 2 | GetAnalyticalLoadCases, CreateAnalyticalLoadCombinations |
| `ACAPI_AnalyticalModel_DeleteAnalyticalLoadCombination` | 2 | CreateAnalyticalLoadCombinations, DeleteAnalyticalLoadCombinations |
| `ACAPI_Analytical_DeleteAnalyticalLoadCombination` | 2 | CreateAnalyticalLoadCombinations, DeleteAnalyticalLoadCombinations |
| `ACAPI_AnalyticalModel_GetCurveElements` | 2 | GetAnalyticalMembers, GetAnalyticalMemberDetails |
| `ACAPI_AnalyticalModel_GetSurfaceElements` | 2 | GetAnalyticalMembers, GetAnalyticalMemberDetails |
| `ACAPI_View_GetGhostRecord` | 2 | DeleteGhostRecords, SetGhostStorySettings |
| `ACAPI_Database_GetLocOrigo` | 2 | ShowNotificationBubble, GetCoordinateOrigins |
| `ACAPI_View_CoordToPoint` | 2 | ShowNotificationBubble, ModelToScreen |
| `ACAPI_View_ModelToScreen` | 2 | ShowNotificationBubble, ModelToScreen |
| `ACAPI_UserInput_GetLine` | 2 | GetLineFromUser, GetArcFromUser |
| `ACAPI_Toolbox_GetToolBoxMode` | 2 | GetCurrentTool, OpenSettingsDialog |
| `ACAPI_Attribute_GetAttributesFromProject` | 2 | GetAttributesFromProject, ImportAttributesFromProject |
| `ACAPI_Attribute_GetCurrPenSet` | 2 | GetCurrentPenTable, GetUnusedAttributes |
| `ACAPI_Attribute_GetPen` | 2 | GetPens, SetPens |
| `ACAPI_Attribute_GetUserData` | 2 | GetUserDataOfAttributes, SetUserDataOfAttributes |
| `ACAPI_UserData_GetUserData` | 2 | GetUserDataOfAttributes, SetUserDataOfAttributes |
| `ACAPI_Attribute_SetUserData` | 2 | SetUserDataOfAttributes, DeleteUserDataOfAttributes |
| `ACAPI_UserData_SetUserData` | 2 | SetUserDataOfAttributes, DeleteUserDataOfAttributes |
| `ACAPI_Attribute_AddClassificationItem` | 2 | DuplicateAttributes, SetClassificationsOfAttributes |
| `ACAPI_Attribute_GetPropertyDefinitions` | 2 | DuplicateAttributes, GetPropertyDefinitionsOfAttributes |
| `ACAPI_Attribute_GetPropertyValues` | 2 | DuplicateAttributes, GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_RemoveClassificationItem` | 2 | DuplicateAttributes, SetClassificationsOfAttributes |
| `ACAPI_Attribute_SetProperty` | 2 | DuplicateAttributes, SetPropertyValuesOfAttributes |
| `ACAPI_Element_GetClassificationInSystem` | 2 | GetClassificationsOfElements, SetClassificationsOfElements |
| `ACAPI_Classification_GetClassificationItemSystem` | 2 | SetClassificationsOfElements, GetClassificationItemParents |
| `ACAPI_Element_GetClassificationInSystemDefault` | 2 | GetClassificationsOfElementDefaults, SetClassificationsOfElementDefaults |
| `ACAPI_Classification_CreateClassificationItem` | 2 | CreateClassificationSystems, CreateClassificationItems |
| `ACAPI_Classification_GetClassificationSystem` | 2 | DeleteClassificationSystems, UpdateClassificationSystems |
| `ACAPI_Element_GetUserData` | 2 | SetElementUserData, GetElementUserData |
| `ACAPI::DesignOptions::DesignOptionCombination::GetName` | 2 | GetDesignOptionCombinations, GetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionCombination::GetGuid` | 2 | GetDesignOptionCombinations, GetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionManager::GetAvailableDesignOptionCombinations` | 2 | GetDesignOptionCombinations, SetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionCombination::GetGuid` | 2 | GetDesignOptionCombinations, GetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionManager::GetAvailableDesignOptionCombinations` | 2 | GetDesignOptionCombinations, SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::DesignOptionManager::GetDesignOptionStatusOf` | 2 | GetDesignOptionForElements, GetDefaultDesignOption |
| `ACAPI::DesignOptions::DesignOptionsManipulationRightsChecker::CheckCreationRights` | 2 | CreateDesignOptionSets, CreateDesignOptions |
| `ACAPI::DesignOptions::DesignOptionManager::SetActiveOptionsInCombination` | 2 | CreateDesignOptionCombinations, SetActiveDesignOptionsInCombinations |
| `ACAPI::DesignOptions::DesignOptionManager::RelinkElementToDesignOption` | 2 | MoveElementsToDesignOptions, GetDefaultDesignOption |
| `ACAPI::DesignOptions::DesignOptionManager::GetDesignOptionCombinationSettingsOf` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionManager::GetDesignOptionCombinationSettingsOf` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::ModelViews::FindViewByGuid` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::ModelViews::v1::FindViewByGuid` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionManager::GetDesignOptionCombinationSettingsOf` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::v1::FindViewByGuid` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::DesignOptionManager::GetHotlinkDesignOptionTable` | 2 | GetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails |
| `ACAPI::DesignOptions::DesignOptionManager::GetHotlinkInstanceDesignOptionTable` | 2 | GetHotlinkDesignOptionTables, SetHotlinkDesignOptionTables |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::GetActiveCombination` | 2 | SetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::GetActiveOptionInSet` | 2 | SetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::GetFilterMode` | 2 | SetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails |
| `ACAPI_Navigator_CreateSubSet` | 2 | CreateLayoutSubset, ChangeLayoutSubsetSettings |
| `ACAPI_Navigator_GetSubSet` | 2 | GetLayoutSubsetSettings, ChangeLayoutSubsetSettings |
| `ACAPI_Database_ModifyDatabase` | 2 | SetLayoutSettings, RenameNavigatorItem |
| `ACAPI_View_GetDocumentFrom3DDefaults` | 2 | GetDocumentFrom3DDefaults, SetDocumentFrom3DDefaults |
| `ACAPI_DrawingPrimitive_ShapePrimsExt` | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `ACAPI_Element_ShapePrimsExt` | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `ACAPI_LibPart_ShapePrims` | 2 | GetDrawingPrimitivesOfElements, GetLibraryPart2DPrimitives |
| `ACAPI_LibraryPart_ShapePrims` | 2 | GetDrawingPrimitivesOfElements, GetLibraryPart2DPrimitives |
| `ACAPI_Element_GetElemTypeName` | 2 | GetElementTypeNames, ResolveNames |
| `ACAPI::MEP::Branch::GetBranchAngle` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Branch::GetBranchLength` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Branch::GetInsulationThickness` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Elbow::Get` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Elbow::GetFactorRadius` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Elbow::GetInsulationThickness` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Elbow::GetPreferenceTable` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Elbow::GetRoutingNodeId` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::FlexibleSegment::GetControlPoints` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::FlexibleSegment::GetHeight` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::FlexibleSegment::GetPolyline` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::FlexibleSegment::GetWidth` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::RoutingElement::GetBranchPreferenceTableId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::GetCutPlanePosition` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::GetFloorPlanDisplayOption` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::GetOffsetFromHomeStory` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::GetOnStoryVisibility` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::GetShowProjection` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::GetIncomingSegmentId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::GetOutgoingSegmentId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::RoutingNode::GetRoutingElementId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::Transition::Get` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::GetInsulationThickness` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::GetNarrowerPortID` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::GetOffsetY` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::GetOffsetZ` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::GetPreferenceTable` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::GetRoutingNodeId` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::GetWiderPortID` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::IsControlledByPreference` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Branch::GetBranchAngle` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Branch::GetBranchLength` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Branch::GetInsulationThickness` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::ElementBase::GetOrientation` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::FlexibleSegment::GetControlPoints` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::FlexibleSegment::GetHeight` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::FlexibleSegment::GetPolyline` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::FlexibleSegment::GetWidth` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::RigidSegment::GetRoutingSegmentId` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::RoutingElement::GetBranchPreferenceTableId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::GetOffsetFromHomeStory` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::GetIncomingSegmentId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::GetOutgoingSegmentId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::GetRoutingElementId` | 2 | GetDetailsOfElements, GetMEPRoutingElements |
| `ACAPI::MEP::v1::Transition::Get` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Transition::GetInsulationThickness` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Transition::GetNarrowerPortID` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Transition::GetOffsetY` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Transition::GetOffsetZ` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Transition::GetRoutingNodeId` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::v1::Transition::GetWiderPortID` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI_CurtainWall_GetCWHeight` | 2 | GetDetailsOfElements, ModifyCurtainWalls |
| `ACAPI_Drawing_GetDrawingLink` | 2 | GetDetailsOfElements, RenameNavigatorItem |
| `ACAPI::Element::Opening::GetParentElement` | 2 | SetDetailsOfElements, GetOpeningDetails |
| `ACAPI::CreateZoneLabelingSettings` | 2 | SetZoneLabelingSettings, GetZoneLabelingSettings |
| `ACAPI::v1::CreateZoneLabelingSettings` | 2 | SetZoneLabelingSettings, GetZoneLabelingSettings |
| `ACAPI::Element::Opening::GetCutElements` | 2 | Get3DBoundingBoxes, GetOpeningDetails |
| `ACAPI::Element::OpeningGeometry::GetPolygon` | 2 | Get3DBoundingBoxes, GetOpeningDetails |
| `ACAPI_Element_GetHotspots` | 2 | GetSnapPointsOfElements, CreateRadialDimensions |
| `ACAPI_Element_Decompose` | 2 | GetRoofPlanes, CreateSkylights |
| `ACAPI_LibraryPart_CheckLibPartSubtypeOf` | 2 | SetMarkerLibraryPartOfElements, IsLibraryPartSubtypeOf |
| `ACAPI_ElementGroup_GetRootGroup` | 2 | UngroupElements, GetMainGroups |
| `ACAPI_Grouping_GetRootGroup` | 2 | UngroupElements, GetMainGroups |
| `ACAPI_ElementSet_GetData` | 2 | GetElementSetData, DeleteElementSets |
| `ACAPI_ElementGroup_GetUserData` | 2 | GetUserDataOfGroups, SetUserDataOfGroups |
| `ACAPI_Grouping_GetUserData` | 2 | GetUserDataOfGroups, SetUserDataOfGroups |
| `ACAPI::Element::OpeningExtrusionParameters::AreOverriddenSurfaceAttributesLinked` | 2 | GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetConstraint` | 2 | GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetOverriddenEndSurfaceAttributeIndex` | 2 | GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetOverriddenExtrusionSurfaceAttributeIndex` | 2 | GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::GetShapeType` | 2 | GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::IsEndSurfaceAttributeOverridden` | 2 | GetOpeningDetails, GetOpeningDefault |
| `ACAPI::Element::OpeningExtrusionParameters::IsExtrusionSurfaceAttributeOverridden` | 2 | GetOpeningDetails, GetOpeningDefault |
| `ACAPI::ElementBase::GetElemId` | 2 | GetOpeningDetails, GetOpeningFloorPlanParameters |
| `ACAPI_Body_AddEdge` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_AddPolygon` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_AddVertex` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_Create` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_Dispose` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_Finish` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Element_ChangeMorphEdgeType` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Element_Trim_GetTrimmedElements` | 2 | ModifyShells, GetElementTrims |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCoverFillOrientation` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCoverFillTransformation` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCoverFillsBackgroundPenIndex` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCoverFillsPenIndex` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCutSurfacesLinePenIndex` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCutSymbolLibpartId` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetDividedOpeningMode` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetFloorPlanDisplayMode` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetOpenEdgeStyle` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetOutlinesOverheadLinePenIndex` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetOutlinesUncutLinePenIndex` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetReferenceAxisOverhang` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetReferenceAxisPenIndex` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetUnCutSymbolLibpartId` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetUseCoverFills` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::HasCutSymbol` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::HasUnCutSymbol` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::IsCoverFillsUseFillsOfCutElements` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::IsCutSurfacesUseLineOfCutElements` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::IsOutlinesUseLineOfCutElements` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::IsShowReferenceAxis` | 2 | GetOpeningFloorPlanParameters, GetOpeningDefault |
| `ACAPI::Element::OpeningFloorPlanParameters::GetCutSymbolParameters` | 2 | GetOpeningSymbolParameters, SetOpeningSymbolParameters |
| `ACAPI::Element::OpeningFloorPlanParameters::GetUnCutSymbolParameters` | 2 | GetOpeningSymbolParameters, SetOpeningSymbolParameters |
| `ACAPI::Element::OpeningDefault::Modifier::GetExtrusionParameters` | 2 | SetOpeningDefault, PlaceOpenings |
| `ACAPI::ElementDefault::GetElemType` | 2 | SetOpeningDefault, ApplyFavoriteToToolDefault |
| `ACAPI_LibraryPart_CheckLibPartSubtypeOfbyMain` | 2 | ModifyRailings, IsLibraryPartSubtypeOf |
| `ACAPI_GraphicalOverride_CreateOverrideRule` | 2 | CreateGraphicalOverrideRule, CreateGraphicOverrideRules |
| `ACAPI_GraphicalOverride_ChangeOverrideCombination` | 2 | CreateGraphicalOverrideCombination, ModifyGraphicOverrideCombinations |
| `ACAPI_GraphicalOverride_CreateOverrideCombination` | 2 | CreateGraphicalOverrideCombination, CreateGraphicOverrideCombinations |
| `ACAPI_GraphicalOverride_SetOverrideRuleOrder` | 2 | SetGraphicOverrideRuleOrder, MoveGraphicOverrideRules |
| `ACAPI_GraphicalOverride_ChangeOverrideRuleGroup` | 2 | RenameGraphicOverrideRuleGroups, SetGraphicOverrideRuleGroupOrder |
| `ACAPI_GraphicalOverride_DeleteOverrideRuleGroup` | 2 | DeleteGraphicOverrideRuleGroups, MoveGraphicOverrideRules |
| `ACAPI_GraphicalOverride_MoveOverrideRule` | 2 | DeleteGraphicOverrideRuleGroups, MoveGraphicOverrideRules |
| `ACAPI_Element_GetIFCProperties` | 2 | GetIFCPropertiesOfElements, RemoveIFCPropertiesOfElements |
| `ACAPI_Element_GetIFCAttributes` | 2 | GetIFCAttributesOfElements, SetIFCAttributesOfElements |
| `ACAPI_Element_GetIFCClassificationReferences` | 2 | GetIFCClassificationReferencesOfElements, RemoveIFCClassificationReferencesOfElements |
| `IFCAPI::ObjectID::GenerateHashValue` | 2 | GetIFCSpatialStructure, GetIFCAssignments |
| `IFCAPI::v1::ObjectID::GenerateHashValue` | 2 | GetIFCSpatialStructure, GetIFCAssignments |
| `ACAPI::Keynote::KeynoteFolder::GetKey` | 2 | GetKeynoteTree, DeleteKeynoteFolders |
| `ACAPI::Keynote::KeynoteFolder::GetTitle` | 2 | GetKeynoteTree, DeleteKeynoteFolders |
| `ACAPI::Keynote::KeynoteItem::GetKey` | 2 | GetKeynoteTree, DeleteKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteFolder::GetKey` | 2 | GetKeynoteTree, DeleteKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::GetTitle` | 2 | GetKeynoteTree, DeleteKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteItem::GetKey` | 2 | GetKeynoteTree, DeleteKeynoteItems |
| `ACAPI::Keynote::KeynoteManager::GetAutoTextTokenFor` | 2 | GetKeynoteAutoTexts, CreateKeynoteLabels |
| `ACAPI::Keynote::v1::KeynoteManager::GetAutoTextTokenFor` | 2 | GetKeynoteAutoTexts, CreateKeynoteLabels |
| `ACAPI::Keynote::KeynoteItem::SetDescription` | 2 | CreateKeynoteItems, ModifyKeynoteItems |
| `ACAPI::Keynote::KeynoteItem::SetReference` | 2 | CreateKeynoteItems, ModifyKeynoteItems |
| `ACAPI::Keynote::KeynoteItem::SetTitle` | 2 | CreateKeynoteItems, ModifyKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteItem::SetDescription` | 2 | CreateKeynoteItems, ModifyKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteItem::SetReference` | 2 | CreateKeynoteItems, ModifyKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteItem::SetTitle` | 2 | CreateKeynoteItems, ModifyKeynoteItems |
| `ACAPI_LibPart_AddSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_Create` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_EndSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_GetSect_ParamDef` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_NewSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_Save` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_SetDetails_ParamDef` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_WriteSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_AddSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_Create` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_EndSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_GetSect_ParamDef` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_NewSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_Save` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_SetDetails_ParamDef` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_WriteSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibraryManagement_CreateFolderInLibrary` | 2 | CreateFolderInEmbeddedLibrary, CopyFilesIntoEmbeddedLibrary |
| `ACAPI_LibraryManagement_SetLibraries` | 2 | SetLibraries, AddLibraries |
| `ACAPI::Library::Library::GetName` | 2 | GetLibraries, GetLibraryPartDetails |
| `ACAPI::Library::v1::Library::GetName` | 2 | GetLibraries, GetLibraryPartDetails |
| `ACAPI::Library::LibraryManager::GetLibraryTreePathOfLibPart` | 2 | GetLibrariesOfLibParts, GetLibraryPartDetails |
| `ACAPI::Library::LibraryTreePath::GetParts` | 2 | GetLibrariesOfLibParts, GetLibraryPartDetails |
| `ACAPI_Database_GetDetailDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetDocumentFrom3DDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetElevationDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetInteriorElevationDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetSectionDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetWorksheetDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI::Library::LibraryManager::GetLibIndOfLibPart` | 2 | FindLibraryParts, GetLibraryPartDetails |
| `ACAPI::Library::v1::LibraryManager::GetLibIndOfLibPart` | 2 | FindLibraryParts, GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::GetSubTypeUnID` | 2 | GetLibraryPartDetails, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::GetSubTypeUnID` | 2 | GetLibraryPartDetails, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::GetKeywords` | 2 | GetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::GetKeywords` | 2 | GetLibraryPartMetadata, UpdateLibraryPartSections |
| `ACAPI::Library::GSMObject::Get2DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::Get3DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::GetMasterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::GetParameterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::GetPropertiesScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::Has2DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::Has3DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::HasMasterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::HasParameterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::GSMObject::HasPropertiesScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::Get2DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::Get3DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::GetMasterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::GetParameterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::GetPropertiesScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::Has2DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::Has3DScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::HasMasterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::HasParameterScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::Library::v1::GSMObject::HasPropertiesScript` | 2 | GetLibraryPartScripts, GetLibraryPartFileInfo |
| `ACAPI::MEP::ElementBase::Exists` | 2 | GetMEPPorts, ModifyMEPElements |
| `ACAPI::MEP::PipingPort::Get` | 2 | GetMEPPorts, ModifyMEPPorts |
| `ACAPI::MEP::PortBase::Exists` | 2 | GetMEPPorts, CheckMEPPortConnectability |
| `ACAPI::MEP::VentilationPort::Get` | 2 | GetMEPPorts, ModifyMEPPorts |
| `ACAPI::MEP::v1::ElementBase::Exists` | 2 | GetMEPPorts, ModifyMEPElements |
| `ACAPI::MEP::v1::PipingPort::Get` | 2 | GetMEPPorts, ModifyMEPPorts |
| `ACAPI::MEP::v1::PortBase::Exists` | 2 | GetMEPPorts, CheckMEPPortConnectability |
| `ACAPI::MEP::v1::VentilationPort::Get` | 2 | GetMEPPorts, ModifyMEPPorts |
| `ACAPI::MEP::CreateRoutingElementDefault` | 2 | CreateMEPRoutingElements, GetMEPToolDefaults |
| `ACAPI::MEP::ElbowDefault::Modifier::SetFactorRadius` | 2 | CreateMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::ElbowDefault::Modifier::SetPreferenceTable` | 2 | CreateMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::ElbowDefault::Modify` | 2 | CreateMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingElementDefault::GetRoutingNodeDefault` | 2 | CreateMEPRoutingElements, GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::GetRoutingSegmentDefault` | 2 | CreateMEPRoutingElements, GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::Place` | 2 | CreateMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::TransitionDefault::Modifier::SetPreferenceTable` | 2 | CreateMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::TransitionDefault::Modify` | 2 | CreateMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::CreateRoutingElementDefault` | 2 | CreateMEPRoutingElements, GetMEPToolDefaults |
| `ACAPI::MEP::v1::RoutingElementDefault::GetRoutingSegmentDefault` | 2 | CreateMEPRoutingElements, GetMEPToolDefaults |
| `ACAPI::MEP::v1::RoutingElementDefault::Place` | 2 | CreateMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::CreateAccessoryDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::CreateEquipmentDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::CreateFittingDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::CreateTerminalDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateAccessoryDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateEquipmentDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateFittingDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateTerminalDefault` | 2 | CreateMEPElements, GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElement::Modifier::SetRoutingNodeDefaultParameters` | 2 | ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingElement::Modifier::SetRoutingSegmentDefaultParameters` | 2 | ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNode::Modifier::SetPreferredTransitionPlacement` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::GetRigidSegmentDefaultParameters` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetAnchor` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetConnectionStyle` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetCrossSectionHeight` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetCrossSectionReferenceId` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetCrossSectionShape` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetCrossSectionWidth` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetFlangeSize` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetPreferenceTableId` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetReferenceLineOffsetX` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetReferenceLineOffsetY` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetRigidSegmentDefaultParameters` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingSegment::Modifier::SetWallThickness` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::Modifier::SetRoutingNodeDefaultParameters` | 2 | ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElement::Modifier::SetRoutingSegmentDefaultParameters` | 2 | ModifyMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingNode::GetBendDefaultParameters` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::Modifier::SetBendDefaultParameters` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::Modifier::SetPreferredTransitionPlacement` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNode::Modifier::SetTransitionDefaultParameters` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetAnchor` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetConnectionStyle` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetCrossSectionHeight` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetCrossSectionReferenceId` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetCrossSectionShape` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetCrossSectionWidth` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetFlangeSize` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetPreferenceTableId` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetReferenceLineOffsetX` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetReferenceLineOffsetY` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetRigidSegmentDefaultParameters` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::SetWallThickness` | 2 | ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modifier::ConnectLogically` | 2 | ConnectMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::Modifier::ConnectLogically` | 2 | ConnectMEPElements, RebuildMEPRoutingElements |
| `ACAPI::MEP::GetCableCarrierSegmentPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetDuctAngleSet` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetDuctBranchPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetDuctElbowPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetDuctReferenceSet` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetDuctSegmentPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetDuctTransitionPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetPipeAngleSet` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetPipeBranchPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetPipeElbowPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetPipeReferenceSet` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetPipeSegmentPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::GetPipeTransitionPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetCableCarrierSegmentPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetDuctBranchPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetDuctElbowPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetDuctReferenceSet` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetDuctSegmentPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetPipeBranchPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetPipeElbowPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetPipeReferenceSet` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::v1::GetPipeSegmentPreferenceTableContainer` | 2 | GetMEPPreferenceTables, ModifyMEPPreferenceTables |
| `ACAPI::MEP::ElectricalPanel::GetCircuitIds` | 2 | GetElectricalPanels, GetElectricalCircuits |
| `ACAPI::MEP::ElementBase::GetBaseRotation` | 2 | GetElectricalPanels, GetElectricalDevices |
| `ACAPI::MEP::ElementBase::GetReflected` | 2 | GetElectricalPanels, GetElectricalDevices |
| `ACAPI::MEP::ElectricalCircuit::GetOwnerPanelId` | 2 | GetElectricalCircuits, DeleteElectricalCircuits |
| `ACAPI::MEP::ElementBase::GetDirectConnectedMEPElementIds` | 2 | GetElectricalDevices, RebuildMEPRoutingElements |
| `ACAPI::MEP::CreateElectricalPanelDefault` | 2 | CreateElectricalPanels, GetMEPToolDefaults |
| `ACAPI::MEP::ElectricalPanel::Modifier::SetCircuitIdStyle` | 2 | CreateElectricalPanels, ModifyElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::Modifier::SetCircuitNamePrefix` | 2 | CreateElectricalPanels, ModifyElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::Modifier::SetPanelName` | 2 | CreateElectricalPanels, ModifyElectricalPanels |
| `ACAPI::MEP::ElectricalDevice::Modifier::ConnectToCircuit` | 2 | CreateElectricalDevices, ConnectToElectricalCircuits |
| `ACAPI::MEP::ElectricalDevice::Modifier::SetApparentPower` | 2 | CreateElectricalDevices, ModifyElectricalDevices |
| `ACAPI::MEP::ElectricalDevice::Modifier::SetApparentPowerEnabled` | 2 | CreateElectricalDevices, ModifyElectricalDevices |
| `ACAPI::MEP::ElectricalDevice::Modifier::SetLoadClassificationName` | 2 | CreateElectricalDevices, ModifyElectricalDevices |
| `ACAPI::MEP::ElectricalDevice::Modify` | 2 | CreateElectricalDevices, ConnectToElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Modifier::SetCircuitDescription` | 2 | CreateElectricalCircuits, ModifyElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Modifier::SetIsPhaseAUsed` | 2 | CreateElectricalCircuits, ModifyElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Modifier::SetIsPhaseBUsed` | 2 | CreateElectricalCircuits, ModifyElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Modifier::SetIsPhaseCUsed` | 2 | CreateElectricalCircuits, ModifyElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Modifier::SetVoltage` | 2 | CreateElectricalCircuits, ModifyElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Modifier::SetWiringTypeName` | 2 | CreateElectricalCircuits, ModifyElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::Modify` | 2 | CreateElectricalCircuits, ModifyElectricalCircuits |
| `ACAPI::MEP::PhysicalSystem::GetName` | 2 | GetMEPSystemGroups, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::PhysicalSystem::GetSystemCategory` | 2 | GetMEPSystemGroups, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::PhysicalSystem::Modifier::SetRootElement` | 2 | CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::PhysicalSystem::Modifier::SetSystemCategory` | 2 | CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::PhysicalSystem::Modify` | 2 | CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems |
| `ACAPI::MEP::SystemGroup::Modifier::Remove` | 2 | CreateMEPPhysicalSystems, DeleteMEPPhysicalSystems |
| `ACAPI::MEP::CreateFlexibleSegmentDefault` | 2 | GetMEPToolDefaults, CreateMEPFlexibleSegments |
| `ACAPI::MEP::RoutingNodeDefault::GetPreferredTransitionPlacement` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetAnchor` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetConnectionStyle` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetCrossSectionHeight` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetCrossSectionReferenceId` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetCrossSectionWidth` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetFlangeSize` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetReferenceLineOffsetX` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetReferenceLineOffsetY` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegmentDefault::GetWallThickness` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::TransitionDefault::GetAngle` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::TransitionDefault::GetOffsetY` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::TransitionDefault::GetOffsetZ` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::CreateFlexibleSegmentDefault` | 2 | GetMEPToolDefaults, CreateMEPFlexibleSegments |
| `ACAPI::MEP::v1::RigidSegmentDefault::GetHeight` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RigidSegmentDefault::GetShape` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RigidSegmentDefault::GetWidth` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingNodeDefault::GetPreferredTransitionPlacement` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetAnchor` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetConnectionStyle` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetCrossSectionHeight` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetCrossSectionReferenceId` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetCrossSectionWidth` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetFlangeSize` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetReferenceLineOffsetX` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetReferenceLineOffsetY` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetWallThickness` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::TransitionDefault::GetAngle` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::TransitionDefault::GetOffsetY` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::v1::TransitionDefault::GetOffsetZ` | 2 | GetMEPToolDefaults, GetMEPRoutingParameters |
| `ACAPI::MEP::FlexibleSegmentPolylineSplinePart::FlexibleSegmentPolylineSplinePart` | 2 | CreateMEPFlexibleSegments, ModifyMEPElements |
| `ACAPI::MEP::TakeOff::Get` | 2 | CreateMEPTakeOffs, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::TakeOff::Get` | 2 | CreateMEPTakeOffs, RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::PickUpDefault` | 2 | RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElementDefault::Modifier::SetRoutingNodeDefault` | 2 | RebuildMEPRoutingElements, SetMEPRoutingParameters |
| `ACAPI::MEP::v1::PreferenceTableBase::Modifier::SetDescription` | 2 | SetMEPPreferenceTableRows, AddMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::Modifier::SetValue` | 2 | SetMEPPreferenceTableRows, AddMEPPreferenceTableRows |
| `ACAPI_ModelAccess_GetBuildingMaterial` | 2 | GetBodyMaterialsOfElements, GetCutPolygonsOfElements |
| `ACAPI_Navigator_GetViewOptions` | 2 | GetViewOptions, SetViewOptions |
| `ACAPI_Element_GetExtent` | 2 | SetViewSettings, SetViewRotation |
| `ACAPI_View_GetGhostStorySettings` | 2 | GetGhostStorySettings, SetGhostStorySettings |
| `ACAPI_Navigator_GetStructureDisplay` | 2 | GetStructureDisplay, SetStructureDisplay |
| `ACAPI_Navigator_CloneProjectMapItemToViewMap` | 2 | CloneProjectMapItemToViewMap, CreateViewsInViewMap |
| `ACAPI_Navigator_ChangeNavigatorItem` | 2 | CreateViewsInViewMap, RenameNavigatorItem |
| `ACAPI_Navigator_DeleteNavigatorView` | 2 | CreateViewsInViewMap, DeleteNavigatorItems |
| `ACAPI_Element_CatchChangeDefaults` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Element_DetachObserver` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notification_CatchAttributeReplacement` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notification_CatchLockableReservationChange` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notification_CatchSelectionChange` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notification_CatchToolChange` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notification_CatchViewEvent` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notification_UnregisterEventHandler` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notify_CatchAttributeReplacement` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notify_CatchChangeDefaults` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notify_CatchLockableReservationChange` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notify_CatchSelectionChange` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notify_CatchToolChange` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notify_CatchViewEvent` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Notify_UnregisterEventHandler` | 2 | SetElementNotificationClient, RemoveElementNotificationClient |
| `ACAPI_Polygon_DisposeRegularizedPoly` | 2 | RegularizePolygons, RegularizePolylines |
| `ACAPI_ProjectInfo_DeleteField` | 2 | CreateProjectInfoFields, DeleteProjectInfoFields |
| `ACAPI_ProjectInfo_GetField` | 2 | DeleteProjectInfoFields, GetProjectInfoGroups |
| `ACAPI_ProjectInfo_GetFields` | 2 | DeleteProjectInfoFields, GetProjectInfoGroups |
| `ACAPI_ProjectInfo_MoveGroup` | 2 | CreateProjectInfoGroups, MoveProjectInfoGroups |
| `ACAPI_GeoLocation_GetGeoLocation` | 2 | GetGeoLocation, SetGeoLocation |
| `ACAPI_ProjectSetting_GetProjectNotes` | 2 | GetProjectNotes, SetProjectNotes |
| `ACAPI_GeoLocation_CalcSunOnPlace` | 2 | GetSunSettings, CalculateSunPosition |
| `ACAPI_View_Rebuild` | 2 | RebuildView, Set3DFilterAndCutSettings |
| `ACAPI_View_IsAutoIntersectOn` | 2 | GetAutoIntersect, SetAutoIntersect |
| `ACAPI_Hotlink_CreateHotlinkNode` | 2 | CreateHotlinkNodes, MergeFile |
| `ACAPI_Hotlink_GetHotlinkStoryInfo` | 2 | CreateHotlinkNodes, MergeFile |
| `ACAPI_Hotlink_ModifyHotlinkNode` | 2 | CreateHotlinkNodes, ChangeHotlinkNodes |
| `ACAPI_AddOnObject_GetObjectContent` | 2 | GetProjectDataKeys, GetProjectData |
| `ACAPI_Element_IsPropertyDefinitionAvailable` | 2 | GetPropertyValuesOfElements, GetPropertyValuesOfElementComponents |
| `ACAPI_Element_IsPropertyDefinitionValueEditable` | 2 | SetPropertyValuesOfElements, GetPropertyEditability |
| `ACAPI_Attribute_GetPropertyValuesByGuid` | 2 | SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes |
| `ACAPI_Element_GetPropertyValueOfDefaultElem` | 2 | GetPropertiesOfToolDefaults, GetPropertyValuesOfElementDefaults |
| `ACAPI_Property_GetPropertyGroup` | 2 | DeletePropertyGroups, UpdatePropertyGroups |
| `ACAPI_Property_DeletePropertyDefinition` | 2 | CreatePropertyDefinitions, DeletePropertyDefinitions |
| `ACAPI_ElementLink_GetLinkedPropertyObjects` | 2 | GetLinkedPropertyObjectsOfElements, SetLinkedPropertyObjectsOfElements |
| `ACAPI_Element_GetLinkedPropertyObjects` | 2 | GetLinkedPropertyObjectsOfElements, SetLinkedPropertyObjectsOfElements |
| `ACAPI_Rendering_SetCurrentRenderingScene` | 2 | SetCurrentRenderingScene, PhotoRender |
| `ACAPI_Revision_GetRVMIssueCustomScheme` | 2 | GetRevisionIssues, ModifyRevisionIssues |
| `ACAPI_Revision_GetRVMIssues` | 2 | GetRevisionIssues, ModifyRevisionIssues |
| `ACAPI_Element_Trim_Remove` | 2 | RemoveElementTrims, RemoveElementTrimDirection |
| `ACAPI_Element_Merge_GetMergedElements` | 2 | MergeElements, GetMergedElements |
| `ACAPI_TeamworkControl_IsOnline` | 2 | GetTeamworkProjectInfo, GetTeamworkStatus |
| `ACAPI_Teamwork_IsOnline` | 2 | GetTeamworkProjectInfo, GetTeamworkStatus |
| `ACAPI_Window_GetGridSettings` | 2 | GetGridSettings, SetGridSettings |
| `ACAPI_View_Get3DImageSets` | 2 | Get3DFilterAndCutSettings, Set3DFilterAndCutSettings |
| `ACAPI_View_Change3DCuttingPlanes` | 1 | Set3DCutPlanes |
| `ACAPI_View_ChangeDocumentFrom3DSettings` | 1 | Set3DDocumentSettings |
| `ACAPI_View_ShowAllIn3D` | 1 | ShowElementsIn3D |
| `ACAPI_View_ShowSelectionIn3D` | 1 | ShowElementsIn3D |
| `ACAPI_View_Change3DWindowSets` | 1 | Set3DWindowSettings |
| `ACAPI_View_StoreViewSettings` | 1 | StoreViewSettings |
| `ACAPI_View_Create3DStyle` | 1 | Create3DStyles |
| `ACAPI_View_Change3DStyle` | 1 | Change3DStyles |
| `ACAPI_Analytical_UpdateAnalyticalModel` | 1 | UpdateAnalyticalModel |
| `ACAPI_Analytical_SetGenerationSettingsToNoRule` | 1 | SetAnalyticalGenerationSettingsToNoRule |
| `ACAPI_Analytical_GetModelCheckTypeId` | 1 | GetAnalyticalModelCheckTypeId |
| `ACAPI_AnalyticalModel_GetAnalyticalModelVariation` | 1 | GetAnalyticalModelVariation |
| `ACAPI_Analytical_GetAnalyticalModelVariation` | 1 | GetAnalyticalModelVariation |
| `ACAPI_AnalyticalModel_GetAnalyticalModel` | 1 | GetAnalyticalModel |
| `ACAPI_Analytical_GetAnalyticalModel` | 1 | GetAnalyticalModel |
| `ACAPI_AnalyticalModel_SetVisibilitySettings` | 1 | SetAnalyticalVisibilitySettings |
| `ACAPI_Analytical_SetVisibilitySettings` | 1 | SetAnalyticalVisibilitySettings |
| `ACAPI_AnalyticalModel_GetComplementaryProjectMemberType` | 1 | GetAnalyticalMemberTypesOfElements |
| `ACAPI_Analytical_GetComplementaryProjectMemberType` | 1 | GetAnalyticalMemberTypesOfElements |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadGroup` | 1 | GetAnalyticalLoadGroups |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadGroups` | 1 | GetAnalyticalLoadGroups |
| `ACAPI_Analytical_GetAnalyticalLoadGroup` | 1 | GetAnalyticalLoadGroups |
| `ACAPI_Analytical_GetAnalyticalLoadGroups` | 1 | GetAnalyticalLoadGroups |
| `ACAPI_AnalyticalModel_GetAllAnalyticalLoadCases` | 1 | GetAnalyticalLoadCases |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadCases` | 1 | GetAnalyticalLoadCases |
| `ACAPI_Analytical_GetAllAnalyticalLoadCases` | 1 | GetAnalyticalLoadCases |
| `ACAPI_Analytical_GetAnalyticalLoadCases` | 1 | GetAnalyticalLoadCases |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadCombinations` | 1 | GetAnalyticalLoadCombinations |
| `ACAPI_Analytical_GetAnalyticalLoadCombinations` | 1 | GetAnalyticalLoadCombinations |
| `ACAPI_AnalyticalModel_CreateAnalyticalLoadGroup` | 1 | CreateAnalyticalLoadGroups |
| `ACAPI_Analytical_CreateAnalyticalLoadGroup` | 1 | CreateAnalyticalLoadGroups |
| `ACAPI_AnalyticalModel_CreateAnalyticalLoadCase` | 1 | CreateAnalyticalLoadCases |
| `ACAPI_Analytical_CreateAnalyticalLoadCase` | 1 | CreateAnalyticalLoadCases |
| `ACAPI_AnalyticalModel_CreateAnalyticalLoadCombination` | 1 | CreateAnalyticalLoadCombinations |
| `ACAPI_Analytical_CreateAnalyticalLoadCombination` | 1 | CreateAnalyticalLoadCombinations |
| `ACAPI_AnalyticalModel_DeleteAnalyticalLoadGroup` | 1 | DeleteAnalyticalLoadGroups |
| `ACAPI_Analytical_DeleteAnalyticalLoadGroup` | 1 | DeleteAnalyticalLoadGroups |
| `ACAPI_AnalyticalModel_DeleteAnalyticalLoadCase` | 1 | DeleteAnalyticalLoadCases |
| `ACAPI_Analytical_DeleteAnalyticalLoadCase` | 1 | DeleteAnalyticalLoadCases |
| `ACAPI_AnalyticalModel_AddLoadCaseToLoadCombination` | 1 | AddLoadCasesToLoadCombination |
| `ACAPI_Analytical_AddLoadCaseToLoadCombination` | 1 | AddLoadCasesToLoadCombination |
| `ACAPI_AnalyticalModel_GetAnalyticalMemberConnections` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_AnalyticalModel_GetCurveMember` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_AnalyticalModel_GetSegmentedSurfaceMember` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_AnalyticalModel_GetSurfaceMember` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_Analytical_GetAnalyticalMemberConnections` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_Analytical_GetCurveMember` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_Analytical_GetSegmentedSurfaceMember` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_Analytical_GetSurfaceMember` | 1 | GetAnalyticalMemberDetails |
| `ACAPI_AnalyticalModel_GetAnalyticalRelease` | 1 | GetAnalyticalReleases |
| `ACAPI_Analytical_GetAnalyticalRelease` | 1 | GetAnalyticalReleases |
| `ACAPI_AnalyticalModel_SetAnalyticalRelease` | 1 | SetAnalyticalReleases |
| `ACAPI_Analytical_SetAnalyticalRelease` | 1 | SetAnalyticalReleases |
| `ACAPI_Analytical_GetCustomCurveMemberStretchValues` | 1 | GetCustomCurveMemberStretch |
| `ACAPI_Analytical_SetCustomCurveMember` | 1 | SetCustomCurveMemberStretch |
| `ACAPI_AnalyticalModel_GetLCSOfAnalyticalMember` | 1 | GetLCSOfAnalyticalMembers |
| `ACAPI_AnalyticalModel_GetLCSOfAnalyticalMemberInIntersection` | 1 | GetLCSOfAnalyticalMembers |
| `ACAPI_Analytical_GetLCSOfAnalyticalMember` | 1 | GetLCSOfAnalyticalMembers |
| `ACAPI_Analytical_GetLCSOfAnalyticalMemberInIntersection` | 1 | GetLCSOfAnalyticalMembers |
| `ACAPI_AnalyticalModel_GetAnalyticalMemberPartRefCoord` | 1 | GetAnalyticalMemberPartGeometries |
| `ACAPI_AnalyticalModel_GetAnalyticalMemberPartRefCurve` | 1 | GetAnalyticalMemberPartGeometries |
| `ACAPI_Analytical_GetAnalyticalMemberPartRefCoord` | 1 | GetAnalyticalMemberPartGeometries |
| `ACAPI_Analytical_GetAnalyticalMemberPartRefCurve` | 1 | GetAnalyticalMemberPartGeometries |
| `ACAPI_AnalyticalModel_GetAnalyticalSupportGeometry` | 1 | GetAnalyticalSupports |
| `ACAPI_AnalyticalModel_GetSupportFromElement` | 1 | GetAnalyticalSupports |
| `ACAPI_Analytical_GetAnalyticalSupportGeometry` | 1 | GetAnalyticalSupports |
| `ACAPI_Analytical_GetSupportFromElement` | 1 | GetAnalyticalSupports |
| `ACAPI_AnalyticalModel_GetAnalyticalLinkGeometry` | 1 | GetAnalyticalLinks |
| `ACAPI_AnalyticalModel_GetLinkFromElement` | 1 | GetAnalyticalLinks |
| `ACAPI_Analytical_GetAnalyticalLinkGeometry` | 1 | GetAnalyticalLinks |
| `ACAPI_Analytical_GetLinkFromElement` | 1 | GetAnalyticalLinks |
| `ACAPI_AnalyticalModel_SetElementFromSupport` | 1 | CreateAnalyticalSupports |
| `ACAPI_Analytical_SetElementFromSupport` | 1 | CreateAnalyticalSupports |
| `ACAPI_AnalyticalModel_SetElementFromLink` | 1 | CreateAnalyticalLinks |
| `ACAPI_Analytical_SetElementFromLink` | 1 | CreateAnalyticalLinks |
| `ACAPI_AnalyticalModel_ConvertAnalyticalLinkToNonShortest` | 1 | ConvertAnalyticalLinksToNonShortest |
| `ACAPI_Analytical_ConvertAnalyticalLinkToNonShortest` | 1 | ConvertAnalyticalLinksToNonShortest |
| `ACAPI_AnalyticalModel_GetAnalyticalPointLoadGeometry` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_GetEdgeLoadFromElement` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_GetEdgeLoadGeometry` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_GetPointLoadFromElement` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_GetSurfaceLoadFromElement` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_GetSurfaceLoadGeometry` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_SetEdgeLoadCustomDataFromMemo` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_SetSurfaceLoadCustomDataFromMemo` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_GetAnalyticalPointLoadGeometry` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_GetEdgeLoadFromElement` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_GetEdgeLoadGeometry` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_GetPointLoadFromElement` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_GetSurfaceLoadFromElement` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_GetSurfaceLoadGeometry` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_SetEdgeLoadCustomDataFromMemo` | 1 | GetAnalyticalLoads |
| `ACAPI_Analytical_SetSurfaceLoadCustomDataFromMemo` | 1 | GetAnalyticalLoads |
| `ACAPI_AnalyticalModel_SetElementFromEdgeLoad` | 1 | CreateAnalyticalLoads |
| `ACAPI_AnalyticalModel_SetElementFromPointLoad` | 1 | CreateAnalyticalLoads |
| `ACAPI_AnalyticalModel_SetElementFromSurfaceLoad` | 1 | CreateAnalyticalLoads |
| `ACAPI_AnalyticalModel_SetMemoFromEdgeLoadCustomData` | 1 | CreateAnalyticalLoads |
| `ACAPI_AnalyticalModel_SetMemoFromSurfaceLoadCustomData` | 1 | CreateAnalyticalLoads |
| `ACAPI_Analytical_SetElementFromEdgeLoad` | 1 | CreateAnalyticalLoads |
| `ACAPI_Analytical_SetElementFromPointLoad` | 1 | CreateAnalyticalLoads |
| `ACAPI_Analytical_SetElementFromSurfaceLoad` | 1 | CreateAnalyticalLoads |
| `ACAPI_Analytical_SetMemoFromEdgeLoadCustomData` | 1 | CreateAnalyticalLoads |
| `ACAPI_Analytical_SetMemoFromSurfaceLoadCustomData` | 1 | CreateAnalyticalLoads |
| `ACAPI_AnalyticalModel_CreateElementFromCurveMember` | 1 | CreateElementsFromAnalyticalMembers |
| `ACAPI_AnalyticalModel_CreateElementFromSegmentedSurfaceMember` | 1 | CreateElementsFromAnalyticalMembers |
| `ACAPI_AnalyticalModel_CreateElementFromSurfaceMember` | 1 | CreateElementsFromAnalyticalMembers |
| `ACAPI_Analytical_CreateElementFromCurveMember` | 1 | CreateElementsFromAnalyticalMembers |
| `ACAPI_Analytical_CreateElementFromSegmentedSurfaceMember` | 1 | CreateElementsFromAnalyticalMembers |
| `ACAPI_Analytical_CreateElementFromSurfaceMember` | 1 | CreateElementsFromAnalyticalMembers |
| `ACAPI_GetReleaseNumber` | 1 | GetArchicadReleaseInfo |
| `ACAPI_ProjectOperation_GetMiscAppInfo` | 1 | GetArchicadReleaseInfo |
| `ACAPI_Licensing_GetProtectionMode` | 1 | GetArchicadLicenseInfo |
| `ACAPI_Licensing_IsSSALevelAtLeast` | 1 | GetArchicadLicenseInfo |
| `ACAPI_Protection_GetProtectionMode` | 1 | GetArchicadLicenseInfo |
| `ACAPI_Protection_IsSSALevelAtLeast` | 1 | GetArchicadLicenseInfo |
| `ACAPI_ProjectOperation_GetPrinterPars` | 1 | GetPrinterInfo |
| `ACAPI_ProjectOperation_GetMiscPlotterInfo` | 1 | GetPrinterAndPlotterInfo |
| `ACAPI_ProjectOperation_GetMiscPrinterInfo` | 1 | GetPrinterAndPlotterInfo |
| `ACAPI_ProjectOperation_Quit` | 1 | QuitArchicad |
| `ACAPI_Drawing_GetDrawingScale` | 1 | GetCurrentWindowDrawingScale |
| `ACAPI_Drawing_ChangeDrawingScale` | 1 | SetCurrentWindowDrawingScale |
| `ACAPI_Dialog_ActivateSessionReport` | 1 | ChangeWindow |
| `ACAPI_Window_CloseWindow` | 1 | CloseWindows |
| `ACAPI_Database_RebuildCurrentDatabase` | 1 | RebuildCurrentDatabase |
| `ACAPI_View_DeleteGhostRecord` | 1 | DeleteGhostRecords |
| `ACAPI::UI::Notification::CreateNotificationBubbleManager` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::GetIcon` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::GetLargeIcon` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::GetOffset` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::GetRedrawCountLimit` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::GetText` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::GetTimeout` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::SetDisabled` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::SetIcon` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::SetLargeIcon` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::SetOffset` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::SetRedrawCountLimit` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::SetText` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::SetTimeout` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubble::Show` | 1 | ShowNotificationBubble |
| `ACAPI::UI::Notification::NotificationBubbleManager::CreateNotificationBubble` | 1 | ShowNotificationBubble |
| `ACAPI::CreateGSIDObject` | 1 | GetUserGSID |
| `ACAPI::GSID::GetOrganizationIds` | 1 | GetUserGSID |
| `ACAPI::GSID::GetUserId` | 1 | GetUserGSID |
| `ACAPI::v1::CreateGSIDObject` | 1 | GetUserGSID |
| `ACAPI::v1::GSID::GetOrganizationIds` | 1 | GetUserGSID |
| `ACAPI::v1::GSID::GetUserId` | 1 | GetUserGSID |
| `ACAPI_HierarchicalEditing_IsInBeamEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInColumnEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInCurtainWallEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInStairEditMode` | 1 | GetEditModeState |
| `ACAPI_View_GetShowHideState` | 1 | GetArchicadVisibility |
| `ACAPI_View_ChangeShowHideState` | 1 | SetArchicadVisibility |
| `ACAPI_ActionCenter_Check` | 1 | RunActionCenterChecks |
| `ACAPI_Window_Check` | 1 | RunActionCenterChecks |
| `ACAPI::GetCEIPProjectID` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::GetLicenseInfoManager` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::LicenseInfoManager::GetProductVersionInfo` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetAppVersionString` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetBuildNum` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetGSLanguageCode` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetGSProductType` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetHotfixVersionString` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetMainVersionString` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetProductFamilyId` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetProductName` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::ProductVersionInfo::GetUpdateVersionString` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::GetLicenseInfoManager` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::LicenseInfoManager::GetProductVersionInfo` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::ProductVersionInfo::GetBuildNum` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::ProductVersionInfo::GetGSLanguageCode` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::ProductVersionInfo::GetProductFamilyId` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::ProductVersionInfo::GetVersionNum1` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::ProductVersionInfo::GetVersionNum2` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::ProductVersionInfo::GetVersionNum3` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::v1::ProductVersionInfo::GetVersionString` | 1 | GetProductVersionInfo |
| `ACAPI::Cutaway::CuttingPlane::AreCuttingPlanesVisible` | 1 | Get3DCutawayStatus |
| `ACAPI::Cutaway::CuttingPlane::Is3DCutawayEnabled` | 1 | Get3DCutawayStatus |
| `ACAPI::Cutaway::v1::CuttingPlane::AreCuttingPlanesVisible` | 1 | Get3DCutawayStatus |
| `ACAPI::Cutaway::v1::CuttingPlane::Is3DCutawayEnabled` | 1 | Get3DCutawayStatus |
| `ACAPI_CuttingPlane_Is3DCutawayEnabled` | 1 | Get3DCutawayStatus |
| `ACAPI_CuttingPlane_IsCuttingPlanesVisible` | 1 | Get3DCutawayStatus |
| `ACAPI::Cutaway::CuttingPlane::SetCuttingPlanesVisibility` | 1 | Set3DCutawayStatus |
| `ACAPI::Cutaway::v1::CuttingPlane::SetCuttingPlanesVisibility` | 1 | Set3DCutawayStatus |
| `ACAPI_CuttingPlane_SetCuttingPlanesVisibility` | 1 | Set3DCutawayStatus |
| `ACAPI_UserInput_DrawRubberLine` | 1 | GetLineFromUser |
| `ACAPI_UserInput_DrawRubberArc` | 1 | GetArcFromUser |
| `ACAPI_UserInput_GetArc` | 1 | GetArcFromUser |
| `ACAPI_UserInput_GetPoly` | 1 | GetPolygonFromUser |
| `ACAPI_UserInput_GetMagicWandSets` | 1 | GetMagicWandSettings |
| `ACAPI_View_PointToCoord` | 1 | ScreenToModel |
| `ACAPI_Element_NeigToCoord` | 1 | GetElementFromUser |
| `ACAPI_Selection_GetSelectedElement` | 1 | GetElementFromUser |
| `ACAPI_Toolbox_SetToolBoxMode` | 1 | SetCurrentTool |
| `ACAPI_Toolbox_GetToolBoxInfo` | 1 | GetToolboxItems |
| `ACAPI_Conversion_ConvertMimePicture` | 1 | ConvertImages |
| `ACAPI_Conversion_ConvertPicture` | 1 | ConvertImages |
| `ACAPI_Attribute_GetCreationInfo` | 1 | GetAttributesByType |
| `ACAPI_Attribute_EnumerateAttributesByType` | 1 | GetAttributeIndexes |
| `ACAPI_Attribute_GetFirstValidAttribute` | 1 | GetAttributeIndexes |
| `ACAPI_Navigator_GetCurrLayerComb` | 1 | GetCurrentLayerCombination |
| `ACAPI_Navigator_ChangeCurrLayerComb` | 1 | ActivateLayerCombination |
| `ACAPI_Attribute_ModifyPen` | 1 | SetPens |
| `ACAPI_Element_Elem2UIPriority` | 1 | GetBuildingMaterials |
| `ACAPI_Attribute_DeleteMore` | 1 | DeleteAttributes |
| `ACAPI_Attribute_CreateFolder` | 1 | CreateAttributeFolders |
| `ACAPI_Attribute_DeleteFolder` | 1 | DeleteAttributeFolders |
| `ACAPI_Attribute_RenameFolder` | 1 | RenameAttributeFolders |
| `ACAPI_Element_GetElementsWithClassification` | 1 | GetElementsByClassification |
| `ACAPI_Attribute_GetClassificationInSystem` | 1 | GetClassificationOfAttributesInSystem |
| `ACAPI_Element_RemoveClassificationItemDefault` | 1 | SetClassificationsOfElementDefaults |
| `ACAPI_Classification_CreateClassificationSystem` | 1 | CreateClassificationSystems |
| `ACAPI_Classification_DeleteClassificationSystem` | 1 | DeleteClassificationSystems |
| `ACAPI_Classification_DeleteClassificationItem` | 1 | DeleteClassificationItems |
| `ACAPI_Classification_ChangeClassificationSystem` | 1 | UpdateClassificationSystems |
| `ACAPI_Classification_ChangeClassificationItem` | 1 | UpdateClassificationItems |
| `ACAPI_Classification_GetClassificationItemParent` | 1 | GetClassificationItemParents |
| `ACAPI_Classification_Import` | 1 | ImportClassificationsXml |
| `ACAPI_Attribute_IsClassificationItemVisible` | 1 | GetClassificationItemVisibility |
| `ACAPI_Element_IsClassificationItemVisible` | 1 | GetClassificationItemVisibility |
| `ACAPI_Element_IsClassificationItemVisibleDefault` | 1 | GetClassificationItemVisibility |
| `ACAPI_Element_SetUserData` | 1 | SetElementUserData |
| `ACAPI::DesignOptions::DesignOptionManager::GetTWID` | 1 | GetDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionSet::GetGuid` | 1 | GetDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionManager::GetActiveDesignOptionsOfCombination` | 1 | GetDesignOptionCombinations |
| `ACAPI::DesignOptions::v1::DesignOptionCombination::GetName` | 1 | GetDesignOptionCombinations |
| `ACAPI::v1::DesignOptionCombination::GetName` | 1 | GetDesignOptionCombinations |
| `ACAPI::DesignOptions::DesignOptionManager::CreateDesignOptionSet` | 1 | CreateDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionManager::CreateDesignOption` | 1 | CreateDesignOptions |
| `ACAPI::DesignOptions::DesignOptionManager::CreateDesignOptionCombination` | 1 | CreateDesignOptionCombinations |
| `ACAPI::DesignOptions::DesignOptionManager::DeactivateDesignOptionInCombination` | 1 | DeactivateDesignOptionsInCombinations |
| `ACAPI::DesignOptions::DesignOptionManager::ActivateDesignOptionInCombination` | 1 | ActivateDesignOptionsInCombinations |
| `ACAPI::DesignOptions::DesignOptionManager::DuplicateDesignOptionCombination` | 1 | DuplicateDesignOptionCombinations |
| `ACAPI::DesignOptions::DesignOptionManager::MoveDesignOptionToOtherSet` | 1 | MoveDesignOptionsToAnotherSet |
| `ACAPI::DesignOptions::DesignOption::SetId` | 1 | RenameDesignOptions |
| `ACAPI::DesignOptions::DesignOption::SetName` | 1 | RenameDesignOptions |
| `ACAPI::DesignOptions::DesignOptionSet::SetName` | 1 | RenameDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionCombination::SetName` | 1 | RenameDesignOptionCombinations |
| `ACAPI::DesignOptions::DesignOptionManager::DeleteDesignOption` | 1 | DeleteDesignOptions |
| `ACAPI::DesignOptions::DesignOptionManager::DeleteDesignOptionSet` | 1 | DeleteDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionManager::DeleteDesignOptionCombination` | 1 | DeleteDesignOptionCombinations |
| `ACAPI::DesignOptions::DesignOptionCombinationViewSettings::GetName` | 1 | GetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::DesignOptionCombinationViewSettings::GetStatus` | 1 | GetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionCombinationViewSettings::GetName` | 1 | GetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionCombinationViewSettings::GetStatus` | 1 | GetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionCombinationViewSettings::GetName` | 1 | GetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionCombinationViewSettings::GetStatus` | 1 | GetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::DesignOptionCombinationViewSettings::SetMainModelOnly` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::DesignOptionCombinationViewSettings::SetStandardCombination` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionCombinationViewSettings::Modifier::SetMainModelOnly` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionCombinationViewSettings::Modifier::SetStandardCombination` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::v1::DesignOptionCombinationViewSettings::Modify` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionCombinationViewSettings::Modifier::SetMainModelOnly` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionCombinationViewSettings::Modifier::SetStandardCombination` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::v1::DesignOptionCombinationViewSettings::Modify` | 1 | SetDesignOptionCombinationOfViews |
| `ACAPI::DesignOptions::DesignOptionManager::SetHotlinkDesignOptionTable` | 1 | SetHotlinkDesignOptionTables |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::ActivateCombination` | 1 | SetHotlinkDesignOptionTables |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::ActivateOptionInSet` | 1 | SetHotlinkDesignOptionTables |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::DeactivateCombination` | 1 | SetHotlinkDesignOptionTables |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::DeactivateOptionsInSet` | 1 | SetHotlinkDesignOptionTables |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::SetFilterMode` | 1 | SetHotlinkDesignOptionTables |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::GetCombinationsNames` | 1 | GetHotlinkDesignOptionTableDetails |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::GetNodeGuid` | 1 | GetHotlinkDesignOptionTableDetails |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::GetOptionsNamesOfSet` | 1 | GetHotlinkDesignOptionTableDetails |
| `ACAPI::DesignOptions::HotlinkDesignOptionTable::GetSetsNames` | 1 | GetHotlinkDesignOptionTableDetails |
| `ACAPI::DesignOptions::DesignOptionManager::SetDesignOptionAsDefault` | 1 | SetDefaultDesignOption |
| `ACAPI::DesignOptions::DesignOptionManager::MoveDesignOptionSet` | 1 | ReorderDesignOptionSets |
| `ACAPI::DesignOptions::DesignOptionManager::MoveDesignOptionWithinSet` | 1 | ReorderDesignOptionsInSet |
| `ACAPI::DesignOptions::DesignOptionManager::CanBeMovedToOtherDesignOption` | 1 | CanMoveElementsToDesignOptions |
| `ACAPI_WriteReport` | 1 | GetAddOnStartupStatistics |
| `ACAPI_Dialog_SettingsDialog` | 1 | OpenSettingsDialog |
| `ACAPI_Dialog_ObjectSettings` | 1 | PickLibraryPart |
| `ACAPI_Dialog_OpenLibPartFileDialog` | 1 | PickLibraryPartFile |
| `ACAPI_Dialog_OpenPictureDialog` | 1 | PickPictureFile |
| `ACAPI_Dialog_OpenOtherObjectDialog` | 1 | PickZoneStampOrLabelFile |
| `ACAPI_Dialog_SaveLibPartFileDialog` | 1 | PickLibraryPartSaveLocation |
| `ACAPI_LibraryManagement_NewLibDial` | 1 | PickLibraryFolder |
| `ACAPI_IFC_InvokeIFCExportSettingsDlg` | 1 | ShowIFCExportSettings |
| `ACAPI_Dialog_CreateAttributePicker` | 1 | PickAttribute |
| `ACAPI_Interface_CreateAttributePicker` | 1 | PickAttribute |
| `ACAPI_Attribute_CreateAttributeFolderPicker` | 1 | PickAttributeFolder |
| `ACAPI_Navigator_CreateLayout` | 1 | CreateLayout |
| `ACAPI_Navigator_GetSubSetDefault` | 1 | CreateLayoutSubset |
| `ACAPI_Drawing_GetNumberingGridLines` | 1 | GetDrawingNumberingGridLines |
| `ACAPI_View_ChangeDocumentFrom3DDefaults` | 1 | SetDocumentFrom3DDefaults |
| `ACAPI_DrawingPrimitive_DrawStoryControl` | 1 | GetStoryControlPrimitives |
| `ACAPI_DrawingPrimitive_ShapePrims` | 1 | GetShapePrimitivesOfElements |
| `ACAPI_Drawing_ChangeMarkerDrawingEnabled` | 1 | GetShapePrimitivesOfElements |
| `ACAPI_Drawing_IsMarkerDrawingEnabled` | 1 | GetShapePrimitivesOfElements |
| `ACAPI_Element_ShapePrims` | 1 | GetShapePrimitivesOfElements |
| `ACAPI_DifferenceGenerator_GetState` | 1 | CaptureElementState |
| `ACAPI_ElemDifferenceGenerator_GetState` | 1 | CaptureElementState |
| `ACAPI_DifferenceGenerator_GenerateDifference` | 1 | GetElementChangesSince |
| `ACAPI_ElemDifferenceGenerator_GenerateDifference` | 1 | GetElementChangesSince |
| `ACAPI_CurtainWall_IsCWPanelDegenerate` | 1 | GetDetailsOfElements |
| `ACAPI_Drawing_CheckDrawingStatus` | 1 | GetDetailsOfElements |
| `ACAPI_Element_GetCompoundInfoString` | 1 | GetDetailsOfElements |
| `ACAPI_Element_GetElemCreatorToolUnId` | 1 | GetDetailsOfElements |
| `ACAPI_Element_GetElementFromAnywhere` | 1 | GetDetailsOfElements |
| `ACAPI_LibraryPart_GetElemLibPartUnId` | 1 | GetDetailsOfElements |
| `ACAPI_Selection_SetMarquee` | 1 | SetMarquee |
| `ACAPI_Element_GetMemo_ExternalHierarchical` | 1 | GetSubelementsOfHierarchicalElements |
| `ACAPI_HierarchicalEditing_EditHierarchicalElem` | 1 | EditHierarchicalElement |
| `ACAPI_HierarchicalEditing_CancelHierarchicalElem` | 1 | FinishHierarchicalEditing |
| `ACAPI_HierarchicalEditing_OkHierarchicalElem` | 1 | FinishHierarchicalEditing |
| `ACAPI_DisposeBeamRelationHdls` | 1 | GetRelationsOfElements |
| `ACAPI_DisposeBeamSegmentRelationHdls` | 1 | GetRelationsOfElements |
| `ACAPI_DisposeRoomRelationHdls` | 1 | GetRelationsOfElements |
| `ACAPI_DisposeWallRelationHdls` | 1 | GetRelationsOfElements |
| `ACAPI_Element_GetRelations` | 1 | GetRelationsOfElements |
| `ACAPI_ElementLink_Link` | 1 | LinkElements |
| `ACAPI_Element_Link` | 1 | LinkElements |
| `ACAPI_ElementLink_Unlink` | 1 | UnlinkElements |
| `ACAPI_Element_Unlink` | 1 | UnlinkElements |
| `ACAPI_ElementLink_GetLinkFlags` | 1 | GetLinksOfElements |
| `ACAPI_ElementLink_GetLinks` | 1 | GetLinksOfElements |
| `ACAPI_Element_GetLinkFlags` | 1 | GetLinksOfElements |
| `ACAPI_Element_GetLinks` | 1 | GetLinksOfElements |
| `ACAPI::CreateZoneBoundaryQuery` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundary::GetArea` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundary::GetBody` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundary::GetElemId` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundary::GetNeighbouringZoneId` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundary::GetPolygon` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundary::IsExternal` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundaryQuery::GetZoneBoundaries` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundaryQuery::Modifier::Update` | 1 | GetZoneBoundaries |
| `ACAPI::ZoneBoundaryQuery::Modify` | 1 | GetZoneBoundaries |
| `ACAPI::v1::CreateZoneBoundaryQuery` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundary::GetArea` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundary::GetBody` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundary::GetElemId` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundary::GetNeighbouringZoneId` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundary::GetPolygon` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundary::IsExternal` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundaryQuery::GetZoneBoundaries` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundaryQuery::Modifier::Update` | 1 | GetZoneBoundaries |
| `ACAPI::v1::ZoneBoundaryQuery::Modify` | 1 | GetZoneBoundaries |
| `ACAPI_Element_RoomReductions` | 1 | GetZoneReductions |
| `ACAPI_Internal` | 1 | UpdateZones |
| `ACAPI::Ok` | 1 | SetZoneLabelingSettings |
| `ACAPI::ZoneLabelingSettings::Modifier::SetAutomaticLabeling` | 1 | SetZoneLabelingSettings |
| `ACAPI::ZoneLabelingSettings::Modifier::SetSelectedFavorite` | 1 | SetZoneLabelingSettings |
| `ACAPI::ZoneLabelingSettings::Modify` | 1 | SetZoneLabelingSettings |
| `ACAPI::v1::ZoneLabelingSettings::Modifier::SetAutomaticLabeling` | 1 | SetZoneLabelingSettings |
| `ACAPI::v1::ZoneLabelingSettings::Modifier::SetSelectedFavorite` | 1 | SetZoneLabelingSettings |
| `ACAPI::v1::ZoneLabelingSettings::Modify` | 1 | SetZoneLabelingSettings |
| `ACAPI::ZoneLabelingSettings::GetSelectedFavoriteName` | 1 | GetZoneLabelingSettings |
| `ACAPI::ZoneLabelingSettings::IsAutomaticLabelingOn` | 1 | GetZoneLabelingSettings |
| `ACAPI::v1::ZoneLabelingSettings::GetSelectedFavoriteName` | 1 | GetZoneLabelingSettings |
| `ACAPI::v1::ZoneLabelingSettings::IsAutomaticLabelingOn` | 1 | GetZoneLabelingSettings |
| `ACAPI_Element_GetCollisions` | 1 | GetCollisions |
| `ACAPI_Interface_ClearElementHighlight` | 1 | HighlightElements |
| `ACAPI_Interface_SetElementHighlight` | 1 | HighlightElements |
| `ACAPI_UserInput_ClearElementHighlight` | 1 | HighlightElements |
| `ACAPI_UserInput_SetElementHighlight` | 1 | HighlightElements |
| `ACAPI_View_Redraw` | 1 | HighlightElements |
| `ACAPI_Element_GetSyTran` | 1 | GetLibPartTransformations |
| `ACAPI_Element_CalcSideOffsetToCoreOffset` | 1 | ConvertRevealOffsets |
| `ACAPI_Element_GetSkylightHolePolygon` | 1 | GetSkylightHolePolygons |
| `ACAPI_Element_ElemHasVisibleSkin` | 1 | GetVisibleSkinStatus |
| `ACAPI_Element_SearchElementByCoord` | 1 | GetElementAtCoordinate |
| `ACAPI_Element_DeleteSelected` | 1 | DeleteSelectedElements |
| `ACAPI_Element_RefreshElement` | 1 | RefreshElements |
| `ACAPI_Element_GetVisualOverriddenImage` | 1 | GetElementPreviewImage |
| `ACAPI_GraphicalOverride_GetVisualOverriddenImage` | 1 | GetElementPreviewImage |
| `ACAPI_Element_GetRoomImage` | 1 | GetRoomImage |
| `ACAPI_3D_DecomposePgon` | 1 | TriangulatePolygonsOfElements |
| `ACAPI_ModelAccess_DecomposePgon` | 1 | TriangulatePolygonsOfElements |
| `ACAPI_Polygon_TriangulatePoly` | 1 | TriangulatePolygonsOfElements |
| `ACAPI_ModelAccess_GetNum` | 1 | Get3DModelCounts |
| `ACAPI_Element_GetExtent3D` | 1 | GetModelExtent |
| `ACAPI_Element_DeleteUserData` | 1 | DeleteUserDataOfElements |
| `ACAPI_UserData_DeleteUserData` | 1 | DeleteUserDataOfElements |
| `ACAPI_ModelAccess_GetTextureCoord` | 1 | GetTextureCoordinates |
| `ACAPI_ELEMENT_QUANTITIES_MASK_SETFULL` | 1 | GetQuantitiesOfElements |
| `ACAPI_Element_GetMoreQuantities` | 1 | GetQuantitiesOfElements |
| `ACAPI_Element_GetQuantities` | 1 | GetQuantitiesOfElements |
| `ACAPI_Element_GetSurfaceQuantities` | 1 | GetSurfaceQuantitiesOfElements |
| `ACAPI_CurtainWall_GetCWAbsoluteBottom` | 1 | GetCurtainWallAbsoluteBottoms |
| `ACAPI_Element_ChangeContent` | 1 | ChangeTextContent |
| `ACAPI_Element_GetTextLineLength` | 1 | MeasureTexts |
| `ACAPI_Element_GetTextSizeFactor` | 1 | MeasureTexts |
| `ACAPI_LibraryPart_GetParamValues` | 1 | GetGDLParametersOfElements |
| `ACAPI_CurtainWall_GetCWSubElemParams` | 1 | GetCalculatedParametersOfCurtainWallSubElements |
| `ACAPI_LibPart_GetHotspots` | 1 | GetHotspotsOfElements |
| `ACAPI_LibraryPart_GetHotspots` | 1 | GetHotspotsOfElements |
| `ACAPI_LibraryManagement_RunGDLParScript` | 1 | RunParameterScriptOfElements |
| `ACAPI_ElementGroup_Create` | 1 | CreateGroups |
| `ACAPI_Grouping_CreateGroup` | 1 | CreateGroups |
| `ACAPI_View_IsAutoGroupOn` | 1 | GetAutoGroupMode |
| `ACAPI_ElementGroup_SetUserData` | 1 | SetUserDataOfGroups |
| `ACAPI_Grouping_SetUserData` | 1 | SetUserDataOfGroups |
| `ACAPI_View_IsSuspendGroupOn` | 1 | GetSuspendGroupsMode |
| `ACAPI_Grouping_ChangeSuspendGroup` | 1 | SetSuspendGroupsMode |
| `ACAPI_ElementSet_Create` | 1 | CreateElementSets |
| `ACAPI_ElementSet_Delete` | 1 | DeleteElementSets |
| `ACAPI_ElementSet_Identify` | 1 | GetElementSetsOfElements |
| `ACAPI_Element_GetElementURLRef` | 1 | GetURLReferencesOfElements |
| `ACAPI_Element_SetElementURLRef` | 1 | SetURLReferencesOfElements |
| `ACAPI_HierarchicalEditing_SolveStair` | 1 | SolveStairBaseline |
| `ACAPI::Element::OpeningDefault::PlacePolygonal` | 1 | CreateOpenings |
| `ACAPI::Element::Opening::Exists` | 1 | GetOpeningDetails |
| `ACAPI::Element::Opening::GetConnectedOpenings` | 1 | GetOpeningDetails |
| `ACAPI::Element::ModifiableOpeningGeometry::SetPolygon` | 1 | SetOpeningDetails |
| `ACAPI::Element::ModifiableOpeningGeometry::Transform` | 1 | SetOpeningDetails |
| `ACAPI::Element::Opening::Modifier::AddCutElement` | 1 | SetOpeningDetails |
| `ACAPI::Element::Opening::Modifier::ChangeParentElement` | 1 | SetOpeningDetails |
| `ACAPI::Element::Opening::Modifier::GetOpeningGeometry` | 1 | SetOpeningDetails |
| `ACAPI::Element::Opening::Modifier::RemoveCutElement` | 1 | SetOpeningDetails |
| `ACAPI_Element_GetOpeningTransformation` | 1 | GetOpeningTransformations |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetCutSymbolParameters` | 1 | SetOpeningSymbolParameters |
| `ACAPI::Element::ModifiableOpeningFloorPlanParameters::SetUnCutSymbolParameters` | 1 | SetOpeningSymbolParameters |
| `ACAPI::Element::OpeningDefault::Place` | 1 | PlaceOpenings |
| `ACAPI::Favorite::FavoriteManager::GetFavoritesByElementType` | 1 | GetAllFavorites |
| `ACAPI_Favorite_GetPreviewImage` | 1 | GetFavoritePreviewImage |
| `ACAPI::Favorite::FavoriteManager::ImportAllFavorites` | 1 | ImportFavorites |
| `ACAPI::Favorite::FavoriteManager::ImportFavorites` | 1 | ImportFavorites |
| `ACAPI::Favorite::FavoriteManager::ImportFavoritesFromLegacyPRF` | 1 | ImportFavorites |
| `ACAPI_Favorite_Import` | 1 | ImportFavorites |
| `ACAPI::Favorite::FavoriteManager::ExportFavorites` | 1 | ExportFavorites |
| `ACAPI::Favorite::FavoriteManager::ExportFavoritesToLegacyPRF` | 1 | ExportFavorites |
| `ACAPI_Favorite_Export` | 1 | ExportFavorites |
| `ACAPI_Favorite_Rename` | 1 | RenameFavorites |
| `ACAPI_Favorite_Delete` | 1 | DeleteFavorites |
| `ACAPI::Favorite::FavoriteManager::CreateFolder` | 1 | CreateFavoriteFolder |
| `ACAPI::Favorite::FavoriteManager::RenameFolder` | 1 | RenameFavoriteFolder |
| `ACAPI::Favorite::FavoriteManager::DeleteFavoriteFolder` | 1 | DeleteFavoriteFolder |
| `ACAPI_Favorite_Read` | 1 | ReadFavoritesFile |
| `ACAPI::Favorite::FavoriteManager::MoveFolder` | 1 | MoveFavoriteFolder |
| `ACAPI::Favorite::FavoriteManager::MoveFavorite` | 1 | MoveFavorites |
| `ACAPI::Favorite::Favorite::GetElementMarker` | 1 | GetFavoriteDefaults |
| `ACAPI::Favorite::Favorite::GetMemo` | 1 | GetFavoriteDefaults |
| `ACAPI::Favorite::Favorite::GetMemoMarker` | 1 | GetFavoriteDefaults |
| `ACAPI::Favorite::Favorite::GetOldElementDefault` | 1 | GetFavoriteDefaults |
| `ACAPI::Favorite::Favorite::GetSubElements` | 1 | GetFavoriteDefaults |
| `ACAPI_Element_GetActualOverrideStyle` | 1 | GetGraphicalOverrideStyleOfElements |
| `ACAPI_Override_GetOverrideRule` | 1 | GetGraphicOverrideRules |
| `ACAPI_Override_GetOverrideRuleList` | 1 | GetGraphicOverrideRules |
| `ACAPI_GraphicalOverride_GetOverrideRuleByName` | 1 | GetGraphicOverrideRulesByName |
| `ACAPI_GraphicalOverride_DeleteOverrideRule` | 1 | DeleteGraphicOverrideRules |
| `ACAPI_Override_GetOverrideCombination` | 1 | GetGraphicOverrideCombinations |
| `ACAPI_Override_GetOverrideCombinationList` | 1 | GetGraphicOverrideCombinations |
| `ACAPI_GraphicalOverride_SetOverrideRuleGroupOrder` | 1 | SetGraphicOverrideRuleGroupOrder |
| `ACAPI_GraphicalOverride_DeleteOverrideCombination` | 1 | DeleteGraphicOverrideCombinations |
| `ACAPI_Element_GetElemListByIFCIdentifier` | 1 | GetElementsByIFCIds |
| `ACAPI_IFC_IFCGuidToAPIGuid` | 1 | GetElementsByIFCIds |
| `IFCAPI::ObjectAccessor::FindElementsByGlobalId` | 1 | GetElementsByIFCIds |
| `IFCAPI::v1::ObjectAccessor::FindElementsByGlobalId` | 1 | GetElementsByIFCIds |
| `ACAPI_Element_GetIFCIdentifier` | 1 | GetIFCIdsOfElements |
| `ACAPI_IFC_APIGuidToIFCGuid` | 1 | GetIFCIdsOfElements |
| `IFCAPI::ObjectAccessor::GetExternalGlobalId` | 1 | GetIFCIdsOfElements |
| `IFCAPI::v1::ObjectAccessor::GetExternalGlobalId` | 1 | GetIFCIdsOfElements |
| `ACAPI_Element_GetIFCType` | 1 | GetIFCTypeOfElements |
| `IFCAPI::ObjectAccessor::GetTypeObjectIFCType` | 1 | GetIFCTypeOfElements |
| `IFCAPI::v1::ObjectAccessor::GetTypeObjectIFCType` | 1 | GetIFCTypeOfElements |
| `IFCAPI::Property::GetName` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::Property::GetPropertySetName` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::Property::GetTyped` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyAccessor::GetLocalProperties` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyAccessor::GetPreviewProperties` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyBoundedValue::GetLowerBoundValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyBoundedValue::GetSetPointValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyBoundedValue::GetUpperBoundValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyEnumeratedValue::GetEnumerationReference` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyEnumeratedValue::GetEnumerationValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyListValue::GetListValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertySingleValue::GetNominalValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyTableValue::GetDefinedValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::PropertyTableValue::GetDefiningValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::Value::GetAnyValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::Value::GetType` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::Property::GetName` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::Property::GetPropertySetName` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::Property::GetTyped` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyAccessor::GetLocalProperties` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyAccessor::GetPreviewProperties` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyBoundedValue::GetLowerBoundValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyBoundedValue::GetSetPointValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyBoundedValue::GetUpperBoundValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyEnumeratedValue::GetEnumerationReference` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyEnumeratedValue::GetEnumerationValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyListValue::GetListValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertySingleValue::GetNominalValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyTableValue::GetDefinedValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::PropertyTableValue::GetDefiningValues` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::Value::GetAnyValue` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::v1::Value::GetType` | 1 | GetIFCPropertiesOfElements |
| `IFCAPI::Attribute::GetName` | 1 | GetIFCAttributesOfElements |
| `IFCAPI::Attribute::GetValue` | 1 | GetIFCAttributesOfElements |
| `IFCAPI::Attribute::GetValueType` | 1 | GetIFCAttributesOfElements |
| `IFCAPI::PropertyAccessor::GetAttributes` | 1 | GetIFCAttributesOfElements |
| `IFCAPI::v1::Attribute::GetName` | 1 | GetIFCAttributesOfElements |
| `IFCAPI::v1::Attribute::GetValue` | 1 | GetIFCAttributesOfElements |
| `IFCAPI::v1::Attribute::GetValueType` | 1 | GetIFCAttributesOfElements |
| `IFCAPI::v1::PropertyAccessor::GetAttributes` | 1 | GetIFCAttributesOfElements |
| `ACAPI_Element_SetIFCAttribute` | 1 | SetIFCAttributesOfElements |
| `ACAPI_Element_GetIFCPropertyValuePrimitiveType` | 1 | SetIFCPropertiesOfElements |
| `ACAPI_Element_SetIFCProperty` | 1 | SetIFCPropertiesOfElements |
| `ACAPI_Element_RemoveIFCProperty` | 1 | RemoveIFCPropertiesOfElements |
| `IFCAPI::Classification::GetDescription` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::Classification::GetEdition` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::Classification::GetEditionDate` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::Classification::GetLocation` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::Classification::GetName` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::Classification::GetSource` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::ClassificationReference::GetDescription` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::ClassificationReference::GetIdentification` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::ClassificationReference::GetIfcRelAssociatesClassificationName` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::ClassificationReference::GetLocation` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::ClassificationReference::GetName` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::ClassificationReference::GetReferencedSource` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::ClassificationReference::GetSort` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::PropertyAccessor::GetLocalClassificationReferences` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::PropertyAccessor::GetPreviewClassificationReferences` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::Classification::GetDescription` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::Classification::GetEdition` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::Classification::GetEditionDate` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::Classification::GetLocation` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::Classification::GetName` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::Classification::GetSource` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::ClassificationReference::GetIdentification` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::ClassificationReference::GetIfcRelAssociatesClassificationName` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::ClassificationReference::GetLocation` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::ClassificationReference::GetName` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::ClassificationReference::GetReferencedSource` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::PropertyAccessor::GetLocalClassificationReferences` | 1 | GetIFCClassificationReferencesOfElements |
| `IFCAPI::v1::PropertyAccessor::GetPreviewClassificationReferences` | 1 | GetIFCClassificationReferencesOfElements |
| `ACAPI_Element_SetIFCClassificationReference` | 1 | SetIFCClassificationReferencesOfElements |
| `ACAPI_Element_RemoveIFCClassificationReference` | 1 | RemoveIFCClassificationReferencesOfElements |
| `IFCAPI::ObjectAccessor::CreateIfcBuildingObjectID` | 1 | GetIFCSpatialStructure |
| `IFCAPI::ObjectAccessor::CreateIfcProjectObjectID` | 1 | GetIFCSpatialStructure |
| `IFCAPI::ObjectAccessor::CreateIfcSiteObjectID` | 1 | GetIFCSpatialStructure |
| `IFCAPI::ObjectAccessor::GetStoryIndex` | 1 | GetIFCSpatialStructure |
| `IFCAPI::v1::ObjectAccessor::CreateIfcBuildingObjectID` | 1 | GetIFCSpatialStructure |
| `IFCAPI::v1::ObjectAccessor::CreateIfcProjectObjectID` | 1 | GetIFCSpatialStructure |
| `IFCAPI::v1::ObjectAccessor::CreateIfcSiteObjectID` | 1 | GetIFCSpatialStructure |
| `IFCAPI::v1::ObjectAccessor::GetStoryIndex` | 1 | GetIFCSpatialStructure |
| `IFCAPI::Assignments::Assignments` | 1 | GetIFCAssignments |
| `IFCAPI::Assignments::GetChildObjectTable` | 1 | GetIFCAssignments |
| `IFCAPI::Assignments::GetParentObjectTable` | 1 | GetIFCAssignments |
| `IFCAPI::Assignments::GetRootGroups` | 1 | GetIFCAssignments |
| `IFCAPI::ObjectAccessor::GetAssignments` | 1 | GetIFCAssignments |
| `IFCAPI::v1::Assignments::Assignments` | 1 | GetIFCAssignments |
| `IFCAPI::v1::Assignments::GetChildObjectTable` | 1 | GetIFCAssignments |
| `IFCAPI::v1::Assignments::GetParentObjectTable` | 1 | GetIFCAssignments |
| `IFCAPI::v1::Assignments::GetRootGroups` | 1 | GetIFCAssignments |
| `IFCAPI::v1::ObjectAccessor::GetAssignments` | 1 | GetIFCAssignments |
| `ACAPI_MarkUp_Create` | 1 | CreateIssue |
| `ACAPI_Markup_Create` | 1 | CreateIssue |
| `ACAPI_MarkUp_Delete` | 1 | DeleteIssue |
| `ACAPI_Markup_Delete` | 1 | DeleteIssue |
| `ACAPI_MarkUp_AddComment` | 1 | AddCommentToIssue |
| `ACAPI_Markup_AddComment` | 1 | AddCommentToIssue |
| `ACAPI_MarkUp_GetComments` | 1 | GetCommentsFromIssue |
| `ACAPI_Markup_GetComments` | 1 | GetCommentsFromIssue |
| `ACAPI_MarkUp_AttachElements` | 1 | AttachElementsToIssue |
| `ACAPI_Markup_AttachElements` | 1 | AttachElementsToIssue |
| `ACAPI_MarkUp_DetachElements` | 1 | DetachElementsFromIssue |
| `ACAPI_Markup_DetachElements` | 1 | DetachElementsFromIssue |
| `ACAPI_MarkUp_GetAttachedElements` | 1 | GetElementsAttachedToIssue |
| `ACAPI_Markup_GetAttachedElements` | 1 | GetElementsAttachedToIssue |
| `ACAPI_MarkUp_ExportToBCF` | 1 | ExportIssuesToBCF |
| `ACAPI_Markup_ExportToBCF` | 1 | ExportIssuesToBCF |
| `ACAPI_IFC_GetIFCRelationshipData` | 1 | ImportIssuesFromBCF |
| `ACAPI_MarkUp_ImportFromBCF` | 1 | ImportIssuesFromBCF |
| `ACAPI_Markup_ImportFromBCF` | 1 | ImportIssuesFromBCF |
| `ACAPI_Markup_ImportFromPDF` | 1 | ImportMarkupsFromPDF |
| `ACAPI::Keynote::KeynoteFolder::GetReference` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::KeynoteFolder::GetUIText` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::KeynoteItem::GetDescription` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::KeynoteItem::GetReference` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::KeynoteItem::GetTitle` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::KeynoteItem::GetUIText` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::v1::KeynoteFolder::GetReference` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::v1::KeynoteFolder::GetUIText` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::v1::KeynoteItem::GetDescription` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::v1::KeynoteItem::GetReference` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::v1::KeynoteItem::GetTitle` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::v1::KeynoteItem::GetUIText` | 1 | GetKeynoteTree |
| `ACAPI::Keynote::KeynoteFolder::AddSubFolder` | 1 | CreateKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::AddSubFolder` | 1 | CreateKeynoteFolders |
| `ACAPI::Keynote::KeynoteFolder::AddItem` | 1 | CreateKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteFolder::AddItem` | 1 | CreateKeynoteItems |
| `ACAPI::Keynote::KeynoteFolder::SetKey` | 1 | ModifyKeynoteFolders |
| `ACAPI::Keynote::KeynoteFolder::SetReference` | 1 | ModifyKeynoteFolders |
| `ACAPI::Keynote::KeynoteFolder::SetTitle` | 1 | ModifyKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::SetKey` | 1 | ModifyKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::SetReference` | 1 | ModifyKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::SetTitle` | 1 | ModifyKeynoteFolders |
| `ACAPI::Keynote::KeynoteItem::SetKey` | 1 | ModifyKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteItem::SetKey` | 1 | ModifyKeynoteItems |
| `ACAPI::Keynote::KeynoteFolder::GetParentFolder` | 1 | DeleteKeynoteFolders |
| `ACAPI::Keynote::KeynoteFolder::RemoveSubFolder` | 1 | DeleteKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::GetParentFolder` | 1 | DeleteKeynoteFolders |
| `ACAPI::Keynote::v1::KeynoteFolder::RemoveSubFolder` | 1 | DeleteKeynoteFolders |
| `ACAPI::Keynote::KeynoteFolder::RemoveItem` | 1 | DeleteKeynoteItems |
| `ACAPI::Keynote::v1::KeynoteFolder::RemoveItem` | 1 | DeleteKeynoteItems |
| `ACAPI_LibPart_Register` | 1 | AddFilesToEmbeddedLibrary |
| `ACAPI_LibraryPart_Register` | 1 | AddFilesToEmbeddedLibrary |
| `ACAPI::Library::Library::GetPackageDependencies` | 1 | GetLibraries |
| `ACAPI::Library::Library::GetPackageID` | 1 | GetLibraries |
| `ACAPI::Library::Library::GetPackageMainVersion` | 1 | GetLibraries |
| `ACAPI::Library::Library::GetPackageMinACBuildNumber` | 1 | GetLibraries |
| `ACAPI::Library::Library::GetPackageMinACVersion` | 1 | GetLibraries |
| `ACAPI::Library::Library::GetPackageSubVersion` | 1 | GetLibraries |
| `ACAPI::Library::LibraryManager::FindLibraries` | 1 | GetLibraries |
| `ACAPI::Library::v1::Library::GetPackageDependencies` | 1 | GetLibraries |
| `ACAPI::Library::v1::Library::GetPackageID` | 1 | GetLibraries |
| `ACAPI::Library::v1::Library::GetPackageMainVersion` | 1 | GetLibraries |
| `ACAPI::Library::v1::Library::GetPackageMinACBuildNumber` | 1 | GetLibraries |
| `ACAPI::Library::v1::Library::GetPackageMinACVersion` | 1 | GetLibraries |
| `ACAPI::Library::v1::Library::GetPackageSubVersion` | 1 | GetLibraries |
| `ACAPI::Library::v1::LibraryManager::FindLibraries` | 1 | GetLibraries |
| `ACAPI_LibraryManagement_GetGDLDate` | 1 | GetGDLDate |
| `ACAPI_LibraryManagement_ChangeGDLDate` | 1 | SetGDLDate |
| `ACAPI_LibraryManagement_CheckLibraries` | 1 | CheckLibraries |
| `ACAPI_LibraryManagement_ResetLibraries` | 1 | ResetLibraries |
| `ACAPI::Library::LibPart::GetType` | 1 | GetAvailableLibraryParts |
| `ACAPI::Library::v1::LibPart::GetType` | 1 | GetAvailableLibraryParts |
| `ACAPI::Library::Library::GetDisplayName` | 1 | GetLibrariesOfLibParts |
| `ACAPI::Library::Library::IsMissing` | 1 | GetLibrariesOfLibParts |
| `ACAPI_LibPart_GetDetails` | 1 | GetLibraryPartTypeDetails |
| `ACAPI_LibraryPart_GetDetails` | 1 | GetLibraryPartTypeDetails |
| `ACAPI_LibraryPart_GetUnloadedLibpartName` | 1 | GetMissingLibPartNames |
| `ACAPI::Library::LibraryManager::FindLibPart` | 1 | FindLibraryParts |
| `ACAPI::Library::LibraryManager::FindLibParts` | 1 | FindLibraryParts |
| `ACAPI::Library::v1::LibraryManager::FindLibPart` | 1 | FindLibraryParts |
| `ACAPI::Library::v1::LibraryManager::FindLibParts` | 1 | FindLibraryParts |
| `ACAPI::Library::GSMObject::GetBackwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::GetForwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::GetInterfaceScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::GetLicense` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::GetLicenseVersion` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::Has2DVectorImage` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::HasBackwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::HasDarkGDLPictures` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::HasDarkPreviewPicture` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::HasForwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::HasGDLPictures` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::HasInterfaceScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::HasPreviewPicture` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::IsInSubTypeOf` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::IsSubType` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::GSMObject::IsUIDefault` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::Library::GetLocalizedName` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::Library::GetTWServerPath` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::Library::GetTWServerUrl` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::LibraryManager::GetTWID` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::LibraryTreePath::GetLastPart` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::LibraryTreePath::GetParent` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::LibraryTreePath::IsRoot` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::GetBackwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::GetForwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::GetInterfaceScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::GetLicense` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::GetLicenseVersion` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::Has2DVectorImage` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::HasBackwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::HasForwardMigrationScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::HasGDLPictures` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::HasInterfaceScript` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::HasPreviewPicture` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::IsInSubTypeOf` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::IsSubType` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::GSMObject::IsUIDefault` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::Library::GetTWServerPath` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::Library::GetTWServerUrl` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::LibraryManager::GetLibraryTreePathOfLibPart` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::LibraryManager::GetTWID` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::LibraryTreePath::GetLastPart` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::LibraryTreePath::GetParent` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::LibraryTreePath::GetParts` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::v1::LibraryTreePath::IsRoot` | 1 | GetLibraryPartDetails |
| `ACAPI::Library::LibraryManager::FindLibrary` | 1 | ModifyLibraryList |
| `ACAPI::Library::LibraryManager::GetLibraryByName` | 1 | ModifyLibraryList |
| `ACAPI::Library::LibraryManager::Modifier::AddLibrary` | 1 | ModifyLibraryList |
| `ACAPI::Library::LibraryManager::Modifier::RemoveLibrary` | 1 | ModifyLibraryList |
| `ACAPI::Library::LibraryManager::ModifyLibraryList` | 1 | ModifyLibraryList |
| `ACAPI::Library::v1::LibraryManager::FindLibrary` | 1 | ModifyLibraryList |
| `ACAPI::Library::v1::LibraryManager::GetLibraryByName` | 1 | ModifyLibraryList |
| `ACAPI::Library::v1::LibraryManager::Modifier::AddLibrary` | 1 | ModifyLibraryList |
| `ACAPI::Library::v1::LibraryManager::Modifier::RemoveLibrary` | 1 | ModifyLibraryList |
| `ACAPI::Library::v1::LibraryManager::ModifyLibraryList` | 1 | ModifyLibraryList |
| `ACAPI::Library::GSMObject::GetAuthor` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::GetDescription` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::IsHierarchicalPagesUsed` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::IsPasswordProtected` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::IsPlaceable` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::GetAuthor` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::GetDescription` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::IsHierarchicalPagesUsed` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::IsPasswordProtected` | 1 | GetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::IsPlaceable` | 1 | GetLibraryPartMetadata |
| `ACAPI_LibraryManagement_GetLibPartOrigLocation` | 1 | GetLibraryPartOriginalLocations |
| `ACAPI_LibraryManagement_UsableGDLString` | 1 | IsUsableGDLString |
| `ACAPI_LibPart_GetSectionList` | 1 | GetLibraryPartSections |
| `ACAPI_LibraryPart_GetSectionList` | 1 | GetLibraryPartSections |
| `ACAPI::Library::GSMObject::Modifier::Delete2DScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::Delete3DScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::DeleteBackwardMigrationScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::DeleteForwardMigrationScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::DeleteInterfaceScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::DeleteMasterScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::DeleteParameterScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::DeletePropertiesScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::Delete2DScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::Delete3DScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::DeleteBackwardMigrationScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::DeleteForwardMigrationScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::DeleteInterfaceScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::DeleteMasterScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::DeleteParameterScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::v1::GSMObject::Modifier::DeletePropertiesScript` | 1 | SetLibraryPartScripts |
| `ACAPI::Library::GSMObject::Modifier::SetHierarchicalPagesUsed` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::Modifier::SetIsSubtype` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::Modifier::SetPlaceable` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::Modifier::SetUIDefault` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::Modifier::SetHierarchicalPagesUsed` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::Modifier::SetIsSubtype` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::Modifier::SetPlaceable` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::v1::GSMObject::Modifier::SetUIDefault` | 1 | SetLibraryPartMetadata |
| `ACAPI::Library::GSMObject::Modifier::MergeParameters` | 1 | SetLibraryPartParameters |
| `ACAPI::Library::GSMObject::Modifier::SetParameters` | 1 | SetLibraryPartParameters |
| `ACAPI::Library::v1::GSMObject::Modifier::MergeParameters` | 1 | SetLibraryPartParameters |
| `ACAPI::Library::v1::GSMObject::Modifier::SetParameters` | 1 | SetLibraryPartParameters |
| `ACAPI::Library::LibraryManager::GetEmbeddedLibrary` | 1 | CopyLibraryParts |
| `ACAPI::Library::v1::LibraryManager::GetEmbeddedLibrary` | 1 | CopyLibraryParts |
| `ACAPI_LibraryPart_GetLibPartLockStatus` | 1 | GetLibraryPartIdentities |
| `ACAPI_LibraryPart_GetLibPartRefGuid` | 1 | GetLibraryPartIdentities |
| `ACAPI_LibraryPart_GetLibPartUnIDStr` | 1 | GetLibraryPartIdentities |
| `ACAPI_TeamworkControl_IsServerLibPart` | 1 | GetLibraryPartIdentities |
| `ACAPI_Teamwork_IsServerLibPart` | 1 | GetLibraryPartIdentities |
| `ACAPI_LibraryPart_CompareLibPartUnIds` | 1 | CompareLibraryPartUnIds |
| `ACAPI_LibraryPart_GetLastValidEmbeddedLPName` | 1 | GetLastValidEmbeddedLibraryPartName |
| `ACAPI_LibPart_PatternSearch` | 1 | SearchLibraryParts |
| `ACAPI_LibraryPart_PatternSearch` | 1 | SearchLibraryParts |
| `ACAPI::Library::GSMObject::Modifier::SetDarkGDLPictures` | 1 | SetLibraryPartPictureImages |
| `ACAPI::Library::GSMObject::Modifier::SetDarkPreviewPicture` | 1 | SetLibraryPartPictureImages |
| `ACAPI::Library::GSMObject::Modifier::SetGDLPictures` | 1 | SetLibraryPartPictureImages |
| `ACAPI::Library::GSMObject::Modifier::SetPreviewPicture` | 1 | SetLibraryPartPictureImages |
| `ACAPI::Library::v1::GSMObject::Modifier::SetGDLPictures` | 1 | SetLibraryPartPictureImages |
| `ACAPI::Library::v1::GSMObject::Modifier::SetPreviewPicture` | 1 | SetLibraryPartPictureImages |
| `ACAPI_LibraryManagement_OpenLibraryPart` | 1 | OpenLibraryPartInEditor |
| `ACAPI::Library::GSMObject::Modifier::Delete2DVectorImage` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::GSMObject::Modifier::DeleteDarkGDLPictures` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::GSMObject::Modifier::DeleteDarkPreviewPicture` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::GSMObject::Modifier::DeleteGDLPictures` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::GSMObject::Modifier::DeletePreviewPicture` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::GSMObject::Modifier::Set2DVectorImage` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::v1::GSMObject::Modifier::Delete2DVectorImage` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::v1::GSMObject::Modifier::DeleteGDLPictures` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::v1::GSMObject::Modifier::DeletePreviewPicture` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::v1::GSMObject::Modifier::Set2DVectorImage` | 1 | SetLibraryPartPictures |
| `ACAPI::Library::GSMObject::Modifier::DeleteCustomSection` | 1 | SetLibraryPartCustomSection |
| `ACAPI::Library::GSMObject::Modifier::SetCustomSection` | 1 | SetLibraryPartCustomSection |
| `ACAPI::Library::v1::GSMObject::Modifier::DeleteCustomSection` | 1 | SetLibraryPartCustomSection |
| `ACAPI::Library::v1::GSMObject::Modifier::SetCustomSection` | 1 | SetLibraryPartCustomSection |
| `ACAPI::Library::GSMObject::CreateNew` | 1 | CreateLibraryPart |
| `ACAPI::Library::LibraryManager::GetLibPartByGSMObject` | 1 | CreateLibraryPart |
| `ACAPI::Library::v1::GSMObject::CreateNew` | 1 | CreateLibraryPart |
| `ACAPI::Library::v1::LibraryManager::GetLibPartByGSMObject` | 1 | CreateLibraryPart |
| `ACAPI_LibPart_GetSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibPart_SetUpSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryManagement_AddLibraries` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryManagement_OverwriteLibPart` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_GetSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_SetUpSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryManagement_InterpretGDLScript3D` | 1 | InterpretGDLScript3D |
| `ACAPI_LibraryManagement_CreateCopyOfGdlUserGlobalsHandle` | 1 | GetGDLUserGlobals |
| `ACAPI_LibraryManagement_DestroyCopyOfGdlUserGlobalsHandle` | 1 | GetGDLUserGlobals |
| `ACAPI::Library::GSMObject::Modifier::SetDescription` | 1 | UpdateLibraryPartSections |
| `ACAPI::Library::v1::GSMObject::Modifier::SetDescription` | 1 | UpdateLibraryPartSections |
| `ACAPI_LibPart_UpdateSection` | 1 | UpdateLibraryPartSections |
| `ACAPI_LibraryPart_UpdateSection` | 1 | UpdateLibraryPartSections |
| `ACAPI::MEP::CollectAllMEPElements` | 1 | GetMEPElements |
| `ACAPI::MEP::GetLocalizedElemTypeName` | 1 | GetMEPElements |
| `ACAPI::MEP::ElementBase::GetPorts` | 1 | GetMEPPorts |
| `ACAPI::MEP::PipingPort::GetFlangeSize` | 1 | GetMEPPorts |
| `ACAPI::MEP::PipingPort::GetFlowDirection` | 1 | GetMEPPorts |
| `ACAPI::MEP::PipingPort::GetNominalSize` | 1 | GetMEPPorts |
| `ACAPI::MEP::PipingPort::GetOuterDiameter` | 1 | GetMEPPorts |
| `ACAPI::MEP::PipingPort::GetWallThickness` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetConnectedMEPElementId` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetConnectedPortId` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetConnectionStyle` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetElemId` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetHeight` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetMEPSystem` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetName` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetOrientation` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetShape` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::GetWidth` | 1 | GetMEPPorts |
| `ACAPI::MEP::PortBase::IsPhysicallyConnected` | 1 | GetMEPPorts |
| `ACAPI::MEP::VentilationPort::GetFlangeSize` | 1 | GetMEPPorts |
| `ACAPI::MEP::VentilationPort::GetFlowDirection` | 1 | GetMEPPorts |
| `ACAPI::MEP::VentilationPort::GetWallThickness` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::CableCarrierPort::Get` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PipingPort::GetFlowDirection` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PipingPort::GetOuterDiameter` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PipingPort::GetWallThickness` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetConnectedMEPElementId` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetConnectedPortId` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetHeight` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetMEPSystem` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetName` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetOrientation` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetShape` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::GetWidth` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::PortBase::IsPhysicallyConnected` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::VentilationPort::GetFlowDirection` | 1 | GetMEPPorts |
| `ACAPI::MEP::v1::VentilationPort::GetWallThickness` | 1 | GetMEPPorts |
| `ACAPI::MEP::DistributionSystem::GetElements` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystem::GetMEPDomain` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystem::GetPhysicalSystemIDs` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystem::GetSystemCategory` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystem::TraverseTree` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraph::GetPorts` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraph::GetSystems` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraphTreeNode::GetConnectedPortFromPreviousElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraphTreeNode::GetConnectedPortFromThisElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraphTreeNode::GetDepthFromRootNode` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraphTreeNode::GetElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraphTreeNode::GetNextElements` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::DistributionSystemsGraphTreeNode::GetPreviousElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::CreateDistributionSystemsGraph` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystem::GetElements` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystem::GetMEPDomain` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystem::GetSystemCategory` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystem::TraverseTree` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraph::GetPorts` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraph::GetSystems` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraphTreeNode::GetConnectedPortFromPreviousElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraphTreeNode::GetConnectedPortFromThisElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraphTreeNode::GetDepthFromRootNode` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraphTreeNode::GetElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraphTreeNode::GetNextElements` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::v1::DistributionSystemsGraphTreeNode::GetPreviousElement` | 1 | GetMEPDistributionSystems |
| `ACAPI::MEP::RoutingElementDefault::Modifier::SetMEPSystem` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::RoutingSegmentDefault::Modifier::SetCrossSectionHeight` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::RoutingSegmentDefault::Modifier::SetCrossSectionReferenceId` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::RoutingSegmentDefault::Modifier::SetCrossSectionShape` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::RoutingSegmentDefault::Modifier::SetCrossSectionWidth` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::RoutingSegmentDefault::Modifier::SetPreferenceTableId` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElementDefault::Modifier::SetMEPSystem` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegmentDefault::Modifier::SetCrossSectionHeight` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegmentDefault::Modifier::SetCrossSectionReferenceId` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegmentDefault::Modifier::SetCrossSectionShape` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegmentDefault::Modifier::SetCrossSectionWidth` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegmentDefault::Modifier::SetPreferenceTableId` | 1 | CreateMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modifier::SetBranchPreferenceTableId` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modifier::SetCutPlanePosition` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modifier::SetFloorPlanDisplayOption` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modifier::SetMEPSystem` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modifier::SetOnStoryVisibility` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::RoutingElement::Modifier::SetShowProjection` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::RoutingSegmentDefault::GetRigidSegmentDefault` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::RoutingSegmentDefault::Modifier::SetRigidSegmentDefault` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::Modifier::SetBranchPreferenceTableId` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingElement::Modifier::SetMEPSystem` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNodeDefault::GetBendDefault` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNodeDefault::Modifier::SetBendDefault` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNodeDefault::Modifier::SetTransitionDefault` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingNodeDefault::Modify` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegmentDefault::GetRigidSegmentDefault` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::v1::RoutingSegmentDefault::Modifier::SetRigidSegmentDefault` | 1 | ModifyMEPRoutingElements |
| `ACAPI::MEP::PipingPort::Modifier::SetFlowDirection` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PipingPort::Modifier::SetNominalSize` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PipingPort::Modifier::SetOuterDiameter` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PipingPort::Modify` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PortBase::Modifier::SetConnectionStyle` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PortBase::Modifier::SetHeight` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PortBase::Modifier::SetShape` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PortBase::Modifier::SetWidth` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::PortBase::Modify` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::VentilationPort::Modifier::SetFlowDirection` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::VentilationPort::Modify` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::PipingPort::Modifier::SetFlowDirection` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::PipingPort::Modifier::SetOuterDiameter` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::PipingPort::Modify` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::PortBase::Modifier::SetHeight` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::PortBase::Modifier::SetShape` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::PortBase::Modifier::SetWidth` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::PortBase::Modify` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::VentilationPort::Modifier::SetFlowDirection` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::VentilationPort::Modify` | 1 | ModifyMEPPorts |
| `ACAPI::MEP::v1::RoutingElement::Modifier::Connect` | 1 | ConnectMEPElements |
| `ACAPI::MEP::PortBase::IsPhysicallyConnectable` | 1 | CheckMEPPortConnectability |
| `ACAPI::MEP::v1::PortBase::IsConnectable` | 1 | CheckMEPPortConnectability |
| `ACAPI::MEP::v1::PortBase::IsPhysicallyConnectable` | 1 | CheckMEPPortConnectability |
| `ACAPI::MEP::AngleSetBase::Exists` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::AngleSetBase::GetAngle` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::AngleSetBase::GetName` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::AngleSetBase::GetSize` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::AngleSetBase::IsAngleDefined` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::AngleSetBase::IsEditable` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::DuctCircularSegmentPreferenceTable::Get` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::PipeSegmentPreferenceTable::Get` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::PreferenceTableContainerBase::GetPreferenceTables` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::ReferenceSetBase::Exists` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::ReferenceSetBase::GetName` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::ReferenceSetBase::GetReferenceId` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::ReferenceSetBase::GetSize` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::ReferenceSetBase::IsEditable` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::ReferenceSetBase::IsReferenceIdDefined` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::DuctCircularSegmentPreferenceTable::Get` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::PipeSegmentPreferenceTable::Get` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::PreferenceTableContainerBase::GetPreferenceTables` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::ReferenceSetBase::Exists` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::ReferenceSetBase::GetName` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::ReferenceSetBase::GetReferenceId` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::ReferenceSetBase::GetSize` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::ReferenceSetBase::IsEditable` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::v1::ReferenceSetBase::IsReferenceIdDefined` | 1 | GetMEPPreferenceTables |
| `ACAPI::MEP::ElectricalPanel::GetCircuitIdStyle` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetCircuitNamePrefix` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetConnectedLoad` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetConnectedLoadPhaseA` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetConnectedLoadPhaseB` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetConnectedLoadPhaseC` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetDemandLoad` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetDemandLoadPhaseA` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetDemandLoadPhaseB` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetDemandLoadPhaseC` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetPanelName` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalPanel::GetParentCircuitId` | 1 | GetElectricalPanels |
| `ACAPI::MEP::ElectricalCircuit::GetChildDeviceIds` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetChildPanelIds` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetCircuitDescription` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetCircuitNameWithPrefix` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetConnectedLoad` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetConnectedLoadPhaseA` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetConnectedLoadPhaseB` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetConnectedLoadPhaseC` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetDemandLoad` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetDemandLoadPhaseA` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetDemandLoadPhaseB` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetDemandLoadPhaseC` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetEstimatedCableLength` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetPhaseString` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetVoltage` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetVoltageDrop` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::GetWiringTypeName` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::IsPhaseAUsed` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::IsPhaseBUsed` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalCircuit::IsPhaseCUsed` | 1 | GetElectricalCircuits |
| `ACAPI::MEP::ElectricalDevice::GetApparentPower` | 1 | GetElectricalDevices |
| `ACAPI::MEP::ElectricalDevice::GetApparentPowerEnabled` | 1 | GetElectricalDevices |
| `ACAPI::MEP::ElectricalDevice::GetDemandLoad` | 1 | GetElectricalDevices |
| `ACAPI::MEP::ElectricalDevice::GetLoadClassificationName` | 1 | GetElectricalDevices |
| `ACAPI::MEP::ElectricalDevice::GetParentCircuitId` | 1 | GetElectricalDevices |
| `ACAPI::MEP::ElectricalProjectSettings::GetLoadClassificationDemandFactor` | 1 | GetElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::GetVoltage` | 1 | GetElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::GetWiringTypeCrossSectionalArea` | 1 | GetElectricalProjectSettings |
| `ACAPI::MEP::ElectricalPanelDefault::Place` | 1 | CreateElectricalPanels |
| `ACAPI::MEP::CreateElectricalDeviceDefault` | 1 | CreateElectricalDevices |
| `ACAPI::MEP::ElectricalDeviceDefault::Place` | 1 | CreateElectricalDevices |
| `ACAPI::MEP::ElectricalPanel::Modifier::AddCircuit` | 1 | CreateElectricalCircuits |
| `ACAPI::MEP::ElectricalPanel::Modifier::RemoveCircuit` | 1 | DeleteElectricalCircuits |
| `ACAPI::MEP::ElectricalPanel::Modifier::ConnectToCircuit` | 1 | ConnectToElectricalCircuits |
| `ACAPI::MEP::ElectricalProjectSettings::Modifier::AddLoadClassification` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::Modifier::AddWiringType` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::Modifier::ClearLoadClassifications` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::Modifier::ClearWiringTypes` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::Modifier::RemoveLoadClassification` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::Modifier::RemoveWiringType` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::Modifier::SetVoltage` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::ElectricalProjectSettings::Modify` | 1 | ModifyElectricalProjectSettings |
| `ACAPI::MEP::PhysicalSystem::IsEditable` | 1 | GetMEPSystemGroups |
| `ACAPI::MEP::SystemGroup::GetName` | 1 | GetMEPSystemGroups |
| `ACAPI::MEP::SystemGroup::IsEditable` | 1 | GetMEPSystemGroups |
| `ACAPI::MEP::CreateSystemGroup` | 1 | CreateMEPSystemGroups |
| `ACAPI::MEP::SystemGroup::Modifier::Add` | 1 | CreateMEPPhysicalSystems |
| `ACAPI::MEP::SystemGroup::Modifier::SetName` | 1 | ModifyMEPSystemGroups |
| `ACAPI::MEP::PhysicalSystem::Modifier::SetName` | 1 | ModifyMEPPhysicalSystems |
| `ACAPI::MEP::CreateBranchDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::CreateRigidSegmentDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::ElectricalPanelDefault::GetCircuitDefaultCount` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::ElectricalPanelDefault::GetCircuitIdStyle` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::ElectricalPanelDefault::GetCircuitNamePrefix` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::ElectricalPanelDefault::GetPanelName` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::ElementDefault::GetInsulationThickness` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::FlexibleSegmentDefault::GetHeight` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::FlexibleSegmentDefault::GetShape` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::FlexibleSegmentDefault::GetWidth` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::GetBranchPreferenceTableId` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::GetCutPlanePosition` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::GetFloorPlanDisplayOption` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::GetMEPSystem` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::GetOnStoryVisibility` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::RoutingElementDefault::GetShowProjection` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::BendDefault::GetFactorRadius` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateBendDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateBranchDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateRigidSegmentDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateRoutingNodeDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateRoutingSegmentDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::CreateTransitionDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::ElementDefault::GetInsulationThickness` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::ElementDefault::GetObjectId` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::ElementDefault::GetPortCount` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::ElementDefault::GetShapeOfPort` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::FlexibleSegmentDefault::GetHeight` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::FlexibleSegmentDefault::GetShape` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::FlexibleSegmentDefault::GetWidth` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::RoutingElementDefault::GetBranchPreferenceTableId` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::RoutingElementDefault::GetMEPSystem` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::v1::RoutingElementDefault::GetRoutingNodeDefault` | 1 | GetMEPToolDefaults |
| `ACAPI::MEP::FlexibleSegmentDefault::Place` | 1 | CreateMEPFlexibleSegments |
| `ACAPI::MEP::FlexibleSegmentDefault::PlacePolyline` | 1 | CreateMEPFlexibleSegments |
| `ACAPI::MEP::v1::FlexibleSegmentDefault::Place` | 1 | CreateMEPFlexibleSegments |
| `ACAPI::MEP::v1::FlexibleSegmentDefault::PlacePolyline` | 1 | CreateMEPFlexibleSegments |
| `ACAPI::MEP::CreateTakeOffDefault` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::TakeOff::Modifier::SetLength` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::TakeOff::Modify` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::TakeOffDefault::Place` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::v1::CreateTakeOffDefault` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::v1::TakeOff::Modifier::SetLength` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::v1::TakeOff::Modify` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::v1::TakeOffDefault::Place` | 1 | CreateMEPTakeOffs |
| `ACAPI::MEP::FlexibleSegment::Modifier::SetControlPoints` | 1 | ModifyMEPElements |
| `ACAPI::MEP::FlexibleSegment::Modifier::SetHeight` | 1 | ModifyMEPElements |
| `ACAPI::MEP::FlexibleSegment::Modifier::SetPolyline` | 1 | ModifyMEPElements |
| `ACAPI::MEP::FlexibleSegment::Modifier::SetWidth` | 1 | ModifyMEPElements |
| `ACAPI::MEP::FlexibleSegment::Modify` | 1 | ModifyMEPElements |
| `ACAPI::MEP::ModifiableElementBase::Modifier::SetObjectId` | 1 | ModifyMEPElements |
| `ACAPI::MEP::ModifiableElementBase::Modifier::SetObjectXSize` | 1 | ModifyMEPElements |
| `ACAPI::MEP::ModifiableElementBase::Modifier::SetObjectYSize` | 1 | ModifyMEPElements |
| `ACAPI::MEP::ModifiableElementBase::Modifier::SetOrientation` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::FlexibleSegment::Modifier::SetControlPoints` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::FlexibleSegment::Modifier::SetHeight` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::FlexibleSegment::Modifier::SetPolyline` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::FlexibleSegment::Modifier::SetWidth` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::FlexibleSegment::Modify` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::ModifiableElementBase::Modifier::SetObjectId` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::ModifiableElementBase::Modifier::SetOrientation` | 1 | ModifyMEPElements |
| `ACAPI::MEP::v1::ElementBase::GetDirectConnectedMEPElementIds` | 1 | RebuildMEPRoutingElements |
| `ACAPI::MEP::v1::PreferenceTableBase::Exists` | 1 | GetMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::GetDescription` | 1 | GetMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::GetName` | 1 | GetMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::GetSize` | 1 | GetMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::GetValue` | 1 | GetMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::Modifier::AddNewPreference` | 1 | AddMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::Modifier::Delete` | 1 | DeleteMEPPreferenceTableRows |
| `ACAPI::MEP::v1::PreferenceTableBase::Get` | 1 | GetMEPPreferenceTableContainers |
| `ACAPI::MEP::v1::PreferenceTableContainerBase::Modifier::AddNewTable` | 1 | CreateMEPPreferenceTables |
| `ACAPI::MEP::RoutingElement::Modifier::Inject` | 1 | SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNode::Modifier::Inject` | 1 | SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingNode::PickUpDefault` | 1 | SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegment::Modifier::Inject` | 1 | SetMEPRoutingParameters |
| `ACAPI::MEP::RoutingSegment::PickUpDefault` | 1 | SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingElement::Modifier::Inject` | 1 | SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegment::Modifier::Inject` | 1 | SetMEPRoutingParameters |
| `ACAPI::MEP::v1::RoutingSegment::PickUpDefault` | 1 | SetMEPRoutingParameters |
| `ACAPI_ModelAccess_GetConnectionTable` | 1 | GetElementConnections |
| `ACAPI_3D_GetCutPolygonInfo` | 1 | GetCutPolygonsOfElements |
| `ACAPI_CuttingPlane_GetCutPolygonInfo` | 1 | GetCutPolygonsOfElements |
| `ACAPI_CuttingPlane_GetCutPolygonInfo_New` | 1 | GetCutPolygonsOfElements |
| `ACAPI_Polygon_PolygonId2SurfaceType` | 1 | GetSurfaceTypesOfElements |
| `ACAPI_ProjectOperation_Publish` | 1 | PublishPublisherSet |
| `ACAPI_Drawing_Update_Drawings` | 1 | UpdateDrawings |
| `ACAPI_Drawing_GetFullDrawingContentBox` | 1 | GetDrawingContentBoxes |
| `ACAPI_Navigator_ChangeViewOptions` | 1 | SetViewOptions |
| `ACAPI_GraphicalOverride_GetActualOverrideCombination` | 1 | GetActiveGraphicalOverrideCombination |
| `ACAPI_GraphicalOverride_SetActualOverrideCombination` | 1 | SetActiveGraphicalOverrideCombination |
| `ACAPI_View_ChangeGhostRecord` | 1 | SetGhostStorySettings |
| `ACAPI_View_CreateGhostRecord` | 1 | SetGhostStorySettings |
| `ACAPI_Navigator_ChangeStructureDisplay` | 1 | SetStructureDisplay |
| `ACAPI_View_Zoom` | 1 | FitInWindow |
| `ACAPI_View_ZoomToElements` | 1 | FitInWindow |
| `ACAPI_View_ZoomToSelected` | 1 | ZoomToElements |
| `ACAPI_View_SetZoom` | 1 | SetZoom |
| `ACAPI_View_ResetZoom` | 1 | ResetZoom |
| `ACAPI_Navigator_NewNavigatorView` | 1 | CreateViewMapFolder |
| `ACAPI_Database_DeleteDatabase` | 1 | DeleteNavigatorItems |
| `ACAPI_Navigator_DeleteNavigatorVPItem` | 1 | DeleteNavigatorItems |
| `ACAPI_Navigator_GetNavigatorChildNum` | 1 | GetNavigatorItemTree |
| `ACAPI_Navigator_SetMasterLayoutOnLayout` | 1 | SetMasterLayoutContext |
| `ACAPI_Navigator_GetNavigatorVPRootGroups` | 1 | GetAddOnViewpointRoots |
| `ACAPI_Navigator_GetNavigatorVPItemChildren` | 1 | GetAddOnViewpointChildren |
| `ACAPI_Navigator_CreateNavigatorVPItem` | 1 | CreateAddOnViewpoints |
| `ACAPI_Navigator_ChangeNavigatorVPItem` | 1 | ChangeAddOnViewpoints |
| `ACAPI_Element_CatchNewElement` | 1 | SetElementNotificationClient |
| `ACAPI_Element_InstallElementObserver` | 1 | SetElementNotificationClient |
| `ACAPI_Notification_CatchElementReservationChange` | 1 | SetElementNotificationClient |
| `ACAPI_Notify_CatchElementReservationChange` | 1 | SetElementNotificationClient |
| `ACAPI_Notify_CatchNewElement` | 1 | SetElementNotificationClient |
| `ACAPI_Notify_InstallElementObserver` | 1 | SetElementNotificationClient |
| `ACAPI_Polygon_RegularizePolygon` | 1 | RegularizePolygons |
| `ACAPI_Polygon_RegularizePolyline` | 1 | RegularizePolylines |
| `ACAPI_ProjectSetting_GetSplineMaxDist` | 1 | GetSplineMaxDistances |
| `ACAPI_AutoText_GetPropertyAutoTextKeyTable` | 1 | GetAutoTextKeys |
| `ACAPI_AutoText_GetAutoTextKeys` | 1 | GetAllAutoTextKeys |
| `ACAPI_AutoText_InterpretAutoText` | 1 | InterpretAutoTexts |
| `ACAPI_AutoText_GetNoteAutotexts` | 1 | GetNoteAutotexts |
| `ACAPI_Element_GetNoteAutotexts` | 1 | GetNoteAutotexts |
| `ACAPI_AutoText_CreateAnAutoText` | 1 | CreateProjectInfoFields |
| `ACAPI_ProjectInfo_CreateField` | 1 | CreateProjectInfoFields |
| `ACAPI_ProjectInfo_SetFieldValue` | 1 | CreateProjectInfoFields |
| `ACAPI_AutoText_DeleteAnAutoText` | 1 | DeleteProjectInfoFields |
| `ACAPI_ProjectInfo_RenameField` | 1 | RenameProjectInfoFields |
| `ACAPI_ProjectInfo_MoveField` | 1 | MoveProjectInfoFields |
| `ACAPI_ProjectInfo_GetGroupName` | 1 | GetProjectInfoGroups |
| `ACAPI_ProjectInfo_CreateGroup` | 1 | CreateProjectInfoGroups |
| `ACAPI_ProjectInfo_RenameGroup` | 1 | RenameProjectInfoGroups |
| `ACAPI_ProjectInfo_DeleteGroup` | 1 | DeleteProjectInfoGroups |
| `ACAPI_Hotlink_GetHotlinkNodeTree` | 1 | GetHotlinks |
| `ACAPI_Hotlink_GetHotlinkRootNodeGuid` | 1 | GetHotlinks |
| `ACAPI_ProjectOperation_Open` | 1 | OpenProject |
| `ACAPI_ProjectOperation_NewProject` | 1 | NewProject |
| `ACAPI_ProjectOperation_Close` | 1 | CloseProject |
| `ACAPI_ProjectOperation_SaveAsModuleFile` | 1 | SaveAsModuleFile |
| `ACAPI_View_GetCurrentImage` | 1 | GetCurrentViewImage |
| `ACAPI_SurveyPoint_IsSurveyPointLocked` | 1 | GetGeoLocation |
| `ACAPI_SurveyPoint_IsSurveyPointVisible` | 1 | GetGeoLocation |
| `ACAPI_SurveyPoint_GetSurveyPointTransformation` | 1 | GetSurveyPointTransformation |
| `ACAPI_GeoLocation_SetGeoLocation` | 1 | SetGeoLocation |
| `ACAPI_SurveyPoint_SetSurveyPointLocked` | 1 | SetGeoLocation |
| `ACAPI_SurveyPoint_SetSurveyPointVisibility` | 1 | SetGeoLocation |
| `ACAPI_ProjectSetting_GetOffset` | 1 | GetCoordinateOrigins |
| `ACAPI_ProjectSetting_ChangeProjectNotes` | 1 | SetProjectNotes |
| `ACAPI_GeoLocation_GetSunSets` | 1 | GetSunSettings |
| `ACAPI_Navigator_DimStand_Get` | 1 | GetDimensionStandards |
| `ACAPI_Navigator_DimStand_GetNum` | 1 | GetDimensionStandards |
| `ACAPI_ProjectSetting_GetExportTolerance` | 1 | GetExportTolerance |
| `ACAPI_Database_GetLast3DDefLevels` | 1 | GetLast3DDefaultLevels |
| `ACAPI_ProjectSetting_GetLast3DDefLevels` | 1 | GetLast3DDefaultLevels |
| `ACAPI_Database_SetLast3DDefLevels` | 1 | SetLast3DDefaultLevels |
| `ACAPI_ProjectSetting_SetLast3DDefLevels` | 1 | SetLast3DDefaultLevels |
| `ACAPI_ProjectSetting_SetPreferences` | 1 | SetProjectPreferences |
| `ACAPI_AddOnAddOnCommunication_Call` | 1 | IFCFileOperation |
| `ACAPI_Command_Call` | 1 | IFCFileOperation |
| `ACAPI_ProjectOperation_Print` | 1 | PrintView |
| `ACAPI_View_ChangeAutoIntersect` | 1 | SetAutoIntersect |
| `ACAPI_Hotlink_UpdateHotlinkCache` | 1 | UpdateHotlinks |
| `ACAPI_Hotlink_GetContainingHotlinkGuid` | 1 | GetHotlinkOwnersOfElements |
| `ACAPI_Hotlink_GetHotLinkOwner` | 1 | GetHotlinkOwnersOfElements |
| `ACAPI_Hotlink_GetHotlinkProxyElementTable` | 1 | GetHotlinkProxyElementTable |
| `ACAPI_Hotlink_GetHotlinkSourceStatus` | 1 | GetHotlinkSourceStatus |
| `ACAPI_Conversion_GetConvertedUnitValue` | 1 | ConvertUnitValues |
| `ACAPI_Renovation_GetRenovationStatusName` | 1 | GetRenovationStatusNames |
| `ACAPI_AddOnObject_GetObjectList` | 1 | GetProjectDataKeys |
| `ACAPI_AddOnObject_GetTeamworkOwnerId` | 1 | GetProjectDataKeys |
| `ACAPI_AddOnObject_CreateClientOnlyObject` | 1 | SetProjectData |
| `ACAPI_AddOnObject_CreateObject` | 1 | SetProjectData |
| `ACAPI_AddOnObject_CreateUniqueObjectMore` | 1 | SetProjectData |
| `ACAPI_AddOnObject_ModifyObject` | 1 | SetProjectData |
| `ACAPI_AddOnObject_SetUIProperties` | 1 | SetProjectData |
| `ACAPI_AddOnObject_DeleteObject` | 1 | DeleteProjectData |
| `ACAPI_AddOnObject_ReserveObjects` | 1 | ReserveProjectData |
| `ACAPI_AddOnObject_ReleaseObjects` | 1 | ReleaseProjectData |
| `ACAPI_AddOnObject_RequestObjects` | 1 | RequestProjectData |
| `ACAPI_AddOnObject_GrantObjects` | 1 | GrantProjectData |
| `ACAPI_ModulData_Get` | 1 | GetModulData |
| `ACAPI_ModulData_GetInfo` | 1 | GetModulData |
| `ACAPI_ModulData_GetList` | 1 | GetModulData |
| `ACAPI_ModulData_Store` | 1 | StoreModulData |
| `ACAPI_ModulData_Delete` | 1 | DeleteModulData |
| `ACAPI_Element_GetComponents` | 1 | GetComponentsOfElements |
| `ACAPI_ElemComponent_GetPropertyDefinitions` | 1 | GetPropertyDefinitionsOfElementComponents |
| `ACAPI_ElemComponent_GetPropertyValuesByGuid` | 1 | GetPropertyValuesOfElementComponents |
| `ACAPI_Element_SetProperty` | 1 | SetPropertyValuesOfElements |
| `ACAPI_Element_GetPropertyValuesOfDefaultElem` | 1 | SetPropertyValuesOfElementDefaults |
| `ACAPI_Element_SetPropertyOfDefaultElem` | 1 | SetPropertyValuesOfElementDefaults |
| `ACAPI_Attribute_GetPropertyValue` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_IsPropertyDefinitionAvailable` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_IsPropertyDefinitionValueEditable` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_IsPropertyDefinitionVisible` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_SetProperties` | 1 | SetBuiltInPropertyValuesOfAttributes |
| `ACAPI_AttributeList_ModifyPropertyValue` | 1 | SetPropertyValueOfAttributes |
| `ACAPI_Attribute_ModifyPropertyValue` | 1 | SetPropertyValueOfAttributes |
| `ACAPI_Element_GetPropertyDefinitionsOfDefaultElem` | 1 | GetPropertiesOfToolDefaults |
| `ACAPI_AttributeList_AddProperty` | 1 | AddPropertyToAttributes |
| `ACAPI_Attribute_AddProperty` | 1 | AddPropertyToAttributes |
| `ACAPI_AttributeList_DeleteProperty` | 1 | RemovePropertyFromAttributes |
| `ACAPI_Attribute_DeleteProperty` | 1 | RemovePropertyFromAttributes |
| `ACAPI_Property_CreatePropertyGroup` | 1 | CreatePropertyGroups |
| `ACAPI_Property_DeletePropertyGroup` | 1 | DeletePropertyGroups |
| `ACAPI_Property_CreatePropertyDefinition` | 1 | CreatePropertyDefinitions |
| `ACAPI_Property_ChangePropertyDefinition` | 1 | UpdatePropertyDefinitions |
| `ACAPI_Property_ChangePropertyGroup` | 1 | UpdatePropertyGroups |
| `ACAPI_Property_Import` | 1 | ImportPropertiesXml |
| `ACAPI_ElementList_ModifyPropertyValue` | 1 | ModifyPropertyValueOfElements |
| `ACAPI_Property_ModifyPropertyValue` | 1 | ModifyPropertyValueOfElements |
| `ACAPI_Property_GetPropertyExprReferenceString` | 1 | GetPropertyExpressionReferences |
| `ACAPI_Property_IsValidValue` | 1 | CheckPropertyValues |
| `ACAPI_Element_IsPropertyDefinitionValueEditableDefault` | 1 | GetPropertyEditability |
| `ACAPI_Element_IsPropertyDefinitionVisible` | 1 | GetPropertyEditability |
| `ACAPI_Element_IsPropertyDefinitionAvailableDefault` | 1 | GetPropertyAvailabilityOfDefaults |
| `ACAPI_Element_IsPropertyDefinitionVisibleDefault` | 1 | GetPropertyAvailabilityOfDefaults |
| `ACAPI_ElementList_AddProperty` | 1 | MakePropertyAvailableForElements |
| `ACAPI_Property_AddProperty` | 1 | MakePropertyAvailableForElements |
| `ACAPI_ElementList_DeleteProperty` | 1 | MakePropertyUnavailableForElements |
| `ACAPI_Property_DeleteProperty` | 1 | MakePropertyUnavailableForElements |
| `ACAPI_Element_GetPropertyObjects` | 1 | GetPropertyObjectsOfElements |
| `ACAPI_Element_GetDescriptors` | 1 | GetDescriptorsOfElements |
| `ACAPI_ElementLink_SetLinkedPropertyObjects` | 1 | SetLinkedPropertyObjectsOfElements |
| `ACAPI_Element_SetLinkedPropertyObjects` | 1 | SetLinkedPropertyObjectsOfElements |
| `ACAPI_Rendering_ChangeRenderingSets` | 1 | PhotoRender |
| `ACAPI_Rendering_GetRenderingSets` | 1 | PhotoRender |
| `ACAPI_Rendering_PhotoRender` | 1 | PhotoRender |
| `ACAPI_Revision_GetRVMIssueDocumentRevisions` | 1 | GetRevisionIssues |
| `ACAPI_Revision_ChangeRVMIssue` | 1 | ModifyRevisionIssues |
| `ACAPI_Revision_GetRVMChangeCustomScheme` | 1 | GetRevisionChangeCustomScheme |
| `ACAPI_Revision_GetRVMDocumentRevisionChanges` | 1 | GetDocumentRevisions |
| `ACAPI_Revision_GetRVMDocumentRevisions` | 1 | GetDocumentRevisions |
| `ACAPI_Revision_GetRVMLayoutCurrentRevisionChanges` | 1 | GetCurrentRevisionChangesOfLayouts |
| `ACAPI_Revision_GetRVMChangesFromChangeIds` | 1 | GetRevisionChangesOfElements |
| `ACAPI_Revision_GetRVMElemChangeIds` | 1 | GetRevisionChangesOfElements |
| `ACAPI_Element_SolidLink_Remove` | 1 | RemoveSolidElementLinks |
| `ACAPI_Element_SolidOperation_Create` | 1 | CreateSolidOperations |
| `ACAPI_Element_SolidLink_GetTime` | 1 | GetSolidElementLinks |
| `ACAPI_Element_Trim_Elements` | 1 | TrimElements |
| `ACAPI_Element_Merge_Elements` | 1 | MergeElements |
| `ACAPI_Element_Merge_Remove` | 1 | UnmergeElements |
| `ACAPI_TeamworkControl_SendChanges` | 1 | TeamworkSend |
| `ACAPI_Teamwork_SendChanges` | 1 | TeamworkSend |
| `ACAPI_TeamworkControl_ReceiveChanges` | 1 | TeamworkReceive |
| `ACAPI_Teamwork_ReceiveChanges` | 1 | TeamworkReceive |
| `ACAPI_TeamworkControl_GetTeamworkProjectDetails` | 1 | GetTeamworkProjectInfo |
| `ACAPI_Teamwork_GetTeamworkProjectDetails` | 1 | GetTeamworkProjectInfo |
| `ACAPI_TeamworkControl_ReserveElements` | 1 | ReserveElements |
| `ACAPI_Teamwork_ReserveElements` | 1 | ReserveElements |
| `ACAPI_TeamworkControl_ReleaseElements` | 1 | ReleaseElements |
| `ACAPI_Teamwork_ReleaseElements` | 1 | ReleaseElements |
| `ACAPI_Teamwork_GrantElements` | 1 | GrantElements |
| `ACAPI_TeamworkControl_ReserveLockable` | 1 | ReserveLockableObjectSet |
| `ACAPI_Teamwork_ReserveLockable` | 1 | ReserveLockableObjectSet |
| `ACAPI_TeamworkControl_ReleaseLockable` | 1 | ReleaseLockableObjectSet |
| `ACAPI_Teamwork_ReleaseLockable` | 1 | ReleaseLockableObjectSet |
| `ACAPI_TeamworkControl_GetLockableStatus` | 1 | GetLockableObjectSetStatus |
| `ACAPI_Teamwork_GetLockableStatus` | 1 | GetLockableObjectSetStatus |
| `ACAPI_TeamworkControl_ReserveHotlinkCacheManagement` | 1 | ReserveHotlinkCacheManagement |
| `ACAPI_Teamwork_ReserveHotlinkCacheManagement` | 1 | ReserveHotlinkCacheManagement |
| `ACAPI_TeamworkControl_ReleaseHotlinkCacheManagement` | 1 | ReleaseHotlinkCacheManagement |
| `ACAPI_Teamwork_ReleaseHotlinkCacheManagement` | 1 | ReleaseHotlinkCacheManagement |
| `ACAPI_TeamworkControl_GetHotlinkCacheManagementOwner` | 1 | GetTeamworkStatus |
| `ACAPI_Teamwork_GetHotlinkCacheManagementOwner` | 1 | GetTeamworkStatus |
| `ACAPI_Teamwork_ProjectSharing` | 1 | GetTeamworkStatus |
| `ACAPI_Teamwork_GetTWOwner` | 1 | GetTeamworkOwnersOfDatabases |
| `ACAPI_Teamwork_UploadLibraries` | 1 | UploadLibrariesToBIMcloud |
| `ACAPI_Teamwork_RemoveLibraries` | 1 | RemoveLibrariesFromBIMcloud |
| `ACAPI_Teamwork_GetTWAccessRight` | 1 | GetTeamworkAccessRights |
| `ACAPI_TeamworkControl_HasCreateRight` | 1 | GetTeamworkRightsOfObjects |
| `ACAPI_TeamworkControl_HasDeleteModifyRight` | 1 | GetTeamworkRightsOfObjects |
| `ACAPI_Teamwork_HasCreateRight` | 1 | GetTeamworkRightsOfObjects |
| `ACAPI_Teamwork_HasDeleteModifyRight` | 1 | GetTeamworkRightsOfObjects |
| `ACAPI_Window_ChangeGridSettings` | 1 | SetGridSettings |
| `ACAPI_View_Change3DImageSets` | 1 | Set3DFilterAndCutSettings |
| `ACAPI_Navigator_DimStand_Search` | 1 | FindDimensionStandard |
| `ACAPI_GeoLocation_CanChangePlaceSets` | 1 | SetPlaceSettings |
| `ACAPI_GeoLocation_ChangePlaceSets` | 1 | SetPlaceSettings |
| `ACAPI_Element_UI2ElemPriority` | 1 | CreateBuildingMaterials |
