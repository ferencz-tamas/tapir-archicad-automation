# Tapir commands that reach the same Archicad API fields

Complete static analysis of `archicad-addon/Sources/*.cpp`. Made by `sandbox/api-field-overlap/analyze.js` and `report.js` (no Archicad needed: `node analyze.js && node report.js`). **Nothing is left out of the data**: the CSV files hold every command, every field, every command pair that shares a field and every Archicad API call; this page prints every row of each table.

Files: `commands.csv` (all 846 commands, their fields and API calls), `fields.csv` (all 3073 fields with their readers, writers and writer functions), `pairs_all.csv` (all 38416 command pairs that share at least one field, split by shared / separate code), `acapi_calls.csv` (every `ACAPI_*` call and who makes it), `overlap.json` (raw), `report.json`.

## Method

- Every one of the 846 registered commands: its `Execute` (creation commands also the hooks of their class and base class), followed through the add-on's own helper functions.
- In that code every member of an `API_*` struct that is accessed. **Write** = an assignment, or `ACAPI_ELEMENT_MASK_SET (mask, API_WallType, member)`; anything else is a **read**. `element.wall.x` and `const API_WallType& wall … wall.x` are both `API_WallType.x`.
- Two commands **overlap** on a field when both access it. The overlap is **shared code** when a function that touches the field is reached by both (one `ApplyWallDetails` behind `CreateWalls` and `ModifyWalls`: by design), and **separate code** when each has its own function that writes it (the case that can drift apart or be merged).
- A field touched by more than 30 commands, a `header` member, or a basic type such as coordinates or colours is labelled **plumbing** (guid, index, typeID …). It is not removed: the tables count it in the "all fields" columns, and the sections for settings list only the fields that are not plumbing, because a guid written by 100 commands says nothing about a duplicated setting. Section 8 lists the plumbing fields themselves.
- The three generic commands (`GetElementFields`, `SetElementFields`, `GetElementFieldDefinitions`) reach every field through the field table (`ElementFieldTable.cpp`). They are analysed like all others and shown apart in section 4.
- Limits: a text analysis. A field reached through an alias, a macro, a function name that exists twice, or the generic field table can be missed or over-counted. A getter that fills a struct only as the lookup key of an API call (`definition.guid = …`) counts as a write of that field, so identifier fields (`guid`, `index`, `typeID`) show getters among the writers; element settings (wall, slab, openings) are not affected. Commands with no `API_*` access are listed in section 7.

## Numbers

|  |  |
|---|---|
| Commands analysed | 846 |
| …with at least one field access | 577 |
| …that write a field | 472 |
| …with no `API_*` field access found | 269 |
| Fields seen (all) | 3073 |
| …of which plumbing | 141 |
| …written at all | 1620 |
| Settings (not plumbing) written by 2+ commands | 723 |
| Fields written by 2+ separate functions (all) | 395 |
| Command pairs sharing at least one field | 38416 |
| …writing a common field in separate code (all fields) | 29175 |
| …writing a common setting in separate code | 881 (different things: 829, one thing in different verbs: 52, with a generic command: 0) |
| Archicad API calls (`ACAPI_*`) used | 843 |

## 1. Different commands that write the same settings in separate code (829 pairs)

Not Get/Set/Create/Modify of one thing, not a generic command. All pairs, most shared settings first.

| Command A | Command B | Settings (separate code) | All fields (separate code) | Fields (shared code) | Fields (first 4; full list in pairs_all.csv) |
|---|---|---|---|---|---|
| SetGDLParametersOfElements | ChangeLibraryPartOfElements | 15 | 16 | 0 | `API_ChangeParamType.ind1`, `API_ChangeParamType.ind2`, `API_ChangeParamType.uStrValue`, `API_ChangeParamType.realValue` … +11 |
| SetDetailsOfElements | SplitElements | 14 | 18 | 4 | `API_WallType.begC`, `API_WallType.endC`, `API_LineType.begC`, `API_LineType.endC` … +10 |
| CreateWindows | CreateSkylights | 12 | 17 | 4 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +8 |
| CreateDoors | CreateSkylights | 12 | 17 | 4 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +8 |
| ModifyWindows | ModifySkylights | 11 | 12 | 3 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| ModifyDoors | ModifySkylights | 11 | 12 | 3 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| CreateWindows | ModifySkylights | 11 | 12 | 3 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| CreateDoors | ModifySkylights | 11 | 12 | 3 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| SetDetailsOfElements | ModifyHatches | 11 | 12 | 9 | `API_HatchType.contPen.penIndex`, `API_HatchType.contPen.colorOverridePenIndex`, `API_HatchType.fillPen.penIndex`, `API_HatchType.fillPen.colorOverridePenIndex` … +7 |
| ModifyWindows | CreateSkylights | 11 | 12 | 3 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| ModifyDoors | CreateSkylights | 11 | 12 | 3 | `API_OpeningBaseType.displayOption`, `API_OpeningBaseType.pen`, `API_OpeningBaseType.sectFillPen`, `API_OpeningBaseType.sectBGPen` … +7 |
| SetDetailsOfElements | CreateHatches | 10 | 14 | 9 | `API_HatchType.contPen.penIndex`, `API_HatchType.contPen.colorOverridePenIndex`, `API_HatchType.fillPen.penIndex`, `API_HatchType.fillPen.colorOverridePenIndex` … +6 |
| ModifyWindows | ApplyFavoritesToElements | 10 | 11 | 0 | `API_WindowType.lower`, `API_WindowType.openingBase.reflected`, `API_WindowType.openingBase.refSide`, `API_WindowType.openingBase.oSide` … +6 |
| ModifyDoors | ApplyFavoritesToElements | 10 | 11 | 0 | `API_WindowType.lower`, `API_WindowType.openingBase.reflected`, `API_WindowType.openingBase.refSide`, `API_WindowType.openingBase.oSide` … +6 |
| CreateDrawings | SetDetailsOfElements | 10 | 13 | 0 | `API_DrawingType.anchorPoint`, `API_DrawingType.useOwnOrigoAsAnchor`, `API_DrawingType.pos`, `API_DrawingType.nameType` … +6 |
| CreateWindows | ApplyFavoritesToElements | 10 | 11 | 0 | `API_WindowType.lower`, `API_WindowType.openingBase.reflected`, `API_WindowType.openingBase.refSide`, `API_WindowType.openingBase.oSide` … +6 |
| CreateDoors | ApplyFavoritesToElements | 10 | 11 | 0 | `API_WindowType.lower`, `API_WindowType.openingBase.reflected`, `API_WindowType.openingBase.refSide`, `API_WindowType.openingBase.oSide` … +6 |
| ChangeDrawingLink | SetDetailsOfElements | 9 | 14 | 0 | `API_DrawingType.nameType`, `API_DrawingType.anchorPoint`, `API_DrawingType.pos`, `API_DrawingType.ratio` … +5 |
| SetGDLParametersOfElements | CreateWindows | 8 | 11 | 0 | `API_ChangeParamType.realValue`, `API_ParamOwnerType.libInd`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID` … +4 |
| SetGDLParametersOfElements | CreateDoors | 8 | 11 | 0 | `API_ChangeParamType.realValue`, `API_ParamOwnerType.libInd`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID` … +4 |
| CreateCameras | Set3DProjectionSettings | 7 | 7 | 0 | `API_PerspPars.pos`, `API_PerspPars.cameraZ`, `API_PerspPars.target`, `API_PerspPars.targetZ` … +3 |
| ModifyCameras | Set3DProjectionSettings | 7 | 7 | 0 | `API_PerspPars.pos`, `API_PerspPars.cameraZ`, `API_PerspPars.target`, `API_PerspPars.targetZ` … +3 |
| ChangeLibraryPartOfElements | CreateWindows | 7 | 8 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID`, `API_ParamOwnerType.guid` … +3 |
| ChangeLibraryPartOfElements | CreateDoors | 7 | 8 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID`, `API_ParamOwnerType.guid` … +3 |
| SetDetailsOfElements | ModifyTexts | 7 | 9 | 12 | `API_TextType.loc`, `API_TextType.nLine`, `API_TextType.useEolPos`, `API_TextType.charCode` … +3 |
| CreateLibraryParts | CreateLibraryPartFromElements | 6 | 8 | 0 | `API_LibPart.typeID`, `API_LibPart.isTemplate`, `API_LibPart.isPlaceable`, `API_LibPart.platformSign` … +2 |
| SetDetailsOfElements | ModifyLabels | 6 | 9 | 13 | `API_LabelType.u.text.nLine`, `API_LabelType.u.text.useEolPos`, `API_LabelType.u.text.charCode`, `API_LabelType.u.text.nonBreaking` … +2 |
| SetDetailsOfElements | CreateWalls | 6 | 11 | 4 | `API_WallType.begC`, `API_WallType.endC`, `API_WallType.height`, `API_WallType.offset` … +2 |
| SetDetailsOfElements | ModifyWalls | 6 | 9 | 3 | `API_WallType.begC`, `API_WallType.endC`, `API_WallType.height`, `API_WallType.offset` … +2 |
| ModifyPropertyValueOfElements | CheckPropertyValues | 5 | 5 | 0 | `API_PropertyDefinition.guid`, `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` … +1 |
| SetPropertyValueOfAttributes | ModifyPropertyValueOfElements | 5 | 5 | 0 | `API_PropertyDefinition.guid`, `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` … +1 |
| SetPropertyValueOfAttributes | CheckPropertyValues | 5 | 5 | 0 | `API_PropertyDefinition.guid`, `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` … +1 |
| ModifySlabs | ModifyRoofs | 5 | 6 | 16 | `API_ElementMemo.vertexIDs`, `API_ElementMemo.edgeIDs`, `API_ElementMemo.edgeTrims`, `API_ElementMemo.sideMaterials` … +1 |
| SetDetailsOfElements | CreatePolylines | 5 | 11 | 63 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.ltypeInd` … +1 |
| SplitElements | ModifyPolylines | 5 | 6 | 4 | `API_LineType.startArrowData.arrowVisibility`, `API_LineType.endArrowData.arrowVisibility`, `API_LineType.arrowData.begArrow`, `API_LineType.arrowData.endArrow` … +1 |
| SetElementUserData | SetUserDataOfGroups | 4 | 4 | 0 | `API_UserData.dataVersion`, `API_UserData.platformSign`, `API_UserData.flags`, `API_UserData.dataHdl` |
| InsertStory | ModifyStory | 4 | 4 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index`, `API_StoryCmdType.height`, `API_StoryCmdType.dispOnSections` |
| CreateColumns | CreateBeams | 4 | 4 | 25 | `API_AssemblySegmentData.circleBased`, `API_AssemblySegmentData.modelElemStructureType`, `API_AssemblySegmentData.profileAttr`, `API_AssemblySegmentData.buildingMaterial` |
| CreateHotlinkInstances | MergeFile | 4 | 8 | 0 | `API_HotlinkNode.guid`, `API_HotlinkType.type`, `API_HotlinkType.hotlinkNodeGuid`, `API_HotlinkType.transformation` |
| ModifySections | CreateElevations | 4 | 6 | 1 | `API_CutPlaneType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlIdStr`, `API_ElevationType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr` |
| ModifyCurtainWallPanels | ModifyCurtainWallClasses | 4 | 5 | 0 | `API_CWPanelType.outerSurfaceMaterial`, `API_CWPanelType.innerSurfaceMaterial`, `API_CWPanelType.cutSurfaceMaterial`, `API_CWPanelType.thickness` |
| ModifyBeams | ApplyFavoritesToElements | 4 | 6 | 0 | `API_AssemblySegmentData.nominalWidth`, `API_AssemblySegmentData.nominalHeight`, `API_AssemblySegmentData.endWidth`, `API_AssemblySegmentData.endHeight` |
| GetGDLParametersOfElements | ChangeLibraryPartOfElements | 4 | 5 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.guid`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID` |
| ModifyCurtainWallFrames | ModifyCurtainWallClasses | 4 | 5 | 0 | `API_CWFrameType.a1`, `API_CWFrameType.a2`, `API_CWFrameType.b1`, `API_CWFrameType.b2` |
| ModifyBeams | CreateColumns | 4 | 4 | 7 | `API_AssemblySegmentData.circleBased`, `API_AssemblySegmentData.modelElemStructureType`, `API_AssemblySegmentData.profileAttr`, `API_AssemblySegmentData.buildingMaterial` |
| SplitElements | ModifyWalls | 4 | 7 | 4 | `API_WallType.thickness`, `API_WallType.thickness1`, `API_WallType.begC`, `API_WallType.endC` |
| ApplyFavoritesToElements | CreateBeams | 4 | 6 | 0 | `API_AssemblySegmentData.nominalWidth`, `API_AssemblySegmentData.endWidth`, `API_AssemblySegmentData.nominalHeight`, `API_AssemblySegmentData.endHeight` |
| ModifySections | RenameNavigatorItem | 4 | 5 | 0 | `API_CutPlaneType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlIdStr`, `API_ElevationType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr` |
| GetGDLParametersOfElements | CreateWindows | 4 | 5 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.guid`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID` |
| GetGDLParametersOfElements | CreateDoors | 4 | 5 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.guid`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID` |
| SplitElements | CreateWalls | 4 | 8 | 2 | `API_WallType.thickness`, `API_WallType.thickness1`, `API_WallType.begC`, `API_WallType.endC` |
| SplitElements | CreatePolylines | 4 | 6 | 4 | `API_LineType.startArrowData.arrowVisibility`, `API_LineType.endArrowData.arrowVisibility`, `API_LineType.arrowData.begArrow`, `API_LineType.arrowData.endArrow` |
| SetDetailsOfElements | CreateLineElements | 4 | 7 | 8 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.determination` |
| SetDetailsOfElements | CreateArcs | 4 | 7 | 8 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.determination` |
| SetDetailsOfElements | CreateSplines | 4 | 7 | 8 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.determination` |
| CreateElevations | RenameNavigatorItem | 4 | 5 | 0 | `API_ElevationType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr`, `API_CutPlaneType.segment.cutPlIdStr` |
| CreateSections | RenameNavigatorItem | 4 | 5 | 0 | `API_ElevationType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr`, `API_CutPlaneType.segment.cutPlIdStr` |
| SetDetailsOfElements | CreateCircles | 4 | 7 | 4 | `API_LineType.determination`, `API_ArcType.determination`, `API_SplineType.determination`, `API_PolyLineType.determination` |
| SetGDLParametersOfElements | ApplyFavoritesToElements | 4 | 5 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ChangeLibraryPartOfElements | ApplyFavoritesToElements | 4 | 5 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height`, `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ApplyFavoritesToElements | CreateWalls | 4 | 6 | 0 | `API_WallType.height`, `API_WallType.referenceLineLocation`, `API_WallType.topOffset`, `API_WallType.relativeTopStory` |
| ModifyWalls | ApplyFavoritesToElements | 4 | 5 | 0 | `API_WallType.referenceLineLocation`, `API_WallType.height`, `API_WallType.relativeTopStory`, `API_WallType.topOffset` |
| SetStories | ModifyStory | 3 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index`, `API_StoryCmdType.elevation` |
| GetAllProperties | CheckPropertyValues | 3 | 3 | 0 | `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` |
| CheckPropertyValues | SearchProperties | 3 | 3 | 0 | `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` |
| GetAllProperties | ModifyPropertyValueOfElements | 3 | 3 | 0 | `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` |
| ModifyPropertyValueOfElements | SearchProperties | 3 | 3 | 0 | `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` |
| CreateHotlinkNodes | MergeFile | 3 | 3 | 2 | `API_HotlinkNode.type`, `API_HotlinkNode.storyRangeType`, `API_HotlinkNode.refFloorInd` |
| GetAllProperties | SetPropertyValueOfAttributes | 3 | 3 | 0 | `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` |
| SetPropertyValueOfAttributes | SearchProperties | 3 | 3 | 0 | `API_Property.definition`, `API_Property.isDefault`, `API_Property.status` |
| SetGDLParametersOfElements | CreateGridElements | 3 | 5 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio`, `API_AddParType.value.real` |
| ModifyColumns | ApplyFavoritesToElements | 3 | 5 | 0 | `API_ColumnType.height`, `API_ColumnType.relativeTopStory`, `API_ColumnType.topOffset` |
| ChangeWindow | ModifyStory | 3 | 3 | 0 | `API_WindowInfo.typeID`, `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetBuildingMaterials | DuplicateAttributes | 3 | 6 | 0 | `API_Attribute.buildingMaterial.id`, `API_Attribute.buildingMaterial.manufacturer`, `API_Attribute.buildingMaterial.description` |
| ModifyStory | IFCFileOperation | 3 | 3 | 0 | `API_WindowInfo.typeID`, `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeWindow | IFCFileOperation | 3 | 3 | 0 | `API_WindowInfo.typeID`, `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SplitElements | RecreateZones | 3 | 6 | 0 | `API_ElementMemo.coords`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| SaveProject | IFCFileOperation | 3 | 3 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file`, `API_WindowInfo.typeID` |
| RecreateZones | ModifySlabs | 3 | 4 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| RecreateZones | ModifyRoofs | 3 | 4 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends`, `API_ElementMemo.parcs` |
| GetDrawingPrimitivesOfElements | GetDetailsOfElements | 3 | 5 | 0 | `API_ShapePrimsParams.dontClip`, `API_ShapePrimsParams.allStories`, `API_ShapePrimsParams.polygon` |
| GetGraphicalOverrideRules | MoveGraphicOverrideRules | 2 | 2 | 0 | `API_OverrideRuleGroup.guid`, `API_OverrideRule.guid` |
| PublishPublisherSet | GetPublisherSets | 2 | 2 | 0 | `API_NavigatorSet.mapId`, `API_NavigatorSet.wantsExtraInfo` |
| CreateRailingsFromPolyline | CreateZones | 2 | 2 | 23 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateZones | CreateRailings | 2 | 2 | 21 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateLayout | SetLayoutSettings | 2 | 3 | 3 | `API_LayoutInfo.showMasterBelow`, `API_LayoutInfo.customData` |
| SetStories | InsertStory | 2 | 2 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetPropertyValuesOfElementDefaults | ModifyPropertyValueOfElements | 2 | 2 | 0 | `API_PropertyDefinition.guid`, `API_Property.definition` |
| RegularizePolygons | RegularizePolylines | 2 | 2 | 2 | `API_RegularizedPoly.needVertexAncestry`, `API_RegularizedPoly.needEdgeAncestry` |
| InsertStory | DeleteStory | 2 | 2 | 5 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetModelViewOptionDetails | GetViewOptions | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| CaptureElementState | GetElementChangesSince | 2 | 2 | 0 | `API_ElemDifferenceGeneratorState.stateType`, `API_ElemDifferenceGeneratorState.fileLocation` |
| SetUserDataOfGroups | CreateElementSets | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| RenameGraphicOverrideRuleGroups | MoveGraphicOverrideRules | 2 | 2 | 0 | `API_OverrideRuleGroup.guid`, `API_OverrideRuleGroup.name` |
| GetPropertyValuesOfElementDefaults | CheckPropertyValues | 2 | 2 | 0 | `API_PropertyDefinition.guid`, `API_Property.definition` |
| CreateInteriorElevations | CreateZones | 2 | 5 | 6 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateObjects | CreateWalls | 2 | 2 | 22 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateLamps | CreateWalls | 2 | 2 | 22 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetStories | DeleteStory | 2 | 2 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateInteriorElevations | CreateRailings | 2 | 5 | 6 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetLineFromUser | GetArcFromUser | 2 | 2 | 0 | `API_GetLineType.startCoord`, `API_GetLineType.changeFilter` |
| CreateRailingsFromPolyline | CreateInteriorElevations | 2 | 5 | 6 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetElementUserData | CreateElementSets | 2 | 2 | 0 | `API_UserData.platformSign`, `API_UserData.dataHdl` |
| SetPropertyValueOfAttributes | GetPropertyValuesOfElementDefaults | 2 | 2 | 0 | `API_PropertyDefinition.guid`, `API_Property.definition` |
| CreateGraphicalOverrideRule | GetGraphicalOverrideRules | 2 | 2 | 0 | `API_OverrideRule.guid`, `API_OverrideRuleGroup.guid` |
| ChangeWindow | DeleteStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetGraphicalOverrideRules | GetGraphicOverrideRules | 2 | 2 | 0 | `API_OverrideRuleGroup.guid`, `API_OverrideRule.guid` |
| ImportAttributesFromProject | CreateComposites | 2 | 6 | 0 | `API_CWallComponent.buildingMaterial`, `API_CWallLineComponent.ltypeInd` |
| GetAttributesByType | PickAttributeFolder | 2 | 2 | 0 | `API_AttributeFolder.typeID`, `API_AttributeFolder.guid` |
| SetDetailsOfElements | ModifyPolylines | 2 | 4 | 64 | `API_PolyLineType.poly`, `API_PolyLineType.ltypeInd` |
| CreateObjects | CreateStairs | 2 | 3 | 21 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateLamps | CreateStairs | 2 | 3 | 21 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeWindow | SetStories | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateGraphicalOverrideRule | GetGraphicOverrideRules | 2 | 2 | 0 | `API_OverrideRule.guid`, `API_OverrideRuleGroup.guid` |
| CreateWalls | CreateStairs | 2 | 4 | 26 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateGraphicalOverrideRule | ModifyGraphicOverrideRules | 2 | 2 | 3 | `API_OverrideRule.guid`, `API_OverrideRuleGroup.guid` |
| GetModelViewOptions | FindModelViewOption | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ChangeLibraryPartOfElements | CreateGridElements | 2 | 2 | 0 | `API_ObjectType.xRatio`, `API_ObjectType.yRatio` |
| ChangeWindow | InsertStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateRailings | DeleteStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyObjects | ModifyLabels | 2 | 3 | 6 | `API_ObjectType.visibility.showRelAbove`, `API_ObjectType.visibility.showRelBelow` |
| ModifyLamps | ModifyLabels | 2 | 3 | 6 | `API_ObjectType.visibility.showRelAbove`, `API_ObjectType.visibility.showRelBelow` |
| RecreateRailings | InsertStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateZones | CreateChangeMarkers | 2 | 6 | 0 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| RecreateRailings | CreateZones | 2 | 9 | 1 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SaveProject | SaveCurrentWindowAsImage | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| SetStories | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| DeleteStory | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRailingsFromPolyline | RecreateRailings | 2 | 8 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateRailings | SetStories | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateRailings | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ShowNotificationBubble | ScreenToModel | 2 | 2 | 0 | `API_Point.h`, `API_Point.v` |
| SaveProject | SaveProjectAsArchive | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| SetMarkerLibraryPartOfElements | CreateInteriorElevations | 2 | 6 | 0 | `API_SubElement.memo.params`, `API_SubElement.subElem.object` |
| InsertStory | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateDrawings | CreateChangeMarkers | 2 | 5 | 4 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| CreateGraphicalOverrideRule | GetGraphicOverrideRulesByName | 2 | 2 | 0 | `API_OverrideRule.name`, `API_OverrideRuleGroup.guid` |
| SplitElements | CreateChangeMarkers | 2 | 5 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ChangeWindow | RecreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateRailings | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateViewsInViewMap | RenameNavigatorItem | 2 | 2 | 1 | `API_NavigatorItem.customName`, `API_NavigatorItem.customUiId` |
| ModifyObjects | ModifyCurtainWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyCurtainWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | CreateChangeMarkers | 2 | 5 | 4 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ChangeDrawingLink | CreateZones | 2 | 5 | 4 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | CreateInteriorElevations | 2 | 5 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| RecreateRailings | CreateInteriorElevations | 2 | 6 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyObjects | CreateLabels | 2 | 3 | 3 | `API_ObjectType.visibility.showRelAbove`, `API_ObjectType.visibility.showRelBelow` |
| ModifyLamps | CreateLabels | 2 | 3 | 3 | `API_ObjectType.visibility.showRelAbove`, `API_ObjectType.visibility.showRelBelow` |
| ChangeLibraryPartOfElements | SetZoneStampOfDefaults | 2 | 2 | 2 | `API_ZoneType.libInd`, `API_ElementMemo.params` |
| ModifyObjects | ModifyColumns | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyColumns | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| GetGraphicalOverrideRules | ModifyGraphicOverrideRules | 2 | 2 | 0 | `API_OverrideRuleGroup.guid`, `API_OverrideRule.guid` |
| ModifyObjects | ModifyBeams | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyBeams | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | RecreateZones | 2 | 5 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| CreateGraphicalOverrideRule | RenameGraphicOverrideRuleGroups | 2 | 2 | 0 | `API_OverrideRuleGroup.name`, `API_OverrideRuleGroup.guid` |
| ModifyObjects | ModifyWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeDrawingLink | CreateRailingsFromPolyline | 2 | 7 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | RecreateRailings | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | SplitElements | 2 | 7 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| DeleteStory | CreateRailings | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| InsertStory | CreateRailings | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetMissingAttributes | GetModelViewOptionDetails | 2 | 2 | 1 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| DeleteStory | CreateZones | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| InsertStory | CreateZones | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyDetailMarkers | RenameNavigatorItem | 2 | 5 | 0 | `API_DetailType.detailName`, `API_DetailType.detailIdStr` |
| ChangeWindow | CreateZones | 2 | 3 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRailingsFromPolyline | DeleteStory | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRailingsFromPolyline | InsertStory | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifySlabs | CreateChangeMarkers | 2 | 5 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ChangeDrawingLink | CreateRailings | 2 | 5 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateInteriorElevations | InsertStory | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateInteriorElevations | DeleteStory | 2 | 5 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateDrawings | RecreateZones | 2 | 5 | 0 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| CreateWindows | RecreateDoors | 2 | 4 | 4 | `API_WindowType.owner`, `API_WindowType.objLoc` |
| CreateDoors | RecreateWindows | 2 | 4 | 4 | `API_WindowType.owner`, `API_WindowType.objLoc` |
| ModifyBeams | CreateObjects | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | CreateLamps | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyObjects | CreateWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | CreateWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| FindModelViewOption | GetModelViewOptionDetails | 2 | 2 | 1 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ChangeWindow | ChangeDrawingLink | 2 | 2 | 1 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SaveProjectAsArchive | SaveCurrentWindowAsImage | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| ChangeWindow | CreateRailings | 2 | 3 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyColumns | CreateObjects | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyColumns | CreateLamps | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateDrawings | SplitElements | 2 | 5 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ModifyCurtainWalls | CreateObjects | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyCurtainWalls | CreateLamps | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetStories | CreateRailings | 2 | 4 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetModelViewOptions | GetViewOptions | 2 | 5 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ChangeWindow | CreateRailingsFromPolyline | 2 | 3 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | ModifySlabs | 2 | 5 | 4 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ModifyRoofs | CreateChangeMarkers | 2 | 5 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| SetStories | CreateZones | 2 | 4 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyWalls | CreateObjects | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyWalls | CreateLamps | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetDetailsOfElements | CreateTexts | 2 | 5 | 13 | `API_TextType.nonBreaking`, `API_TextType.width` |
| CreateRailingsFromPolyline | SetStories | 2 | 4 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetMissingAttributes | FindModelViewOption | 2 | 2 | 1 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| GetMissingAttributes | GetViewOptions | 2 | 5 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| SaveCurrentWindowAsImage | IFCFileOperation | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| ChangeDrawingLink | ModifyRoofs | 2 | 5 | 4 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| CreateInteriorElevations | SetStories | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetGDLParametersOfElements | ModifySkylights | 2 | 3 | 2 | `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| GetMissingAttributes | GetModelViewOptions | 2 | 5 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ChangeDrawingLink | InsertStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetGDLParametersOfElements | ModifyWindows | 2 | 3 | 2 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| SetGDLParametersOfElements | ModifyDoors | 2 | 3 | 2 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| SetDetailsOfElements | ModifySlabs | 2 | 4 | 6 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| CreateDrawings | ModifySlabs | 2 | 5 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ChangeDrawingLink | DeleteStory | 2 | 3 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyStory | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SaveProjectAsArchive | IFCFileOperation | 2 | 2 | 0 | `API_FileSavePars.fileTypeID`, `API_FileSavePars.file` |
| SplitElements | ModifyBeams | 2 | 3 | 2 | `API_BeamType.begC`, `API_BeamType.endC` |
| ModifyObjects | CreateStairs | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | CreateStairs | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetDetailsOfElements | ModifyRoofs | 2 | 3 | 6 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ModifyWalls | CreateStairs | 2 | 5 | 7 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyBeams | CreateStairs | 2 | 2 | 8 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyWalls | 2 | 3 | 7 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateGraphicOverrideRules | RenameGraphicOverrideRuleGroups | 2 | 2 | 0 | `API_OverrideRuleGroup.name`, `API_OverrideRuleGroup.guid` |
| ModifyStairs | ModifyBeams | 2 | 2 | 8 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| IFCFileOperation | CreateZones | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyStory | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | SetStories | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| SetGDLParametersOfElements | CreateSkylights | 2 | 5 | 0 | `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ModifyColumns | CreateStairs | 2 | 3 | 7 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRailings | CreateObjects | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyRailings | CreateLamps | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateInteriorElevations | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateDrawings | ModifyRoofs | 2 | 5 | 2 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ChangeLibraryPartOfElements | CreateSkylights | 2 | 3 | 0 | `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ModifyObjects | ModifyStairs | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyStairs | 2 | 4 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyColumns | 2 | 3 | 7 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| IFCFileOperation | CreateRailings | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRailingsFromPolyline | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ChangeDrawingLink | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyObjects | ModifyRailings | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyLamps | ModifyRailings | 2 | 3 | 2 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | CreateObjects | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | CreateLamps | 2 | 6 | 0 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| CreateInteriorElevations | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateRailingsFromPolyline | IFCFileOperation | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| ModifyCurtainWalls | CreateStairs | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | CreateWalls | 2 | 3 | 7 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ModifyStairs | ModifyCurtainWalls | 2 | 3 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| SetDetailsOfElements | RecreateZones | 2 | 6 | 1 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| ChangeWindow | CreateInteriorElevations | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| GetModelViewOptions | GetModelViewOptionDetails | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| FindModelViewOption | GetViewOptions | 2 | 2 | 0 | `API_ModelViewOptionsType.head.index`, `API_ModelViewOptionsType.head.uniStringNamePtr` |
| ChangeLibraryPartOfElements | ModifySkylights | 2 | 3 | 0 | `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ModifySkylights | ApplyFavoritesToElements | 2 | 3 | 0 | `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| ModifyRailings | CreateStairs | 2 | 5 | 1 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ChangeLibraryPartOfElements | ModifyWindows | 2 | 3 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| ChangeLibraryPartOfElements | ModifyDoors | 2 | 3 | 0 | `API_WindowType.openingBase.width`, `API_WindowType.openingBase.height` |
| ModifyStairs | ModifyRailings | 2 | 2 | 3 | `API_StoryVisibility.showRelAbove`, `API_StoryVisibility.showRelBelow` |
| ApplyFavoritesToElements | CreateSkylights | 2 | 4 | 0 | `API_SkylightType.openingBase.width`, `API_SkylightType.openingBase.height` |
| SetDetailsOfElements | CreateChangeMarkers | 2 | 5 | 0 | `API_ElementMemo.coords`, `API_ElementMemo.pends` |
| SetDetailsOfElements | RenameNavigatorItem | 2 | 3 | 0 | `API_DrawingType.nameType`, `API_DrawingType.name` |
| CreateLayoutSubset | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetGraphicOverrideCombinations | GetActiveGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| GetGraphicOverrideCombinations | SetActiveGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| ModifyGraphicOverrideCombinations | GetActiveGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| ModifyGraphicOverrideCombinations | SetActiveGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| GetGraphicOverrideRuleGroups | SetGraphicOverrideRuleOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRuleGroups | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| SetGraphicOverrideRuleOrder | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| SetGraphicOverrideRuleOrder | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| RenameGraphicOverrideRuleGroups | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| DeleteGraphicOverrideRuleGroups | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| CloneProjectMapItemToViewMap | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetPropertyValuesOfElementDefaults | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValuesOfElementDefaults | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValuesOfElementDefaults | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValuesOfElementDefaults | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeletePropertyDefinitions | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeletePropertyDefinitions | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeletePropertyDefinitions | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyExpressionReferences | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyExpressionReferences | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyEditability | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateLayout | GetLayoutSettings | 1 | 3 | 1 | `API_LayoutInfo.customData` |
| GetGraphicOverrideRules | GetGraphicOverrideRulesByName | 1 | 1 | 8 | `API_OverrideRuleGroup.guid` |
| GetModelSummary | GetElementTable | 1 | 4 | 2 | `API_PropertyDefinition.guid` |
| GetHotlinks | CreateHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| CreateAssociativeDimensions | CreateWallThicknessDimensions | 1 | 1 | 27 | `API_DimElem.base.base` |
| CreateLayoutSubset | GetDatabaseIdFromNavigatorItemId | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | MoveNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateAssociativeDimensionsOnSection | CreateWallThicknessDimensions | 1 | 1 | 27 | `API_DimElem.base.base` |
| GetDatabaseIdFromNavigatorItemId | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetDatabaseIdFromNavigatorItemId | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CloneProjectMapItemToViewMap | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| MoveNavigatorItem | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetNavigatorItemTree | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPropertiesOfToolDefaults | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_Property.definition` |
| GetAttributesByType | MoveAttributesAndFolders | 1 | 4 | 0 | `API_AttributeFolder.guid` |
| GetPropertyValuesOfAttributes | SetPropertyValueOfAttributes | 1 | 1 | 3 | `API_PropertyDefinition.guid` |
| GetUnusedAttributes | GetMissingAttributes | 1 | 3 | 8 | `API_OverrideRule.guid` |
| DeleteAndReplaceAttributes | GetMissingAttributes | 1 | 3 | 8 | `API_OverrideRule.guid` |
| ReindexAttributes | GetMissingAttributes | 1 | 3 | 8 | `API_OverrideRule.guid` |
| CreateInteriorElevations | CreateDetailMarkers | 1 | 2 | 8 | `API_SubElement.subElem.object` |
| CreateInteriorElevations | CreateWorksheetMarkers | 1 | 2 | 8 | `API_SubElement.subElem.object` |
| DeleteClassificationItems | GetClassificationItemParents | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| GetHotlinkDesignOptionTables | GetHotlinkDesignOptionTableDetails | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinkDesignOptionTableDetails | BreakHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinkDesignOptionTableDetails | DeleteHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ShowIFCExportSettings | CreateLayoutSubset | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ShowIFCExportSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ShowIFCExportSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | ReorderNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateElevations | CreateInteriorElevations | 1 | 2 | 8 | `API_ElementMemo.sectionSegmentMainCoords` |
| CreateGraphicalOverrideCombination | GetGraphicOverrideCombinations | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| CreateGraphicalOverrideCombination | ModifyGraphicOverrideCombinations | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| CreateGraphicalOverrideCombination | GetActiveGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| CreateGraphicalOverrideCombination | SetActiveGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| DeleteGraphicOverrideRules | GetGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| DeleteGraphicOverrideRules | SetGraphicOverrideRuleOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| DeleteGraphicOverrideRules | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| DeleteGraphicOverrideRules | DeleteGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| DeleteGraphicOverrideRules | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRuleGroups | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| SetGraphicOverrideRuleGroupOrder | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetDatabaseIdFromNavigatorItemId | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CloneProjectMapItemToViewMap | ReorderNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| MoveNavigatorItem | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ReorderNavigatorItems | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetAutoTextName | SetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetAutoTextName | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetAutoTextName | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetAutoTextName | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetAutoTextName | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetAllProperties | GetPropertiesOfToolDefaults | 1 | 1 | 0 | `API_Property.definition` |
| GetPropertiesOfToolDefaults | SearchProperties | 1 | 1 | 0 | `API_Property.definition` |
| GetGraphicOverrideRulesByName | CreateGraphicOverrideRules | 1 | 1 | 8 | `API_OverrideRuleGroup.guid` |
| CreateSections | CreateInteriorElevations | 1 | 2 | 8 | `API_ElementMemo.sectionSegmentMainCoords` |
| RecreateWindows | RecreateSkylights | 1 | 9 | 5 | `API_ElementMemo.params` |
| RecreateDoors | RecreateSkylights | 1 | 9 | 5 | `API_ElementMemo.params` |
| RecreateZones | RecreateSkylights | 1 | 8 | 5 | `API_ElementMemo.params` |
| GetPointFromUser | GetElementFromUser | 1 | 1 | 0 | `API_GetPointType.enableQuickSelection` |
| GetGraphicOverrideRulesByName | ModifyGraphicOverrideRules | 1 | 1 | 8 | `API_OverrideRuleGroup.guid` |
| MoveAttributesAndFolders | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.guid` |
| CreateClassificationSystems | UpdateClassificationItems | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| ShowIFCExportSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetGraphicalOverrideRules | GetGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicalOverrideRules | SetGraphicOverrideRuleOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicalOverrideRules | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicalOverrideRules | DeleteGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicalOverrideRules | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ReorderNavigatorItems | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetHotlinks | BreakHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinks | DeleteHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetAllProperties | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_Property.definition` |
| GetPropertiesOfToolDefaults | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_Property.definition` |
| GetPropertyValuesOfElementDefaults | SearchProperties | 1 | 1 | 0 | `API_Property.definition` |
| ModifyObjects | ModifyMorphs | 1 | 2 | 3 | `API_LinkToSettings.homeStoryDifference` |
| ModifyLamps | ModifyMorphs | 1 | 2 | 3 | `API_LinkToSettings.homeStoryDifference` |
| GetPublisherSets | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetHotlinks | ChangeHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| RecreateWindows | RecreateZones | 1 | 8 | 5 | `API_ElementMemo.params` |
| RecreateDoors | RecreateZones | 1 | 8 | 5 | `API_ElementMemo.params` |
| CreateMorphs | CreateObjects | 1 | 3 | 13 | `API_LinkToSettings.homeStoryDifference` |
| CreateMorphs | CreateLamps | 1 | 3 | 13 | `API_LinkToSettings.homeStoryDifference` |
| SetPens | CreatePenTables | 1 | 1 | 3 | `API_Pen.index` |
| GetPropertyValueSummary | GetElementTable | 1 | 1 | 2 | `API_PropertyDefinition.guid` |
| CreateMorphs | CreateHatches | 1 | 3 | 13 | `API_HatchOrientation.type` |
| GetHotlinkDesignOptionTables | BreakHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinkDesignOptionTables | DeleteHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| CreateLayoutSubset | SetViewRotation | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateGraphicalOverrideCombination | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| SetViewRotation | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetViewRotation | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPropertyValuesOfAttributes | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertiesOfToolDefaults | CheckPropertyValues | 1 | 1 | 0 | `API_Property.definition` |
| DeletePropertyDefinitions | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfElementDefaults | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfElementDefaults | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfElementDefaults | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateMorphs | CreateSlabs | 1 | 2 | 13 | `API_HatchOrientation.type` |
| CreateLabels | CreateSkylights | 1 | 1 | 22 | `API_LibPart.typeID` |
| GetGraphicOverrideRulesByName | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ReindexLayers | DuplicateAttributes | 1 | 7 | 0 | `API_AttributeFolder.typeID` |
| GetAttributesByType | DuplicateAttributes | 1 | 5 | 0 | `API_AttributeFolder.typeID` |
| CreateLayoutSubset | GetView2DTransformations | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateWorksheetMarkers | ModifyDetailMarkers | 1 | 4 | 2 | `API_DetailType.constructionElementsOnly` |
| CreateGraphicalOverrideRule | MoveGraphicOverrideRules | 1 | 1 | 2 | `API_OverrideRule.guid` |
| GetGraphicalOverrideRules | CreateGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetGraphicalOverrideRules | GetGraphicOverrideRulesByName | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetLibraryPartSection | UpdateLibraryPartSections | 1 | 1 | 0 | `API_LibPartSection.subIdent` |
| GetView2DTransformations | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetView2DTransformations | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetViewRotation | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateHotlinkNodes | BreakHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ReindexLayers | ReindexAttributes | 1 | 9 | 4 | `API_AttributeFolder.typeID` |
| ModifySlabs | ModifyMorphs | 1 | 2 | 3 | `API_HatchOrientation.type` |
| SetMarkerLibraryPartOfElements | RecreateWindows | 1 | 5 | 0 | `API_SubElement.memo.params` |
| SetMarkerLibraryPartOfElements | RecreateDoors | 1 | 5 | 0 | `API_SubElement.memo.params` |
| CreateViewsInViewMap | CreateViewMapFolder | 1 | 1 | 0 | `API_NavigatorItem.customName` |
| GetHotlinks | MergeFile | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| SetPropertyValuesOfElements | CreatePropertyDefinitions | 1 | 1 | 0 | `API_Variant.type` |
| CreateLayoutSubset | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetMarkerParametersOfElements | CreateGridElements | 1 | 1 | 0 | `API_AddParType.value.real` |
| CreateGraphicOverrideRuleGroups | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.name` |
| GetPublisherSets | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetView2DTransformations | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetAutoTextName | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfAttributes | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValueOfAttributes | GetPropertiesOfToolDefaults | 1 | 1 | 0 | `API_Property.definition` |
| CreateLayout | RenameNavigatorItem | 1 | 3 | 1 | `API_LayoutInfo.customData` |
| GetLayoutSettings | RenameNavigatorItem | 1 | 2 | 1 | `API_LayoutInfo.customData` |
| SetLayoutSettings | RenameNavigatorItem | 1 | 3 | 1 | `API_LayoutInfo.customData` |
| ChangeHotlinkInstances | MergeFile | 1 | 2 | 0 | `API_HotlinkType.transformation` |
| ModifyRoofs | ModifyMorphs | 1 | 2 | 3 | `API_HatchOrientation.type` |
| ModifyShells | ModifyMorphs | 1 | 2 | 3 | `API_HatchOrientation.type` |
| CreateLayoutSubset | CreateViewsInViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | DeleteNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLibraryParts | InterpretGDLScript3D | 1 | 3 | 0 | `API_LibPartSection.sectType` |
| GetPublisherSets | GetDatabaseIdFromNavigatorItemId | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | MoveNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CloneProjectMapItemToViewMap | DeleteNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateViewsInViewMap | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| DeleteNavigatorItems | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPropertyValuesOfAttributes | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ModifyMorphs | CreateObjects | 1 | 2 | 3 | `API_LinkToSettings.homeStoryDifference` |
| ModifyMorphs | CreateLamps | 1 | 2 | 3 | `API_LinkToSettings.homeStoryDifference` |
| CreateGridElements | ModifyChangeMarkers | 1 | 3 | 0 | `API_ObjectType.pos` |
| SetGDLParametersOfElements | SetMarkerParametersOfElements | 1 | 1 | 1 | `API_GetParamsType.params` |
| CreateDetailMarkers | CreateChangeMarkers | 1 | 6 | 2 | `API_SubElement.subElem.object` |
| CreateWorksheetMarkers | CreateChangeMarkers | 1 | 6 | 2 | `API_SubElement.subElem.object` |
| ModifyHatches | ModifyMorphs | 1 | 2 | 3 | `API_HatchOrientation.type` |
| ModifyObjects | CreateMorphs | 1 | 2 | 3 | `API_LinkToSettings.homeStoryDifference` |
| ModifyLamps | CreateMorphs | 1 | 2 | 3 | `API_LinkToSettings.homeStoryDifference` |
| CreateClassificationSystems | GetClassificationItemParents | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| CreateClassificationItems | GetClassificationItemParents | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| UpdateClassificationItems | GetClassificationItemParents | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| GetHotlinkDesignOptionTableDetails | GetHotlinks | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ShowIFCExportSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetGraphicalOverrideRules | DeleteGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| PublishPublisherSet | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | ReorderNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateViewsInViewMap | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| DeleteNavigatorItems | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetPropertyValuesOfElementDefaults | GetPropertyValuesOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValuesOfElementDefaults | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfAttributes | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfAttributes | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfAttributes | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValuesOfAttributes | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeletePropertyDefinitions | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ModifyPropertyValueOfElements | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ModifyPropertyValueOfElements | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ModifyPropertyValueOfElements | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateInteriorElevations | CreateChangeMarkers | 1 | 6 | 2 | `API_SubElement.subElem.object` |
| SetPropertyValuesOfElements | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_Variant.type` |
| GetAttributesByType | ReindexLayers | 1 | 5 | 0 | `API_AttributeFolder.typeID` |
| GetGraphicalOverrideRules | CreateGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ChangeLayoutSubsetSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | GetDatabaseIdFromNavigatorItemId | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | MoveNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLibraryParts | CreateZoneCategories | 1 | 1 | 0 | `API_LibPart.typeID` |
| RecreateWindows | CreateInteriorElevations | 1 | 7 | 0 | `API_SubElement.memo.params` |
| RecreateDoors | CreateInteriorElevations | 1 | 7 | 0 | `API_SubElement.memo.params` |
| SetMarkerLibraryPartOfElements | CreateDetailMarkers | 1 | 4 | 0 | `API_SubElement.subElem.object` |
| SetMarkerLibraryPartOfElements | CreateWorksheetMarkers | 1 | 4 | 0 | `API_SubElement.subElem.object` |
| GetHotlinkDesignOptionTables | GetHotlinks | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinkDesignOptionTableDetails | UpdateHotlinks | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinkDesignOptionTableDetails | ChangeHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ShowIFCExportSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | GetLayoutSubsetSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | ReorderNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | SetViewRotation | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetAutoTextName | GetPropertyValuesOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetAutoTextName | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValuesOfElementDefaults | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeletePropertyDefinitions | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyExpressionReferences | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CheckPropertyValues | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CheckPropertyValues | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ModifyMorphs | CreateHatches | 1 | 2 | 3 | `API_HatchOrientation.type` |
| CreateMorphs | ModifySlabs | 1 | 2 | 3 | `API_HatchOrientation.type` |
| CreateLibraryPartFromElements | InterpretGDLScript3D | 1 | 3 | 0 | `API_LibPartSection.sectType` |
| DeleteAndReplaceAttributes | SetGDLParametersOfElements | 1 | 2 | 2 | `API_AddParType.value.real` |
| ModifyHatches | CreateMorphs | 1 | 2 | 3 | `API_HatchOrientation.type` |
| SetMarkerLibraryPartOfElements | CreateChangeMarkers | 1 | 4 | 0 | `API_SubElement.subElem.object` |
| SplitElements | ModifyHatches | 1 | 2 | 6 | `API_HatchType.poly` |
| DeleteAndReplaceAttributes | CreateObjects | 1 | 9 | 0 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | CreateLamps | 1 | 9 | 0 | `API_AddParType.value.real` |
| ChangeWindow | CreateLayoutSubset | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeWindow | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeWindow | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLayoutSubsetSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetGraphicOverrideRulesByName | GetGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRulesByName | SetGraphicOverrideRuleOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRulesByName | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRulesByName | DeleteGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRulesByName | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetPublisherSets | GetView2DTransformations | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ModifyMorphs | CreateSlabs | 1 | 1 | 3 | `API_HatchOrientation.type` |
| CreateMorphs | ModifyShells | 1 | 2 | 4 | `API_HatchOrientation.type` |
| CreateHotlinkInstances | UpdateHotlinks | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| CreateHotlinkInstances | ChangeHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| DeleteAndReplaceAttributes | CreateGridElements | 1 | 5 | 0 | `API_AddParType.value.real` |
| ReindexAttributes | SetGDLParametersOfElements | 1 | 4 | 0 | `API_AddParType.value.real` |
| ReindexAttributes | CreateObjects | 1 | 8 | 0 | `API_AddParType.value.real` |
| ReindexAttributes | CreateLamps | 1 | 8 | 0 | `API_AddParType.value.real` |
| ModifySlabs | ModifyCurtainWalls | 1 | 3 | 4 | `API_ElementMemo.coords` |
| ChangeWindow | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ReindexAttributes | DuplicateAttributes | 1 | 7 | 0 | `API_AttributeFolder.typeID` |
| DeleteClassificationItems | GetClassificationItemVisibility | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| GetHotlinkDesignOptionTables | UpdateHotlinks | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinkDesignOptionTables | ChangeHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetHotlinkDesignOptionTableDetails | CreateHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetPropertyValueSummary | SetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValueSummary | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValueSummary | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValueSummary | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValueSummary | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateMorphs | ModifyRoofs | 1 | 2 | 3 | `API_HatchOrientation.type` |
| CreateGraphicalOverrideRule | GetGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| CreateGraphicalOverrideRule | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| PublishPublisherSet | SetViewRotation | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetAutoTextName | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetUnusedAttributes | CreateObjects | 1 | 8 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | CreateLamps | 1 | 8 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | SetGDLParametersOfElements | 1 | 4 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | CreateGridElements | 1 | 4 | 0 | `API_AddParType.value.real` |
| GetUnusedAttributes | SetMarkerParametersOfElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| GetGraphicOverrideRules | GetGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRules | SetGraphicOverrideRuleOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRules | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRules | DeleteGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRules | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| PublishPublisherSet | GetView2DTransformations | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | CreateViewsInViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | DeleteNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPens | CreatePenTables | 1 | 1 | 0 | `API_Pen.index` |
| ReindexAttributes | CreateGridElements | 1 | 4 | 0 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | SetMarkerParametersOfElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| ReindexAttributes | SetMarkerParametersOfElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| DeleteAndReplaceAttributes | GetGraphicOverrideRules | 1 | 6 | 0 | `API_OverrideRule.guid` |
| GetMissingAttributes | CreateObjects | 1 | 8 | 0 | `API_AddParType.value.real` |
| GetMissingAttributes | CreateLamps | 1 | 8 | 0 | `API_AddParType.value.real` |
| GetClassificationItemParents | GetClassificationItemVisibility | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| GetHotlinkDesignOptionTables | CreateHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetPropertyValueSummary | GetAutoTextName | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| AddFilesToEmbeddedLibrary | CreateZoneCategories | 1 | 1 | 0 | `API_LibPart.typeID` |
| SetPropertyValuesOfElementDefaults | SetPropertyValueOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValueOfAttributes | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValueOfAttributes | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValueOfAttributes | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValueOfAttributes | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ReindexAttributes | GetGraphicOverrideRules | 1 | 6 | 0 | `API_OverrideRule.guid` |
| ModifyCurtainWalls | ModifyRoofs | 1 | 2 | 4 | `API_ElementMemo.coords` |
| SetGDLParametersOfElements | CreateObjects | 1 | 4 | 0 | `API_AddParType.value.real` |
| SetGDLParametersOfElements | CreateLamps | 1 | 4 | 0 | `API_AddParType.value.real` |
| CreateLibraryPartFromElements | CreateZoneCategories | 1 | 1 | 0 | `API_LibPart.typeID` |
| Get3DDocumentSettings | CreateLayoutSubset | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Get3DDocumentSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Get3DDocumentSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | CreateLayoutSubset | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateGraphicalOverrideCombination | GetGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| AddFilesToEmbeddedLibrary | CreateLibraryParts | 1 | 2 | 0 | `API_LibPart.typeID` |
| PublishPublisherSet | CreateViewsInViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| PublishPublisherSet | DeleteNavigatorItems | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeLibraryPartOfElements | RecreateWindows | 1 | 2 | 0 | `API_ElementMemo.params` |
| ChangeLibraryPartOfElements | RecreateDoors | 1 | 2 | 0 | `API_ElementMemo.params` |
| Get3DDocumentSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSubsetSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPropertyValueSummary | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeleteNavigatorItems | ChangeAddOnViewpoints | 1 | 1 | 0 | `API_NavigatorAddOnViewPointData.guid` |
| GetAutoTextName | SetPropertyValueOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateDrawings | RenameNavigatorItem | 1 | 2 | 1 | `API_DrawingType.nameType` |
| DeleteAndReplaceAttributes | ModifyGraphicOverrideRules | 1 | 6 | 0 | `API_OverrideRule.guid` |
| ChangeWindow | GetModelExtent | 1 | 2 | 0 | `API_WindowInfo.typeID` |
| ChangeWindow | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ReindexAttributes | ModifyGraphicOverrideRules | 1 | 6 | 0 | `API_OverrideRule.guid` |
| GetMissingAttributes | SetGDLParametersOfElements | 1 | 4 | 0 | `API_AddParType.value.real` |
| BreakHotlinkNodes | MergeFile | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| DeleteHotlinkNodes | MergeFile | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ModifyZones | SetZoneStampOfDefaults | 1 | 3 | 0 | `API_ZoneType.catInd` |
| CreateClassificationSystems | DeleteClassificationItems | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| CreateClassificationItems | GetClassificationItemVisibility | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| UpdateClassificationItems | GetClassificationItemVisibility | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| GetLayoutSubsetSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetElementTable | GetAutoTextName | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetMarkerParametersOfElements | CreateWindows | 1 | 2 | 0 | `API_GetParamsType.params` |
| SetMarkerParametersOfElements | CreateDoors | 1 | 2 | 0 | `API_GetParamsType.params` |
| SetMarkerParametersOfElements | CreateObjects | 1 | 2 | 0 | `API_AddParType.value.real` |
| SetMarkerParametersOfElements | CreateLamps | 1 | 2 | 0 | `API_AddParType.value.real` |
| GetMissingAttributes | CreateGridElements | 1 | 4 | 0 | `API_AddParType.value.real` |
| ChangeDrawingLink | RenameNavigatorItem | 1 | 2 | 1 | `API_DrawingType.nameType` |
| GetUnusedAttributes | GetGraphicOverrideRules | 1 | 5 | 0 | `API_OverrideRule.guid` |
| ChangeWindow | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetMissingAttributes | SetMarkerParametersOfElements | 1 | 2 | 0 | `API_AddParType.value.real` |
| GetAttributesByType | ReindexAttributes | 1 | 1 | 4 | `API_AttributeFolder.typeID` |
| CreateWindows | CreateLabels | 1 | 6 | 4 | `API_LibPart.typeID` |
| CreateDoors | CreateLabels | 1 | 6 | 4 | `API_LibPart.typeID` |
| CreateLayout | CreateLayoutSubset | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayout | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayout | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPropertyValueSummary | GetPropertyValuesOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValueSummary | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ScaleElements | ModifyBeams | 1 | 5 | 0 | `API_BeamType.level` |
| Get3DDocumentSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayout | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLayoutSubset | GetLayoutSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetAutoTextName | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SplitElements | ModifyCurtainWalls | 1 | 2 | 3 | `API_ElementMemo.coords` |
| GetUnusedAttributes | ModifyGraphicOverrideRules | 1 | 5 | 0 | `API_OverrideRule.guid` |
| CreateLayoutSubset | SetLayoutSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetLayoutSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetLayoutSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetLayoutSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPropertyValueSummary | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SplitElements | ModifyWindows | 1 | 2 | 2 | `API_WindowType.objLoc` |
| SplitElements | ModifyDoors | 1 | 2 | 2 | `API_WindowType.objLoc` |
| CreateViewMapFolder | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorItem.customName` |
| ModifyCurtainWalls | CreateChangeMarkers | 1 | 4 | 1 | `API_ElementMemo.coords` |
| Get3DDocumentSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| Set3DDocumentSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetLayoutSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetDetailsOfElements | ModifyMorphs | 1 | 3 | 2 | `API_HatchOrientation.type` |
| SetGDLParametersOfElements | RecreateSkylights | 1 | 2 | 0 | `API_ElementMemo.params` |
| SetDetailsOfElements | CreateMorphs | 1 | 6 | 1 | `API_HatchOrientation.type` |
| SplitElements | CreateWindows | 1 | 5 | 0 | `API_WindowType.objLoc` |
| SplitElements | CreateDoors | 1 | 5 | 0 | `API_WindowType.objLoc` |
| GetMissingAttributes | GetGraphicOverrideRules | 1 | 5 | 0 | `API_OverrideRule.guid` |
| GetModelExtent | SaveProject | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| ModifyLabels | ModifyDetailMarkers | 1 | 3 | 1 | `API_ObjectType.pen` |
| GetGraphicOverrideRulesByName | DeleteGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetAutoTextName | CreatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateLibraryPartFromElements | CreateLabels | 1 | 2 | 0 | `API_LibPart.typeID` |
| ChangeLibraryPartOfElements | RecreateSkylights | 1 | 2 | 0 | `API_ElementMemo.params` |
| CreateWindows | CreateZoneCategories | 1 | 4 | 0 | `API_LibPart.typeID` |
| CreateDoors | CreateZoneCategories | 1 | 4 | 0 | `API_LibPart.typeID` |
| ModifyCameraSets | Set3DProjectionSettings | 1 | 1 | 0 | `API_3DProjectionInfo.camGuid` |
| CreateGraphicOverrideRules | GetGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| CreateGraphicOverrideRules | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| CreateWindows | CreateLibraryParts | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateDoors | CreateLibraryParts | 1 | 1 | 0 | `API_LibPart.typeID` |
| ModifyDetailMarkers | CreateLabels | 1 | 7 | 0 | `API_ObjectType.pen` |
| SetGDLParametersOfElements | RecreateWindows | 1 | 2 | 0 | `API_ElementMemo.params` |
| SetGDLParametersOfElements | RecreateDoors | 1 | 2 | 0 | `API_ElementMemo.params` |
| SetGDLParametersOfElements | RecreateZones | 1 | 2 | 0 | `API_ElementMemo.params` |
| CreateLayout | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPropertyValueSummary | SetPropertyValueOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeleteElements | GetModelExtent | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| CreateGraphicalOverrideRule | DeleteGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| CreateGraphicalOverrideRule | CreateGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.name` |
| CreateGraphicalOverrideCombination | ModifyGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetHotlinks | CreateHotlinkInstances | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ChangeLibraryPartOfElements | RecreateZones | 1 | 2 | 0 | `API_ElementMemo.params` |
| GetLayoutSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetMissingAttributes | ModifyGraphicOverrideRules | 1 | 5 | 0 | `API_OverrideRule.guid` |
| RecreateZones | ModifyCurtainWalls | 1 | 3 | 0 | `API_ElementMemo.coords` |
| CreateLayout | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetLayoutSettings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetZoneStampOfDefaults | RecreateWindows | 1 | 1 | 0 | `API_ElementMemo.params` |
| SetZoneStampOfDefaults | RecreateDoors | 1 | 1 | 0 | `API_ElementMemo.params` |
| DeleteNavigatorItems | GetAddOnViewpoints | 1 | 1 | 0 | `API_NavigatorAddOnViewPointData.guid` |
| CreateHotlinkNodes | CreateHotlinkInstances | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| SetGDLParametersOfElements | SetZoneStampOfDefaults | 1 | 2 | 0 | `API_ElementMemo.params` |
| DeleteGhostRecords | SetGhostStorySettings | 1 | 1 | 0 | `API_GhostRecord.parentDatabase` |
| GetLayoutSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| AddFilesToEmbeddedLibrary | CreateLibraryPartFromElements | 1 | 2 | 0 | `API_LibPart.typeID` |
| ChangeDrawingLink | ModifyCurtainWalls | 1 | 4 | 1 | `API_ElementMemo.coords` |
| CreateClassificationSystems | GetClassificationItemVisibility | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| SetLayoutSettings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetDetailsOfElements | ModifyOpenings | 1 | 2 | 2 | `API_OpeningType.extrusionGeometryData.parameters.anchorAltitude` |
| ChangeWindow | DeleteElements | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| CreateLayoutSubset | SetViewSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetViewSettings | ReorderNavigatorItems | 1 | 2 | 0 | `API_NavigatorItem.guid` |
| SetViewSettings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SetViewSettings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| DuplicateAttributes | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| CreateLayoutSubset | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateLibraryPartFromElements | CreateSkylights | 1 | 2 | 0 | `API_LibPart.typeID` |
| SetViewSettings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CloneProjectMapItemToViewMap | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| RenameNavigatorItem | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | ModifyCurtainWalls | 1 | 4 | 1 | `API_ElementMemo.coords` |
| CreateZoneCategories | CreateSkylights | 1 | 4 | 0 | `API_LibPart.typeID` |
| RenameNavigatorItem | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| SplitElements | RecreateWindows | 1 | 3 | 0 | `API_WindowType.objLoc` |
| SplitElements | RecreateDoors | 1 | 3 | 0 | `API_WindowType.objLoc` |
| CreateCameraSets | Set3DProjectionSettings | 1 | 1 | 0 | `API_3DProjectionInfo.camGuid` |
| ChangeWindow | SaveProject | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| CreateWindows | CreateLibraryPartFromElements | 1 | 2 | 0 | `API_LibPart.typeID` |
| CreateDoors | CreateLibraryPartFromElements | 1 | 2 | 0 | `API_LibPart.typeID` |
| CreateZoneCategories | CreateLabels | 1 | 5 | 0 | `API_LibPart.typeID` |
| GetHotlinkDesignOptionTableDetails | MergeFile | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| CreateLayoutSubset | CreateDrawings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetModelSummary | SetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetModelSummary | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetModelSummary | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetModelSummary | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetModelSummary | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetViewSettings | DeleteNavigatorItems | 1 | 2 | 0 | `API_NavigatorItem.guid` |
| CreateDrawings | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetPublisherSets | SetViewSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetHotlinkDesignOptionTables | MergeFile | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| GetModelSummary | GetAutoTextName | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | SetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPublisherSets | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetElementTable | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| PublishPublisherSet | SetViewSettings | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| RecreateWindows | ApplyFavoritesToElements | 1 | 4 | 0 | `API_WindowType.openingBase.markGuid` |
| RecreateDoors | ApplyFavoritesToElements | 1 | 4 | 0 | `API_WindowType.openingBase.markGuid` |
| GetModelSummary | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| PublishPublisherSet | RenameNavigatorItem | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ModifyStory | SaveProject | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| SetDetailsOfElements | ModifyCurtainWalls | 1 | 3 | 3 | `API_ElementMemo.coords` |
| CreateLayoutSubset | ChangeDrawingLink | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | CloneProjectMapItemToViewMap | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| ChangeDrawingLink | GetSchedules | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetElementTable | CreatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ChangeDrawingLink | GetNavigatorItemTree | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| CreateDrawings | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetModelSummary | GetPropertyValuesOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetModelSummary | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetModelExtent | ModifyStory | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| SetPropertyValuesOfElementDefaults | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| UpdatePropertyDefinitions | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| UpdatePropertyDefinitions | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| UpdatePropertyDefinitions | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ModifyLabels | ChangeLibraryPartOfElements | 1 | 2 | 0 | `API_LabelType.u.symbol` |
| GetModelSummary | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | GetPropertyValuesOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetElementTable | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetHotlinkDesignOptionTableDetails | CreateHotlinkInstances | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ChangeDrawingLink | GetPublisherSets | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetElementTable | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| UpdatePropertyDefinitions | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetHotlinkDesignOptionTables | CreateHotlinkInstances | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| ChangeDrawingLink | PublishPublisherSet | 1 | 1 | 0 | `API_NavigatorSet.mapId` |
| GetModelSummary | SetPropertyValueOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateHotlinkInstances | BreakHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| CreateHotlinkInstances | DeleteHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| SetPropertyValuesOfElementDefaults | CreatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreatePropertyDefinitions | GetPropertyExpressionReferences | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreatePropertyDefinitions | GetPropertyEditability | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreatePropertyDefinitions | GetPropertyAvailabilityOfDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetUnusedAttributes | CreateGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetUnusedAttributes | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetElementTable | SetPropertyValueOfAttributes | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeleteElements | SaveProject | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| CreateGraphicOverrideRules | CreateGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.name` |
| ModifyGraphicOverrideRules | GetGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ModifyGraphicOverrideRules | SetGraphicOverrideRuleOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ModifyGraphicOverrideRules | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ModifyGraphicOverrideRules | DeleteGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ModifyGraphicOverrideRules | SetGraphicOverrideRuleGroupOrder | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetPropertyValuesOfAttributes | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| UpdatePropertyDefinitions | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetUnusedAttributes | GetGraphicalOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| ReindexLayers | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| GetModelExtent | IFCFileOperation | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| CreatePropertyDefinitions | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| UpdatePropertyDefinitions | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| GetPropertyValueSummary | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeleteAndReplaceAttributes | CreateGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideRule.guid` |
| DeleteAndReplaceAttributes | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| ReindexAttributes | CreateGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideRule.guid` |
| ReindexAttributes | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| DeleteAndReplaceAttributes | GetGraphicalOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetPropertyValuesOfAttributes | CreatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetPropertyValueOfAttributes | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreatePropertyDefinitions | ModifyPropertyValueOfElements | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| ReindexAttributes | GetGraphicalOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| CreatePropertyDefinitions | CheckPropertyValues | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateLibraryParts | CreateSkylights | 1 | 1 | 0 | `API_LibPart.typeID` |
| GetUnusedAttributes | CreateGraphicalOverrideRule | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetPropertyValueSummary | CreatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| RecreateWindows | ModifyDoors | 1 | 2 | 0 | `API_WindowType.objLoc` |
| RecreateDoors | ModifyWindows | 1 | 2 | 0 | `API_WindowType.objLoc` |
| SetPropertyValueOfAttributes | CreatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeleteAndReplaceAttributes | CreateGraphicalOverrideRule | 1 | 1 | 0 | `API_OverrideRule.guid` |
| ReindexAttributes | CreateGraphicalOverrideRule | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetMissingAttributes | CreateGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetMissingAttributes | MoveGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| GetMissingAttributes | GetGraphicalOverrideRules | 1 | 1 | 0 | `API_OverrideRule.guid` |
| DeleteElements | ModifyStory | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| SetCategoryValuesOfElements | CreateRailings | 1 | 1 | 0 | `API_ElemCategoryValue.category` |
| CreateLibraryParts | CreateLabels | 1 | 1 | 0 | `API_LibPart.typeID` |
| GetMissingAttributes | CreateGraphicalOverrideRule | 1 | 1 | 0 | `API_OverrideRule.guid` |
| SetCategoryValuesOfElements | CreateRailingsFromPolyline | 1 | 1 | 0 | `API_ElemCategoryValue.category` |
| GetModelSummary | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeleteElements | IFCFileOperation | 1 | 1 | 0 | `API_WindowInfo.typeID` |
| SetZoneStampOfDefaults | RecreateSkylights | 1 | 1 | 0 | `API_ElementMemo.params` |
| CreateWindows | AddFilesToEmbeddedLibrary | 1 | 1 | 0 | `API_LibPart.typeID` |
| CreateDoors | AddFilesToEmbeddedLibrary | 1 | 1 | 0 | `API_LibPart.typeID` |
| ApplyFavoritesToElements | CreateStairs | 1 | 3 | 0 | `API_StairType.flightWidth` |
| GetModelSummary | CreatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| SetZoneStampOfDefaults | RecreateZones | 1 | 1 | 0 | `API_ElementMemo.params` |
| ModifyStairs | ApplyFavoritesToElements | 1 | 2 | 0 | `API_StairType.flightWidth` |
| SetDetailsOfElements | ApplyFavoritesToElements | 1 | 5 | 0 | `API_WallType.height` |
| AddFilesToEmbeddedLibrary | CreateSkylights | 1 | 1 | 0 | `API_LibPart.typeID` |
| ReindexAttributes | PickAttributeFolder | 1 | 1 | 0 | `API_AttributeFolder.typeID` |
| SetDetailsOfElements | SetZoneStampOfDefaults | 1 | 3 | 0 | `API_ZoneType.catInd` |
| AddFilesToEmbeddedLibrary | CreateLabels | 1 | 1 | 0 | `API_LibPart.typeID` |

## 2. Create / Modify / Set… of one thing with separate code (52 pairs)

The same thing written by two functions that have nothing in common: no shared `Apply…` function. All pairs.

| Command A | Command B | Settings (separate code) | All fields (separate code) | Fields (shared code) | Fields (first 4; full list in pairs_all.csv) |
|---|---|---|---|---|---|
| ModifyPictures | CreatePictures | 10 | 10 | 6 | `API_PictureType.destBox.xMin`, `API_PictureType.destBox.yMin`, `API_PictureType.destBox.xMax`, `API_PictureType.destBox.yMax` … +6 |
| ModifyStairs | CreateStairs | 10 | 10 | 104 | `API_StairRulesData.treadDepthMinValue`, `API_StairRulesData.treadDepthMaxValue`, `API_StairRulesData.treadDepthMinApplied`, `API_StairRulesData.treadDepthMaxApplied` … +6 |
| ModifyShells | CreateShells | 9 | 9 | 9 | `API_ShellContourData.id`, `API_RevolvedShellData.axisBase`, `API_RevolvedShellData.revolutionAngle`, `API_RevolvedShellData.distortionAngle` … +5 |
| CreateMorphs | ModifyMorphs | 5 | 6 | 6 | `API_MorphType.buildingMaterial`, `API_MorphType.bodyType`, `API_MorphType.edgeType`, `API_MorphType.castShadow` … +1 |
| CreatePropertyDefinitions | UpdatePropertyDefinitions | 5 | 5 | 7 | `API_PropertyDefinition.groupGuid`, `API_SingleEnumerationVariant.displayVariant.type`, `API_SingleEnumerationVariant.keyVariant.type`, `API_SingleEnumerationVariant.keyVariant.guidValue` … +1 |
| GetGDLParametersOfElements | SetGDLParametersOfElements | 4 | 5 | 0 | `API_ParamOwnerType.libInd`, `API_ParamOwnerType.guid`, `API_ParamOwnerType.type`, `API_ParamOwnerType.typeID` |
| CreateSections | ModifySections | 4 | 6 | 1 | `API_ElevationType.segment.cutPlName`, `API_CutPlaneType.segment.cutPlName`, `API_ElevationType.segment.cutPlIdStr`, `API_CutPlaneType.segment.cutPlIdStr` |
| ModifyLabels | CreateLabels | 3 | 3 | 29 | `API_LabelType.u.head`, `API_LabelType.u.text.angle`, `API_LabelType.u.text.anchor` |
| SetUserDataOfAttributes | DeleteUserDataOfAttributes | 2 | 2 | 3 | `API_AttributeUserData.platformSign`, `API_AttributeUserData.dataHdl` |
| CreateClassificationSystems | UpdateClassificationSystems | 2 | 2 | 0 | `API_ClassificationSystem.guid`, `API_ClassificationSystem.editionDate` |
| RecreateRailings | CreateRailings | 2 | 8 | 2 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateWindows | RecreateWindows | 2 | 4 | 4 | `API_WindowType.owner`, `API_WindowType.objLoc` |
| CreateDoors | RecreateDoors | 2 | 4 | 4 | `API_WindowType.owner`, `API_WindowType.objLoc` |
| RecreateSkylights | ModifySkylights | 2 | 3 | 0 | `API_SkylightType.elevationAngle`, `API_SkylightType.anchorPosition` |
| RecreateSkylights | CreateSkylights | 2 | 12 | 1 | `API_SkylightType.elevationAngle`, `API_SkylightType.anchorPosition` |
| CreateOpenings | ModifyOpenings | 2 | 5 | 0 | `API_OpeningType.extrusionGeometryData.frame`, `API_OpeningExtrusionParameters.anchorAltitude` |
| GetGraphicOverrideRules | ModifyGraphicOverrideRules | 2 | 2 | 8 | `API_OverrideRuleGroup.guid`, `API_OverrideRule.guid` |
| GetGraphicOverrideRules | MoveGraphicOverrideRules | 2 | 2 | 0 | `API_OverrideRuleGroup.guid`, `API_OverrideRule.guid` |
| RenameGraphicOverrideRuleGroups | DeleteGraphicOverrideRuleGroups | 2 | 2 | 0 | `API_OverrideRuleGroup.guid`, `API_OverrideRuleGroup.name` |
| DeleteStory | ModifyStory | 2 | 2 | 0 | `API_StoryCmdType.action`, `API_StoryCmdType.index` |
| CreateHotlinkInstances | ChangeHotlinkInstances | 2 | 3 | 2 | `API_HotlinkType.transformation`, `API_HotlinkType.floorDifference` |
| CreateCameras | ModifyCameras | 1 | 2 | 7 | `API_CameraType.perspCam.persp.isTwoPointPersp` |
| GetPens | SetPens | 1 | 1 | 0 | `API_Pen.index` |
| CreateClassificationSystems | DeleteClassificationSystems | 1 | 1 | 0 | `API_ClassificationSystem.guid` |
| CreateClassificationItems | DeleteClassificationItems | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| CreateClassificationItems | UpdateClassificationItems | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| DeleteClassificationSystems | UpdateClassificationSystems | 1 | 1 | 0 | `API_ClassificationSystem.guid` |
| DeleteClassificationItems | UpdateClassificationItems | 1 | 1 | 0 | `API_ClassificationItem.guid` |
| GetLayoutSettings | SetLayoutSettings | 1 | 2 | 2 | `API_LayoutInfo.customData` |
| RecreateWindows | ModifyWindows | 1 | 2 | 0 | `API_WindowType.objLoc` |
| RecreateDoors | ModifyDoors | 1 | 2 | 0 | `API_WindowType.objLoc` |
| CreateRoofs | ModifyRoofs | 1 | 2 | 6 | `API_RoofType.u.polyRoof` |
| CreateDetailMarkers | ModifyDetailMarkers | 1 | 4 | 2 | `API_DetailType.constructionElementsOnly` |
| GetGraphicOverrideRules | CreateGraphicOverrideRules | 1 | 1 | 8 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRules | DeleteGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| CreateGraphicOverrideRules | ModifyGraphicOverrideRules | 1 | 1 | 16 | `API_OverrideRuleGroup.guid` |
| CreateGraphicOverrideRules | DeleteGraphicOverrideRules | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| ModifyGraphicOverrideRules | MoveGraphicOverrideRules | 1 | 1 | 1 | `API_OverrideRule.guid` |
| GetGraphicOverrideCombinations | ModifyGraphicOverrideCombinations | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| CreateGraphicOverrideRuleGroups | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.name` |
| CreateGraphicOverrideRuleGroups | DeleteGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.name` |
| GetGraphicOverrideRuleGroups | RenameGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetGraphicOverrideRuleGroups | DeleteGraphicOverrideRuleGroups | 1 | 1 | 0 | `API_OverrideRuleGroup.guid` |
| GetActiveGraphicalOverrideCombination | SetActiveGraphicalOverrideCombination | 1 | 1 | 0 | `API_OverrideCombination.guid` |
| GetAddOnViewpoints | ChangeAddOnViewpoints | 1 | 1 | 0 | `API_NavigatorAddOnViewPointData.guid` |
| GetHotlinks | UpdateHotlinks | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| CreateHotlinkNodes | DeleteHotlinkNodes | 1 | 1 | 0 | `API_HotlinkNode.guid` |
| SetPropertyValuesOfElementDefaults | GetPropertyValuesOfElementDefaults | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeletePropertyGroups | UpdatePropertyGroups | 1 | 1 | 0 | `API_PropertyGroup.guid` |
| CreatePropertyDefinitions | DeletePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| DeletePropertyDefinitions | UpdatePropertyDefinitions | 1 | 1 | 0 | `API_PropertyDefinition.guid` |
| CreateChangeMarkers | ModifyChangeMarkers | 1 | 4 | 2 | `API_ChangeMarkerType.pos` |

## 3. Twins: same settings through shared code (176 pairs)

Different commands, at least half of their fields in common, written by a function both use. Not duplicates; candidates for one component.

| Command A | Command B | Shared fields | Written via shared code | Jaccard |
|---|---|---|---|---|
| CreateWindows | CreateDoors | 85 | 63 | 1.00 |
| ModifyWindows | ModifyDoors | 65 | 50 | 1.00 |
| CreateLabels | CreateTexts | 73 | 35 | 0.50 |
| CreateObjects | CreateLamps | 85 | 33 | 1.00 |
| CreateAssociativeDimensions | CreateAssociativeDimensionsOnSection | 47 | 30 | 0.65 |
| CreateLineElements | CreateArcs | 67 | 30 | 1.00 |
| CreateLineElements | CreateSplines | 67 | 30 | 1.00 |
| CreateArcs | CreateSplines | 67 | 30 | 1.00 |
| CreateRailingsFromPolyline | CreateRailings | 73 | 26 | 0.92 |
| CreateLineElements | CreateCircles | 62 | 26 | 0.93 |
| CreateArcs | CreateCircles | 62 | 26 | 0.93 |
| CreateCircles | CreateSplines | 62 | 26 | 0.93 |
| CreateTexts | CreateLevelDimensions | 61 | 26 | 0.72 |
| CreateHatches | CreateObjects | 62 | 25 | 0.53 |
| CreateHatches | CreateLamps | 62 | 25 | 0.53 |
| CreateSlabs | CreateHatches | 69 | 24 | 0.58 |
| CreateAngleDimensions | CreateRadialDimensions | 58 | 24 | 0.62 |
| CreateRailingsFromPolyline | CreateHatches | 61 | 23 | 0.55 |
| CreateRailingsFromPolyline | CreateShells | 64 | 23 | 0.58 |
| CreateSlabs | CreateZones | 61 | 23 | 0.61 |
| CreateZones | CreateMeshes | 61 | 23 | 0.58 |
| CreateRailingsFromPolyline | CreateSlabs | 60 | 22 | 0.53 |
| CreateRailingsFromPolyline | CreateMeshes | 63 | 22 | 0.55 |
| RecreateWindows | RecreateDoors | 36 | 22 | 1.00 |
| CreateColumns | CreateZones | 58 | 22 | 0.60 |
| CreateColumns | CreateLineElements | 58 | 22 | 0.60 |
| CreateColumns | CreateArcs | 58 | 22 | 0.60 |
| CreateColumns | CreateCircles | 58 | 22 | 0.64 |
| CreateColumns | CreateSplines | 58 | 22 | 0.60 |
| CreateZones | CreateLineElements | 58 | 22 | 0.76 |
| CreateZones | CreateArcs | 58 | 22 | 0.76 |
| CreateZones | CreateCircles | 58 | 22 | 0.82 |
| CreateZones | CreateSplines | 58 | 22 | 0.76 |
| CreateZones | CreateBeams | 59 | 22 | 0.51 |
| CreateLineElements | CreateBeams | 58 | 22 | 0.50 |
| CreateArcs | CreateBeams | 58 | 22 | 0.50 |
| CreateCircles | CreateBeams | 58 | 22 | 0.52 |
| CreatePictures | CreateAngleDimensions | 57 | 22 | 0.70 |
| CreatePictures | CreateRadialDimensions | 57 | 22 | 0.58 |
| CreateHatches | CreateLevelDimensions | 58 | 22 | 0.56 |
| CreateHatches | CreateAngleDimensions | 58 | 22 | 0.56 |
| CreateHatches | CreateRadialDimensions | 59 | 22 | 0.50 |
| CreateSplines | CreateBeams | 58 | 22 | 0.50 |
| CreateObjects | CreateLevelDimensions | 58 | 22 | 0.61 |
| CreateObjects | CreateAngleDimensions | 58 | 22 | 0.61 |
| CreateObjects | CreateRadialDimensions | 59 | 22 | 0.54 |
| CreateObjects | CreateShells | 62 | 22 | 0.53 |
| CreateLamps | CreateLevelDimensions | 58 | 22 | 0.61 |
| CreateLamps | CreateAngleDimensions | 58 | 22 | 0.61 |
| CreateLamps | CreateRadialDimensions | 59 | 22 | 0.54 |
| CreateLamps | CreateShells | 62 | 22 | 0.53 |
| CreateLevelDimensions | CreateAngleDimensions | 58 | 22 | 0.74 |
| CreateLevelDimensions | CreateRadialDimensions | 58 | 22 | 0.62 |
| CreateLevelDimensions | CreateShells | 58 | 22 | 0.55 |
| CreateAngleDimensions | CreateShells | 58 | 22 | 0.55 |
| CreateDrawings | ChangeDrawingLink | 38 | 21 | 0.86 |
| CreateRailingsFromPolyline | CreateColumns | 60 | 21 | 0.57 |
| CreateRailingsFromPolyline | CreateLineElements | 57 | 21 | 0.64 |
| CreateRailingsFromPolyline | CreateArcs | 57 | 21 | 0.64 |
| CreateRailingsFromPolyline | CreateCircles | 57 | 21 | 0.68 |
| CreateRailingsFromPolyline | CreateSplines | 57 | 21 | 0.64 |
| CreateRailingsFromPolyline | CreateObjects | 61 | 21 | 0.59 |
| CreateRailingsFromPolyline | CreateLamps | 61 | 21 | 0.59 |
| CreateRailingsFromPolyline | CreateCurtainWalls | 59 | 21 | 0.63 |
| CreateRailingsFromPolyline | CreateTexts | 58 | 21 | 0.59 |
| CreateRailingsFromPolyline | CreateLevelDimensions | 58 | 21 | 0.65 |
| CreateRailingsFromPolyline | CreateAngleDimensions | 57 | 21 | 0.63 |
| CreateRailingsFromPolyline | CreateRadialDimensions | 58 | 21 | 0.55 |
| CreateColumns | CreateRailings | 57 | 21 | 0.55 |
| CreateColumns | CreateCurtainWalls | 57 | 21 | 0.55 |
| CreateColumns | CreateTexts | 58 | 21 | 0.54 |
| CreateSlabs | CreateLineElements | 58 | 21 | 0.56 |
| CreateSlabs | CreateArcs | 58 | 21 | 0.56 |
| CreateSlabs | CreateCircles | 58 | 21 | 0.59 |
| CreateSlabs | CreateSplines | 58 | 21 | 0.56 |
| CreateSlabs | CreateLevelDimensions | 58 | 21 | 0.56 |
| CreateSlabs | CreateAngleDimensions | 58 | 21 | 0.56 |
| CreateZones | CreateCurtainWalls | 58 | 21 | 0.71 |
| CreateZones | CreateTexts | 55 | 21 | 0.61 |
| CreateLineElements | CreateMeshes | 58 | 21 | 0.54 |
| CreateLineElements | CreateRailings | 57 | 21 | 0.69 |
| CreateLineElements | CreateCurtainWalls | 57 | 21 | 0.69 |
| CreateLineElements | CreateTexts | 55 | 21 | 0.61 |
| CreateArcs | CreateMeshes | 58 | 21 | 0.54 |
| CreateArcs | CreateRailings | 57 | 21 | 0.69 |
| CreateArcs | CreateCurtainWalls | 57 | 21 | 0.69 |
| CreateArcs | CreateTexts | 55 | 21 | 0.61 |
| CreateCircles | CreateMeshes | 58 | 21 | 0.56 |
| CreateCircles | CreateRailings | 57 | 21 | 0.73 |
| CreateCircles | CreateCurtainWalls | 57 | 21 | 0.73 |
| CreateCircles | CreateTexts | 55 | 21 | 0.65 |
| CreateHatches | CreateRailings | 58 | 21 | 0.54 |
| CreateHatches | CreateCurtainWalls | 58 | 21 | 0.54 |
| CreateSplines | CreateMeshes | 58 | 21 | 0.54 |
| CreateSplines | CreateRailings | 57 | 21 | 0.69 |
| CreateSplines | CreateCurtainWalls | 57 | 21 | 0.69 |
| CreateSplines | CreateTexts | 55 | 21 | 0.61 |
| CreateObjects | CreateRailings | 58 | 21 | 0.58 |
| CreateObjects | CreateCurtainWalls | 60 | 21 | 0.61 |
| CreateObjects | CreateTexts | 58 | 21 | 0.55 |
| CreateLamps | CreateRailings | 58 | 21 | 0.58 |
| CreateLamps | CreateCurtainWalls | 60 | 21 | 0.61 |
| CreateLamps | CreateTexts | 58 | 21 | 0.55 |
| CreateMeshes | CreateLevelDimensions | 58 | 21 | 0.53 |
| CreateMeshes | CreateAngleDimensions | 58 | 21 | 0.53 |
| CreateRailings | CreateCurtainWalls | 59 | 21 | 0.68 |
| CreateRailings | CreateTexts | 55 | 21 | 0.57 |
| CreateRailings | CreateLevelDimensions | 58 | 21 | 0.70 |
| CreateRailings | CreateAngleDimensions | 57 | 21 | 0.68 |
| CreateRailings | CreateRadialDimensions | 58 | 21 | 0.59 |
| CreateRailings | CreateShells | 58 | 21 | 0.53 |
| CreateCurtainWalls | CreateTexts | 55 | 21 | 0.57 |
| CreateCurtainWalls | CreateLevelDimensions | 57 | 21 | 0.68 |
| CreateCurtainWalls | CreateAngleDimensions | 57 | 21 | 0.68 |
| CreateCurtainWalls | CreateRadialDimensions | 58 | 21 | 0.59 |
| CreateCurtainWalls | CreateShells | 59 | 21 | 0.54 |
| CreateTexts | CreateAngleDimensions | 55 | 21 | 0.60 |
| CreateTexts | CreateRadialDimensions | 55 | 21 | 0.51 |
| CreateTexts | CreateShells | 58 | 21 | 0.50 |
| CreateRailingsFromPolyline | CreateHotspots | 57 | 20 | 0.72 |
| CreateRailingsFromPolyline | CreatePictures | 57 | 20 | 0.61 |
| CreateColumns | CreateHotspots | 57 | 20 | 0.66 |
| CreateColumns | CreatePictures | 57 | 20 | 0.56 |
| CreateSlabs | CreateHotspots | 57 | 20 | 0.61 |
| CreateSlabs | CreatePictures | 57 | 20 | 0.53 |
| CreateSlabs | CreateRailings | 57 | 20 | 0.52 |
| CreateSlabs | CreateCurtainWalls | 57 | 20 | 0.52 |
| CreateZones | CreateHotspots | 57 | 20 | 0.85 |
| CreateZones | CreatePictures | 57 | 20 | 0.70 |
| CreateLineElements | CreateHotspots | 57 | 20 | 0.85 |
| CreateLineElements | CreatePictures | 57 | 20 | 0.70 |
| CreateArcs | CreateHotspots | 57 | 20 | 0.85 |
| CreateArcs | CreatePictures | 57 | 20 | 0.70 |
| CreateCircles | CreateHotspots | 57 | 20 | 0.92 |
| CreateCircles | CreatePictures | 57 | 20 | 0.75 |
| CreateHotspots | CreatePictures | 57 | 20 | 0.80 |
| CreateHotspots | CreateHatches | 57 | 20 | 0.61 |
| CreateHotspots | CreateSplines | 57 | 20 | 0.85 |
| CreateHotspots | CreateObjects | 57 | 20 | 0.67 |
| CreateHotspots | CreateLamps | 57 | 20 | 0.67 |
| CreateHotspots | CreateMeshes | 57 | 20 | 0.58 |
| CreateHotspots | CreateRailings | 57 | 20 | 0.78 |
| CreateHotspots | CreateCurtainWalls | 57 | 20 | 0.78 |
| CreateHotspots | CreateTexts | 55 | 20 | 0.69 |
| CreateHotspots | CreateLevelDimensions | 57 | 20 | 0.84 |
| CreateHotspots | CreateAngleDimensions | 57 | 20 | 0.84 |
| CreateHotspots | CreateRadialDimensions | 57 | 20 | 0.68 |
| CreateHotspots | CreateBeams | 57 | 20 | 0.53 |
| CreateHotspots | CreateShells | 57 | 20 | 0.60 |
| CreateHotspots | CreateSkylights | 57 | 20 | 0.50 |
| CreatePictures | CreateHatches | 57 | 20 | 0.53 |
| CreatePictures | CreateSplines | 57 | 20 | 0.70 |
| CreatePictures | CreateObjects | 57 | 20 | 0.58 |
| CreatePictures | CreateLamps | 57 | 20 | 0.58 |
| CreatePictures | CreateMeshes | 57 | 20 | 0.50 |
| CreatePictures | CreateRailings | 57 | 20 | 0.66 |
| CreatePictures | CreateCurtainWalls | 57 | 20 | 0.66 |
| CreatePictures | CreateTexts | 55 | 20 | 0.59 |
| CreatePictures | CreateLevelDimensions | 57 | 20 | 0.70 |
| CreatePictures | CreateShells | 57 | 20 | 0.52 |
| ModifyObjects | ModifyLamps | 41 | 19 | 1.00 |
| ReindexAttributes | DeleteAndReplaceAttributes | 55 | 17 | 0.92 |
| CreateDetailMarkers | CreateWorksheetMarkers | 46 | 16 | 1.00 |
| ReindexAttributes | GetUnusedAttributes | 52 | 14 | 0.90 |
| DeleteAndReplaceAttributes | GetUnusedAttributes | 52 | 14 | 0.91 |
| GetFontsByName | GetGraphicOverrideRules | 8 | 7 | 0.53 |
| GetFontsByName | GetGraphicOverrideRulesByName | 8 | 7 | 0.62 |
| SetOpeningDefault | PlaceOpenings | 10 | 4 | 0.71 |
| GetAllProperties | SearchProperties | 4 | 4 | 1.00 |
| DeleteGraphicOverrideRuleGroups | MoveGraphicOverrideRules | 2 | 2 | 0.50 |
| UpdateHotlinks | ChangeHotlinkNodes | 6 | 2 | 1.00 |
| SetGraphicOverrideRuleOrder | DeleteGraphicOverrideRuleGroups | 2 | 1 | 1.00 |
| SetGraphicOverrideRuleOrder | MoveGraphicOverrideRules | 2 | 1 | 0.50 |
| GetDatabaseIdFromNavigatorItemId | MoveNavigatorItem | 2 | 1 | 0.50 |
| CloneProjectMapItemToViewMap | MoveNavigatorItem | 2 | 1 | 0.67 |
| BreakHotlinkNodes | DeleteHotlinkNodes | 2 | 1 | 1.00 |

## 4. The generic field commands against the typed commands (0 pairs)

`SetElementFields` / `GetElementFields` reach any field of any element. Pairs where one of them and a typed command write the same setting in separate code.

None: the analysis sees no direct `API_*` member access in the three generic commands, because they read and write through the offset table of `ElementFieldTable.cpp`. They can write every field of every typed command; that overlap is by design and cannot be listed per field by a text analysis (the table itself is the list: `archicad-addon/Sources/ElementFieldTable.cpp`).

## 5. Settings written by two or more separate functions (343)

Every setting (not plumbing) that has more than one writer function, most functions first. `fields.csv` has the function names.

| Field | Writer functions | Writer commands | Commands |
|---|---|---|---|
| `API_PropertyDefinition.guid` | 15 | 16 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetAutoTextName, SetPropertyValuesOfElementDefaults, GetPropertyValuesOfAttributes, SetPropertyValueOfAttributes, CreatePropertyDefinitions, DeletePropertyDefinitions, UpdatePropertyDefinitions, GetPropertyValuesOfElementDefaults, ModifyPropertyValueOfElements, GetPropertyExpressionReferences, CheckPropertyValues, GetPropertyEditability, GetPropertyAvailabilityOfDefaults |
| `API_NavigatorSet.mapId` | 14 | 26 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset, GetLayoutSubsetSettings, ChangeLayoutSubsetSettings, CreateDrawings, ChangeDrawingLink, GetLayoutSettings, SetLayoutSettings, PublishPublisherSet, GetPublisherSets, GetDatabaseIdFromNavigatorItemId, SetViewSettings, GetView2DTransformations, SetViewRotation, CloneProjectMapItemToViewMap, CreateViewsInViewMap, MoveNavigatorItem, RenameNavigatorItem, DeleteNavigatorItems, ReorderNavigatorItems, GetNavigatorItemTree, GetSchedules |
| `API_HotlinkNode.guid` | 12 | 10 | GetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails, GetHotlinks, CreateHotlinkNodes, CreateHotlinkInstances, UpdateHotlinks, ChangeHotlinkNodes, BreakHotlinkNodes, DeleteHotlinkNodes, MergeFile |
| `API_StoryCmdType.action` | 11 | 12 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories, InsertStory, DeleteStory, ModifyStory, IFCFileOperation, CreateZones, CreateRailings |
| `API_StoryCmdType.index` | 11 | 12 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories, InsertStory, DeleteStory, ModifyStory, IFCFileOperation, CreateZones, CreateRailings |
| `API_ElementMemo.coords` | 9 | 9 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SplitElements, RecreateZones, ModifySlabs, ModifyCurtainWalls, ModifyRoofs, CreateChangeMarkers |
| `API_OverrideRuleGroup.guid` | 9 | 13 | CreateGraphicalOverrideRule, GetGraphicalOverrideRules, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, DeleteGraphicOverrideRules, GetGraphicOverrideRuleGroups, SetGraphicOverrideRuleOrder, RenameGraphicOverrideRuleGroups, DeleteGraphicOverrideRuleGroups, SetGraphicOverrideRuleGroupOrder, MoveGraphicOverrideRules |
| `API_AttributeFolder.typeID` | 8 | 5 | GetAttributesByType, ReindexLayers, ReindexAttributes, DuplicateAttributes, PickAttributeFolder |
| `API_OverrideRule.guid` | 8 | 10 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateGraphicalOverrideRule, GetGraphicalOverrideRules, CreateGraphicalOverrideCombination, GetGraphicOverrideRules, ModifyGraphicOverrideRules, MoveGraphicOverrideRules |
| `API_ElementMemo.pends` | 8 | 8 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SplitElements, RecreateZones, ModifySlabs, ModifyRoofs, CreateChangeMarkers |
| `API_ElementMemo.params` | 7 | 7 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, SetZoneStampOfDefaults, RecreateWindows, RecreateDoors, RecreateZones, RecreateSkylights |
| `API_LibPart.typeID` | 7 | 8 | CreateWindows, CreateDoors, AddFilesToEmbeddedLibrary, CreateLibraryParts, CreateLibraryPartFromElements, CreateZoneCategories, CreateLabels, CreateSkylights |
| `API_WindowInfo.typeID` | 6 | 6 | ChangeWindow, DeleteElements, GetModelExtent, ModifyStory, SaveProject, IFCFileOperation |
| `API_ClassificationItem.guid` | 6 | 6 | CreateClassificationSystems, CreateClassificationItems, DeleteClassificationItems, UpdateClassificationItems, GetClassificationItemParents, GetClassificationItemVisibility |
| `API_OverrideCombination.guid` | 6 | 5 | CreateGraphicalOverrideCombination, GetGraphicOverrideCombinations, ModifyGraphicOverrideCombinations, GetActiveGraphicalOverrideCombination, SetActiveGraphicalOverrideCombination |
| `API_Property.definition` | 6 | 7 | GetAllProperties, SetPropertyValueOfAttributes, GetPropertiesOfToolDefaults, GetPropertyValuesOfElementDefaults, ModifyPropertyValueOfElements, CheckPropertyValues, SearchProperties |
| `API_ModelViewOptionsType.head.index` | 5 | 5 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `API_ModelViewOptionsType.head.uniStringNamePtr` | 5 | 5 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `API_AssemblySegmentData.modelElemStructureType` | 5 | 3 | ModifyBeams, CreateColumns, CreateBeams |
| `API_AssemblySegmentData.profileAttr` | 5 | 3 | ModifyBeams, CreateColumns, CreateBeams |
| `API_ElementMemo.parcs` | 5 | 4 | SplitElements, RecreateZones, ModifySlabs, ModifyRoofs |
| `API_AttributeFolder.guid` | 4 | 3 | GetAttributesByType, MoveAttributesAndFolders, PickAttributeFolder |
| `API_AddParType.value.real` | 4 | 9 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateGridElements, CreateObjects, CreateLamps |
| `API_LayoutInfo.customData` | 4 | 4 | CreateLayout, GetLayoutSettings, SetLayoutSettings, RenameNavigatorItem |
| `API_DrawingType.pos` | 4 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_RadialDimensionType.prefixUStr` | 4 | 3 | GetDetailsOfElements, ModifyRadialDimensions, CreateRadialDimensions |
| `API_WallType.begC` | 4 | 4 | SetDetailsOfElements, SplitElements, ModifyWalls, CreateWalls |
| `API_WallType.endC` | 4 | 4 | SetDetailsOfElements, SplitElements, ModifyWalls, CreateWalls |
| `API_WallType.thickness1` | 4 | 4 | SetDetailsOfElements, SplitElements, ModifyWalls, CreateWalls |
| `API_AssemblySegmentData.circleBased` | 4 | 3 | ModifyBeams, CreateColumns, CreateBeams |
| `API_AssemblySegmentData.buildingMaterial` | 4 | 3 | ModifyBeams, CreateColumns, CreateBeams |
| `API_WindowType.openingBase.width` | 4 | 7 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.height` | 4 | 7 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.objLoc` | 4 | 7 | SplitElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, ModifyWindows, ModifyDoors |
| `API_RailingBalusterSetType.distribution` | 4 | 1 | ModifyRailings |
| `API_StoryVisibility.showRelAbove` | 4 | 12 | ModifyObjects, ModifyLamps, ModifyStairs, ModifyWalls, ModifyBeams, ModifyCurtainWalls, ModifyColumns, ModifyRailings, CreateObjects, CreateLamps, CreateWalls, CreateStairs |
| `API_StoryVisibility.showRelBelow` | 4 | 12 | ModifyObjects, ModifyLamps, ModifyStairs, ModifyWalls, ModifyBeams, ModifyCurtainWalls, ModifyColumns, ModifyRailings, CreateObjects, CreateLamps, CreateWalls, CreateStairs |
| `API_ParamOwnerType.libInd` | 4 | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_ParamOwnerType.guid` | 4 | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_ParamOwnerType.type` | 4 | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_ParamOwnerType.typeID` | 4 | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_GetParamsType.params` | 4 | 4 | SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateWindows, CreateDoors |
| `API_ChangeParamType.realValue` | 4 | 4 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_SkylightType.openingBase.width` | 4 | 5 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, ModifySkylights, ApplyFavoritesToElements, CreateSkylights |
| `API_SkylightType.openingBase.height` | 4 | 5 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, ModifySkylights, ApplyFavoritesToElements, CreateSkylights |
| `API_SubElement.subElem.object` | 4 | 5 | SetMarkerLibraryPartOfElements, CreateInteriorElevations, CreateDetailMarkers, CreateWorksheetMarkers, CreateChangeMarkers |
| `API_Property.isDefault` | 4 | 5 | GetAllProperties, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements, CheckPropertyValues, SearchProperties |
| `API_Property.status` | 4 | 5 | GetAllProperties, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements, CheckPropertyValues, SearchProperties |
| `API_AssemblySegmentData.profileType` | 4 | 2 | ModifyBeams, CreateBeams |
| `API_LibPartSection.sectType` | 4 | 3 | CreateLibraryParts, CreateLibraryPartFromElements, InterpretGDLScript3D |
| `API_FileSavePars.fileTypeID` | 4 | 4 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `API_FileSavePars.file` | 4 | 4 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `API_Pen.index` | 3 | 3 | GetPens, SetPens, CreatePenTables |
| `API_ClassificationSystem.guid` | 3 | 3 | CreateClassificationSystems, DeleteClassificationSystems, UpdateClassificationSystems |
| `API_UserData.platformSign` | 3 | 3 | SetElementUserData, SetUserDataOfGroups, CreateElementSets |
| `API_UserData.dataHdl` | 3 | 3 | SetElementUserData, SetUserDataOfGroups, CreateElementSets |
| `API_DrawingType.anchorPoint` | 3 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.nameType` | 3 | 4 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, RenameNavigatorItem |
| `API_WallType.height` | 3 | 4 | SetDetailsOfElements, ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_WallType.offset` | 3 | 3 | SetDetailsOfElements, ModifyWalls, CreateWalls |
| `API_WallType.thickness` | 3 | 4 | SetDetailsOfElements, SplitElements, ModifyWalls, CreateWalls |
| `API_WallType.referenceLineLocation` | 3 | 3 | ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_OpeningBaseType.displayOption` | 3 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_TextType.nonBreaking` | 3 | 3 | SetDetailsOfElements, ModifyTexts, CreateTexts |
| `API_TextType.width` | 3 | 3 | SetDetailsOfElements, ModifyTexts, CreateTexts |
| `API_HotlinkType.transformation` | 3 | 3 | CreateHotlinkInstances, ChangeHotlinkInstances, MergeFile |
| `API_StairType.flightWidth` | 3 | 3 | ModifyStairs, ApplyFavoritesToElements, CreateStairs |
| `API_CutPlaneType.segment.cutPlName` | 3 | 4 | CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_CutPlaneType.segment.cutPlIdStr` | 3 | 4 | CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_ElevationType.segment.cutPlName` | 3 | 4 | CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_ElevationType.segment.cutPlIdStr` | 3 | 4 | CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_ElementMemo.sectionSegmentMainCoords` | 3 | 3 | CreateSections, CreateElevations, CreateInteriorElevations |
| `API_ObjectType.xRatio` | 3 | 3 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateGridElements |
| `API_ObjectType.yRatio` | 3 | 3 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateGridElements |
| `API_PolyLineType.poly` | 3 | 3 | SetDetailsOfElements, SplitElements, ModifyPolylines |
| `API_HatchType.poly` | 3 | 3 | SetDetailsOfElements, SplitElements, ModifyHatches |
| `API_SubElement.memo.params` | 3 | 4 | SetMarkerLibraryPartOfElements, RecreateWindows, RecreateDoors, CreateInteriorElevations |
| `API_ChangeParamType.ind1` | 3 | 2 | SetGDLParametersOfElements, ChangeLibraryPartOfElements |
| `API_ChangeParamType.ind2` | 3 | 2 | SetGDLParametersOfElements, ChangeLibraryPartOfElements |
| `API_RadialDimensionType.note.contentUStr` | 3 | 2 | ModifyRadialDimensions, CreateRadialDimensions |
| `API_RoofType.shellBase.sidMat` | 3 | 1 | ModifyRoofs |
| `API_OverrideRuleGroup.name` | 3 | 6 | CreateGraphicalOverrideRule, CreateGraphicOverrideRules, CreateGraphicOverrideRuleGroups, RenameGraphicOverrideRuleGroups, DeleteGraphicOverrideRuleGroups, MoveGraphicOverrideRules |
| `API_NavigatorItem.customName` | 3 | 3 | CreateViewsInViewMap, CreateViewMapFolder, RenameNavigatorItem |
| `API_NavigatorAddOnViewPointData.guid` | 3 | 3 | DeleteNavigatorItems, GetAddOnViewpoints, ChangeAddOnViewpoints |
| `API_HotlinkNode.sourceLocation` | 3 | 3 | CreateHotlinkNodes, ChangeHotlinkNodes, MergeFile |
| `API_Property.value.variantStatus` | 3 | 3 | SetPropertyValueOfAttributes, ModifyPropertyValueOfElements, CheckPropertyValues |
| `API_PerspPars.pos` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.target` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_3DProjectionInfo.isPersp` | 2 | 1 | Set3DProjectionSettings |
| `API_3DProjectionInfo.camGuid` | 2 | 3 | CreateCameraSets, ModifyCameraSets, Set3DProjectionSettings |
| `API_CamSetType.active` | 2 | 2 | CreateCameraSets, ModifyCameraSets |
| `API_CameraType.perspCam.persp.isTwoPointPersp` | 2 | 2 | CreateCameras, ModifyCameras |
| `API_PerspPars.cameraZ` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.targetZ` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.azimuth` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.distance` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_PerspPars.sunAngSets` | 2 | 3 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_GhostRecord.parentDatabase` | 2 | 2 | DeleteGhostRecords, SetGhostStorySettings |
| `API_Point.h` | 2 | 2 | ShowNotificationBubble, ScreenToModel |
| `API_Point.v` | 2 | 2 | ShowNotificationBubble, ScreenToModel |
| `API_GetPointType.enableQuickSelection` | 2 | 2 | GetPointFromUser, GetElementFromUser |
| `API_GetLineType.startCoord` | 2 | 2 | GetLineFromUser, GetArcFromUser |
| `API_GetLineType.changeFilter` | 2 | 2 | GetLineFromUser, GetArcFromUser |
| `API_CWallComponent.buildingMaterial` | 2 | 2 | ImportAttributesFromProject, CreateComposites |
| `API_CWallLineComponent.ltypeInd` | 2 | 2 | ImportAttributesFromProject, CreateComposites |
| `API_LayerStat.conClassId` | 2 | 1 | CreateLayerCombinations |
| `API_Attribute.buildingMaterial.id` | 2 | 2 | GetBuildingMaterials, DuplicateAttributes |
| `API_Attribute.buildingMaterial.manufacturer` | 2 | 2 | GetBuildingMaterials, DuplicateAttributes |
| `API_Attribute.buildingMaterial.description` | 2 | 2 | GetBuildingMaterials, DuplicateAttributes |
| `API_FontType.head.uniStringNamePtr` | 2 | 19 | GetFontsByName, GetDetailsOfElements, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, GetDimensionData, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, CreateLabels, CreateTexts, CreateLevelDimensions |
| `API_AttributeUserData.dataHdl` | 2 | 2 | SetUserDataOfAttributes, DeleteUserDataOfAttributes |
| `API_AttributeUserData.platformSign` | 2 | 2 | SetUserDataOfAttributes, DeleteUserDataOfAttributes |
| `API_OverrideRule.name` | 2 | 2 | CreateGraphicalOverrideRule, GetGraphicOverrideRulesByName |
| `API_ModelViewOptions_Head.index` | 2 | 3 | GetMissingAttributes, FindModelViewOption, GetModelViewOptionDetails |
| `API_ClassificationSystem.editionDate` | 2 | 2 | CreateClassificationSystems, UpdateClassificationSystems |
| `API_UserData.dataVersion` | 2 | 2 | SetElementUserData, SetUserDataOfGroups |
| `API_UserData.flags` | 2 | 2 | SetElementUserData, SetUserDataOfGroups |
| `API_LayoutInfo.sizeX` | 2 | 1 | CreateLayout |
| `API_LayoutInfo.sizeY` | 2 | 1 | CreateLayout |
| `API_LayoutInfo.showMasterBelow` | 2 | 2 | CreateLayout, SetLayoutSettings |
| `API_NavigatorItem.guid` | 2 | 3 | GetViewSettings, DeleteNavigatorItems, ReorderNavigatorItems |
| `API_DrawingType.useOwnOrigoAsAnchor` | 2 | 2 | CreateDrawings, SetDetailsOfElements |
| `API_DrawingType.ratio` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.modelOffset` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.isCutWithFrame` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.poly.nSubPolys` | 2 | 3 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements |
| `API_DrawingType.name` | 2 | 2 | SetDetailsOfElements, RenameNavigatorItem |
| `API_ShapePrimsParams.dontClip` | 2 | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_ShapePrimsParams.allStories` | 2 | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_ShapePrimsParams.polygon` | 2 | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_ZoneType.libInd` | 2 | 2 | ChangeLibraryPartOfElements, SetZoneStampOfDefaults |
| `API_ElemCategoryValue.category` | 2 | 3 | SetCategoryValuesOfElements, CreateRailingsFromPolyline, CreateRailings |
| `API_ElemDifferenceGeneratorState.stateType` | 2 | 2 | CaptureElementState, GetElementChangesSince |
| `API_ElemDifferenceGeneratorState.fileLocation` | 2 | 2 | CaptureElementState, GetElementChangesSince |
| `API_WallType.type` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.angle` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.flipped` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.profileType` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.topOffset` | 2 | 3 | ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_WallType.relativeTopStory` | 2 | 3 | ModifyWalls, ApplyFavoritesToElements, CreateWalls |
| `API_WallType.isAutoOnStoryVisibility` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.polyCanChange` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.logHeight` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_WallType.beamFlags` | 2 | 2 | ModifyWalls, CreateWalls |
| `API_BeamType.level` | 2 | 2 | ScaleElements, ModifyBeams |
| `API_BeamType.begC` | 2 | 2 | SplitElements, ModifyBeams |
| `API_BeamType.endC` | 2 | 2 | SplitElements, ModifyBeams |
| `API_AssemblySegmentData.nominalWidth` | 2 | 3 | ModifyBeams, ApplyFavoritesToElements, CreateBeams |
| `API_AssemblySegmentData.nominalHeight` | 2 | 3 | ModifyBeams, ApplyFavoritesToElements, CreateBeams |
| `API_AssemblySegmentData.endWidth` | 2 | 3 | ModifyBeams, ApplyFavoritesToElements, CreateBeams |
| `API_AssemblySegmentData.endHeight` | 2 | 3 | ModifyBeams, ApplyFavoritesToElements, CreateBeams |
| `API_SlabType.sideMat` | 2 | 2 | ModifySlabs, CreateSlabs |
| `API_ZoneType.catInd` | 2 | 3 | SetDetailsOfElements, ModifyZones, SetZoneStampOfDefaults |
| `API_ZoneType.manual` | 2 | 1 | RecreateZones |
| `API_ColumnType.height` | 2 | 2 | ModifyColumns, ApplyFavoritesToElements |
| `API_ColumnType.topOffset` | 2 | 2 | ModifyColumns, ApplyFavoritesToElements |
| `API_ColumnType.relativeTopStory` | 2 | 2 | ModifyColumns, ApplyFavoritesToElements |
| `API_WindowType.owner` | 2 | 4 | CreateWindows, CreateDoors, RecreateWindows, RecreateDoors |
| `API_WindowType.lower` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.reflected` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.refSide` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.oSide` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.reveal` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.revealDepthOffset` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_OpeningBaseType.pen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.sectFillPen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.sectBGPen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.sectContPen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.aboveViewLinePen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.belowViewLinePen` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjPens` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjLtypes` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjSectAttrs` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_LabelType.u.symbol` | 2 | 2 | ModifyLabels, ChangeLibraryPartOfElements |
| `API_LabelType.begC` | 2 | 1 | ModifyLabels |
| `API_LabelType.midC` | 2 | 1 | ModifyLabels |
| `API_TextType.loc` | 2 | 2 | SetDetailsOfElements, ModifyTexts |
| `API_ChangeMarkerType.linkType` | 2 | 2 | CreateChangeMarkers, ModifyChangeMarkers |
| `API_ChangeMarkerType.markerComponent` | 2 | 2 | CreateChangeMarkers, ModifyChangeMarkers |
| `API_ChangeMarkerType.pos` | 2 | 2 | CreateChangeMarkers, ModifyChangeMarkers |
| `API_DetailType.constructionElementsOnly` | 2 | 3 | CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers |
| `API_PolyLineType.ltypeInd` | 2 | 3 | SetDetailsOfElements, ModifyPolylines, CreatePolylines |
| `API_PolyLineType.determination` | 2 | 6 | SetDetailsOfElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_HatchType.contPen.penIndex` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.fillPen.penIndex` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.fillBGPen` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.hatchFlags` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.roomSpecial` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.note.notePen` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.note.noteSize` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_LineType.begC` | 2 | 2 | SetDetailsOfElements, SplitElements |
| `API_LineType.endC` | 2 | 2 | SetDetailsOfElements, SplitElements |
| `API_LineType.determination` | 2 | 6 | SetDetailsOfElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_ArcType.determination` | 2 | 6 | SetDetailsOfElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_PictureType.destBox.xMax` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.destBox.xMin` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.destBox.yMax` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.destBox.yMin` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.mirrored` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.rotAngle` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.transparent` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.anchorPoint` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_SplineType.determination` | 2 | 6 | SetDetailsOfElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines |
| `API_RailingRailType.visible` | 2 | 1 | ModifyRailings |
| `API_RailingRailType.relative` | 2 | 1 | ModifyRailings |
| `API_RailingRailType.horizontalOffset` | 2 | 1 | ModifyRailings |
| `API_RailingRailType.height` | 2 | 1 | ModifyRailings |
| `API_CurtainWallType.height` | 2 | 1 | ModifyCurtainWalls |
| `API_CWFrameType.a1` | 2 | 2 | ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CWFrameType.a2` | 2 | 2 | ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CWFrameType.b1` | 2 | 2 | ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CWFrameType.b2` | 2 | 2 | ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_ShellType.isFlipped` | 2 | 1 | ModifyShells |
| `API_HotlinkType.type` | 2 | 2 | CreateHotlinkInstances, MergeFile |
| `API_HotlinkType.hotlinkNodeGuid` | 2 | 2 | CreateHotlinkInstances, MergeFile |
| `API_HotlinkType.floorDifference` | 2 | 2 | CreateHotlinkInstances, ChangeHotlinkInstances |
| `API_StairType.finishVisible` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_ElementMemo.sectionSegmentDepthCoords` | 2 | 2 | CreateSections, CreateElevations |
| `API_RuledShellData.plane1` | 2 | 2 | ModifyShells, CreateShells |
| `API_RuledShellData.plane2` | 2 | 2 | ModifyShells, CreateShells |
| `API_RuledShellData.morphingRule` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.axisBase` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.revolutionAngle` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.distortionAngle` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.segmentType` | 2 | 2 | ModifyShells, CreateShells |
| `API_RevolvedShellData.segmentsByCircle` | 2 | 2 | ModifyShells, CreateShells |
| `API_ElementMemo.edgeTrims` | 2 | 2 | ModifySlabs, ModifyRoofs |
| `API_ElementMemo.sideMaterials` | 2 | 2 | ModifySlabs, ModifyRoofs |
| `API_CWPanelType.thickness` | 2 | 2 | ModifyCurtainWallPanels, ModifyCurtainWallClasses |
| `API_CWPanelType.outerSurfaceMaterial` | 2 | 2 | ModifyCurtainWallPanels, ModifyCurtainWallClasses |
| `API_CWPanelType.innerSurfaceMaterial` | 2 | 2 | ModifyCurtainWallPanels, ModifyCurtainWallClasses |
| `API_CWPanelType.cutSurfaceMaterial` | 2 | 2 | ModifyCurtainWallPanels, ModifyCurtainWallClasses |
| `API_ObjectType.pen` | 2 | 3 | ModifyLabels, ModifyDetailMarkers, CreateLabels |
| `API_SkylightType.anchorPosition` | 2 | 3 | RecreateSkylights, ModifySkylights, CreateSkylights |
| `API_SkylightType.azimuthAngle` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_SkylightType.elevationAngle` | 2 | 3 | RecreateSkylights, ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.reflected` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.oSide` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.refSide` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_OpeningBaseType.useObjMaterials` | 2 | 6 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_HatchType.contPen.colorOverridePenIndex` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.fillPen.colorOverridePenIndex` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_HatchType.hatchType` | 2 | 3 | SetDetailsOfElements, ModifyHatches, CreateHatches |
| `API_TextType.nLine` | 2 | 2 | SetDetailsOfElements, ModifyTexts |
| `API_TextType.useEolPos` | 2 | 2 | SetDetailsOfElements, ModifyTexts |
| `API_TextType.charCode` | 2 | 2 | SetDetailsOfElements, ModifyTexts |
| `API_TextType.height` | 2 | 2 | SetDetailsOfElements, ModifyTexts |
| `API_LabelType.u.text.nLine` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_LabelType.u.text.useEolPos` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_LabelType.u.text.charCode` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_LabelType.u.text.nonBreaking` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_LabelType.u.text.width` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_LabelType.u.text.height` | 2 | 2 | SetDetailsOfElements, ModifyLabels |
| `API_OpeningType.extrusionGeometryData.parameters.anchorAltitude` | 2 | 2 | SetDetailsOfElements, ModifyOpenings |
| `API_HatchOrientation.type` | 2 | 9 | SetDetailsOfElements, ModifyHatches, CreateMorphs, ModifySlabs, ModifyRoofs, ModifyShells, ModifyMorphs, CreateSlabs, CreateHatches |
| `API_LineType.startArrowData.arrowVisibility` | 2 | 4 | SetDetailsOfElements, SplitElements, ModifyPolylines, CreatePolylines |
| `API_LineType.endArrowData.arrowVisibility` | 2 | 4 | SetDetailsOfElements, SplitElements, ModifyPolylines, CreatePolylines |
| `API_LineType.arrowData.begArrow` | 2 | 4 | SetDetailsOfElements, SplitElements, ModifyPolylines, CreatePolylines |
| `API_LineType.arrowData.endArrow` | 2 | 4 | SetDetailsOfElements, SplitElements, ModifyPolylines, CreatePolylines |
| `API_ParagraphType.just` | 2 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_ParagraphType.spacing` | 2 | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_LabelType.u.text` | 2 | 2 | ModifyLabels, CreateLabels |
| `API_OpeningExtrusionParameters.anchorAltitude` | 2 | 2 | CreateOpenings, ModifyOpenings |
| `API_ElementMemo.vertexIDs` | 2 | 2 | ModifySlabs, ModifyRoofs |
| `API_ElementMemo.edgeIDs` | 2 | 2 | ModifySlabs, ModifyRoofs |
| `API_QuantityPar.minOpeningSize` | 2 | 1 | GetQuantitiesOfElements |
| `API_Quantities.elements` | 2 | 1 | GetQuantitiesOfElements |
| `API_Quantities.composites` | 2 | 1 | GetQuantitiesOfElements |
| `API_ObjectType.visibility.showRelAbove` | 2 | 4 | ModifyObjects, ModifyLamps, ModifyLabels, CreateLabels |
| `API_ObjectType.visibility.showRelBelow` | 2 | 4 | ModifyObjects, ModifyLamps, ModifyLabels, CreateLabels |
| `API_LinkToSettings.homeStoryDifference` | 2 | 6 | ModifyObjects, ModifyLamps, CreateMorphs, ModifyMorphs, CreateObjects, CreateLamps |
| `API_PictureType.usePixelSize` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_PictureType.directCreate` | 2 | 2 | ModifyPictures, CreatePictures |
| `API_LabelType.u.head` | 2 | 2 | ModifyLabels, CreateLabels |
| `API_LabelType.u.text.angle` | 2 | 2 | ModifyLabels, CreateLabels |
| `API_LabelType.u.text.anchor` | 2 | 2 | ModifyLabels, CreateLabels |
| `API_ChangeParamType.uStrValue` | 2 | 2 | SetGDLParametersOfElements, ChangeLibraryPartOfElements |
| `API_StairRulesData.treadDepthMinValue` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.treadDepthMaxValue` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.treadDepthMinApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.treadDepthMaxApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.ruleMinApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.ruleMaxApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.riserPlusGoingMinApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.riserPlusGoingMaxApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.riserGoingRatioMinApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_StairRulesData.riserGoingRatioMaxApplied` | 2 | 2 | ModifyStairs, CreateStairs |
| `API_WindowType.openingBase.verticalLink` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.subFloorThickness` | 2 | 5 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ApplyFavoritesToElements |
| `API_WindowType.openingBase.markGuid` | 2 | 3 | RecreateWindows, RecreateDoors, ApplyFavoritesToElements |
| `API_AngleDimensionType.note.contentUStr` | 2 | 1 | RecreateAngleDimensions |
| `API_OpeningType.extrusionGeometryData.frame` | 2 | 2 | CreateOpenings, ModifyOpenings |
| `API_MorphType.buildingMaterial` | 2 | 2 | CreateMorphs, ModifyMorphs |
| `API_MorphType.bodyType` | 2 | 2 | CreateMorphs, ModifyMorphs |
| `API_MorphType.edgeType` | 2 | 2 | CreateMorphs, ModifyMorphs |
| `API_MorphType.castShadow` | 2 | 2 | CreateMorphs, ModifyMorphs |
| `API_MorphType.receiveShadow` | 2 | 2 | CreateMorphs, ModifyMorphs |
| `API_RoofType.u.polyRoof` | 2 | 2 | CreateRoofs, ModifyRoofs |
| `API_DimElem.base.base` | 2 | 3 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions |
| `API_DimensionType.ed_arrowUp` | 2 | 1 | ModifyAssociativeDimensions |
| `API_DimensionType.ed_arrowFill` | 2 | 1 | ModifyAssociativeDimensions |
| `API_ElementMemo.contourIDs` | 2 | 2 | ModifySlabs, ModifyRoofs |
| `API_RoofType.shellBase.topMat` | 2 | 1 | ModifyRoofs |
| `API_RoofType.shellBase.botMat` | 2 | 1 | ModifyRoofs |
| `API_RoofType.shellBase.materialsChained` | 2 | 1 | ModifyRoofs |
| `API_ShellContourData.id` | 2 | 2 | ModifyShells, CreateShells |
| `API_SkylightType.openingBase.reflected` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.oSide` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.refSide` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_SkylightType.openingBase.displayOption` | 2 | 2 | ModifySkylights, CreateSkylights |
| `API_DetailType.detailName` | 2 | 2 | ModifyDetailMarkers, RenameNavigatorItem |
| `API_DetailType.detailIdStr` | 2 | 2 | ModifyDetailMarkers, RenameNavigatorItem |
| `API_Element.railingPost` | 2 | 1 | ModifyRailings |
| `API_Element.railingInnerPost` | 2 | 1 | ModifyRailings |
| `API_Element.railingPanel` | 2 | 1 | ModifyRailings |
| `API_Element.railingBalusterSet` | 2 | 1 | ModifyRailings |
| `API_ObjectType.pos` | 2 | 2 | CreateGridElements, ModifyChangeMarkers |
| `API_LibPart.isTemplate` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPart.isPlaceable` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPart.platformSign` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPartDetails.object.autoHotspot` | 2 | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_LibPartSection.subIdent` | 2 | 2 | GetLibraryPartSection, UpdateLibraryPartSections |
| `API_Plane3D.basePoint` | 2 | 1 | GetCutPolygonsOfElements |
| `API_Plane3D.axisX` | 2 | 1 | GetCutPolygonsOfElements |
| `API_Plane3D.axisY` | 2 | 1 | GetCutPolygonsOfElements |
| `API_Plane3D.axisZ` | 2 | 1 | GetCutPolygonsOfElements |
| `API_NavigatorSet.wantsExtraInfo` | 2 | 2 | PublishPublisherSet, GetPublisherSets |
| `API_NavigatorItem.customUiId` | 2 | 2 | CreateViewsInViewMap, RenameNavigatorItem |
| `API_RegularizedPoly.needVertexAncestry` | 2 | 2 | RegularizePolygons, RegularizePolylines |
| `API_RegularizedPoly.needEdgeAncestry` | 2 | 2 | RegularizePolygons, RegularizePolylines |
| `API_HotlinkNode.type` | 2 | 2 | CreateHotlinkNodes, MergeFile |
| `API_StoryCmdType.elevation` | 2 | 2 | SetStories, ModifyStory |
| `API_StoryCmdType.dispOnSections` | 2 | 2 | InsertStory, ModifyStory |
| `API_StoryCmdType.height` | 2 | 2 | InsertStory, ModifyStory |
| `API_HotlinkNode.storyRangeType` | 2 | 2 | CreateHotlinkNodes, MergeFile |
| `API_HotlinkNode.refFloorInd` | 2 | 2 | CreateHotlinkNodes, MergeFile |
| `API_Variant.type` | 2 | 3 | SetPropertyValuesOfElements, CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_PropertyGroup.guid` | 2 | 2 | DeletePropertyGroups, UpdatePropertyGroups |
| `API_PropertyDefinition.groupGuid` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_SingleEnumerationVariant.displayVariant.type` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_SingleEnumerationVariant.keyVariant.type` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_SingleEnumerationVariant.keyVariant.guidValue` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_SingleEnumerationVariant.nonLocalizedValue` | 2 | 2 | CreatePropertyDefinitions, UpdatePropertyDefinitions |

## 6. Every struct: fields, writers, readers (317)

| Struct | Fields | Written by (commands) | Read only by (commands) | Fields with 2+ writer functions | Writer commands |
|---|---|---|---|---|---|
| `API_Attribute` | 88 | 189 | 1 | 8 | Set3DCutPlanes, Get3DCutPlanes, Get3DDocumentSettings, Set3DDocumentSettings, CreateAnalyticalSupports, CreateAnalyticalLinks, GetAttributesByType, ImportAttributesFromProject, GetBuildingMaterialPhysicalProperties, GetLayerCombinations, GetCurrentLayerCombination, ActivateLayerCombination, GetLines, GetFills, GetZoneCategories, GetMEPSystems, GetPenTables, GetCurrentPenTable, GetProfiles, GetComposites, GetSurfaces, GetLayers, GetBuildingMaterials, DeleteAttributes, MoveAttributesAndFolders, CreateFills, CreatePenTables, ModifyPens, ModifyLayers, CreateProfiles, CreateComposites, GetFontsByName, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetLayerOfElementDefaults, SetLayerOfElementDefaults, RenameAttributes, DuplicateAttributes, GetProfileValuesOfElements, SetClassificationsOfElements, GetDefaultDesignOption, PickAttribute, CreateDrawings, ChangeDrawingLink, GetModelSummary, GetElementTable, GetDetailsOfElements, SetDetailsOfElements, UpdateZones, MoveElements, CopyElementsToDatabase, ElevateElements, RotateElements, MirrorElements, CopyElements, RotateCopyElements, SplitElements, ScaleElements, AlignElements, DistributeElements, Get3DGeometryOfElements, GetRoofPlanes, DeleteElements, GetQuantitiesOfElements, GetSurfaceQuantitiesOfElements, ModifyZones, ModifyPolylines, ModifyHatches, ModifyObjects, ModifyLamps, ModifyTexts, ModifyLabels, CreateRailingsFromPolyline, ModifyAngleDimensions, ModifyLevelDimensions, MeasureTexts, SetElementFields, SetGDLParametersOfElements, SetZoneStampOfDefaults, ModifyRadialDimensions, ModifyStairs, CreateWindows, CreateDoors, CreateOpenings, GetOpeningDetails, CreateMorphs, CreateRoofs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyCurtainWallClasses, ModifyRoofs, ModifyShells, GetDimensionData, ModifyColumns, ModifyWindows, ModifyDoors, ModifySkylights, ModifyOpenings, ModifyMorphs, CreateSections, ModifySections, CreateElevations, GetSectionsAndElevationsDetails, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails, CreateInteriorElevations, ModifyMeshes, GetOpeningFloorPlanParameters, GetOpeningDefault, SetOpeningDefault, PlaceOpenings, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, ModifyRailings, GetGraphicalOverrideStyleOfElements, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, CreateGridElements, CreateKeynoteLabels, GetMEPRoutingElements, GetMEPPorts, GetMEPDistributionSystems, CreateMEPRoutingElements, CreateMEPElements, ModifyMEPRoutingElements, GetMEPSystemGroups, CreateMEPPhysicalSystems, ModifyMEPPhysicalSystems, GetMEPToolDefaults, RebuildMEPRoutingElements, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, ResolveNames, GetModelViewOptions, GetViewOptions, GetViewSettings, SetViewSettings, SetElementNotificationClient, GetProjectPreferences, CreateHotlinkInstances, ChangeHotlinkInstances, CreateChangeMarkers, ModifyChangeMarkers, CreateBuildingMaterials, CreateLayers, CreateLayerCombinations, CreateLines, CreateZoneCategories, CreateMEPSystems, CreateSurfaces, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, GetAttributeIndexes |
| `API_Element` | 96 | 162 | 6 | 13 | GetCameras, CreateCameras, ModifyCameras, GetAnalyticalLoads, GetElementFromUser, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetProfileValuesOfElements, CreateDrawings, ChangeDrawingLink, GetDrawingPrimitivesOfElements, GetModelSummary, GetPropertyValueSummary, GetElementTable, GetSectionElements, GetElementsInDrawOrder, GetElementsByType, GetAllElements, GetDetailsOfElements, SetDetailsOfElements, GetSelectedElements, ChangeSelectionOfElements, GetSubelementsOfHierarchicalElements, GetRailingSegmentPatterns, GetCollisions, SplitElements, ScaleElements, GetRoofPlanes, DeleteElements, GetElementsByCriteria, ModifyZones, ModifyPolylines, ModifyHatches, ModifyObjects, ModifyLamps, ModifyTexts, ModifyPictures, ModifyLabels, ChangeTextContent, CreateRailingsFromPolyline, ModifyAngleDimensions, ModifyLevelDimensions, GetElementFields, SetElementFields, GetGDLParametersOfElements, SetGDLParametersOfElements, SetMarkerLibraryPartOfElements, ChangeLibraryPartOfElements, GetCalculatedParametersOfCurtainWallSubElements, GetHotspotsOfElements, RunParameterScriptOfElements, ModifyRadialDimensions, ModifyStairs, RecreateStairs, RecreateRailings, RecreateCurtainWalls, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateZones, RecreateAngleDimensions, RecreateSkylights, CreateOpenings, CreateMorphs, CreateRoofs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, ModifyWalls, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyCurtainWallFrames, ModifyCurtainWallPanels, ModifyCurtainWallClasses, ModifyRoofs, ModifyShells, GetDimensionData, ModifyColumns, ModifyWindows, ModifyDoors, ModifySkylights, ModifyOpenings, ModifyMorphs, CreateSections, ModifySections, CreateElevations, GetSectionsAndElevationsDetails, SetSectionsAndElevationsDetails, SetInteriorElevationsDetails, CreateInteriorElevations, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, ModifyRailings, ApplyFavoritesToElements, GetGridElements, GetUnusedLibraryParts, GetLibraryPartScripts, CopyLibraryParts, CreateLibraryPartFromElements, GetMEPRoutingElements, CreateMEPRoutingElements, CreateMEPElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements, GetSurfaceTypesOfElements, SetActiveRenovationFilter, RenameNavigatorItem, SetElementNotificationClient, InsertStory, DeleteStory, ChangeHotlinkInstances, UpdateHotlinks, ChangeHotlinkNodes, GetRevisionChangesOfElements, CreateChangeMarkers, ModifyChangeMarkers, CreateColumns, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, CreateSlabs, CreateHotspots, CreatePictures, CreateMeshes, CreateCameraSets, CreateAnalyticalSupports, CreateAnalyticalLinks, CreateAnalyticalLoads, GetDefaultDesignOption, SolveStairBaseline, GetGridElementDefaults, CreateGridElements, CreateKeynoteLabels, CreateHotlinkInstances, MergeFile, SetLayerOfElementDefaults |
| `API_Elem_Head` | 12 | 131 | 9 | 3 | ShowElementsIn3D, GetAnalyticalMemberTypesOfElements, CreateAnalyticalLoads, GetElementFromUser, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetClassificationsOfElements, GetClassificationItemVisibility, GetDrawingPrimitivesOfElements, GetShapePrimitivesOfElements, GetModelSummary, GetPropertyValueSummary, GetElementTable, GetSectionElements, GetElementsInDrawOrder, GetDetailsOfElements, SetDetailsOfElements, ChangeSelectionOfElements, GetSubelementsOfHierarchicalElements, GetRailingSegmentPatterns, GetConnectedElements, GetRelationsOfElements, LinkElements, UnlinkElements, GetLinksOfElements, GetZoneReductions, UpdateZones, MoveElements, ElevateElements, RotateElements, MirrorElements, SplitElements, FilterElements, Get3DBoundingBoxes, Get2DBoundingBoxes, GetLibPartTransformations, GetSnapPointsOfElements, GetPolygonVertexIdsOfElements, ConvertRevealOffsets, Get3DGeometryOfElements, GetSkylightHolePolygons, GetVisibleSkinStatus, TriangulatePolygonsOfElements, DeleteUserDataOfElements, GetTextureCoordinates, GetQuantitiesOfElements, GetSurfaceQuantitiesOfElements, GetCurtainWallAbsoluteBottoms, GetElementsByCriteria, CreateRailingsFromPolyline, ModifyLevelDimensions, SetMarkerParametersOfElements, SetMarkerLibraryPartOfElements, CreateGroups, GetURLReferencesOfElements, SetURLReferencesOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateSkylights, CreateOpenings, CreateInteriorElevations, CreateFavoritesFromElements, UpdateFavoritesFromElements, GetGridElements, GetUnusedLibraryParts, GetLibraryPart2DPrimitives, GetMEPElements, GetMEPElementDetails, TransferMEPSettings, GetElementConnections, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements, GetDrawingContentBoxes, SetElementNotificationClient, GetSplineMaxDistances, SetStories, InsertStory, DeleteStory, SaveAsModuleFile, GetHotlinkOwnersOfElements, GetHotlinkProxyElementTable, ReserveElements, ReleaseElements, GetReservationStatusOfElements, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, SetLayerOfElementDefaults, ApplyFavoritesToElements, CreateMEPRoutingElements, RebuildMEPRoutingElements, ChangeHotlinkInstances, ScaleElements, ModifyTexts, ModifyBeams, ModifySlabs, ModifyCurtainWalls, ModifyColumns, ModifyMeshes, ModifyRailings, CreateMEPElements, ModifyMEPRoutingElements |
| `API_ElementMemo` | 96 | 62 | 36 | 11 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, SplitElements, RecreateZones, ModifySlabs, ModifyCurtainWalls, ModifyRoofs, CreateChangeMarkers, ModifyPictures, CreateRailingsFromPolyline, RecreateStairs, RecreateRailings, RecreateCurtainWalls, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateAngleDimensions, RecreateSkylights, CreateMorphs, CreateRoofs, ModifyShells, RebuildMEPRoutingElements, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, ModifyMeshes, CreateInteriorElevations, CreateSections, CreateElevations, SetGDLParametersOfElements, ChangeLibraryPartOfElements, SetZoneStampOfDefaults, CreateWallThicknessDimensions, CreateKeynoteLabels |
| `API_DatabaseInfo` | 8 | 55 | 27 | 2 | ChangeWindow, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout, SetLayoutSettings, GetStoryControlPrimitives, GetSectionElements, GetDetailsOfElements, CopyElementsToDatabase, Get3DGeometryOfElements, GetModelExtent, ModifyPolylines, ModifyHatches, ModifyPictures, CreateRailingsFromPolyline, ModifyDetailMarkers, GetUnusedLibraryParts, GetDatabases, RenameNavigatorItem, SetStories, InsertStory, DeleteStory, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, GetLayoutSettings |
| `API_LibPart` | 12 | 54 | 5 | 6 | PickLibraryPart, GetDetailsOfElements, GetRailingSegmentPatterns, GetMarkerParametersOfElements, GetGDLParametersOfLibraryParts, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults, CreateSections, CreateDetailMarkers, CreateWorksheetMarkers, ModifyRailings, GetFavoriteSettings, GetFavoriteDefaults, GetGridElementDefaults, GetGridElements, CreateLibraryParts, GetAvailableLibraryParts, GetLibrariesOfLibParts, GetLibraryPartTypeDetails, IsLibraryPartSubtypeOf, GetUnusedLibraryParts, GetLibraryPartDetails, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata, SetLibraryPartParameters, GetLibraryPartScripts, CopyLibraryParts, GetLibraryPartIdentities, GetLibraryPartParameterValues, SetLibraryPartPictureImages, OpenLibraryPartInEditor, GetLibraryPartPictures, SetLibraryPartPictures, GetLibraryPartCustomSection, SetLibraryPartCustomSection, CreateLibraryPart, CreateLibraryPartFromElements, InterpretGDLScript3D, UpdateLibraryPartSections, GetModelViewOptionDetails, GetPropertyObjectsOfElements, GetDescriptorsOfElements, GetLinkedPropertyObjectsOfElements, CreateCurtainWalls, SetMarkerLibraryPartOfElements, AddFilesToEmbeddedLibrary, SearchLibraryParts, CreateWindows, CreateDoors, CreateZoneCategories, CreateLabels, CreateSkylights |
| `API_NavigatorItem` | 12 | 51 | 8 | 6 | ChangeWindow, CreateDetails, CreateWorksheets, Create3DDocuments, GetStoryControlPrimitives, GetSectionElements, CopyElementsToDatabase, ModifyPolylines, ModifyHatches, ModifyPictures, CreateRailingsFromPolyline, CreateViewMapFolder, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, CreateLayout, GetLayoutSettings, SetLayoutSettings, DeleteNavigatorItems, ChangeLayoutSubsetSettings, GetViewSettings, SetViewSettings, GetView2DTransformations, SetViewRotation, CreateViewsInViewMap, MoveNavigatorItem, ReorderNavigatorItems, RenameNavigatorItem |
| `API_NotifyElementType` | 2 | 50 | 0 | 2 | CreateRailingsFromPolyline, RecreateStairs, RecreateRailings, RecreateCurtainWalls, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, RecreateZones, RecreateAngleDimensions, RecreateSkylights, CreateOpenings, CreateMorphs, CreateRoofs, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, CreateSections, CreateElevations, CreateInteriorElevations, PlaceOpenings, CreateDetailMarkers, CreateWorksheetMarkers, CreateChangeMarkers, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights |
| `API_Attr_Head` | 6 | 38 | 2 | 4 | GetUserDataOfAttributes, SetUserDataOfAttributes, DeleteUserDataOfAttributes, RenameAttributes, DuplicateAttributes, GetClassificationsOfAttributes, SetClassificationsOfAttributes, GetClassificationOfAttributesInSystem, GetClassificationItemVisibility, GetPropertyValuesOfAttributes, SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes, SetPropertyValueOfAttributes, GetPropertyDefinitionsOfAttributes, AddPropertyToAttributes, RemovePropertyFromAttributes, DeleteAttributes, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, ModifyLayers, GetFontsByName, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, CreateLabels, CreateTexts, CreateLevelDimensions |
| `API_SubElement` | 8 | 36 | 4 | 3 | CreateRailingsFromPolyline, CreateSections, CreateElevations, CreateInteriorElevations, CreateDetailMarkers, CreateWorksheetMarkers, CreateChangeMarkers, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, SetMarkerLibraryPartOfElements, RecreateWindows, RecreateDoors |
| `API_Favorite` | 29 | 32 | 6 | 1 | DeleteAndReplaceAttributes, CreateRailingsFromPolyline, CreateMorphs, CreateColumns, CreateSlabs, CreateZones, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateHotspots, CreatePictures, CreateHatches, CreateSplines, CreateObjects, CreateLamps, CreateMeshes, CreateRailings, CreateCurtainWalls, CreateLabels, CreateTexts, CreateLevelDimensions, CreateAngleDimensions, CreateRadialDimensions, CreateWalls, CreateBeams, CreateStairs, CreateShells, CreateSkylights, GetFavoriteDetails, ApplyFavoritesToElementDefaults, GetFavoriteSettings |
| `API_PolyArc` | 3 | 32 | 1 | 2 | CreateFills, GetDefaultDesignOption, ChangeDrawingLink, GetDetailsOfElements, SetDetailsOfElements, SplitElements, GetRoofPlanes, ModifyZones, ModifyPolylines, ModifyHatches, CreateRailingsFromPolyline, RecreateZones, CreateRoofs, ModifyWalls, ModifySlabs, ModifyRoofs, ModifyShells, ModifyMeshes, CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, RegularizePolygons, RegularizePolylines, CreateSlabs, CreateZones, CreatePolylines, CreateHatches, CreateMeshes, CreateLabels, CreateWalls, CreateStairs, CreateShells |
| `API_NavigatorSet` | 8 | 26 | 0 | 2 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset, GetLayoutSubsetSettings, ChangeLayoutSubsetSettings, CreateDrawings, ChangeDrawingLink, GetLayoutSettings, SetLayoutSettings, PublishPublisherSet, GetPublisherSets, GetDatabaseIdFromNavigatorItemId, SetViewSettings, GetView2DTransformations, SetViewRotation, CloneProjectMapItemToViewMap, CreateViewsInViewMap, MoveNavigatorItem, RenameNavigatorItem, DeleteNavigatorItems, ReorderNavigatorItems, GetNavigatorItemTree, GetSchedules |
| `API_RGBColor` | 3 | 19 | 2 | 0 | Create3DStyles, Change3DStyles, SetPens, CreatePenTables, ModifyPens, SetDetailsOfElements, GetRoomImage, ModifyHatches, ModifyObjects, ModifyLamps, CreateGraphicalOverrideRule, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, SetGhostStorySettings, CreateZoneCategories, CreateSurfaces, CreateHatches, CreateObjects, CreateLamps |
| `API_FontType` | 2 | 19 | 0 | 1 | GetFontsByName, GetDetailsOfElements, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions, GetDimensionData, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, CreateLabels, CreateTexts, CreateLevelDimensions |
| `API_Coord` | 2 | 18 | 70 | 2 | ShowNotificationBubble, CreateProfiles, CreateDrawings, ChangeDrawingLink, GetDetailsOfElements, SplitElements, ModifyHatches, ModifyPictures, ModifyLabels, ModifyWalls, ModifySlabs, ModifyRoofs, CreateLibraryPartFromElements, CreateChangeMarkers, CreatePictures, CreateAngleDimensions, CreateRadialDimensions, ModifyCurtainWalls |
| `API_EditPars` | 9 | 17 | 0 | 6 | SetDetailsOfElements, MoveElements, CopyElementsToDatabase, ElevateElements, RotateElements, MirrorElements, CopyElements, RotateCopyElements, SplitElements, ScaleElements, AlignElements, DistributeElements, ModifyObjects, ModifyLamps, ModifyLabels, CreateObjects, CreateLamps |
| `API_PropertyDefinition` | 17 | 16 | 8 | 2 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetAutoTextName, SetPropertyValuesOfElementDefaults, GetPropertyValuesOfAttributes, SetPropertyValueOfAttributes, CreatePropertyDefinitions, DeletePropertyDefinitions, UpdatePropertyDefinitions, GetPropertyValuesOfElementDefaults, ModifyPropertyValueOfElements, GetPropertyExpressionReferences, CheckPropertyValues, GetPropertyEditability, GetPropertyAvailabilityOfDefaults |
| `API_OverriddenAttribute` | 4 | 15 | 30 | 2 | SetElementFields, SetFieldsOfElementDefaults, ModifyStairs, ModifyWalls, ModifyBeams, ModifySlabs, ModifyRoofs, ModifyShells, ModifyColumns, ModifyMeshes, CreateSlabs, CreateMeshes, CreateWalls, CreateBeams, CreateStairs |
| `API_OverrideRuleGroup` | 2 | 14 | 0 | 2 | CreateGraphicalOverrideRule, CreateGraphicOverrideRules, CreateGraphicOverrideRuleGroups, RenameGraphicOverrideRuleGroups, DeleteGraphicOverrideRuleGroups, MoveGraphicOverrideRules, GetGraphicalOverrideRules, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, ModifyGraphicOverrideRules, DeleteGraphicOverrideRules, GetGraphicOverrideRuleGroups, SetGraphicOverrideRuleOrder, SetGraphicOverrideRuleGroupOrder |
| `API_StoryCmdType` | 6 | 12 | 0 | 5 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories, InsertStory, DeleteStory, ModifyStory, IFCFileOperation, CreateZones, CreateRailings |
| `API_StoryVisibility` | 5 | 12 | 7 | 2 | ModifyStairs, CreateStairs, ModifyObjects, ModifyLamps, ModifyWalls, ModifyBeams, ModifyCurtainWalls, ModifyColumns, ModifyRailings, CreateObjects, CreateLamps, CreateWalls |
| `API_OverrideRule` | 8 | 11 | 1 | 2 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateGraphicalOverrideRule, GetGraphicalOverrideRules, CreateGraphicalOverrideCombination, GetGraphicOverrideRules, ModifyGraphicOverrideRules, MoveGraphicOverrideRules, GetGraphicOverrideRulesByName |
| `API_WindowType` | 43 | 10 | 2 | 13 | ChangeLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, SetGDLParametersOfElements, ModifyWindows, ModifyDoors, ApplyFavoritesToElements, SplitElements |
| `API_AddParType` | 11 | 10 | 18 | 1 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateGridElements, CreateObjects, CreateLamps, CreateLibraryParts |
| `API_HotlinkNode` | 7 | 10 | 0 | 5 | GetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails, GetHotlinks, CreateHotlinkNodes, CreateHotlinkInstances, UpdateHotlinks, ChangeHotlinkNodes, BreakHotlinkNodes, DeleteHotlinkNodes, MergeFile |
| `API_ObjectType` | 34 | 9 | 36 | 6 | ModifyLabels, ModifyDetailMarkers, CreateLabels, CreateGridElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, ModifyObjects, ModifyLamps, ModifyChangeMarkers |
| `API_HatchOrientation` | 10 | 9 | 0 | 1 | SetDetailsOfElements, ModifyHatches, CreateMorphs, ModifySlabs, ModifyRoofs, ModifyShells, ModifyMorphs, CreateSlabs, CreateHatches |
| `API_PolyLineType` | 25 | 8 | 1 | 3 | SetDetailsOfElements, ModifyPolylines, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines, SplitElements |
| `API_Component3D` | 22 | 8 | 0 | 2 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements, Get3DModelCounts, GetTextureCoordinates |
| `API_LineType` | 20 | 8 | 2 | 7 | SetDetailsOfElements, SplitElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines, ModifyPolylines |
| `API_LabelType` | 30 | 7 | 2 | 13 | CreateKeynoteLabels, ModifyLabels, ChangeLibraryPartOfElements, SetDetailsOfElements, CreateLabels, ModifyTexts, CreateTexts |
| `API_ArcType` | 25 | 7 | 2 | 1 | SetDetailsOfElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines, ModifyPolylines |
| `API_SplineType` | 19 | 7 | 1 | 1 | SetDetailsOfElements, CreatePolylines, CreateLineElements, CreateArcs, CreateCircles, CreateSplines, ModifyPolylines |
| `API_Property` | 7 | 7 | 16 | 4 | GetAllProperties, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements, CheckPropertyValues, SearchProperties, GetPropertiesOfToolDefaults, GetPropertyValuesOfElementDefaults |
| `API_Vector3D` | 3 | 7 | 4 | 3 | CopyElementsToDatabase, ModifyLabels, ModifyShells, ModifyObjects, ModifyLamps, CreateObjects, CreateLamps |
| `API_SkylightType` | 34 | 6 | 2 | 9 | ChangeLibraryPartOfElements, RecreateSkylights, ModifySkylights, CreateSkylights, SetGDLParametersOfElements, ApplyFavoritesToElements |
| `API_OpeningBaseType` | 27 | 6 | 1 | 14 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors, ModifySkylights, CreateSkylights |
| `API_TextType` | 19 | 6 | 1 | 7 | GetDetailsOfElements, SetDetailsOfElements, ModifyTexts, CreateTexts, ModifyLabels, CreateLabels |
| `API_AttributeFolder` | 7 | 6 | 3 | 2 | GetAttributesByType, ReindexLayers, ReindexAttributes, DuplicateAttributes, PickAttributeFolder, MoveAttributesAndFolders |
| `API_CoverFillTransformation` | 5 | 6 | 0 | 0 | ModifyBeams, ModifyColumns, SetOpeningDefault, PlaceOpenings, CreateColumns, CreateBeams |
| `API_ClassificationItem` | 4 | 6 | 5 | 1 | CreateClassificationSystems, CreateClassificationItems, DeleteClassificationItems, UpdateClassificationItems, GetClassificationItemParents, GetClassificationItemVisibility |
| `API_ArrowData` | 4 | 6 | 0 | 0 | SetDetailsOfElements, ModifyPolylines, CreatePolylines, CreateLineElements, CreateArcs, CreateSplines |
| `API_WindowInfo` | 2 | 6 | 12 | 1 | ChangeWindow, DeleteElements, GetModelExtent, ModifyStory, SaveProject, IFCFileOperation |
| `API_LinkToSettings` | 2 | 6 | 0 | 1 | ModifyObjects, ModifyLamps, CreateMorphs, ModifyMorphs, CreateObjects, CreateLamps |
| `API_WallType` | 59 | 5 | 7 | 17 | ModifyWalls, CreateWalls, SetDetailsOfElements, SplitElements, ApplyFavoritesToElements |
| `API_ZoneType` | 28 | 5 | 4 | 3 | ChangeLibraryPartOfElements, SetZoneStampOfDefaults, SetDetailsOfElements, ModifyZones, RecreateZones |
| `API_CutPlaneType` | 9 | 5 | 5 | 2 | CreateSections, ModifySections, CreateElevations, RenameNavigatorItem, SetInteriorElevationsDetails |
| `API_ParagraphType` | 7 | 5 | 1 | 2 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `API_ModelViewOptionsType` | 6 | 5 | 0 | 2 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `API_ParamOwnerType` | 4 | 5 | 0 | 4 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_Coord3D` | 3 | 5 | 51 | 3 | GetArcFromUser, GetDetailsOfElements, GetMEPRoutingElements, GetElementConnections, ChangeHotlinkInstances |
| `API_OverrideCombination` | 2 | 5 | 1 | 1 | CreateGraphicalOverrideCombination, GetGraphicOverrideCombinations, ModifyGraphicOverrideCombinations, GetActiveGraphicalOverrideCombination, SetActiveGraphicalOverrideCombination |
| `API_LibPartSection` | 2 | 5 | 1 | 2 | CreateLibraryParts, CreateLibraryPartFromElements, InterpretGDLScript3D, GetLibraryPartSection, UpdateLibraryPartSections |
| `API_DrawingType` | 57 | 4 | 1 | 9 | CreateDrawings, ChangeDrawingLink, SetDetailsOfElements, RenameNavigatorItem |
| `API_StairType` | 57 | 4 | 2 | 2 | RecreateStairs, ModifyStairs, CreateStairs, ApplyFavoritesToElements |
| `API_BeamType` | 50 | 4 | 2 | 3 | ScaleElements, ModifyBeams, SplitElements, CreateBeams |
| `API_DimensionType` | 42 | 4 | 10 | 2 | CreateWallThicknessDimensions, CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, ModifyAssociativeDimensions |
| `API_HatchType` | 27 | 4 | 2 | 11 | SetDetailsOfElements, ModifyHatches, CreateHatches, SplitElements |
| `API_DimElem` | 25 | 4 | 1 | 1 | CreateAssociativeDimensions, CreateAssociativeDimensionsOnSection, CreateWallThicknessDimensions, ModifyAssociativeDimensions |
| `API_DetailType` | 19 | 4 | 1 | 3 | CreateDetailMarkers, CreateWorksheetMarkers, ModifyDetailMarkers, RenameNavigatorItem |
| `API_AttributeDefExt` | 18 | 4 | 11 | 0 | CreateFills, CreatePenTables, CreateProfiles, CreateComposites |
| `API_LayoutInfo` | 14 | 4 | 0 | 4 | CreateLayout, SetLayoutSettings, GetLayoutSettings, RenameNavigatorItem |
| `API_AssemblySegmentData` | 13 | 4 | 3 | 9 | ModifyBeams, CreateColumns, CreateBeams, ApplyFavoritesToElements |
| `API_ElevationType` | 9 | 4 | 5 | 2 | CreateSections, ModifySections, CreateElevations, RenameNavigatorItem |
| `API_NavigatorAddOnViewPointData` | 7 | 4 | 0 | 1 | DeleteNavigatorItems, GetAddOnViewpoints, ChangeAddOnViewpoints, CreateAddOnViewpoints |
| `API_ChangeParamType` | 5 | 4 | 0 | 4 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `API_GetParamsType` | 3 | 4 | 2 | 1 | SetGDLParametersOfElements, SetMarkerParametersOfElements, CreateWindows, CreateDoors |
| `API_VerticalLink` | 2 | 4 | 0 | 0 | CreateWindows, CreateDoors, ModifyWindows, ModifyDoors |
| `API_AssemblySegmentCutData` | 2 | 4 | 0 | 0 | ModifyBeams, ModifyColumns, CreateColumns, CreateBeams |
| `API_FileSavePars` | 2 | 4 | 0 | 2 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `API_ColumnType` | 44 | 3 | 1 | 3 | ModifyColumns, ApplyFavoritesToElements, CreateColumns |
| `API_AngleDimensionType` | 30 | 3 | 1 | 1 | RecreateAngleDimensions, ModifyAngleDimensions, CreateAngleDimensions |
| `API_RadialDimensionType` | 22 | 3 | 0 | 2 | GetDetailsOfElements, ModifyRadialDimensions, CreateRadialDimensions |
| `API_PerspPars` | 14 | 3 | 2 | 7 | CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `API_HotlinkType` | 11 | 3 | 3 | 4 | CreateHotlinkInstances, ChangeHotlinkInstances, MergeFile |
| `API_Pen` | 7 | 3 | 0 | 1 | GetPens, SetPens, CreatePenTables |
| `API_OpeningType` | 7 | 3 | 0 | 2 | SetDetailsOfElements, ModifyOpenings, CreateOpenings |
| `API_ClassificationSystem` | 6 | 3 | 2 | 2 | CreateClassificationSystems, DeleteClassificationSystems, UpdateClassificationSystems |
| `API_Variant` | 6 | 3 | 3 | 1 | CreatePropertyDefinitions, UpdatePropertyDefinitions, SetPropertyValuesOfElements |
| `API_3DProjectionInfo` | 5 | 3 | 1 | 2 | Set3DProjectionSettings, CreateCameraSets, ModifyCameraSets |
| `API_UserData` | 4 | 3 | 3 | 4 | SetElementUserData, SetUserDataOfGroups, CreateElementSets |
| `API_ModelViewOptions_Head` | 3 | 3 | 0 | 1 | GetMissingAttributes, FindModelViewOption, GetModelViewOptionDetails |
| `API_ElemCategoryValue` | 2 | 3 | 3 | 1 | SetCategoryValuesOfElements, CreateRailingsFromPolyline, CreateRailings |
| `API_MeshType` | 48 | 2 | 1 | 0 | ModifyMeshes, CreateMeshes |
| `API_StairLayoutData` | 34 | 2 | 0 | 0 | ModifyStairs, CreateStairs |
| `API_ShellType` | 32 | 2 | 2 | 1 | ModifyShells, CreateShells |
| `API_SlabType` | 31 | 2 | 2 | 1 | ModifySlabs, CreateSlabs |
| `API_LevelDimensionType` | 24 | 2 | 9 | 0 | GetDetailsOfElements, ModifyLevelDimensions |
| `API_CWPanelType` | 24 | 2 | 33 | 4 | ModifyCurtainWallPanels, ModifyCurtainWallClasses |
| `API_StairStructureType` | 23 | 2 | 1 | 0 | ModifyStairs, CreateStairs |
| `API_PictureType` | 20 | 2 | 1 | 10 | ModifyPictures, CreatePictures |
| `API_CWFrameType` | 18 | 2 | 34 | 4 | ModifyCurtainWallFrames, ModifyCurtainWallClasses |
| `API_CameraType` | 17 | 2 | 1 | 1 | CreateCameras, ModifyCameras |
| `API_GhostRecord` | 16 | 2 | 0 | 1 | DeleteGhostRecords, SetGhostStorySettings |
| `API_RoofType` | 16 | 2 | 3 | 5 | CreateRoofs, ModifyRoofs |
| `API_InteriorElevationType` | 15 | 2 | 1 | 0 | SetInteriorElevationsDetails, CreateInteriorElevations |
| `API_MorphType` | 15 | 2 | 0 | 5 | CreateMorphs, ModifyMorphs |
| `API_MonolithStairStructData` | 14 | 2 | 0 | 0 | ModifyStairs, CreateStairs |
| `API_ChangeMarkerType` | 13 | 2 | 2 | 3 | CreateChangeMarkers, ModifyChangeMarkers |
| `API_RevolvedShellData` | 13 | 2 | 1 | 5 | ModifyShells, CreateShells |
| `API_CamSetType` | 11 | 2 | 2 | 1 | ModifyCameraSets, CreateCameraSets |
| `API_StairRulesData` | 10 | 2 | 0 | 10 | ModifyStairs, CreateStairs |
| `API_LibPartDetails` | 8 | 2 | 1 | 1 | CreateLibraryParts, CreateLibraryPartFromElements |
| `API_GetPointType` | 7 | 2 | 3 | 1 | GetPointFromUser, GetElementFromUser |
| `API_GetLineType` | 7 | 2 | 0 | 2 | GetLineFromUser, GetArcFromUser |
| `API_RoofSegmentData` | 7 | 2 | 6 | 0 | CreateRoofs, ModifyRoofs |
| `API_StairStructureDrainingData` | 7 | 2 | 1 | 0 | ModifyStairs, CreateStairs |
| `API_Beam_Hole` | 7 | 2 | 1 | 0 | ModifyBeams, CreateBeams |
| `API_RegularizedPoly` | 7 | 2 | 0 | 2 | RegularizePolygons, RegularizePolylines |
| `API_CWSegmentPatternCellData` | 6 | 2 | 1 | 0 | ModifyCurtainWalls, CreateCurtainWalls |
| `API_SingleEnumerationVariant` | 6 | 2 | 0 | 4 | CreatePropertyDefinitions, UpdatePropertyDefinitions |
| `API_RuledShellData` | 5 | 2 | 1 | 3 | ModifyShells, CreateShells |
| `API_OpeningExtrusionParameters` | 5 | 2 | 1 | 1 | CreateOpenings, ModifyOpenings |
| `API_PropertyGroup` | 5 | 2 | 1 | 1 | DeletePropertyGroups, UpdatePropertyGroups |
| `API_CWallComponent` | 4 | 2 | 4 | 1 | ImportAttributesFromProject, CreateComposites |
| `API_StairHeadroomData` | 4 | 2 | 0 | 0 | ModifyStairs, CreateStairs |
| `API_LibraryInfo` | 4 | 2 | 0 | 0 | SetLibraries, AddLibraries |
| `API_AttributeUserData` | 3 | 2 | 1 | 2 | SetUserDataOfAttributes, DeleteUserDataOfAttributes |
| `API_ShapePrimsParams` | 3 | 2 | 0 | 3 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `API_SideStairStructData` | 3 | 2 | 0 | 0 | ModifyStairs, CreateStairs |
| `API_OverriddenFillType` | 3 | 2 | 0 | 0 | CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `API_Point` | 2 | 2 | 1 | 2 | ShowNotificationBubble, ScreenToModel |
| `API_CWallLineComponent` | 2 | 2 | 1 | 1 | ImportAttributesFromProject, CreateComposites |
| `API_ElemDifferenceGeneratorState` | 2 | 2 | 0 | 2 | CaptureElementState, GetElementChangesSince |
| `API_StairStructureComponentSettingsVisibility` | 2 | 2 | 1 | 0 | ModifyStairs, CreateStairs |
| `API_EdgeTrim` | 2 | 2 | 1 | 0 | ModifySlabs, ModifyRoofs |
| `API_OverriddenPen` | 2 | 2 | 2 | 0 | SetElementFields, SetFieldsOfElementDefaults |
| `API_ShellContourData` | 2 | 2 | 0 | 1 | ModifyShells, CreateShells |
| `API_OverriddenSurfaceType` | 2 | 2 | 0 | 0 | CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `API_CurtainWallType` | 56 | 1 | 36 | 1 | ModifyCurtainWalls |
| `API_RailingType` | 33 | 1 | 3 | 0 | ModifyRailings |
| `API_NavigatorView` | 27 | 1 | 5 | 0 | SetViewSettings |
| `API_RailingBalusterSetType` | 21 | 1 | 1 | 1 | ModifyRailings |
| `API_RailingNodeType` | 20 | 1 | 1 | 0 | ModifyRailings |
| `API_ShellBaseType` | 18 | 1 | 3 | 0 | ModifyRoofs |
| `API_RailingSegmentType` | 17 | 1 | 2 | 0 | ModifyRailings |
| `API_GeoLocation` | 17 | 1 | 1 | 0 | SetGeoLocation |
| `API_StairPolylineVertexData` | 15 | 1 | 1 | 0 | CreateStairs |
| `API_DocumentFrom3DDefaults` | 13 | 1 | 1 | 0 | SetDocumentFrom3DDefaults |
| `API_RailingPanelType` | 12 | 1 | 1 | 0 | ModifyRailings |
| `API_RailingPatternType` | 12 | 1 | 3 | 0 | ModifyRailings |
| `API_SectionSegment` | 12 | 1 | 8 | 0 | SetInteriorElevationsDetails |
| `API_ExtrudedShellData` | 12 | 1 | 1 | 0 | CreateShells |
| `API_NoteType` | 11 | 1 | 1 | 0 | ModifyAssociativeDimensions |
| `API_LineItems` | 10 | 1 | 1 | 0 | CreateLines |
| `API_SFill_Arc` | 10 | 1 | 1 | 0 | CreateFills |
| `API_RailingInnerPostType` | 10 | 1 | 1 | 0 | ModifyRailings |
| `API_RailingRailType` | 9 | 1 | 1 | 4 | ModifyRailings |
| `API_TextLinePars` | 9 | 1 | 0 | 0 | MeasureTexts |
| `API_3DWindowInfo` | 8 | 1 | 0 | 0 | Set3DWindowSettings |
| `API_GetArcType` | 8 | 1 | 0 | 0 | GetArcFromUser |
| `API_RailingHandrailType` | 8 | 1 | 1 | 0 | ModifyRailings |
| `API_RailingFrameData` | 8 | 1 | 0 | 0 | ModifyRailings |
| `API_IFCClassificationReference` | 8 | 1 | 0 | 0 | SetIFCClassificationReferencesOfElements |
| `API_PlaceInfo` | 8 | 1 | 1 | 0 | GetSunSettings |
| `API_GetPolyType` | 7 | 1 | 0 | 0 | GetPolygonFromUser |
| `API_PenType` | 7 | 1 | 1 | 0 | CreatePenTables |
| `API_RunType` | 7 | 1 | 4 | 0 | CreateLabels |
| `API_SelectionInfo` | 7 | 1 | 7 | 0 | SetMarquee |
| `API_CWContourData` | 7 | 1 | 0 | 0 | ModifyCurtainWalls |
| `API_IFCProperty` | 7 | 1 | 1 | 0 | SetIFCPropertiesOfElements |
| `API_IOParams` | 7 | 1 | 0 | 0 | IFCFileOperation |
| `API_3DCutPlanesInfo` | 6 | 1 | 1 | 0 | Set3DCutPlanes |
| `API_3DCutShapeType` | 6 | 1 | 0 | 0 | Set3DCutPlanes |
| `API_AxonoPars` | 6 | 1 | 1 | 0 | Set3DProjectionSettings |
| `API_MimePicture` | 6 | 1 | 0 | 0 | ConvertImages |
| `API_RailingPostType` | 6 | 1 | 1 | 0 | ModifyRailings |
| `API_Box3D` | 6 | 1 | 7 | 0 | AlignElements |
| `API_RoomImage` | 6 | 1 | 0 | 0 | GetRoomImage |
| `API_TexCoordPars` | 6 | 1 | 0 | 0 | GetTextureCoordinates |
| `API_GetParamValuesType` | 6 | 1 | 0 | 0 | GetGDLParametersOfElements |
| `API_TestSplineFit` | 6 | 1 | 0 | 0 | GetSplineMaxDistances |
| `API_PivotPolyEdgeData` | 5 | 1 | 7 | 0 | ModifyRoofs |
| `API_ToolBoxItem` | 5 | 1 | 4 | 0 | OpenSettingsDialog |
| `API_ElemSearchPars` | 5 | 1 | 0 | 0 | GetElementAtCoordinate |
| `API_ContentPars` | 5 | 1 | 0 | 0 | ChangeTextContent |
| `API_OverrideRuleStyle` | 5 | 1 | 0 | 0 | CreateGraphicalOverrideRule |
| `API_FileOpenPars` | 5 | 1 | 0 | 0 | OpenProject |
| `API_SavePars_Archive` | 5 | 1 | 0 | 0 | SaveProjectAsArchive |
| `API_SavePars_Ifc` | 5 | 1 | 0 | 0 | IFCFileOperation |
| `API_AnalyticalCurve` | 4 | 1 | 0 | 0 | CreateAnalyticalLoads |
| `API_PrintPars` | 4 | 1 | 1 | 0 | PrintView |
| `API_Box` | 4 | 1 | 6 | 0 | SetZoom |
| `API_ObjectSettingsPars` | 4 | 1 | 0 | 0 | PickLibraryPart |
| `API_RailingToprailType` | 4 | 1 | 1 | 0 | ModifyRailings |
| `API_ShellShapeData` | 4 | 1 | 0 | 0 | ModifyShells |
| `API_RailingDistributionData` | 4 | 1 | 0 | 0 | ModifyRailings |
| `API_Plane3D` | 4 | 1 | 0 | 4 | GetCutPolygonsOfElements |
| `API_SavePars_Picture` | 4 | 1 | 0 | 0 | SaveCurrentWindowAsImage |
| `API_RendImage` | 4 | 1 | 0 | 0 | PhotoRender |
| `API_RVMIssue` | 4 | 1 | 3 | 0 | ModifyRevisionIssues |
| `API_DimensionStandards_Head` | 4 | 1 | 0 | 0 | FindDimensionStandard |
| `API_AnalyticalVaryingSegment` | 3 | 1 | 0 | 0 | CreateElementsFromAnalyticalMembers |
| `API_LayerStat` | 3 | 1 | 2 | 1 | CreateLayerCombinations |
| `API_Polygon` | 3 | 1 | 5 | 0 | CreateFills |
| `API_HotspotType` | 3 | 1 | 2 | 0 | SetDetailsOfElements |
| `API_CollisionDetectionSettings` | 3 | 1 | 0 | 0 | GetCollisions |
| `API_VisualOverriddenImage` | 3 | 1 | 0 | 0 | GetElementPreviewImage |
| `API_PolyRoofData` | 3 | 1 | 0 | 0 | ModifyRoofs |
| `API_MarkUpType` | 3 | 1 | 0 | 0 | CreateIssue |
| `API_OpenLibPartInfo` | 3 | 1 | 0 | 0 | OpenLibraryPartInEditor |
| `API_DimensionStandardsType` | 3 | 1 | 0 | 0 | GetDimensionStandards |
| `API_ModulData` | 3 | 1 | 1 | 0 | StoreModulData |
| `API_PhotoRenderPars` | 3 | 1 | 0 | 0 | PhotoRender |
| `API_GridType` | 3 | 1 | 0 | 0 | SetGridSettings |
| `API_StairPolylineEdgeData` | 3 | 1 | 0 | 0 | CreateStairs |
| `API_PictureHandle` | 2 | 1 | 0 | 0 | ConvertImages |
| `API_IFCTranslatorIdentifier` | 2 | 1 | 1 | 0 | ImportIssuesFromBCF |
| `API_Quantities` | 2 | 1 | 0 | 2 | GetQuantitiesOfElements |
| `API_IFCAttribute` | 2 | 1 | 0 | 0 | SetIFCAttributesOfElements |
| `API_PublishPars` | 2 | 1 | 0 | 0 | PublishPublisherSet |
| `API_UIStructureDisplay` | 2 | 1 | 1 | 0 | SetStructureDisplay |
| `API_WorksheetType` | 2 | 1 | 0 | 0 | RenameNavigatorItem |
| `API_NewProjectPars` | 2 | 1 | 0 | 0 | NewProject |
| `API_RoofRelation` | 1 | 1 | 0 | 0 | GetRelationsOfElements |
| `API_QuantityPar` | 1 | 1 | 0 | 1 | GetQuantitiesOfElements |
| `API_DatabaseUnId` | 1 | 1 | 0 | 0 | GetCurrentRevisionChangesOfLayouts |
| `API_StairMonolithStructureSymbolData` | 23 | 0 | 1 | 0 |  |
| `API_StairModelViewOptions` | 21 | 0 | 4 | 0 |  |
| `API_OnScreenViewOptions` | 19 | 0 | 2 | 0 |  |
| `API_UniformAttributeOptions` | 18 | 0 | 4 | 0 |  |
| `API_CWSegmentType` | 18 | 0 | 2 | 0 |  |
| `API_RailingModelViewOptions` | 13 | 0 | 4 | 0 |  |
| `API_StairTreadType` | 13 | 0 | 3 | 0 |  |
| `API_ProjectNoteInfo` | 13 | 0 | 2 | 0 |  |
| `API_DimensionPrefs` | 13 | 0 | 1 | 0 |  |
| `API_PerspCamPars` | 12 | 0 | 1 | 0 |  |
| `API_StairRiserType` | 11 | 0 | 1 | 0 |  |
| `API_WallRelation` | 10 | 0 | 1 | 0 |  |
| `API_SubSet` | 9 | 0 | 1 | 0 |  |
| `API_BeamSegmentType` | 9 | 0 | 1 | 0 |  |
| `API_ProjectInfo` | 8 | 0 | 73 | 0 |  |
| `API_SunInfo` | 8 | 0 | 1 | 0 |  |
| `API_AnalyticalLink_Settings` | 7 | 0 | 3 | 0 |  |
| `API_AttributeDef` | 7 | 0 | 5 | 0 |  |
| `API_GhostStoryType` | 7 | 0 | 1 | 0 |  |
| `API_AnalyticalLoadCombination` | 6 | 0 | 2 | 0 |  |
| `API_AnalyticalEdgeLoad_Settings` | 6 | 0 | 2 | 0 |  |
| `API_AnalyticalPointLoad_Settings` | 6 | 0 | 2 | 0 |  |
| `API_Region` | 6 | 0 | 1 | 0 |  |
| `API_AssemblySegmentSchemeData` | 6 | 0 | 1 | 0 |  |
| `API_AnalyticalSurfaceLoad_Settings` | 5 | 0 | 2 | 0 |  |
| `API_StoryInfo` | 5 | 0 | 74 | 0 |  |
| `API_MagicWandInfo` | 5 | 0 | 1 | 0 |  |
| `API_Texture` | 5 | 0 | 1 | 0 |  |
| `API_StoryType` | 5 | 0 | 8 | 0 |  |
| `API_ColumnSegmentType` | 5 | 0 | 1 | 0 |  |
| `API_RailingBalusterType` | 5 | 0 | 2 | 0 |  |
| `API_MonolithPartsVisibilityData` | 5 | 0 | 1 | 0 |  |
| `API_StairPolylineData` | 5 | 0 | 1 | 0 |  |
| `API_DrawingLinkInfo` | 5 | 0 | 2 | 0 |  |
| `API_BeamSegmentRelation` | 5 | 0 | 1 | 0 |  |
| `API_BeamRelation` | 5 | 0 | 1 | 0 |  |
| `API_BodyType` | 5 | 0 | 4 | 0 |  |
| `API_SyTran` | 5 | 0 | 1 | 0 |  |
| `API_IFCClassification` | 5 | 0 | 1 | 0 |  |
| `API_UnitConversionData` | 5 | 0 | 1 | 0 |  |
| `API_RoomRelation` | 4 | 0 | 1 | 0 |  |
| `API_Guid` | 4 | 0 | 3 | 0 |  |
| `API_GDLModelViewOptions` | 4 | 0 | 1 | 0 |  |
| `API_CurtainWallModelViewOptions` | 4 | 0 | 3 | 0 |  |
| `API_RefLevelsPrefs` | 4 | 0 | 1 | 0 |  |
| `API_DescriptorRefType` | 4 | 0 | 1 | 0 |  |
| `API_UserInfo` | 4 | 0 | 1 | 0 |  |
| `API_AnalyticalSupport_Settings` | 3 | 0 | 2 | 0 |  |
| `API_SurfaceLoadCustomData` | 3 | 0 | 2 | 0 |  |
| `API_AnalyticalEdgeLoadType` | 3 | 0 | 2 | 0 |  |
| `API_AnalyticalSurfaceLoadType` | 3 | 0 | 2 | 0 |  |
| `API_AnalyticalElemPartId` | 3 | 0 | 1 | 0 |  |
| `API_ServerApplicationInfo` | 3 | 0 | 1 | 0 |  |
| `API_ToolBoxInfo` | 3 | 0 | 1 | 0 |  |
| `API_AttributeFolderContent` | 3 | 0 | 5 | 0 |  |
| `API_ModelViewOptions` | 3 | 0 | 1 | 0 |  |
| `API_AssemblySegmentProfileData` | 3 | 0 | 1 | 0 |  |
| `API_ElemDifference` | 3 | 0 | 1 | 0 |  |
| `API_RoomUpdateParams` | 3 | 0 | 1 | 0 |  |
| `API_DocumentFrom3DType` | 3 | 0 | 3 | 0 |  |
| `API_PgonType` | 3 | 0 | 2 | 0 |  |
| `API_StairStructureComponentSettingsVisibilityOnStory` | 3 | 0 | 2 | 0 |  |
| `API_3DFilterAndCutSettings` | 3 | 0 | 1 | 0 |  |
| `API_3DImageInfo` | 2 | 0 | 2 | 0 |  |
| `API_AM_VisibilitySettings` | 2 | 0 | 1 | 0 |  |
| `API_AnalyticalMemberPartRef` | 2 | 0 | 2 | 0 |  |
| `API_AnalyticalPointLoadType` | 2 | 0 | 1 | 0 |  |
| `API_MiscPrinterInfo` | 2 | 0 | 1 | 0 |  |
| `API_MiscPlotterInfo` | 2 | 0 | 1 | 0 |  |
| `API_ElemCategory` | 2 | 0 | 3 | 0 |  |
| `API_GridMesh` | 2 | 0 | 1 | 0 |  |
| `API_GridMeshPolygon` | 2 | 0 | 1 | 0 |  |
| `API_GridMeshEdge` | 2 | 0 | 1 | 0 |  |
| `API_CWPanelRelation` | 2 | 0 | 1 | 0 |  |
| `API_ElemInfo3D` | 2 | 0 | 8 | 0 |  |
| `API_Neig` | 2 | 0 | 1 | 0 |  |
| `API_UVCoord` | 2 | 0 | 1 | 0 |  |
| `API_ElementQuantity` | 2 | 0 | 1 | 0 |  |
| `API_ElemURLRef` | 2 | 0 | 2 | 0 |  |
| `API_Vector` | 2 | 0 | 3 | 0 |  |
| `API_SafetyPrefs` | 2 | 0 | 1 | 0 |  |
| `API_RenovationStatusType` | 2 | 0 | 1 | 0 |  |
| `API_SharingInfo` | 2 | 0 | 1 | 0 |  |
| `API_Tranmat` | 1 | 0 | 11 | 0 |  |
| `API_AnalyticalLoadGroup` | 1 | 0 | 1 | 0 |  |
| `API_AnalyticalLoadCase` | 1 | 0 | 2 | 0 |  |
| `API_AnalyticalLoadFactor` | 1 | 0 | 2 | 0 |  |
| `API_AnalyticalReleaseType` | 1 | 0 | 1 | 0 |  |
| `API_AnalyticalReleaseDescription` | 1 | 0 | 1 | 0 |  |
| `API_MiscAppInfo` | 1 | 0 | 1 | 0 |  |
| `API_ProtectionInfo` | 1 | 0 | 1 | 0 |  |
| `API_LayoutBook` | 1 | 0 | 3 | 0 |  |
| `API_MeshLevelCoord` | 1 | 0 | 1 | 0 |  |
| `API_ContourEdgeData` | 1 | 0 | 1 | 0 |  |
| `API_ElemType` | 1 | 0 | 1 | 0 |  |
| `API_StairDrainSideNu` | 1 | 0 | 1 | 0 |  |
| `API_ElementConnectionTable` | 1 | 0 | 1 | 0 |  |
| `API_PropertyValue` | 1 | 0 | 1 | 0 |  |
| `API_StairPolylineVertexDat` | 1 | 0 | 1 | 0 |  |

## 7. Commands with no `API_*` field access found (269)

Mostly commands that only call an API function with ids or JSON, work on files, or reach fields through the generic table. Listed so that nothing is silently missing from the analysis.

| Command | File | Archicad API calls |
|---|---|---|
| Get3DStyles | 3DProjectionCommands.cpp | ACAPI_View_Get3DStyleList |
| Get3DWindowSettings | 3DProjectionCommands.cpp | ACAPI_View_Get3DWindowSets |
| SetCurrent3DStyle | 3DProjectionCommands.cpp | ACAPI_View_Get3DStyleList |
| StoreViewSettings | 3DProjectionCommands.cpp | ACAPI_View_StoreViewSettings |
| Get3DStyleDetails | 3DStyleCommands.cpp | ACAPI_View_Get3DStyle |
| GetCurrentAnalyticalModel | AnalyticalCommands.cpp | ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_GetToken |
| UpdateAnalyticalModel | AnalyticalCommands.cpp | ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_Analytical_UpdateAnalyticalModel, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| SetAnalyticalGenerationSettingsToNoRule | AnalyticalCommands.cpp | ACAPI_Analytical_SetGenerationSettingsToNoRule, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| GetAnalyticalModelCheckTypeId | AnalyticalCommands.cpp | ACAPI_Analytical_GetModelCheckTypeId, ACAPI_GetToken |
| GetAnalyticalModelVariation | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetAnalyticalModelVariation, ACAPI_Analytical_GetAnalyticalModelVariation, ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_GetToken |
| GetAnalyticalModel | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetAnalyticalModel, ACAPI_Analytical_GetAnalyticalModel, ACAPI_CreateAttributeIndex, ACAPI_GetToken |
| GetAnalyticalVisibilitySettings | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetVisibilitySettings, ACAPI_Analytical_GetVisibilitySettings, ACAPI_GetToken |
| GetAnalyticalLoadGroups | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetAnalyticalLoadGroup, ACAPI_AnalyticalModel_GetAnalyticalLoadGroups, ACAPI_Analytical_GetAnalyticalLoadGroup, ACAPI_Analytical_GetAnalyticalLoadGroups, ACAPI_GetToken |
| GetAnalyticalLoadCases | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetAllAnalyticalLoadCases, ACAPI_AnalyticalModel_GetAnalyticalLoadCase, ACAPI_AnalyticalModel_GetAnalyticalLoadCases, ACAPI_Analytical_GetAllAnalyticalLoadCases, ACAPI_Analytical_GetAnalyticalLoadCase … +2 |
| GetAnalyticalLoadCombinations | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetAnalyticalLoadCombination, ACAPI_AnalyticalModel_GetAnalyticalLoadCombinations, ACAPI_Analytical_GetAnalyticalLoadCombination, ACAPI_Analytical_GetAnalyticalLoadCombinations, ACAPI_GetToken |
| DeleteAnalyticalLoadGroups | AnalyticalCommands.cpp | ACAPI_CallUndoableCommand |
| DeleteAnalyticalLoadCases | AnalyticalCommands.cpp | ACAPI_CallUndoableCommand |
| DeleteAnalyticalLoadCombinations | AnalyticalCommands.cpp | ACAPI_CallUndoableCommand |
| GetAnalyticalMembers | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetCurveElements, ACAPI_AnalyticalModel_GetSurfaceElements, ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_Analytical_GetCurveElements, ACAPI_Analytical_GetSurfaceElements … +1 |
| GetAnalyticalMemberDetails | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetAnalyticalMemberConnections, ACAPI_AnalyticalModel_GetCurveElements, ACAPI_AnalyticalModel_GetCurveMember, ACAPI_AnalyticalModel_GetSegmentedSurfaceMember, ACAPI_AnalyticalModel_GetSurfaceElements … +9 |
| GetAnalyticalReleases | AnalyticalCommands.cpp | ACAPI_AnalyticalModel_GetAnalyticalRelease, ACAPI_Analytical_GetAnalyticalRelease, ACAPI_Analytical_GetCurrentAnalyticalModel, ACAPI_GetToken |
| GetCustomCurveMemberStretch | AnalyticalCommands.cpp | ACAPI_Analytical_GetCustomCurveMemberStretchValues, ACAPI_GetToken |
| SetCustomCurveMemberStretch | AnalyticalCommands.cpp | ACAPI_Analytical_SetCustomCurveMember, ACAPI_CallUndoableCommand, ACAPI_GetToken |
| GetAppCommands | AppCommandCommands.cpp | - |
| GetAddOnVersion | ApplicationCommands.cpp | - |
| GetArchicadLocation | ApplicationCommands.cpp | - |
| QuitArchicad | ApplicationCommands.cpp | ACAPI_ProjectOperation_Quit |
| GetCurrentWindowDrawingScale | ApplicationCommands.cpp | ACAPI_Drawing_GetDrawingScale |
| RebuildCurrentDatabase | ApplicationCommands.cpp | ACAPI_Database_RebuildCurrentDatabase |
| ShowAlert | ApplicationCommands.cpp | - |
| GetUserGSID | ApplicationCommands.cpp | ACAPI::CreateGSIDObject |
| GetEditModeState | ApplicationCommands.cpp | ACAPI_HierarchicalEditing_IsInBeamEditMode, ACAPI_HierarchicalEditing_IsInColumnEditMode, ACAPI_HierarchicalEditing_IsInCurtainWallEditMode, ACAPI_HierarchicalEditing_IsInEditMode, ACAPI_HierarchicalEditing_IsInStairEditMode |
| GetArchicadVisibility | ApplicationCommands.cpp | - |
| SetArchicadVisibility | ApplicationCommands.cpp | - |
| RunActionCenterChecks | ApplicationCommands.cpp | - |
| RedrawCurrentDatabase | ApplicationCommands.cpp | - |
| Get3DCutawayStatus | ApplicationCommands.cpp | ACAPI::Cutaway::GetCuttingPlane, ACAPI_CuttingPlane_Is3DCutawayEnabled, ACAPI_CuttingPlane_IsCuttingPlanesVisible |
| Set3DCutawayStatus | ApplicationCommands.cpp | ACAPI::Cutaway::GetCuttingPlane, ACAPI_CuttingPlane_Set3DCutawayStatus, ACAPI_CuttingPlane_SetCuttingPlanesVisibility |
| GetCurrentTool | ApplicationCommands.cpp | ACAPI_Environment, ACAPI_Toolbox_GetToolBoxMode |
| SetCurrentTool | ApplicationCommands.cpp | ACAPI_Environment, ACAPI_Toolbox_SetToolBoxMode |
| GetDialogAutoClose | ApplicationCommands.cpp | - |
| SetDialogAutoClose | ApplicationCommands.cpp | - |
| GetUsedAttributes | AttributeCommands.cpp | ACAPI_Database_JsonQuery |
| GetElementsByClassification | ClassificationCommands.cpp | ACAPI_Element_GetElementsWithClassification |
| GetClassificationsOfToolDefaults | ClassificationCommands.cpp | - |
| GetAllClassificationSystems | ClassificationCommands.cpp | ACAPI_Classification_GetClassificationSystems |
| ImportClassificationsXml | ClassificationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Classification_GetClassificationItemChildren, ACAPI_Classification_GetClassificationSystemRootItems, ACAPI_Classification_GetClassificationSystems, ACAPI_Classification_Import |
| GetDesignOptions | DesignOptionCommands.cpp | - |
| GetDesignOptionCombinations | DesignOptionCommands.cpp | - |
| GetElementsOfDesignOptions | DesignOptionCommands.cpp | - |
| GetDesignOptionForElements | DesignOptionCommands.cpp | ACAPI_Element_GetHeader |
| CreateDesignOptionSets | DesignOptionCommands.cpp | ACAPI_CallUndoableCommand |
| CreateDesignOptions | DesignOptionCommands.cpp | ACAPI_CallUndoableCommand |
| GetDesignOptionCombinationOfViews | DesignOptionCommands.cpp | ACAPI::FindViewByGuid, ACAPI::ModelViews::FindViewByGuid |
| SetDesignOptionCombinationOfViews | DesignOptionCommands.cpp | ACAPI::FindViewByGuid, ACAPI::ModelViews::FindViewByGuid, ACAPI_CallUndoableCommand |
| SetDefaultDesignOption | DesignOptionCommands.cpp | ACAPI_CallUndoableCommand |
| CanMoveElementsToDesignOptions | DesignOptionCommands.cpp | ACAPI_Element_GetHeader |
| GenerateDocumentation | DeveloperTools.cpp | - |
| GetCommands | DeveloperTools.cpp | - |
| GetAddOnStartupStatistics | DeveloperTools.cpp | ACAPI_GetOwnResModule, ACAPI_WriteReport |
| TestProgressRing | DeveloperTools.cpp | - |
| PickLibraryPartFile | DialogCommands.cpp | ACAPI_Dialog_OpenLibPartFileDialog, ACAPI_Interface |
| PickPictureFile | DialogCommands.cpp | ACAPI_Dialog_OpenPictureDialog, ACAPI_Interface |
| PickZoneStampOrLabelFile | DialogCommands.cpp | ACAPI_Dialog_OpenOtherObjectDialog, ACAPI_Interface |
| PickLibraryPartSaveLocation | DialogCommands.cpp | ACAPI_Dialog_SaveLibPartFileDialog, ACAPI_Interface, ACAPI_ProjectSettings_GetSpecFolder |
| PickLibraryFolder | DialogCommands.cpp | ACAPI_Environment, ACAPI_LibraryManagement_NewLibDial |
| GetDrawingNumberingGridLines | DocumentCreationCommands.cpp | ACAPI_Drawing_GetNumberingGridLines |
| GetElementCategories | ElementCategoryCommands.cpp | - |
| ReleaseElementState | ElementChangeTrackingCommands.cpp | - |
| GetElementTypeNames | ElementCommands.cpp | ACAPI_Element_GetElemTypeName |
| GetElementsInCreationOrder | ElementCommands.cpp | ACAPI_Database_ChangeCurrentDatabase, ACAPI_Database_GetCurrentDatabase, ACAPI_DrawOrder_CreationOrderGetNext, ACAPI_DrawOrder_DisposeCreationOrderTable, ACAPI_DrawOrder_InitCreationOrderTable … +1 |
| SetElementInfoStrings | ElementCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_ChangeElementInfoString |
| DeselectAll | ElementCommands.cpp | ACAPI_Selection_DeselectAll |
| EditHierarchicalElement | ElementCommands.cpp | ACAPI_HierarchicalEditing_EditHierarchicalElem |
| FinishHierarchicalEditing | ElementCommands.cpp | ACAPI_HierarchicalEditing_CancelHierarchicalElem, ACAPI_HierarchicalEditing_OkHierarchicalElem |
| GetHierarchicalElementOwners | ElementCommands.cpp | ACAPI_HierarchicalEditing_GetHierarchicalElementOwner |
| GetZoneBoundaries | ElementCommands.cpp | - |
| SetZoneLabelingSettings | ElementCommands.cpp | ACAPI::CreateZoneLabelingSettings, ACAPI::Ok |
| GetZoneLabelingSettings | ElementCommands.cpp | ACAPI::CreateZoneLabelingSettings |
| HighlightElements | ElementCommands.cpp | ACAPI_UserInput_ClearElementHighlight, ACAPI_UserInput_SetElementHighlight, ACAPI_View_Redraw |
| LockElements | ElementCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Grouping_Tool |
| UnlockElements | ElementCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Grouping_Tool |
| RefreshElements | ElementCommands.cpp | ACAPI_Element_GetHeader, ACAPI_Element_RefreshElement |
| GetElementFieldDefinitions | ElementFieldCommands.cpp | - |
| UngroupElements | ElementGroupingCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Grouping_GetGroup, ACAPI_Grouping_GetGroupedElems, ACAPI_Grouping_GetRootGroup, ACAPI_Grouping_Tool |
| GetGroupsOfElements | ElementGroupingCommands.cpp | ACAPI_Grouping_GetGroup |
| GetElementsOfGroups | ElementGroupingCommands.cpp | ACAPI_Grouping_GetAllGroupedElems, ACAPI_Grouping_GetGroup, ACAPI_Grouping_GetGroupedElems |
| GetMainGroups | ElementGroupingCommands.cpp | ACAPI_Grouping_GetGroupedElems, ACAPI_Grouping_GetRootGroup |
| GetAllElementsOfGroups | ElementGroupingCommands.cpp | ACAPI_Grouping_GetAllGroupedElems |
| GetAutoGroupMode | ElementGroupingCommands.cpp | ACAPI_View_IsAutoGroupOn |
| GetSuspendGroupsMode | ElementGroupingCommands.cpp | ACAPI_View_IsSuspendGroupOn |
| SetSuspendGroupsMode | ElementGroupingCommands.cpp | ACAPI_Grouping_ChangeSuspendGroup, ACAPI_Grouping_Tool, ACAPI_View_IsSuspendGroupOn |
| DeleteElementSets | ElementGroupingCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ElementSet_Delete, ACAPI_ElementSet_GetData |
| GetElementSetsOfElements | ElementGroupingCommands.cpp | ACAPI_ElementSet_Identify |
| SetOpeningDetails | ExtendedElementCommands.cpp | - |
| SetOpeningFloorPlanParameters | ExtendedElementCommands.cpp | - |
| GetOpeningSymbolParameters | ExtendedElementCommands.cpp | ACAPI::Element::Opening::Get, ACAPI::UniqueID, ACAPI_GetToken |
| SetOpeningSymbolParameters | ExtendedElementCommands.cpp | - |
| GetFavoritesByType | FavoritesCommands.cpp | ACAPI_Favorite_GetNum |
| GetAllFavorites | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager |
| GetFavoritePreviewImage | FavoritesCommands.cpp | ACAPI_Favorite_GetPreviewImage |
| ImportFavorites | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_CallUndoableCommand, ACAPI_Favorite_GetNum, ACAPI_Favorite_Import |
| ExportFavorites | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_Favorite_Export |
| RenameFavorites | FavoritesCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Favorite_Rename |
| DeleteFavorites | FavoritesCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Favorite_Delete |
| SearchFavorites | FavoritesCommands.cpp | ACAPI_Favorite_GetNum |
| GetFavoriteFolders | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager |
| GetFavoriteContents | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_Property_GetPropertyValueString |
| DeleteFavoritesWithManager | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_CallUndoableCommand |
| CreateFavoriteFolder | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_CallCommand |
| RenameFavoriteFolder | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_CallCommand |
| DeleteFavoriteFolder | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_CallCommand |
| ReadFavoritesFile | FavoritesCommands.cpp | ACAPI_DisposeElemMemoHdls, ACAPI_Favorite_Read |
| CreateFavorite | FavoritesCommands.cpp | ACAPI::Element::CreateOpeningDefault, ACAPI::Favorite::GetFavoriteManager, ACAPI_CallUndoableCommand |
| ChangeFavorite | FavoritesCommands.cpp | ACAPI::Element::CreateOpeningDefault, ACAPI::Favorite::GetFavoriteManager, ACAPI_CallUndoableCommand |
| ApplyFavoriteToToolDefault | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager |
| MoveFavoriteFolder | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_CallUndoableCommand |
| MoveFavorites | FavoritesCommands.cpp | ACAPI::Favorite::GetFavoriteManager, ACAPI_CallUndoableCommand |
| DeleteGraphicOverrideCombinations | GraphicOverrideCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_GraphicalOverride_DeleteOverrideCombination |
| GetElementsByIFCIds | IFCCommands.cpp | ACAPI_Element_GetElemListByIFCIdentifier, ACAPI_IFC_IFCGuidToAPIGuid |
| GetIFCTypeOfElements | IFCCommands.cpp | ACAPI_Element_GetHeader, ACAPI_Element_GetIFCType |
| GetIFCPropertiesOfElements | IFCCommands.cpp | ACAPI_Element_GetHeader, ACAPI_Element_GetIFCProperties, ACAPI_Property_GetPropertyValueString |
| GetIFCAttributesOfElements | IFCCommands.cpp | ACAPI_Element_GetHeader, ACAPI_Element_GetIFCAttributes |
| GetIFCExportTranslators | IFCCommands.cpp | ACAPI_IFC_GetIFCExportTranslatorsList |
| RemoveIFCClassificationReferencesOfElements | IFCCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_GetHeader, ACAPI_Element_GetIFCClassificationReferences, ACAPI_Element_RemoveIFCClassificationReference |
| GetIFCAssignments | IFCCommands.cpp | - |
| DeleteIssue | IssueCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Markup_Delete, ACAPI_Markup_GetList |
| GetIssues | IssueCommands.cpp | ACAPI_Markup_GetList |
| AddCommentToIssue | IssueCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Markup_AddComment |
| GetCommentsFromIssue | IssueCommands.cpp | ACAPI_Markup_GetComments |
| AttachElementsToIssue | IssueCommands.cpp | ACAPI_CallUndoableCommand |
| DetachElementsFromIssue | IssueCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Markup_DetachElements |
| GetElementsAttachedToIssue | IssueCommands.cpp | - |
| ExportIssuesToBCF | IssueCommands.cpp | ACAPI_Markup_ExportToBCF, ACAPI_Markup_GetList |
| ImportMarkupsFromPDF | IssueCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Markup_GetList, ACAPI_Markup_ImportFromPDF |
| GetKeynoteTree | KeynoteCommands.cpp | - |
| GetKeynoteAutoTexts | KeynoteCommands.cpp | - |
| CreateKeynoteFolders | KeynoteCommands.cpp | ACAPI_CallUndoableCommand |
| CreateKeynoteItems | KeynoteCommands.cpp | ACAPI_CallUndoableCommand |
| ModifyKeynoteFolders | KeynoteCommands.cpp | ACAPI_CallUndoableCommand |
| ModifyKeynoteItems | KeynoteCommands.cpp | ACAPI_CallUndoableCommand |
| DeleteKeynoteFolders | KeynoteCommands.cpp | ACAPI_CallUndoableCommand |
| DeleteKeynoteItems | KeynoteCommands.cpp | ACAPI_CallUndoableCommand |
| DeleteEmbeddedLibraryItems | LibraryCommands.cpp | ACAPI_LibraryManagement_DeleteEmbeddedLibItem, ACAPI_ProjectOperation_ReloadLibraries, ACAPI_ProjectSettings_GetSpecFolder |
| CreateFolderInEmbeddedLibrary | LibraryCommands.cpp | ACAPI_LibraryManagement_CreateFolderInLibrary, ACAPI_ProjectSettings_GetSpecFolder |
| CopyFilesIntoEmbeddedLibrary | LibraryCommands.cpp | ACAPI_LibraryManagement_CopyFilesIntoLibrary, ACAPI_LibraryManagement_CreateFolderInLibrary, ACAPI_ProjectSettings_GetSpecFolder |
| GetLibraries | LibraryCommands.cpp | ACAPI::Library::GetLibraryManager, ACAPI_LibraryManagement_GetLibraries |
| ReloadLibraries | LibraryCommands.cpp | ACAPI_ProjectOperation_ReloadLibraries |
| GetGDLDate | LibraryCommands.cpp | ACAPI_LibraryManagement_GetGDLDate |
| SetGDLDate | LibraryCommands.cpp | ACAPI_LibraryManagement_ChangeGDLDate |
| CheckLibraries | LibraryCommands.cpp | ACAPI_LibraryManagement_CheckLibraries |
| ResetLibraries | LibraryCommands.cpp | ACAPI_LibraryManagement_ResetLibraries |
| GetMissingLibPartNames | LibraryCommands.cpp | ACAPI_Element_GetHeader, ACAPI_LibraryPart_GetUnloadedLibpartName |
| FindLibraryParts | LibraryCommands.cpp | - |
| ModifyLibraryList | LibraryCommands.cpp | - |
| GetLibraryPartOriginalLocations | LibraryCommands.cpp | ACAPI_LibraryManagement_GetLibPartOrigLocation, ACAPI_LibraryPart_GetNum |
| IsUsableGDLString | LibraryCommands.cpp | ACAPI_LibraryManagement_UsableGDLString |
| GetLibraryPartFileInfo | LibraryCommands.cpp | ACAPI::Library::GetLibraryManager |
| CompareLibraryPartUnIds | LibraryCommands.cpp | ACAPI_LibraryPart_CompareLibPartUnIds |
| GetLastValidEmbeddedLibraryPartName | LibraryCommands.cpp | ACAPI_LibraryPart_GetLastValidEmbeddedLPName |
| GetGDLUserGlobals | LibraryPartCreationCommands.cpp | ACAPI_LibraryManagement_CreateCopyOfGdlUserGlobalsHandle, ACAPI_LibraryManagement_DestroyCopyOfGdlUserGlobalsHandle |
| ModifyMEPPorts | MEPCommands.cpp | - |
| CheckMEPPortConnectability | MEPCommands.cpp | - |
| GetMEPPreferenceTables | MEPCommands.cpp | - |
| ModifyMEPPreferenceTables | MEPCommands.cpp | ACAPI::IsDomainAvailable |
| GetElectricalPanels | MEPCommands.cpp | ACAPI_Element_GetElemList |
| GetElectricalCircuits | MEPCommands.cpp | ACAPI_Element_GetElemList |
| GetElectricalDevices | MEPCommands.cpp | ACAPI_Element_GetElemList |
| GetElectricalProjectSettings | MEPCommands.cpp | ACAPI_GetToken |
| ModifyElectricalPanels | MEPCommands.cpp | - |
| CreateElectricalCircuits | MEPCommands.cpp | ACAPI_GetToken |
| DeleteElectricalCircuits | MEPCommands.cpp | - |
| ModifyElectricalCircuits | MEPCommands.cpp | ACAPI_GetToken |
| ModifyElectricalDevices | MEPCommands.cpp | ACAPI_GetToken |
| ConnectToElectricalCircuits | MEPCommands.cpp | - |
| ModifyElectricalProjectSettings | MEPCommands.cpp | ACAPI_GetToken |
| CreateMEPSystemGroups | MEPCommands.cpp | - |
| ModifyMEPSystemGroups | MEPCommands.cpp | - |
| DeleteMEPPhysicalSystems | MEPCommands.cpp | - |
| GetMEPPhysicalSystemsOfElements | MEPCommands.cpp | - |
| GetMEPPreferenceTableRows | MEPPreferenceTableRowCommands.cpp | - |
| SetMEPPreferenceTableRows | MEPPreferenceTableRowCommands.cpp | - |
| AddMEPPreferenceTableRows | MEPPreferenceTableRowCommands.cpp | - |
| DeleteMEPPreferenceTableRows | MEPPreferenceTableRowCommands.cpp | - |
| GetMEPPreferenceTableContainers | MEPPreferenceTableRowCommands.cpp | - |
| CreateMEPPreferenceTables | MEPPreferenceTableRowCommands.cpp | - |
| GetMEPRoutingParameters | MEPRoutingParameterCommands.cpp | - |
| SetMEPRoutingParameters | MEPRoutingParameterCommands.cpp | ACAPI_CallUndoableCommand |
| UpdateDrawings | NavigatorCommands.cpp | ACAPI_Drawing_Update_Drawings |
| GetRenovationFilters | NavigatorCommands.cpp | ACAPI_Renovation_GetActualRenovationFilter, ACAPI_Renovation_GetRenovationFilterName, ACAPI_Renovation_GetRenovationFilters |
| GetGhostStorySettings | NavigatorCommands.cpp | ACAPI_Database_ChangeCurrentDatabase, ACAPI_View_GetGhostStorySettings |
| FitInWindow | NavigatorCommands.cpp | ACAPI_View_Zoom, ACAPI_View_ZoomToElements |
| ResetZoom | NavigatorCommands.cpp | ACAPI_View_ResetZoom |
| GetAddOnViewpointRoots | NavigatorCommands.cpp | ACAPI_Navigator_GetNavigatorVPRootGroups |
| GetAddOnViewpointChildren | NavigatorCommands.cpp | ACAPI_Navigator_GetNavigatorVPItemChildren |
| RemoveElementNotificationClient | NotificationCommands.cpp | ACAPI_Element_AttachObserver, ACAPI_Element_CatchChangeDefaults, ACAPI_Element_DetachObserver, ACAPI_Element_GetElemList, ACAPI_Element_GetHeader … +6 |
| GetProjectInfoFields | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts |
| SetProjectInfoField | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts, ACAPI_AutoText_SetAnAutoText |
| GetAutoTextKeys | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts, ACAPI_AutoText_GetPropertyAutoTextKeyTable |
| GetAllAutoTextKeys | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTextKeys |
| InterpretAutoTexts | ProjectCommands.cpp | ACAPI_AutoText_InterpretAutoText |
| GetNoteAutotexts | ProjectCommands.cpp | ACAPI_AutoText_GetNoteAutotexts |
| GetNoteAutoTextKeywords | ProjectCommands.cpp | ACAPI_AutoText_GetNoteKeywordForAutotextID |
| CreateProjectInfoFields | ProjectCommands.cpp | ACAPI_AutoText_CreateAnAutoText, ACAPI_AutoText_GetAutoTexts, ACAPI_AutoText_SetAnAutoText, ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_CreateField … +3 |
| RenameProjectInfoFields | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_RenameField |
| MoveProjectInfoFields | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_MoveField |
| GetProjectInfoGroups | ProjectCommands.cpp | ACAPI_AutoText_GetAutoTexts, ACAPI_ProjectInfo_GetField, ACAPI_ProjectInfo_GetFields, ACAPI_ProjectInfo_GetGroupName, ACAPI_ProjectInfo_GetGroups |
| CreateProjectInfoGroups | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_CreateGroup, ACAPI_ProjectInfo_MoveGroup |
| RenameProjectInfoGroups | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_RenameGroup |
| DeleteProjectInfoGroups | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_DeleteGroup |
| MoveProjectInfoGroups | ProjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ProjectInfo_MoveGroup |
| CloseProject | ProjectCommands.cpp | ACAPI_ProjectOperation_Close, ACAPI_ProjectOperation_Project |
| GetCurrentViewImage | ProjectCommands.cpp | ACAPI_View_GetCurrentImage |
| GetCoordinateOrigins | ProjectCommands.cpp | ACAPI_Database_GetLocOrigo, ACAPI_ProjectSetting_GetOffset |
| GetCalculationUnits | ProjectCommands.cpp | ACAPI_ProjectSetting_GetPreferences |
| GetExportTolerance | ProjectCommands.cpp | ACAPI_ProjectSetting_GetExportTolerance |
| GetLast3DDefaultLevels | ProjectCommands.cpp | - |
| SetLast3DDefaultLevels | ProjectCommands.cpp | ACAPI_CallUndoableCommand |
| RebuildView | ProjectCommands.cpp | ACAPI_View_Rebuild |
| GetAutoIntersect | ProjectCommands.cpp | ACAPI_View_IsAutoIntersectOn |
| SetAutoIntersect | ProjectCommands.cpp | ACAPI_View_ChangeAutoIntersect, ACAPI_View_IsAutoIntersectOn |
| GetHotlinkSourceStatus | ProjectCommands.cpp | ACAPI_Hotlink_GetHotlinkSourceStatus |
| GetProjectDataKeys | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectContent, ACAPI_AddOnObject_GetObjectList, ACAPI_AddOnObject_GetTeamworkOwnerId, ACAPI_Teamwork_GetUsernameFromId |
| GetProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectContent, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName |
| SetProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_CreateClientOnlyObject, ACAPI_AddOnObject_CreateObject, ACAPI_AddOnObject_CreateUniqueObjectMore, ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName … +4 |
| DeleteProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_DeleteObject, ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_CallUndoableCommand |
| ReserveProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_ReserveObjects, ACAPI_Teamwork_GetUsernameFromId |
| ReleaseProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_ReleaseObjects |
| RequestProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_RequestObjects |
| GrantProjectData | ProjectDataCommands.cpp | ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName, ACAPI_AddOnObject_GetObjectGuidFromName, ACAPI_AddOnObject_GetUniqueObjectGuidFromName, ACAPI_AddOnObject_GrantObjects |
| DeleteModulData | ProjectDataCommands.cpp | ACAPI_ModulData_Delete |
| GetComponentsOfElements | PropertyCommands.cpp | ACAPI_Element_GetComponents, ACAPI_Element_GetHeader |
| GetPropertyDefinitionsOfElementComponents | PropertyCommands.cpp | ACAPI_Element_GetHeader |
| ImportPropertiesXml | PropertyCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Property_GetPropertyDefinitions, ACAPI_Property_GetPropertyGroups, ACAPI_Property_Import |
| MakePropertyAvailableForElements | PropertyCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_ElementList_AddProperty, ACAPI_Property_AddProperty, ACAPI_Property_GetPropertyDefinition |
| SetLinkedPropertyObjectsOfElements | PropertyObjectCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_GetHeader |
| GetRenderingScenes | RenderingCommands.cpp | ACAPI_Rendering_GetRenderingSceneNames |
| SetCurrentRenderingScene | RenderingCommands.cpp | ACAPI_Rendering_GetRenderingSceneNames, ACAPI_Rendering_SetCurrentRenderingScene |
| GetRevisionIssues | RevisionCommands.cpp | ACAPI_Revision_GetRVMIssueCustomScheme, ACAPI_Revision_GetRVMIssueDocumentRevisions, ACAPI_Revision_GetRVMIssues |
| GetRevisionChangeCustomScheme | RevisionCommands.cpp | ACAPI_Revision_GetRVMChangeCustomScheme |
| GetDocumentRevisions | RevisionCommands.cpp | ACAPI_Revision_GetRVMDocumentRevisionChanges, ACAPI_Revision_GetRVMDocumentRevisions, ACAPI_Teamwork_GetUsernameFromId |
| ShowScriptUI | ScriptUICommands.cpp | - |
| GetScriptUIResult | ScriptUICommands.cpp | - |
| ShowScriptProgress | ScriptUICommands.cpp | - |
| CreateSolidElementLinks | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Database_ChangeCurrentDatabase, ACAPI_Element_SolidLink_Create |
| RemoveSolidElementLinks | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Database_ChangeCurrentDatabase, ACAPI_Element_SolidLink_GetOperators, ACAPI_Element_SolidLink_Remove |
| CreateSolidOperations | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_GetHeader, ACAPI_Element_SolidOperation_Create |
| GetSolidElementLinks | SolidElementOperationCommands.cpp | ACAPI_Database_ChangeCurrentDatabase, ACAPI_Element_SolidLink_GetFlags, ACAPI_Element_SolidLink_GetOperation, ACAPI_Element_SolidLink_GetOperators, ACAPI_Element_SolidLink_GetTargets … +1 |
| TrimElements | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_Trim_Elements, ACAPI_Element_Trim_ElementsWith |
| RemoveElementTrims | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_Trim_GetTrimmingElements, ACAPI_Element_Trim_Remove |
| RemoveElementTrimDirection | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_Trim_ElementsWith, ACAPI_Element_Trim_GetTrimType, ACAPI_Element_Trim_GetTrimmingElements, ACAPI_Element_Trim_Remove |
| GetElementTrims | SolidElementOperationCommands.cpp | ACAPI_Element_Trim_GetTrimType, ACAPI_Element_Trim_GetTrimmedElements, ACAPI_Element_Trim_GetTrimmingElements |
| MergeElements | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_Merge_Elements, ACAPI_Element_Merge_GetMergedElements |
| UnmergeElements | SolidElementOperationCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_Element_Merge_Remove |
| GetMergedElements | SolidElementOperationCommands.cpp | ACAPI_Element_Merge_GetMergedElements |
| TeamworkSend | TeamworkCommands.cpp | ACAPI_Teamwork_SendChanges |
| TeamworkReceive | TeamworkCommands.cpp | ACAPI_Teamwork_ReceiveChanges |
| ReserveLockableObjectSet | TeamworkCommands.cpp | ACAPI_Teamwork_FindLockableObjectSet, ACAPI_Teamwork_GetUsernameFromId, ACAPI_Teamwork_ReserveLockable |
| ReleaseLockableObjectSet | TeamworkCommands.cpp | ACAPI_Teamwork_FindLockableObjectSet, ACAPI_Teamwork_ReleaseLockable |
| GetLockableObjectSetStatus | TeamworkCommands.cpp | ACAPI_Teamwork_FindLockableObjectSet, ACAPI_Teamwork_GetLockableStatus, ACAPI_Teamwork_GetUsernameFromId |
| ReserveHotlinkCacheManagement | TeamworkCommands.cpp | ACAPI_Teamwork_GetUsernameFromId, ACAPI_Teamwork_ReserveHotlinkCacheManagement |
| ReleaseHotlinkCacheManagement | TeamworkCommands.cpp | ACAPI_Teamwork_ReleaseHotlinkCacheManagement |
| UploadLibrariesToBIMcloud | TeamworkCommands.cpp | ACAPI_Teamwork_UploadLibraries |
| RemoveLibrariesFromBIMcloud | TeamworkCommands.cpp | ACAPI_Teamwork_RemoveLibraries |
| GetTeamworkAccessRights | TeamworkCommands.cpp | ACAPI_Teamwork_GetTWAccessRight |
| Get3DFilterAndCutSettings | ViewAndPlaceSettingsCommands.cpp | ACAPI_View_Get3DImageSets |
| SetPlaceSettings | ViewAndPlaceSettingsCommands.cpp | ACAPI_CallUndoableCommand, ACAPI_GeoLocation_CanChangePlaceSets, ACAPI_GeoLocation_ChangePlaceSets, ACAPI_GeoLocation_GetPlaceSets |
| ConsolidateLines | AttributeCommands.cpp | ACAPI_Database_JsonQuery |
| ConsolidateFills | AttributeCommands.cpp | ACAPI_Database_JsonQuery |

## 8. Plumbing fields (141)

Touched by more than 30 commands or part of a `header`/basic type. Overlap on these is expected.

| Field | Commands writing | Commands reading only |
|---|---|---|
| `API_Attribute.header.typeID` | 188 | 1 |
| `API_Attribute.header.index` | 170 | 17 |
| `API_Element.header.guid` | 146 | 14 |
| `API_Element.header` | 35 | 105 |
| `API_Attribute.header.guid` | 110 | 29 |
| `API_Elem_Head.guid` | 116 | 2 |
| `API_Attribute.header.flags` | 5 | 88 |
| `API_Coord.x` | 17 | 71 |
| `API_Coord.y` | 18 | 70 |
| `API_DatabaseInfo.typeID` | 54 | 27 |
| `API_Element.header.layer` | 45 | 29 |
| `API_StoryInfo.data` | 0 | 74 |
| `API_ProjectInfo.teamwork` | 0 | 72 |
| `API_StoryInfo.firstStory` | 0 | 70 |
| `API_StoryInfo.lastStory` | 0 | 70 |
| `API_Element.header.type` | 66 | 3 |
| `API_Attribute.header.uniStringNamePtr` | 64 | 0 |
| `API_Element.header.floorInd` | 23 | 39 |
| `API_LibPart.location` | 35 | 24 |
| `API_LibPart.index` | 46 | 12 |
| `API_Element.header.typeID` | 53 | 4 |
| `API_Coord3D.x` | 5 | 51 |
| `API_Coord3D.y` | 5 | 51 |
| `API_Coord3D.z` | 4 | 51 |
| `API_LibPart.docu_UName` | 0 | 53 |
| `API_NavigatorItem.itemType` | 38 | 12 |
| `API_NavigatorItem.mapId` | 10 | 40 |
| `API_NotifyElementType.notifID` | 50 | 0 |
| `API_ElementMemo.elemInfoString` | 43 | 3 |
| `API_OverriddenAttribute.hasValue` | 15 | 30 |
| `API_OverriddenAttribute.value` | 15 | 30 |
| `API_NavigatorItem.db.databaseUnId` | 41 | 3 |
| `API_SubElement.memo` | 0 | 40 |
| `API_Attr_Head.index` | 20 | 19 |
| `API_Attr_Head.typeID` | 38 | 0 |
| `API_Element.header.drwIndex` | 36 | 2 |
| `API_ObjectType.libInd` | 1 | 37 |
| `API_Element.header.renovationStatus` | 37 | 0 |
| `API_Favorite.element.header` | 1 | 35 |
| `API_Favorite.memo.New` | 0 | 35 |
| `API_NotifyElementType.elemHead` | 35 | 0 |
| `API_Favorite.element` | 28 | 6 |
| `API_Favorite.memo.Get` | 0 | 34 |
| `API_PolyArc.begIndex` | 32 | 1 |
| `API_PolyArc.endIndex` | 32 | 1 |
| `API_Favorite.memo.GetPtr` | 0 | 33 |
| `API_Elem_Head.floorInd` | 16 | 17 |
| `API_SubElement.subType` | 33 | 0 |
| `API_Favorite.name` | 31 | 2 |
| `API_CWFrameType.libInd` | 0 | 33 |
| `API_CWPanelType.hasSymbol` | 1 | 32 |
| `API_CWPanelType.libInd` | 1 | 32 |
| `API_Element.header.variationID` | 32 | 0 |
| `API_SubElement.subElem` | 0 | 32 |
| `API_CurtainWallType.cornerFrameData.hasSymbol` | 0 | 32 |
| `API_CurtainWallType.cornerFrameData.libInd` | 0 | 32 |
| `API_CurtainWallType.boundaryFrameData.hasSymbol` | 0 | 32 |
| `API_CurtainWallType.boundaryFrameData.libInd` | 0 | 32 |
| `API_CurtainWallType.junctionData.hasSymbol` | 0 | 32 |
| `API_CurtainWallType.junctionData.libInd` | 0 | 32 |
| `API_CurtainWallType.accessoryData.hasSymbol` | 0 | 32 |
| `API_CurtainWallType.accessoryData.libInd` | 0 | 32 |
| `API_CWFrameType.hasSymbol` | 0 | 32 |
| `API_Favorite.properties.New` | 0 | 32 |
| `API_Favorite.classifications.New` | 0 | 32 |
| `API_Favorite.elemCategoryValues.New` | 0 | 32 |
| `API_Elem_Head.layer` | 8 | 23 |
| `API_PolyArc.arcAngle` | 2 | 27 |
| `API_Elem_Head.drwIndex` | 0 | 29 |
| `API_DatabaseInfo.name` | 0 | 24 |
| `API_RGBColor.f_red` | 19 | 2 |
| `API_RGBColor.f_green` | 19 | 2 |
| `API_RGBColor.f_blue` | 19 | 2 |
| `API_DatabaseInfo.databaseUnId` | 13 | 7 |
| `API_Attr_Head.uniStringNamePtr` | 20 | 0 |
| `API_Attr_Head.guid` | 16 | 3 |
| `API_EditPars.typeID` | 17 | 0 |
| `API_EditPars.withDelete` | 17 | 0 |
| `API_EditPars.endC` | 15 | 0 |
| `API_StoryInfo.actStory` | 0 | 13 |
| `API_Element.header.renovationFilterGuid` | 9 | 3 |
| `API_Tranmat.tmx` | 0 | 11 |
| `API_Elem_Head.hotlinkGuid` | 0 | 9 |
| `API_Elem_Head.type` | 1 | 8 |
| `API_Vector3D.z` | 5 | 4 |
| `API_Component3D.header.typeID` | 8 | 0 |
| `API_Component3D.header.index` | 8 | 0 |
| `API_Box3D.xMin` | 1 | 7 |
| `API_Box3D.xMax` | 1 | 7 |
| `API_Box3D.yMin` | 1 | 7 |
| `API_Box3D.yMax` | 1 | 7 |
| `API_Box.xMin` | 1 | 6 |
| `API_Box.xMax` | 1 | 6 |
| `API_DatabaseInfo.ref` | 0 | 7 |
| `API_Vector3D.x` | 3 | 4 |
| `API_Vector3D.y` | 3 | 4 |
| `API_Attribute.header` | 0 | 6 |
| `API_Box.yMin` | 1 | 4 |
| `API_Box.yMax` | 1 | 4 |
| `API_Elem_Head.type.classID` | 0 | 5 |
| `API_ProjectInfo.location_team` | 0 | 4 |
| `API_ProjectInfo.location` | 0 | 4 |
| `API_ProjectInfo.untitled` | 0 | 4 |
| `API_Elem_Head.typeID` | 1 | 3 |
| `API_DatabaseInfo.linkedElement` | 0 | 4 |
| `API_EditPars.begC` | 4 | 0 |
| `API_SubElement.subElem.header` | 2 | 2 |
| `API_Element.header.hasMemo` | 0 | 4 |
| `API_Elem_Head.renovationStatus` | 1 | 2 |
| `API_DatabaseInfo.linkedSegmentMemoIndex` | 0 | 3 |
| `API_Vector.x` | 0 | 3 |
| `API_Vector.y` | 0 | 3 |
| `API_Element.header.hotlinkGuid` | 1 | 1 |
| `API_EditPars.endC.z` | 2 | 0 |
| `API_EditPars.origC` | 2 | 0 |
| `API_Box3D.zMin` | 0 | 2 |
| `API_Box3D.zMax` | 0 | 2 |
| `API_ProjectInfo.userId` | 0 | 2 |
| `API_Element.header.type.classID` | 0 | 1 |
| `API_Attr_Head.name` | 0 | 1 |
| `API_Attr_Head.modiTime` | 0 | 1 |
| `API_Attribute.header.name` | 0 | 1 |
| `API_ObjectSettingsPars.elemDef.header` | 1 | 0 |
| `API_DatabaseInfo.masterLayoutUnId` | 1 | 0 |
| `API_DatabaseInfo.HasValue` | 0 | 1 |
| `API_EditPars.endC.x` | 1 | 0 |
| `API_EditPars.endC.y` | 1 | 0 |
| `API_Elem_Head.type.typeID` | 0 | 1 |
| `API_EditPars.endC2` | 1 | 0 |
| `API_Element.header.type.typeID` | 0 | 1 |
| `API_Guid.second` | 0 | 1 |
| `API_Guid.first` | 0 | 1 |
| `API_Elem_Head.type.variationID` | 0 | 1 |
| `API_Guid.Unwrap` | 0 | 1 |
| `API_Element.header.groupGuid` | 1 | 0 |
| `API_ProjectInfo.projectPath` | 0 | 1 |
| `API_ProjectInfo.projectName` | 0 | 1 |
| `API_Guid.HasValue` | 0 | 1 |
| `API_StoryInfo.skipNullFloor` | 0 | 1 |
| `API_ProjectInfo.location.ToDisplayText` | 0 | 1 |
| `API_Elem_Head.userId` | 0 | 1 |

## 9. Shared Archicad API calls (843)

Every `ACAPI_*` call and how many commands make it (names in `acapi_calls.csv`).

| Call | Commands | First 6 |
|---|---|---|
| `ACAPI_CallUndoableCommand` | 313 | Set3DCutPlanes, CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, Set3DProjectionSettings |
| `ACAPI_Attribute_Get` | 189 | Set3DCutPlanes, Get3DCutPlanes, Get3DDocumentSettings, Set3DDocumentSettings, CreateAnalyticalSupports, CreateAnalyticalLinks |
| `ACAPI_Element_GetHeader` | 170 | ShowElementsIn3D, GetAnalyticalMemberTypesOfElements, CreateAnalyticalLoads, GetElementFromUser, ReindexLayers, ReindexAttributes |
| `ACAPI_Element_Get` | 157 | GetCameras, CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, GetAnalyticalSupports |
| `ACAPI_DisposeElemMemoHdls` | 129 | GetAnalyticalLoads, CreateAnalyticalLoads, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes |
| `ACAPI_CreateAttributeIndex` | 125 | Set3DCutPlanes, GetAnalyticalModel, CreateAnalyticalSupports, CreateAnalyticalLinks, CreateAnalyticalLoads, CreateElementsFromAnalyticalMembers |
| `ACAPI_Element_GetMemo` | 110 | GetAnalyticalLoads, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetProfileValuesOfElements |
| `ACAPI_Window_GetDatabaseInfo` | 92 | ChangeWindow, GetContainingDatabases, CloseWindows, DeleteGhostRecords, ReindexLayers, ReindexAttributes |
| `ACAPI_Database_ChangeCurrentDatabase` | 88 | ChangeWindow, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes |
| `ACAPI_Database_GetCurrentDatabase` | 88 | ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, ExecuteCommands |
| `ACAPI_ELEMENT_MASK_SET` | 87 | CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, ReindexLayers, DeleteAndReplaceAttributes |
| `ACAPI_ELEMENT_MASK_CLEAR` | 85 | CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, ReindexLayers, ReindexAttributes |
| `ACAPI_ProjectSetting_GetStorySettings` | 74 | ChangeWindow, GetMissingAttributes, ChangeDrawingLink, GetModelSummary, GetElementTable, GetDetailsOfElements |
| `ACAPI_ProjectOperation_Project` | 74 | GetSpecialFolders, GetProductVersionInfo, DeleteAndReplaceAttributes, SetClassificationsOfElements, GetDesignOptionSets, CreateDesignOptionCombinations |
| `ACAPI_Element_Change` | 73 | ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, CreateDrawings, SetDetailsOfElements |
| `ACAPI_Element_GetDefaults` | 70 | CreateCameraSets, CreateCameras, CreateAnalyticalSupports, CreateAnalyticalLinks, ReindexLayers, ReindexAttributes |
| `ACAPI_LibraryPart_GetNum` | 65 | GetDetailsOfElements, GetRailingSegmentPatterns, CreateRailingsFromPolyline, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults |
| `ACAPI_Element_Create` | 59 | CreateCameraSets, CreateCameras, CreateAnalyticalSupports, CreateAnalyticalLinks, CreateAnalyticalLoads, GetDefaultDesignOption |
| `ACAPI_Element_Delete` | 58 | CreateCameras, CreateAnalyticalLoads, GetDefaultDesignOption, ChangeDrawingLink, SplitElements, DeleteElements |
| `ACAPI_Element_Filter` | 57 | DeleteAndReplaceAttributes, SetClassificationsOfElements, SetElementUserData, SetDetailsOfElements, UpdateZones, GetCollisions |
| `ACAPI::Favorite::GetFavoriteManager` | 53 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateRailingsFromPolyline, CreateMorphs |
| `ACAPI_Element_AttachObserver` | 52 | CreateRailingsFromPolyline, RecreateStairs, RecreateRailings, RecreateCurtainWalls, CreateWindows, CreateDoors |
| `ACAPI_Notification_GetTranParams` | 51 | CreateRailingsFromPolyline, RecreateStairs, RecreateRailings, RecreateCurtainWalls, CreateWindows, CreateDoors |
| `ACAPI_GetToken` | 50 | GetCurrentAnalyticalModel, UpdateAnalyticalModel, SetAnalyticalGenerationSettingsToNoRule, GetAnalyticalModelCheckTypeId, GetAnalyticalModelVariation, GetAnalyticalModel |
| `ACAPI_Window_GetCurrentWindow` | 50 | ExecuteAppCommand, GetCurrentWindowType, SetCurrentWindowDrawingScale, GetArcFromUser, ChangeDrawingLink, GetStoryControlPrimitives |
| `ACAPI_Element_ChangeMemo` | 49 | SetDetailsOfElements, SplitElements, ModifyPictures, CreateRailingsFromPolyline, RecreateStairs, RecreateRailings |
| `ACAPI_LibraryPart_Get` | 47 | PickLibraryPart, GetDetailsOfElements, GetRailingSegmentPatterns, GetMarkerParametersOfElements, GetGDLParametersOfLibraryParts, SetMarkerLibraryPartOfElements |
| `ACAPI_Element_GetElemList` | 46 | GetCameras, CreateCameraSets, ModifyCameraSets, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes |
| `ACAPI_Element_GetElementInfoString` | 45 | GetElementTable, GetDetailsOfElements, SetDetailsOfElements, ModifyPictures, CreateRailingsFromPolyline, RecreateStairs |
| `ACAPI_Element_ChangeElementInfoString` | 44 | SetDetailsOfElements, SetElementInfoStrings, ModifyPictures, CreateRailingsFromPolyline, RecreateStairs, RecreateRailings |
| `ACAPI_Window_ChangeWindow` | 42 | ChangeWindow, CreateDrawings, ChangeDrawingLink, GetStoryControlPrimitives, GetSectionElements, CopyElementsToDatabase |
| `ACAPI_Navigator_SearchNavigatorItem` | 41 | ChangeWindow, CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout, GetLayoutSettings |
| `ACAPI_ELEMENT_MASK_SETFULL` | 40 | ExecuteCommands, ModifyHatches, CreateRailingsFromPolyline, SetMarkerParametersOfElements, SetMarkerLibraryPartOfElements, ModifyStairs |
| `ACAPI_Element_GetDefaultsExt` | 38 | CreateRailingsFromPolyline, SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors |
| `ACAPI_Element_ChangeDefaults` | 37 | ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, SetLayerOfElementDefaults, ExecuteCommands |
| `ACAPI_Favorite_Get` | 36 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateRailingsFromPolyline, CreateMorphs |
| `ACAPI_View_GoToView` | 35 | ChangeWindow, ChangeDrawingLink, GetStoryControlPrimitives, GetSectionElements, CopyElementsToDatabase, ModifyPolylines |
| `ACAPI_Attribute_Search` | 34 | ModifyLayers, GetFontsByName, GetUserDataOfAttributes, SetUserDataOfAttributes, DeleteUserDataOfAttributes, RenameAttributes |
| `ACAPI_AutoText_ChangeAutoTextFlag` | 34 | GetDetailsOfElements, SetDetailsOfElements, CopyElementsToDatabase, ModifyTexts, ModifyLabels, CreateRailingsFromPolyline |
| `ACAPI_AutoText_GetAutoTextFlag` | 34 | GetDetailsOfElements, SetDetailsOfElements, CopyElementsToDatabase, ModifyTexts, ModifyLabels, CreateRailingsFromPolyline |
| `ACAPI_Grouping_Tool` | 32 | SetDetailsOfElements, LockElements, UnlockElements, CreateRailingsFromPolyline, UngroupElements, SetSuspendGroupsMode |
| `ACAPI_DisposeAddParHdl` | 31 | PickLibraryPart, GetDetailsOfElements, ModifyObjects, ModifyLamps, GetGDLParametersOfElements, SetGDLParametersOfElements |
| `ACAPI_LibraryPart_GetParams` | 28 | PickLibraryPart, GetDetailsOfElements, ModifyObjects, ModifyLamps, GetGDLParametersOfElements, GetMarkerParametersOfElements |
| `ACAPI_Attribute_GetAttributesByType` | 27 | GetAttributesByType, CreatePenTables, ModifyPens, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes |
| `ACAPI_Navigator_GetNavigatorSet` | 26 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset |
| `ACAPI_Database_GetContainingDatabase` | 26 | GetContainingDatabases, GetDetailsOfElements, SetDetailsOfElements, UpdateZones, GetCollisions, MoveElements |
| `ACAPI_Element_ChangeParameters` | 24 | CreateCameraSets, ModifyCameraSets, CreateCameras, ModifyCameras, ModifyHatches, ModifyLabels |
| `ACAPI_Navigator_GetNavigatorChildrenItems` | 23 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset |
| `ACAPI_Navigator_GetNavigatorItem` | 23 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, CreateLayoutSubset |
| `ACAPI_Navigator_GetNavigatorSetNum` | 23 | Get3DDocumentSettings, Set3DDocumentSettings, ChangeWindow, ShowIFCExportSettings, CreateLayout, GetLayoutSubsetSettings |
| `ACAPI_LibraryPart_Search` | 22 | GetDetailsOfElements, GetGDLParametersOfLibraryParts, SetMarkerLibraryPartOfElements, ChangeLibraryPartOfElements, GetZoneStampOfDefaults, SetZoneStampOfDefaults |
| `ACAPI_Property_GetPropertyDefinition` | 20 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetAutoTextName, SetPropertyValuesOfElementDefaults, GetPropertyValuesOfAttributes |
| `ACAPI_DisposeAttrDefsHdlsExt` | 19 | GetAttributesFromProject, ImportAttributesFromProject, GetFills, GetPenTables, GetCurrentPenTable, GetProfiles |
| `ACAPI_Font_GetFont` | 19 | GetFontsByName, GetDetailsOfElements, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions |
| `ACAPI_Attribute_GetNum` | 18 | GetFontsByName, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts |
| `ACAPI::Library::GetLibraryManager` | 18 | GetLibraries, GetAvailableLibraryParts, GetLibrariesOfLibParts, GetLibraryPartMetadata, SetLibraryPartScripts, SetLibraryPartMetadata |
| `ACAPI_Attribute_GetDefExt` | 17 | GetFills, GetPenTables, GetCurrentPenTable, GetProfiles, GetComposites, CreateFills |
| `ACAPI_Font_GetFontNum` | 17 | GetFontsByName, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts |
| `ACAPI_Font_SearchFont` | 17 | GetFontsByName, SetDetailsOfElements, ModifyTexts, ModifyLabels, ModifyLevelDimensions, MeasureTexts |
| `ACAPI_Element_Edit` | 17 | SetDetailsOfElements, MoveElements, CopyElementsToDatabase, ElevateElements, RotateElements, MirrorElements |
| `ACAPI_Goodies` | 15 | ChangeWindow, SplitElements, GetSkylightHolePolygons, TriangulatePolygonsOfElements, SetMarkerLibraryPartOfElements, CreateWindows |
| `ACAPI_Attribute_Modify` | 13 | ModifyLayers, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, RenameAttributes |
| `ACAPI_FreeGDLModelViewOptionsPtr` | 13 | GetMissingAttributes, CreateDrawings, ChangeDrawingLink, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails |
| `ACAPI_Element_GetClassificationItems` | 13 | GetModelSummary, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI_GraphicalOverride_GetOverrideRuleGroup` | 13 | CreateGraphicalOverrideRule, GetGraphicalOverrideRules, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `ACAPI_GraphicalOverride_GetOverrideRuleGroupList` | 13 | CreateGraphicalOverrideRule, GetGraphicalOverrideRules, GetGraphicOverrideRules, GetGraphicOverrideRulesByName, CreateGraphicOverrideRules, ModifyGraphicOverrideRules |
| `ACAPI_ELEMENT_MASK_CHECK` | 12 | ModifyCameras, ModifyAngleDimensions, ModifyRadialDimensions, ModifyStairs, ModifyAssociativeDimensions, ModifyBeams |
| `ACAPI_ProjectSetting_ChangeStorySettings` | 12 | ChangeWindow, ChangeDrawingLink, CreateRailingsFromPolyline, RecreateRailings, CreateInteriorElevations, SetStories |
| `ACAPI_Element_AddClassificationItem` | 12 | SetClassificationsOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI_Property_GetPropertyValueString` | 12 | GetElementTable, GetFavoriteDetails, GetFavoriteContents, GetIFCPropertiesOfElements, GetAllProperties, GetPropertyValuesOfElements |
| `ACAPI_Grouping_GetConnectedElements` | 12 | GetConnectedElements, SplitElements, GetQuantitiesOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls |
| `ACAPI_Element_CreateExt` | 12 | CreateRailingsFromPolyline, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors, CreateSections |
| `ACAPI_Element_GetPropertyDefinitions` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_GetPropertyValues` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SetProperties` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetOperators` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_Trim_GetTrimmingElements` | 12 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Teamwork_GetUsernameFromId` | 12 | SetElementNotificationClient, GetProjectDataKeys, ReserveProjectData, GetDocumentRevisions, GetTeamworkProjectInfo, ReserveElements |
| `ACAPI_Analytical_GetCurrentAnalyticalModel` | 11 | GetCurrentAnalyticalModel, UpdateAnalyticalModel, GetAnalyticalModelVariation, GetAnalyticalMembers, GetAnalyticalMemberDetails, GetAnalyticalReleases |
| `ACAPI_DisposeAttrDefsHdls` | 11 | GetLayerCombinations, GetLines, ModifyLayers, ReindexLayers, CreateBuildingMaterials, CreateLayers |
| `ACAPI_GraphicalOverride_GetOverrideRuleList` | 11 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateGraphicalOverrideRule, GetGraphicalOverrideRules |
| `ACAPI_Element_SolidLink_Create` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetFlags` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetOperation` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_SolidLink_GetTargets` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_Trim_ElementsWith` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Element_Trim_GetTrimType` | 11 | RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors, RecreateZones |
| `ACAPI_Attribute_ModifyExt` | 10 | ImportAttributesFromProject, CreateFills, CreatePenTables, ModifyPens, CreateProfiles, CreateComposites |
| `ACAPI::Element::CreateOpeningDefault` | 10 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateOpenings, GetOpeningDefault |
| `ACAPI_GraphicalOverride_GetOverrideRuleById` | 10 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, CreateGraphicalOverrideRule, GetGraphicalOverrideRules |
| `ACAPI_Element_RemoveClassificationItem` | 10 | SetClassificationsOfElements, RecreateStairs, RecreateRailings, RecreateCurtainWalls, RecreateWindows, RecreateDoors |
| `ACAPI_Hotlink_GetHotlinkNode` | 10 | GetHotlinkDesignOptionTables, GetHotlinkDesignOptionTableDetails, GetHotlinks, CreateHotlinkNodes, CreateHotlinkInstances, UpdateHotlinks |
| `ACAPI_Attribute_Create` | 9 | ReindexLayers, DuplicateAttributes, CreateBuildingMaterials, CreateLayers, CreateLayerCombinations, CreateLines |
| `ACAPI::UniqueID` | 9 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, SetDetailsOfElements, Get3DBoundingBoxes |
| `ACAPI_ProjectSettings_GetSpecFolder` | 8 | GetSpecialFolders, PickLibraryPartSaveLocation, AddFilesToEmbeddedLibrary, DeleteEmbeddedLibraryItems, CreateLibraryParts, CreateFolderInEmbeddedLibrary |
| `ACAPI_Attribute_GetFolder` | 8 | GetAttributesByType, DeleteAttributeFolders, RenameAttributeFolders, MoveAttributesAndFolders, ReindexLayers, ReindexAttributes |
| `ACAPI_Attribute_CreateExt` | 8 | ImportAttributesFromProject, CreateFills, CreatePenTables, CreateProfiles, CreateComposites, ReindexAttributes |
| `ACAPI_ModelAccess_Get3DInfo` | 8 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements |
| `ACAPI_ModelAccess_GetComponent` | 8 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, Get3DGeometryOfElements, TriangulatePolygonsOfElements |
| `ACAPI_AutoText_GetAutoTexts` | 8 | GetProjectInfoFields, SetProjectInfoField, GetAutoTextKeys, GetAutoTextName, CreateProjectInfoFields, DeleteProjectInfoFields |
| `ACAPI_AddOnObject_GetClientOnlyObjectGuidFromName` | 8 | GetProjectDataKeys, GetProjectData, SetProjectData, DeleteProjectData, ReserveProjectData, ReleaseProjectData |
| `ACAPI_Environment` | 7 | GetArchicadLicenseInfo, GetCurrentTool, SetCurrentTool, GetToolboxItems, OpenSettingsDialog, PickLibraryFolder |
| `ACAPI::IsDomainAvailable` | 7 | GetProductVersionInfo, CreateMEPRoutingElements, CreateMEPElements, ModifyMEPPreferenceTables, CreateElectricalPanels, CreateElectricalDevices |
| `ACAPI_Favorite_GetNum` | 7 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, GetMissingAttributes, GetFavoritesByType, ImportFavorites |
| `ACAPI_Navigator_GetNavigatorView` | 7 | CreateDrawings, ChangeDrawingLink, GetViewSettings, SetViewSettings, GetView2DTransformations, SetViewRotation |
| `ACAPI_Selection_Get` | 7 | GetSelectedElements, ChangeSelectionOfElements, GetMarquee, UpdateZones, DeleteSelectedElements, ZoomToElements |
| `ACAPI_Element_CalcBounds` | 7 | Get3DBoundingBoxes, Get2DBoundingBoxes, AlignElements, DistributeElements, CreateAssociativeDimensionsOnSection, CreateLibraryPartFromElements |
| `ACAPI_Property_GetPropertyGroups` | 7 | CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames, GetAllProperties, CreatePropertyDefinitions, ImportPropertiesXml |
| `ACAPI_AddOnObject_GetObjectGuidFromName` | 7 | GetProjectData, SetProjectData, DeleteProjectData, ReserveProjectData, ReleaseProjectData, RequestProjectData |
| `ACAPI_AddOnObject_GetUniqueObjectGuidFromName` | 7 | GetProjectData, SetProjectData, DeleteProjectData, ReserveProjectData, ReleaseProjectData, RequestProjectData |
| `ACAPI_Property_SetPropertyValueFromString` | 7 | SetPropertyValuesOfElements, SetPropertyValuesOfElementDefaults, SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes, SetPropertyValueOfAttributes, ModifyPropertyValueOfElements |
| `ACAPI_Attribute_GetDef` | 6 | GetLayerCombinations, GetLines, ReindexLayers, CreateLayerCombinations, CreateLines, CreateZoneCategories |
| `ACAPI_HierarchicalEditing_GetHierarchicalElementOwner` | 6 | GetMissingAttributes, GetDetailsOfElements, GetSubelementsOfHierarchicalElements, GetRailingSegmentPatterns, GetHierarchicalElementOwners, ModifyRailings |
| `ACAPI_Interface` | 6 | OpenSettingsDialog, PickLibraryPart, PickLibraryPartFile, PickPictureFile, PickZoneStampOrLabelFile, PickLibraryPartSaveLocation |
| `ACAPI_Element_GetPropertyValuesByGuid` | 6 | GetModelSummary, GetPropertyValueSummary, GetElementTable, GetPropertyValuesOfElements, GetTypedPropertyValuesOfElements, SetPropertyValuesOfElements |
| `ACAPI_Property_GetPropertyDefinitions` | 6 | CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames, GetAllProperties, ImportPropertiesXml, SearchProperties |
| `ACAPI_Hotlink_GetHotlinkInstances` | 6 | GetHotlinks, UpdateHotlinks, ChangeHotlinkNodes, BreakHotlinkNodes, DeleteHotlinkNodes, MergeFile |
| `ACAPI_View_GetDocumentFrom3DSettings` | 5 | Get3DDocumentSettings, Set3DDocumentSettings, GetCollisions, DeleteElements, SetActiveRenovationFilter |
| `ACAPI_UserInput_ClearNeigFilter` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_UserInput_GetPoint` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_UserInput_InitNeigFilter` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_UserInput_SetNeigFilter` | 5 | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| `ACAPI_Attribute_GetFolderContent` | 5 | GetAttributesByType, MoveAttributesAndFolders, ReindexLayers, ReindexAttributes, DuplicateAttributes |
| `ACAPI_GraphicalOverride_ChangeOverrideRule` | 5 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, CreateGraphicalOverrideRule, ModifyGraphicOverrideRules |
| `ACAPI_Navigator_ModelViewOptions_Get` | 5 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails, GetViewOptions |
| `ACAPI_Classification_GetClassificationSystems` | 5 | GetAllClassificationSystems, ImportClassificationsXml, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames |
| `ACAPI_Classification_GetClassificationSystemRootItems` | 5 | GetClassificationItemParents, ImportClassificationsXml, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames |
| `ACAPI_DisposeParagraphsHdl` | 5 | SetDetailsOfElements, ModifyTexts, ModifyLabels, CreateLabels, CreateTexts |
| `ACAPI::Ok` | 5 | SetZoneLabelingSettings, CreateMEPElements, CreateElectricalPanels, CreateElectricalDevices, CreateMEPTakeOffs |
| `ACAPI_Renovation_GetRenovationFilters` | 5 | GetCollisions, DeleteElements, SetViewSettings, GetRenovationFilters, SetActiveRenovationFilter |
| `ACAPI_LibraryPart_CloseParameters` | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_LibraryPart_GetActParameters` | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_LibraryPart_OpenParameters` | 5 | GetGDLParametersOfElements, SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_Goodies_GetMarkerParent` | 5 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors |
| `ACAPI_LibraryPart_GetMarkerParent` | 5 | SetMarkerLibraryPartOfElements, CreateWindows, CreateDoors, RecreateWindows, RecreateDoors |
| `ACAPI_GraphicalOverride_CreateOverrideRuleGroup` | 5 | CreateGraphicalOverrideRule, CreateGraphicOverrideRules, CreateGraphicOverrideRuleGroups, DeleteGraphicOverrideRuleGroups, MoveGraphicOverrideRules |
| `ACAPI_GraphicalOverride_GetOverrideCombination` | 5 | CreateGraphicalOverrideCombination, GetGraphicOverrideCombinations, ModifyGraphicOverrideCombinations, GetActiveGraphicalOverrideCombination, SetActiveGraphicalOverrideCombination |
| `ACAPI_Markup_GetList` | 5 | CreateIssue, DeleteIssue, GetIssues, ExportIssuesToBCF, ImportMarkupsFromPDF |
| `ACAPI_Hotlink_GetHotlinkNodes` | 5 | GetHotlinks, CreateHotlinkNodes, UpdateHotlinks, ChangeHotlinkNodes, MergeFile |
| `ACAPI_View_Get3DProjectionSets` | 4 | Get3DProjectionSettings, CreateCameraSets, ModifyCameraSets, Set3DProjectionSettings |
| `ACAPI_Selection_Select` | 4 | ShowElementsIn3D, ChangeSelectionOfElements, UpdateZones, ZoomToElements |
| `ACAPI_View_GetZoom` | 4 | ShowNotificationBubble, GetView2DTransformations, SetZoom, SaveCurrentWindowAsImage |
| `ACAPI_Attribute_Delete` | 4 | DeleteAttributes, ReindexLayers, ReindexAttributes, DeleteAndReplaceAttributes |
| `ACAPI_Attribute_Move` | 4 | MoveAttributesAndFolders, ReindexLayers, ReindexAttributes, DuplicateAttributes |
| `ACAPI_Database_JsonQuery` | 4 | GetUsedAttributes, GetUnusedAttributes, ConsolidateLines, ConsolidateFills |
| `ACAPI_Favorite_Change` | 4 | ReindexAttributes, DeleteAndReplaceAttributes, GetUnusedAttributes, UpdateFavoritesFromElements |
| `ACAPI_Navigator_ModelViewOptions_GetNum` | 4 | GetMissingAttributes, GetModelViewOptions, FindModelViewOption, GetModelViewOptionDetails |
| `ACAPI_Classification_GetClassificationItem` | 4 | DeleteClassificationItems, UpdateClassificationItems, GetClassificationItemParents, GetClassificationItemVisibility |
| `ACAPI_Classification_GetClassificationItemChildren` | 4 | ImportClassificationsXml, CreateGraphicOverrideRules, ModifyGraphicOverrideRules, ResolveNames |
| `ACAPI_IFC_GetIFCExportTranslatorsList` | 4 | ShowIFCExportSettings, GetIFCExportTranslators, ImportIssuesFromBCF, IFCFileOperation |
| `ACAPI_Database_NewDatabase` | 4 | CreateDetails, CreateWorksheets, Create3DDocuments, CreateLayout |
| `ACAPI_Database_GetMasterLayoutDatabases` | 4 | CreateLayout, SetLayoutSettings, GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Navigator_GetLayoutSets` | 4 | CreateLayout, GetLayoutSettings, SetLayoutSettings, RenameNavigatorItem |
| `ACAPI_Navigator_SetNavigatorItemPosition` | 4 | CreateLayout, ChangeLayoutSubsetSettings, MoveNavigatorItem, ReorderNavigatorItems |
| `ACAPI_Navigator_GetNavigatorParentItem` | 4 | ChangeLayoutSubsetSettings, RenameNavigatorItem, ReorderNavigatorItems, GetNavigatorParentItems |
| `ACAPI::MEP::Branch::Get` | 4 | GetDetailsOfElements, GetMEPElementDetails, ModifyMEPRoutingElements, RebuildMEPRoutingElements |
| `ACAPI_AutoText_GetNoteKeywordForAutotextID` | 4 | GetDetailsOfElements, ModifyAssociativeDimensions, GetDimensionData, GetNoteAutoTextKeywords |
| `ACAPI_Renovation_GetActualRenovationFilter` | 4 | GetCollisions, DeleteElements, GetRenovationFilters, SetActiveRenovationFilter |
| `ACAPI_Polygon_DeletePolyNode` | 4 | SplitElements, ModifyWalls, ModifySlabs, ModifyRoofs |
| `ACAPI_Polygon_InsertPolyNode` | 4 | SplitElements, ModifyWalls, ModifySlabs, ModifyRoofs |
| `ACAPI_LibraryPart_ChangeAParameter` | 4 | SetGDLParametersOfElements, ChangeLibraryPartOfElements, CreateWindows, CreateDoors |
| `ACAPI_LibraryPart_GetLibPartToolVariation` | 4 | ChangeLibraryPartOfElements, GetAvailableLibraryParts, GetLibraryPartTypeDetails, GetUnusedLibraryParts |
| `ACAPI_Grouping_GetGroup` | 4 | CreateGroups, UngroupElements, GetGroupsOfElements, GetElementsOfGroups |
| `ACAPI_ProjectOperation_ReloadLibraries` | 4 | DeleteEmbeddedLibraryItems, ReloadLibraries, CopyLibraryParts, CreateLibraryPart |
| `ACAPI_LibraryManagement_GetLibraries` | 4 | SetLibraries, AddLibraries, GetLibraries, CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_GetSection` | 4 | GetLibraryPartSections, GetLibraryPartSection, InterpretGDLScript3D, UpdateLibraryPartSections |
| `ACAPI_ModelAccess_GenerateModelWithSeparateComponents` | 4 | GetElementConnections, GetBodyMaterialsOfElements, GetCutPolygonsOfElements, GetSurfaceTypesOfElements |
| `ACAPI_Renovation_GetRenovationFilterName` | 4 | GetViewSettings, SetViewSettings, GetRenovationFilters, SetActiveRenovationFilter |
| `ACAPI_Teamwork_FindLockableObjectSet` | 4 | SetElementNotificationClient, ReserveLockableObjectSet, ReleaseLockableObjectSet, GetLockableObjectSetStatus |
| `ACAPI_ProjectOperation_Save` | 4 | SaveProject, SaveProjectAsArchive, SaveCurrentWindowAsImage, IFCFileOperation |
| `ACAPI::Cutaway::GetCuttingPlane` | 3 | Set3DCutPlanes, Get3DCutawayStatus, Set3DCutawayStatus |
| `ACAPI_View_Change3DProjectionSets` | 3 | CreateCameraSets, ModifyCameraSets, Set3DProjectionSettings |
| `ACAPI_Selection_DeselectAll` | 3 | ShowElementsIn3D, DeselectAll, UpdateZones |
| `ACAPI_View_Get3DStyle` | 3 | Get3DStyleDetails, Create3DStyles, Change3DStyles |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadCombination` | 3 | GetAnalyticalLoadCombinations, CreateAnalyticalLoadCombinations, AddLoadCasesToLoadCombination |
| `ACAPI_Analytical_GetAnalyticalLoadCombination` | 3 | GetAnalyticalLoadCombinations, CreateAnalyticalLoadCombinations, AddLoadCasesToLoadCombination |
| `ACAPI_Attribute_GetPenNum` | 3 | GetCurrentPenTable, GetPens, SetPens |
| `ACAPI_Navigator_ModelViewOptions_Search` | 3 | GetMissingAttributes, FindModelViewOption, GetModelViewOptionDetails |
| `ACAPI_Attribute_GetClassificationItems` | 3 | DuplicateAttributes, GetClassificationsOfAttributes, SetClassificationsOfAttributes |
| `ACAPI_Database_GetLayoutDatabases` | 3 | CreateLayout, GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_RedrawCurrentDatabase` | 3 | CreateLayout, RenameNavigatorItem, DeleteNavigatorItems |
| `ACAPI_Navigator_ChangeLayoutSets` | 3 | CreateLayout, SetLayoutSettings, RenameNavigatorItem |
| `ACAPI_Navigator_GetLayoutBook` | 3 | GetLayoutSettings, SetLayoutSettings, GetLayoutCustomScheme |
| `ACAPI_Element_GetNoteKeywordForAutotextID` | 3 | GetDetailsOfElements, ModifyAssociativeDimensions, GetDimensionData |
| `ACAPI_Renovation_SetActualRenovationFilter` | 3 | GetCollisions, DeleteElements, SetActiveRenovationFilter |
| `ACAPI_Polygon_DeleteSubPoly` | 3 | SplitElements, ModifySlabs, ModifyRoofs |
| `ACAPI_Polygon_InsertSubPoly` | 3 | SplitElements, ModifySlabs, ModifyRoofs |
| `ACAPI_Element_ChangeExt` | 3 | SetMarkerParametersOfElements, SetMarkerLibraryPartOfElements, SetInteriorElevationsDetails |
| `ACAPI_Grouping_GetAllGroupedElems` | 3 | CreateGroups, GetElementsOfGroups, GetAllElementsOfGroups |
| `ACAPI_Grouping_GetGroupedElems` | 3 | UngroupElements, GetElementsOfGroups, GetMainGroups |
| `ACAPI_CallCommand` | 3 | CreateFavoriteFolder, RenameFavoriteFolder, DeleteFavoriteFolder |
| `ACAPI_GraphicalOverride_GetOverrideCombinationList` | 3 | CreateGraphicalOverrideCombination, GetGraphicOverrideCombinations, SetActiveGraphicalOverrideCombination |
| `ACAPI_LibraryManagement_DeleteEmbeddedLibItem` | 3 | AddFilesToEmbeddedLibrary, DeleteEmbeddedLibraryItems, CreateLibraryParts |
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
| `ACAPI_Teamwork_HasConnection` | 3 | GetTeamworkProjectInfo, GetTeamworkOwnersOfDatabases, GetTeamworkRightsOfObjects |
| `ACAPI_CuttingPlane_Set3DCutawayStatus` | 2 | Set3DCutPlanes, Set3DCutawayStatus |
| `ACAPI_View_Get3DCuttingPlanes` | 2 | Set3DCutPlanes, Get3DCutPlanes |
| `ACAPI_View_Get3DStyleList` | 2 | Get3DStyles, SetCurrent3DStyle |
| `ACAPI_View_Get3DWindowSets` | 2 | Get3DWindowSettings, Set3DWindowSettings |
| `ACAPI_AnalyticalModel_GetVisibilitySettings` | 2 | GetAnalyticalVisibilitySettings, SetAnalyticalVisibilitySettings |
| `ACAPI_Analytical_GetVisibilitySettings` | 2 | GetAnalyticalVisibilitySettings, SetAnalyticalVisibilitySettings |
| `ACAPI_AnalyticalModel_GetAnalyticalLoadCase` | 2 | GetAnalyticalLoadCases, CreateAnalyticalLoadCombinations |
| `ACAPI_Analytical_GetAnalyticalLoadCase` | 2 | GetAnalyticalLoadCases, CreateAnalyticalLoadCombinations |
| `ACAPI_AnalyticalModel_GetCurveElements` | 2 | GetAnalyticalMembers, GetAnalyticalMemberDetails |
| `ACAPI_AnalyticalModel_GetSurfaceElements` | 2 | GetAnalyticalMembers, GetAnalyticalMemberDetails |
| `ACAPI_Analytical_GetCurveElements` | 2 | GetAnalyticalMembers, GetAnalyticalMemberDetails |
| `ACAPI_Analytical_GetSurfaceElements` | 2 | GetAnalyticalMembers, GetAnalyticalMemberDetails |
| `ACAPI_View_GetGhostRecord` | 2 | DeleteGhostRecords, SetGhostStorySettings |
| `ACAPI_Database_GetLocOrigo` | 2 | ShowNotificationBubble, GetCoordinateOrigins |
| `ACAPI_View_CoordToPoint` | 2 | ShowNotificationBubble, ModelToScreen |
| `ACAPI_View_ModelToScreen` | 2 | ShowNotificationBubble, ModelToScreen |
| `ACAPI_UserInput_GetLine` | 2 | GetLineFromUser, GetArcFromUser |
| `ACAPI_Toolbox_GetToolBoxMode` | 2 | GetCurrentTool, OpenSettingsDialog |
| `ACAPI_Attribute_GetAttributesFromProject` | 2 | GetAttributesFromProject, ImportAttributesFromProject |
| `ACAPI_Attribute_GetCurrPenSet` | 2 | GetCurrentPenTable, GetUnusedAttributes |
| `ACAPI_Attribute_GetPen` | 2 | GetPens, SetPens |
| `ACAPI_UserData_GetUserData` | 2 | GetUserDataOfAttributes, SetUserDataOfAttributes |
| `ACAPI_UserData_SetUserData` | 2 | SetUserDataOfAttributes, DeleteUserDataOfAttributes |
| `ACAPI_Attribute_AddClassificationItem` | 2 | DuplicateAttributes, SetClassificationsOfAttributes |
| `ACAPI_Attribute_GetPropertyDefinitions` | 2 | DuplicateAttributes, GetPropertyDefinitionsOfAttributes |
| `ACAPI_Attribute_GetPropertyValues` | 2 | DuplicateAttributes, GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_RemoveClassificationItem` | 2 | DuplicateAttributes, SetClassificationsOfAttributes |
| `ACAPI_Attribute_SetProperty` | 2 | DuplicateAttributes, SetPropertyValuesOfAttributes |
| `ACAPI_Element_GetClassificationInSystem` | 2 | GetClassificationsOfElements, SetClassificationsOfElements |
| `ACAPI_Classification_GetClassificationItemSystem` | 2 | SetClassificationsOfElements, GetClassificationItemParents |
| `ACAPI_Classification_CreateClassificationItem` | 2 | CreateClassificationSystems, CreateClassificationItems |
| `ACAPI_Classification_GetClassificationSystem` | 2 | DeleteClassificationSystems, UpdateClassificationSystems |
| `ACAPI_Element_GetUserData` | 2 | SetElementUserData, GetElementUserData |
| `ACAPI::FindViewByGuid` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI::ModelViews::FindViewByGuid` | 2 | GetDesignOptionCombinationOfViews, SetDesignOptionCombinationOfViews |
| `ACAPI_Navigator_CreateSubSet` | 2 | CreateLayoutSubset, ChangeLayoutSubsetSettings |
| `ACAPI_Navigator_GetSubSet` | 2 | GetLayoutSubsetSettings, ChangeLayoutSubsetSettings |
| `ACAPI_Database_ModifyDatabase` | 2 | SetLayoutSettings, RenameNavigatorItem |
| `ACAPI_View_GetDocumentFrom3DDefaults` | 2 | GetDocumentFrom3DDefaults, SetDocumentFrom3DDefaults |
| `ACAPI_DrawingPrimitive_ShapePrimsExt` | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `ACAPI_Element_ShapePrimsExt` | 2 | GetDrawingPrimitivesOfElements, GetDetailsOfElements |
| `ACAPI_LibPart_ShapePrims` | 2 | GetDrawingPrimitivesOfElements, GetLibraryPart2DPrimitives |
| `ACAPI_LibraryPart_ShapePrims` | 2 | GetDrawingPrimitivesOfElements, GetLibraryPart2DPrimitives |
| `ACAPI_Element_GetElemTypeName` | 2 | GetElementTypeNames, ResolveNames |
| `ACAPI::MEP::Elbow::Get` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::FlexibleSegment::Get` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::RigidSegment::Get` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI::MEP::Transition::Get` | 2 | GetDetailsOfElements, GetMEPElementDetails |
| `ACAPI_CurtainWall_GetCWHeight` | 2 | GetDetailsOfElements, ModifyCurtainWalls |
| `ACAPI_Drawing_GetDrawingLink` | 2 | GetDetailsOfElements, RenameNavigatorItem |
| `ACAPI::CreateZoneLabelingSettings` | 2 | SetZoneLabelingSettings, GetZoneLabelingSettings |
| `ACAPI_Element_GetHotspots` | 2 | GetSnapPointsOfElements, CreateRadialDimensions |
| `ACAPI_Element_Decompose` | 2 | GetRoofPlanes, CreateSkylights |
| `ACAPI_LibraryPart_CheckLibPartSubtypeOf` | 2 | SetMarkerLibraryPartOfElements, IsLibraryPartSubtypeOf |
| `ACAPI_Grouping_GetRootGroup` | 2 | UngroupElements, GetMainGroups |
| `ACAPI_ElementSet_GetData` | 2 | GetElementSetData, DeleteElementSets |
| `ACAPI_Grouping_GetUserData` | 2 | GetUserDataOfGroups, SetUserDataOfGroups |
| `ACAPI_View_IsSuspendGroupOn` | 2 | GetSuspendGroupsMode, SetSuspendGroupsMode |
| `ACAPI_Body_AddEdge` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_AddPolygon` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_AddVertex` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_Create` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_Dispose` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Body_Finish` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Element_ChangeMorphEdgeType` | 2 | CreateMorphs, ModifyMorphs |
| `ACAPI_Element_Trim_GetTrimmedElements` | 2 | ModifyShells, GetElementTrims |
| `ACAPI::Element::Opening::Get` | 2 | GetOpeningFloorPlanParameters, GetOpeningSymbolParameters |
| `ACAPI_LibraryPart_CheckLibPartSubtypeOfbyMain` | 2 | ModifyRailings, IsLibraryPartSubtypeOf |
| `ACAPI::MEP::Adapter::UniqueID` | 2 | CreateFavoritesFromElements, UpdateFavoritesFromElements |
| `ACAPI::MEP::RoutingElement::Get` | 2 | CreateFavoritesFromElements, UpdateFavoritesFromElements |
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
| `ACAPI_LibPart_EndSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
| `ACAPI_LibPart_NewSection` | 2 | CreateLibraryParts, CreateLibraryPartFromElements |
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
| `ACAPI_Database_GetDetailDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetDocumentFrom3DDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetElevationDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetInteriorElevationDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetSectionDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_Database_GetWorksheetDatabases` | 2 | GetUnusedLibraryParts, GetDatabases |
| `ACAPI_LibPart_GetSection` | 2 | InterpretGDLScript3D, UpdateLibraryPartSections |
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
| `ACAPI_Polygon_DisposeRegularizedPoly` | 2 | RegularizePolygons, RegularizePolylines |
| `ACAPI_ProjectInfo_DeleteField` | 2 | CreateProjectInfoFields, DeleteProjectInfoFields |
| `ACAPI_ProjectInfo_GetField` | 2 | DeleteProjectInfoFields, GetProjectInfoGroups |
| `ACAPI_ProjectInfo_GetFields` | 2 | DeleteProjectInfoFields, GetProjectInfoGroups |
| `ACAPI_ProjectInfo_MoveGroup` | 2 | CreateProjectInfoGroups, MoveProjectInfoGroups |
| `ACAPI_GeoLocation_GetGeoLocation` | 2 | GetGeoLocation, SetGeoLocation |
| `ACAPI_ProjectSetting_GetProjectNotes` | 2 | GetProjectNotes, SetProjectNotes |
| `ACAPI_View_Rebuild` | 2 | RebuildView, Set3DFilterAndCutSettings |
| `ACAPI_View_IsAutoIntersectOn` | 2 | GetAutoIntersect, SetAutoIntersect |
| `ACAPI_Hotlink_CreateHotlinkNode` | 2 | CreateHotlinkNodes, MergeFile |
| `ACAPI_Hotlink_GetHotlinkStoryInfo` | 2 | CreateHotlinkNodes, MergeFile |
| `ACAPI_Hotlink_ModifyHotlinkNode` | 2 | CreateHotlinkNodes, ChangeHotlinkNodes |
| `ACAPI_AddOnObject_GetObjectContent` | 2 | GetProjectDataKeys, GetProjectData |
| `ACAPI_Element_IsPropertyDefinitionAvailable` | 2 | GetPropertyValuesOfElements, GetPropertyValuesOfElementComponents |
| `ACAPI_Element_IsPropertyDefinitionValueEditable` | 2 | SetPropertyValuesOfElements, GetPropertyEditability |
| `ACAPI_Attribute_GetPropertyValuesByGuid` | 2 | SetPropertyValuesOfAttributes, SetBuiltInPropertyValuesOfAttributes |
| `ACAPI_Property_GetPropertyGroup` | 2 | DeletePropertyGroups, UpdatePropertyGroups |
| `ACAPI_Property_DeletePropertyDefinition` | 2 | CreatePropertyDefinitions, DeletePropertyDefinitions |
| `ACAPI_Rendering_SetCurrentRenderingScene` | 2 | SetCurrentRenderingScene, PhotoRender |
| `ACAPI_Revision_GetRVMIssueCustomScheme` | 2 | GetRevisionIssues, ModifyRevisionIssues |
| `ACAPI_Revision_GetRVMIssues` | 2 | GetRevisionIssues, ModifyRevisionIssues |
| `ACAPI_Element_Trim_Remove` | 2 | RemoveElementTrims, RemoveElementTrimDirection |
| `ACAPI_Element_Merge_GetMergedElements` | 2 | MergeElements, GetMergedElements |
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
| `ACAPI_AnalyticalModel_DeleteAnalyticalLoadCombination` | 1 | CreateAnalyticalLoadCombinations |
| `ACAPI_Analytical_CreateAnalyticalLoadCombination` | 1 | CreateAnalyticalLoadCombinations |
| `ACAPI_Analytical_DeleteAnalyticalLoadCombination` | 1 | CreateAnalyticalLoadCombinations |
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
| `ACAPI::CreateGSIDObject` | 1 | GetUserGSID |
| `ACAPI_HierarchicalEditing_IsInBeamEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInColumnEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInCurtainWallEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInEditMode` | 1 | GetEditModeState |
| `ACAPI_HierarchicalEditing_IsInStairEditMode` | 1 | GetEditModeState |
| `ACAPI::GetCEIPProjectID` | 1 | GetProductVersionInfo |
| `ACAPI::LicenseInfo::GetLicenseInfoManager` | 1 | GetProductVersionInfo |
| `ACAPI_CuttingPlane_Is3DCutawayEnabled` | 1 | Get3DCutawayStatus |
| `ACAPI_CuttingPlane_IsCuttingPlanesVisible` | 1 | Get3DCutawayStatus |
| `ACAPI_CuttingPlane_SetCuttingPlanesVisibility` | 1 | Set3DCutawayStatus |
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
| `ACAPI_Classification_CreateClassificationSystem` | 1 | CreateClassificationSystems |
| `ACAPI_Classification_DeleteClassificationSystem` | 1 | DeleteClassificationSystems |
| `ACAPI_Classification_DeleteClassificationItem` | 1 | DeleteClassificationItems |
| `ACAPI_Classification_ChangeClassificationSystem` | 1 | UpdateClassificationSystems |
| `ACAPI_Classification_ChangeClassificationItem` | 1 | UpdateClassificationItems |
| `ACAPI_Classification_GetClassificationItemParent` | 1 | GetClassificationItemParents |
| `ACAPI_Classification_Import` | 1 | ImportClassificationsXml |
| `ACAPI_Attribute_IsClassificationItemVisible` | 1 | GetClassificationItemVisibility |
| `ACAPI_Element_IsClassificationItemVisible` | 1 | GetClassificationItemVisibility |
| `ACAPI_Element_SetUserData` | 1 | SetElementUserData |
| `ACAPI_GetOwnResModule` | 1 | GetAddOnStartupStatistics |
| `ACAPI_WriteReport` | 1 | GetAddOnStartupStatistics |
| `ACAPI_Dialog_SettingsDialog` | 1 | OpenSettingsDialog |
| `ACAPI_Dialog_ObjectSettings` | 1 | PickLibraryPart |
| `ACAPI_Dialog_OpenLibPartFileDialog` | 1 | PickLibraryPartFile |
| `ACAPI_Dialog_OpenPictureDialog` | 1 | PickPictureFile |
| `ACAPI_Dialog_OpenOtherObjectDialog` | 1 | PickZoneStampOrLabelFile |
| `ACAPI_Dialog_SaveLibPartFileDialog` | 1 | PickLibraryPartSaveLocation |
| `ACAPI_LibraryManagement_NewLibDial` | 1 | PickLibraryFolder |
| `ACAPI_IFC_InvokeIFCExportSettingsDlg` | 1 | ShowIFCExportSettings |
| `ACAPI_Navigator_CreateLayout` | 1 | CreateLayout |
| `ACAPI_Navigator_GetSubSetDefault` | 1 | CreateLayoutSubset |
| `ACAPI_Drawing_GetNumberingGridLines` | 1 | GetDrawingNumberingGridLines |
| `ACAPI_View_ChangeDocumentFrom3DDefaults` | 1 | SetDocumentFrom3DDefaults |
| `ACAPI_DrawingPrimitive_DrawStoryControl` | 1 | GetStoryControlPrimitives |
| `ACAPI_DrawingPrimitive_ShapePrims` | 1 | GetShapePrimitivesOfElements |
| `ACAPI_Drawing_ChangeMarkerDrawingEnabled` | 1 | GetShapePrimitivesOfElements |
| `ACAPI_Drawing_IsMarkerDrawingEnabled` | 1 | GetShapePrimitivesOfElements |
| `ACAPI_DifferenceGenerator_GetState` | 1 | CaptureElementState |
| `ACAPI_DifferenceGenerator_GenerateDifference` | 1 | GetElementChangesSince |
| `ACAPI_DrawOrder_DrawOrderGetNext` | 1 | GetElementsInDrawOrder |
| `ACAPI_DrawOrder_CreationOrderGetNext` | 1 | GetElementsInCreationOrder |
| `ACAPI_DrawOrder_DisposeCreationOrderTable` | 1 | GetElementsInCreationOrder |
| `ACAPI_DrawOrder_InitCreationOrderTable` | 1 | GetElementsInCreationOrder |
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
| `ACAPI_ElementLink_Unlink` | 1 | UnlinkElements |
| `ACAPI_ElementLink_GetLinkFlags` | 1 | GetLinksOfElements |
| `ACAPI_ElementLink_GetLinks` | 1 | GetLinksOfElements |
| `ACAPI_Element_RoomReductions` | 1 | GetZoneReductions |
| `ACAPI_Internal` | 1 | UpdateZones |
| `ACAPI_Element_GetCollisions` | 1 | GetCollisions |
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
| `ACAPI_GraphicalOverride_GetVisualOverriddenImage` | 1 | GetElementPreviewImage |
| `ACAPI_Element_GetRoomImage` | 1 | GetRoomImage |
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
| `ACAPI_LibraryPart_GetHotspots` | 1 | GetHotspotsOfElements |
| `ACAPI_LibraryManagement_RunGDLParScript` | 1 | RunParameterScriptOfElements |
| `ACAPI_Grouping_CreateGroup` | 1 | CreateGroups |
| `ACAPI_View_IsAutoGroupOn` | 1 | GetAutoGroupMode |
| `ACAPI_Grouping_SetUserData` | 1 | SetUserDataOfGroups |
| `ACAPI_Grouping_ChangeSuspendGroup` | 1 | SetSuspendGroupsMode |
| `ACAPI_ElementSet_Create` | 1 | CreateElementSets |
| `ACAPI_ElementSet_Delete` | 1 | DeleteElementSets |
| `ACAPI_ElementSet_Identify` | 1 | GetElementSetsOfElements |
| `ACAPI_Element_GetElementURLRef` | 1 | GetURLReferencesOfElements |
| `ACAPI_Element_SetElementURLRef` | 1 | SetURLReferencesOfElements |
| `ACAPI_HierarchicalEditing_SolveStair` | 1 | SolveStairBaseline |
| `ACAPI_ELEMENT_MASK_CLEAR1` | 1 | ModifyWalls |
| `ACAPI_Element_GetOpeningTransformation` | 1 | GetOpeningTransformations |
| `ACAPI_LibPart_GetParams` | 1 | CreateInteriorElevations |
| `ACAPI_Favorite_GetPreviewImage` | 1 | GetFavoritePreviewImage |
| `ACAPI_Favorite_Create` | 1 | CreateFavoritesFromElements |
| `ACAPI_Favorite_Import` | 1 | ImportFavorites |
| `ACAPI_Favorite_Export` | 1 | ExportFavorites |
| `ACAPI_Favorite_Rename` | 1 | RenameFavorites |
| `ACAPI_Favorite_Delete` | 1 | DeleteFavorites |
| `ACAPI_Favorite_Read` | 1 | ReadFavoritesFile |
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
| `ACAPI_Element_GetIFCIdentifier` | 1 | GetIFCIdsOfElements |
| `ACAPI_IFC_APIGuidToIFCGuid` | 1 | GetIFCIdsOfElements |
| `ACAPI_Element_GetIFCType` | 1 | GetIFCTypeOfElements |
| `ACAPI_Element_SetIFCAttribute` | 1 | SetIFCAttributesOfElements |
| `ACAPI_Element_GetIFCPropertyValuePrimitiveType` | 1 | SetIFCPropertiesOfElements |
| `ACAPI_Element_SetIFCProperty` | 1 | SetIFCPropertiesOfElements |
| `ACAPI_Element_RemoveIFCProperty` | 1 | RemoveIFCPropertiesOfElements |
| `ACAPI_Element_SetIFCClassificationReference` | 1 | SetIFCClassificationReferencesOfElements |
| `ACAPI_Element_RemoveIFCClassificationReference` | 1 | RemoveIFCClassificationReferencesOfElements |
| `ACAPI_Markup_Create` | 1 | CreateIssue |
| `ACAPI_Markup_Delete` | 1 | DeleteIssue |
| `ACAPI_Markup_AddComment` | 1 | AddCommentToIssue |
| `ACAPI_Markup_GetComments` | 1 | GetCommentsFromIssue |
| `ACAPI_Markup_DetachElements` | 1 | DetachElementsFromIssue |
| `ACAPI_Markup_ExportToBCF` | 1 | ExportIssuesToBCF |
| `ACAPI_IFC_GetIFCRelationshipData` | 1 | ImportIssuesFromBCF |
| `ACAPI_Markup_ImportFromBCF` | 1 | ImportIssuesFromBCF |
| `ACAPI_Markup_ImportFromPDF` | 1 | ImportMarkupsFromPDF |
| `ACAPI_LibraryPart_Register` | 1 | AddFilesToEmbeddedLibrary |
| `ACAPI_LibraryManagement_CopyFilesIntoLibrary` | 1 | CopyFilesIntoEmbeddedLibrary |
| `ACAPI_LibraryManagement_GetGDLDate` | 1 | GetGDLDate |
| `ACAPI_LibraryManagement_ChangeGDLDate` | 1 | SetGDLDate |
| `ACAPI_LibraryManagement_CheckLibraries` | 1 | CheckLibraries |
| `ACAPI_LibraryManagement_ResetLibraries` | 1 | ResetLibraries |
| `ACAPI_LibraryPart_GetDetails` | 1 | GetLibraryPartTypeDetails |
| `ACAPI_LibraryPart_GetUnloadedLibpartName` | 1 | GetMissingLibPartNames |
| `ACAPI_LibraryManagement_GetLibPartOrigLocation` | 1 | GetLibraryPartOriginalLocations |
| `ACAPI_LibraryManagement_UsableGDLString` | 1 | IsUsableGDLString |
| `ACAPI_LibraryPart_GetSectionList` | 1 | GetLibraryPartSections |
| `ACAPI_LibraryPart_GetLibPartLockStatus` | 1 | GetLibraryPartIdentities |
| `ACAPI_LibraryPart_GetLibPartRefGuid` | 1 | GetLibraryPartIdentities |
| `ACAPI_LibraryPart_GetLibPartUnIDStr` | 1 | GetLibraryPartIdentities |
| `ACAPI_Teamwork_IsServerLibPart` | 1 | GetLibraryPartIdentities |
| `ACAPI_LibraryPart_CompareLibPartUnIds` | 1 | CompareLibraryPartUnIds |
| `ACAPI_LibraryPart_GetLastValidEmbeddedLPName` | 1 | GetLastValidEmbeddedLibraryPartName |
| `ACAPI_LibraryPart_PatternSearch` | 1 | SearchLibraryParts |
| `ACAPI_LibraryManagement_OpenLibraryPart` | 1 | OpenLibraryPartInEditor |
| `ACAPI_LibPart_GetSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibPart_SetUpSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryManagement_AddLibraries` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryManagement_OverwriteLibPart` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_GetSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryPart_SetUpSect_2DDrawHdl` | 1 | CreateLibraryPartFromElements |
| `ACAPI_LibraryManagement_InterpretGDLScript3D` | 1 | InterpretGDLScript3D |
| `ACAPI_LibraryManagement_CreateCopyOfGdlUserGlobalsHandle` | 1 | GetGDLUserGlobals |
| `ACAPI_LibraryManagement_DestroyCopyOfGdlUserGlobalsHandle` | 1 | GetGDLUserGlobals |
| `ACAPI_LibPart_UpdateSection` | 1 | UpdateLibraryPartSections |
| `ACAPI_LibraryPart_UpdateSection` | 1 | UpdateLibraryPartSections |
| `ACAPI_ModelAccess_GetConnectionTable` | 1 | GetElementConnections |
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
| `ACAPI_Polygon_RegularizePolygon` | 1 | RegularizePolygons |
| `ACAPI_Polygon_RegularizePolyline` | 1 | RegularizePolylines |
| `ACAPI_ProjectSetting_GetSplineMaxDist` | 1 | GetSplineMaxDistances |
| `ACAPI_AutoText_GetPropertyAutoTextKeyTable` | 1 | GetAutoTextKeys |
| `ACAPI_AutoText_GetAutoTextKeys` | 1 | GetAllAutoTextKeys |
| `ACAPI_AutoText_InterpretAutoText` | 1 | InterpretAutoTexts |
| `ACAPI_AutoText_GetNoteAutotexts` | 1 | GetNoteAutotexts |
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
| `ACAPI_ProjectSetting_SetPreferences` | 1 | SetProjectPreferences |
| `ACAPI_AddOnAddOnCommunication_Call` | 1 | IFCFileOperation |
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
| `ACAPI_Element_SetProperty` | 1 | SetPropertyValuesOfElements |
| `ACAPI_Attribute_GetPropertyValue` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_IsPropertyDefinitionAvailable` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_IsPropertyDefinitionValueEditable` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_IsPropertyDefinitionVisible` | 1 | GetPropertyValuesOfAttributes |
| `ACAPI_Attribute_SetProperties` | 1 | SetBuiltInPropertyValuesOfAttributes |
| `ACAPI_AttributeList_ModifyPropertyValue` | 1 | SetPropertyValueOfAttributes |
| `ACAPI_Attribute_ModifyPropertyValue` | 1 | SetPropertyValueOfAttributes |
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
| `ACAPI_Teamwork_SendChanges` | 1 | TeamworkSend |
| `ACAPI_Teamwork_ReceiveChanges` | 1 | TeamworkReceive |
| `ACAPI_Teamwork_GetTeamworkProjectDetails` | 1 | GetTeamworkProjectInfo |
| `ACAPI_Teamwork_ReserveElements` | 1 | ReserveElements |
| `ACAPI_Teamwork_ReleaseElements` | 1 | ReleaseElements |
| `ACAPI_Teamwork_GrantElements` | 1 | GrantElements |
| `ACAPI_Teamwork_ReserveLockable` | 1 | ReserveLockableObjectSet |
| `ACAPI_Teamwork_ReleaseLockable` | 1 | ReleaseLockableObjectSet |
| `ACAPI_Teamwork_GetLockableStatus` | 1 | GetLockableObjectSetStatus |
| `ACAPI_Teamwork_ReserveHotlinkCacheManagement` | 1 | ReserveHotlinkCacheManagement |
| `ACAPI_Teamwork_ReleaseHotlinkCacheManagement` | 1 | ReleaseHotlinkCacheManagement |
| `ACAPI_Teamwork_GetHotlinkCacheManagementOwner` | 1 | GetTeamworkStatus |
| `ACAPI_Teamwork_ProjectSharing` | 1 | GetTeamworkStatus |
| `ACAPI_Teamwork_GetTWOwner` | 1 | GetTeamworkOwnersOfDatabases |
| `ACAPI_Teamwork_UploadLibraries` | 1 | UploadLibrariesToBIMcloud |
| `ACAPI_Teamwork_RemoveLibraries` | 1 | RemoveLibrariesFromBIMcloud |
| `ACAPI_Teamwork_GetTWAccessRight` | 1 | GetTeamworkAccessRights |
| `ACAPI_Teamwork_HasCreateRight` | 1 | GetTeamworkRightsOfObjects |
| `ACAPI_Teamwork_HasDeleteModifyRight` | 1 | GetTeamworkRightsOfObjects |
| `ACAPI_Window_ChangeGridSettings` | 1 | SetGridSettings |
| `ACAPI_View_Change3DImageSets` | 1 | Set3DFilterAndCutSettings |
| `ACAPI_Navigator_DimStand_Search` | 1 | FindDimensionStandard |
| `ACAPI_GeoLocation_CanChangePlaceSets` | 1 | SetPlaceSettings |
| `ACAPI_GeoLocation_ChangePlaceSets` | 1 | SetPlaceSettings |
| `ACAPI_Element_UI2ElemPriority` | 1 | CreateBuildingMaterials |
