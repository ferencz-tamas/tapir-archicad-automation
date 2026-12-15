# Grasshopper: a ribbon that follows Archicad, and about 880 components in about 163

Proposal for the Grasshopper task force. It changes no code; it only works out the grouping.

## The problem

- The plugin has about **800 components**, almost one per Tapir command.
- The **tabs follow the C++ files**, not Archicad. `Elements` alone has 231 components: tool creation, modification, getters, selection, transformations, groups, 2D drawing, dimensions, zones, stairs, curtain walls.
- One thing has several homes: openings, 2D lines, library parts, graphic overrides, the Viewpoint tools, Teamwork.
- **We already have a better pattern**: the tool components of `DesignToolsComponents` (`Walls`, `Slabs`, …): one component with *Refresh*, *Execute*, *Create* and the dialog's panels as grouped JSON.

## The idea

1. Tabs named after how an Archicad user thinks (Toolbox sections, menus, palettes).
2. One component per Archicad thing, not per command, built like the Walls component. Delete stays a separate component.
3. A few components that work on any element (find, info, transform, …) instead of one per type and question.
4. The long tail stays reachable through the *Command* component.

## Decisions taken so far

- **MEP** and **Analytical** are tabs of their own.
- **Viewpoint** is a tab of its own: the six tools of Archicad's Viewpoint toolbox (Section, Elevation, Interior Elevation, Worksheet, Detail, Camera) with their commands.
- **Attributes**: one component per attribute type.
- **Teamwork** is a tab of its own (it has its own menu in Archicad).
- The hidden old components: not decided, and not part of this work. This document only works out the new grouping.

## Overview

| # | Tab | Components today | New |
|---|-----|------------------|----:|
| 1 | **Connect** | General (55) | 8 |
| 2 | **Project** | Project (81) | 11 |
| 3 | **Design Tools** | Design Tools (16) + Elements (about 70) | 20 |
| 4 | **MEP** | MEP (49) | 11 |
| 5 | **Analytical** | Analytical (35) | 8 |
| 6 | **Viewpoint** | Navigator (about 25) + Elements + Document Tools | 7 |
| 7 | **Document Tools** | Document Tools (11) + Elements (about 20) | 13 |
| 8 | **Elements** | Elements (about 90) + Solid Operations (11) | 16 |
| 9 | **Attributes** | Attributes (79) | 15 |
| 10 | **Data** | Classifications (21) + Properties (35) + IFC (15) + Keynotes (9) | 9 |
| 11 | **Navigator** | Navigator (about 70) | 10 |
| 12 | **Library** | Library (52) | 8 |
| 13 | **Collaboration** | Issues (11) + Revision (10) + Design Options (30) | 7 |
| 14 | **Teamwork** | Teamwork (5) + Project (4) + General | 3 |
| 15 | **Favorites** | Favorites (27) | 4 |
| 16 | **Utilities** | Utilities (13) + ExecuteCommands | 13 |
| | **Total** | about 880 | **about 163** |

The counts are an estimate from the file names, not from the commands.

## Tabs, component by component

### 1. Connect (General (55) → 8)

The connection to Archicad and what the user does in the Archicad application itself.

| New component | Replaces |
|---|---|
| **Connect** | ConnectArchicad, QuitArchicad, GetAddOnVersion, GetProductVersionInfo, GetArchicadLocation, GetArchicadLicenseInfo, GetArchicadReleaseInfo, GetUserGSID |
| **Archicad** | Get/SetArchicadVisibility, Get/SetCurrentTool, GetEditModeState, GetToolboxItems, GetSpecialFolders, GetPrinterInfo, GetPrinterAndPlotterInfo, Rebuild/RedrawCurrentDatabase, RunActionCenterChecks, DeleteGhostRecords, GetMagicWandSettings |
| **Window** | ChangeWindow, CloseWindows, GetCurrentWindowType, Get/SetCurrentWindowDrawingScale, Get/Set3DCutawayStatus, ModelToScreen, ScreenToModel |
| **Pick From Archicad (a "what" list: point, line, arc, polygon, element)** | GetPointFromUser, GetLineFromUser, GetArcFromUser, GetPolygonFromUser, GetElementFromUser |
| **Pick Item (attribute, folder, library part, library folder, file)** | the 8 Pick* components |
| **Dialogs** | ShowAlert, ShowNotificationBubble, OpenSettingsDialog, ShowIFCExportSettings, Get/SetDialogAutoClose |
| **Script UI** | ShowScriptUI, GetScriptUIResult |
| **Commands (list)** | GetCommands |

### 2. Project (Project (81) → 11)

The project as a file and its project-wide settings (the Archicad File, Options and Project menus). Teamwork reservation moved to its own tab.

| New component | Replaces |
|---|---|
| **Project** | NewProject, OpenProject, SaveProject, SaveProjectAsArchive, SaveAsModuleFile, CloseProject, MergeFile |
| **Stories** | GetStories, SetStories, InsertStory, ModifyStory, DeleteStory |
| **Project Info (fields and groups)** | GetProjectInfo, Get/Create/Delete/Rename/Move ProjectInfoFields and ...Groups (11 components) |
| **Project Location (location, survey point, origins, sun)** | Get/SetProjectLocation, GetSurveyPointTransformation, GetCoordinateOrigins, CalculateSunPosition, GetSunSettings, SetPlaceSettings |
| **Preferences (units, dimension standards, auto-intersect, tolerance)** | Get/SetProjectPreferences, GetCalculationUnits, ConvertUnitValues, GetDimensionStandards, FindDimensionStandard, Get/SetAutoIntersect, GetExportTolerance |
| **Project Notes and Autotexts** | Get/SetProjectNotes, GetNoteAutotexts, GetNoteAutoTextKeywords, GetAllAutoTextKeys, GetAutoTextKeys, GetAutoTextName, InterpretAutoTexts, ResolveNames |
| **Hotlinks (nodes and instances)** | GetHotLinks, Create/Change/Delete/BreakHotlinkNodes, Create/ChangeHotlinkInstances, UpdateHotlinks, GetHotlinkSourceStatus, GetHotlinkOwnersOfElements, GetHotlinkProxyElementTable |
| **Project Data (keys, content, module data)** | Get/Set/DeleteProjectData, GetProjectDataKeys, Get/Store/DeleteModulData |
| **Rendering and Images** | GetRenderingScenes, SetCurrentRenderingScene, PhotoRender, GetCurrentViewImage, SaveCurrentWindowAsImage, PrintView, RebuildView |
| **Renovation Status** | GetRenovationStatusNames, Get/SetActiveRenovationFilter (from Navigator) |
| **Last 3D Defaults** | Get/SetLast3DDefaultLevels |

### 3. Design Tools (Design Tools (16) + Elements (about 70) → 20)

Every 3D tool of the Toolbox, built like the existing Walls component. MEP, Analytical and the Viewpoint tools have tabs of their own.

| New component | Replaces |
|---|---|
| **Walls, Slabs, Columns, Beams, Roofs, Shells, Meshes, Morphs, Zones, Doors, Windows, Skylights, Curtain Walls, Railings, Objects, Lamps** | the existing tool components plus CreateX / ModifyX / RecreateX of the same type in Elements (about 45 components) |
| **Stairs** | CreateStairs, ModifyStairs, RecreateStairs, SolveStairBaseline, GetStairOutlines |
| **Openings (the Opening tool)** | CreateOpenings, ModifyOpenings, PlaceOpenings, Get/SetOpeningDefault, Get/SetOpeningDetails, Get/SetOpeningFloorPlanParameters, Get/SetOpeningSymbolParameters, GetOpeningTransformations |
| **Grid** | CreateGridElements, GetGridElements, GetGridElementDefaults |
| **Curtain Wall Parts (frames, panels, classes)** | ModifyCurtainWallFrames / Panels / Classes, GetCalculatedParametersOfCurtainWallSubElements, GetCurtainWallAbsoluteBottoms |

- The Recreate* commands become a flag or fourth action of the tool component: they are a variant of Modify.
- The work per tool is its ToolSettings/<Tool>.json table, which the project already requires.

### 4. MEP (MEP (49) → 11)

The MEP Modeler. The component names of the five element tools are to be checked against the MEP Modeler's tool list.

| New component | Replaces |
|---|---|
| **MEP Elements: Pipes, Ducts, Cable Carriers, Fittings, Equipment** | CreateMEPElements, ModifyMEPElements, GetMEPElements, GetMEPElementDetails, CreateMEPRoutingElements, ModifyMEPRoutingElements, RebuildMEPRoutingElements, Get/SetMEPRoutingParameters, GetMEPRoutingElements, CreateMEPFlexibleSegments, GetMEPToolDefaults |
| **Ports and Connections** | GetMEPPorts, ModifyMEPPorts, ConnectMEPElements, CheckMEPPortConnectability, TransferMEPSettings |
| **Systems (physical systems, groups, distribution, take-offs)** | Create/Modify/DeleteMEPPhysicalSystems, GetMEPPhysicalSystemsOfElements, Get/Create/ModifyMEPSystemGroups, GetMEPDistributionSystems, CreateMEPTakeOffs |
| **Preference Tables (tables, rows, containers)** | the 10 ...MEPPreferenceTable... components |
| **Electrical Devices, Panels, Circuits, Project Settings** | Create/Get/ModifyElectricalDevices, ...Panels, ...Circuits, ConnectToElectricalCircuits, Get/ModifyElectricalProjectSettings (13 components, 4 new) |

### 5. Analytical (Analytical (35) → 8)

The structural analytical model.

| New component | Replaces |
|---|---|
| **Analytical Model** | GetAnalyticalModel, GetCurrentAnalyticalModel, GetAnalyticalModelVariation, UpdateAnalyticalModel, SetAnalyticalGenerationSettingsToNoRule, GetAnalyticalModelCheckTypeId |
| **Members** | GetAnalyticalMembers, GetAnalyticalMemberDetails, GetAnalyticalMemberTypesOfElements, GetAnalyticalMemberPartGeometries, GetLCSOfAnalyticalMembers, CreateElementsFromAnalyticalMembers, Get/SetCustomCurveMemberStretch |
| **Supports** | Create/GetAnalyticalSupports |
| **Links** | Create/GetAnalyticalLinks, ConvertAnalyticalLinksToNonShortest |
| **Releases** | Get/SetAnalyticalReleases |
| **Visibility** | Get/SetAnalyticalVisibilitySettings |
| **Load Cases, Combinations, Groups** | Create/Get/Delete AnalyticalLoadCases, ...LoadCombinations, ...LoadGroups, AddLoadCasesToLoadCombination |
| **Loads** | CreateAnalyticalLoads, GetAnalyticalLoads |

### 6. Viewpoint (Navigator (about 25) + Elements + Document Tools → 7)

The six tools of Archicad's Viewpoint toolbox (Section, Elevation, Interior Elevation, Worksheet, Detail, Camera). Each is a tool component with its own settings dialog; the commands that make and change these viewpoints and their markers go there.

| New component | Replaces |
|---|---|
| **Sections** | CreateSections, ModifySections, Get/SetSectionsAndElevationsDetails (section part) |
| **Elevations** | CreateElevations, Get/SetSectionsAndElevationsDetails (elevation part) |
| **Interior Elevations** | CreateInteriorElevations, SetInteriorElevationsDetails |
| **Worksheets** | CreateWorksheets, CreateWorksheetMarkers |
| **Details** | CreateDetails, CreateDetailMarkers, ModifyDetailMarkers |
| **Cameras** | Create/Modify/GetCameras |
| **Camera Sets** | CreateCameraSets, ModifyCameraSets |

- Two tools of the picture have no gap: the settings of the 3D window, 3D styles and the view settings stay in Navigator (they are palettes, not tools).
- Create3DDocuments stays in Navigator, with the 3D Window.

### 7. Document Tools (Document Tools (11) + Elements (about 20) → 13)

Every 2D tool of the Toolbox.

| New component | Replaces |
|---|---|
| **Lines, Arcs, Circles, Polylines, Splines, Hatches, Fills** | the existing ones plus CreateLineElements, CreateArcs, CreateCircles, CreatePolylines, ModifyPolylines, CreateSplines, CreateHatches, ModifyHatches, RegularizePolylines, GetSplineMaxDistances |
| **Texts** | CreateTexts, ModifyTexts, ChangeTextContent, MeasureTexts, GetFontsByName |
| **Labels** | LabelElements, ModifyLabels, Get/SetMarkerParameters, SetMarkerLibraryPartOfElements, CreateKeynoteLabels |
| **Dimensions (linear, angle, radial, level, wall thickness, associative)** | CreateAngle/Radial/Associative/WallThicknessDimensions, ...OnSection, Modify...Dimensions, RecreateAngleDimensions, GetDimensionData, LevelDimensions |
| **Pictures** | CreatePictures, ModifyPictures |
| **Hotspots** | CreateHotspots, GetHotspotsOfElements |
| **Drawings** | Drawings, CreateDrawings, UpdateDrawings, ChangeDrawingLink, GetDrawingContentBoxes, GetDrawingNumberingGridLines |

### 8. Elements (Elements (about 90) + Solid Operations (11) → 16)

Not tools: these work on a list of GUIDs, whatever the element type.

| New component | Replaces |
|---|---|
| **Find Elements (a "what" list)** | GetAllElements, GetElementsByType, GetElementsByCriteria, GetElementAtCoordinate, FilterElements, GetElementsInCreationOrder, GetElementsInDrawOrder, GetElementsByClassification, GetElementsByIFCIds, GetSectionElements (about 14) |
| **Element Info** | GetDetailsOfElements, GetElementCategories, GetDescriptorsOfElements, GetElementTypeNames, GetElementConnections, GetRelationsOfElements, GetLinksOfElements, GetCollisions, GetConnectedElements, GetElementChangesSince, GetElementTable, GetModelSummary, Get3DModelCounts (about 15) |
| **Element Fields** | Get/SetElementFields, GetElementFieldDefinitions, Get/SetFieldsOfElementDefaults, Get/SetDetailsOfElements, RefreshElements |
| **Geometry** | Get2D/3DBoundingBoxes, Get3DGeometry, GetCutPolygons, GetShape/DrawingPrimitives, GetPolygonVertexIds, GetSnapPoints, GetModelExtent, GetTextureCoordinates (about 12) |
| **Quantities** | GetQuantities, GetSurfaceQuantities, GetBodyMaterials, GetSurfaceTypes, GetProfileValues, GetVisibleSkinStatus, GetZoneReductions |
| **Selection** | ChangeSelection, DeselectAll, HighlightElements, ZoomToElements, GetSelectedElements |
| **Transform (a mode list)** | Move, Rotate, Scale, Mirror, Copy, RotateCopy, Elevate, Align, Distribute, Split, CopyElementsToDatabase |
| **Groups and Sets** | CreateGroups, UngroupElements, GetMainGroups, Get(Elements)OfGroups, GetGroupsOfElements, Get/SetSuspendGroupsMode, GetAutoGroupMode, element sets (4), Get/SetUserDataOfGroups |
| **Lock and Link** | LockElements, UnlockElements, LinkElements, UnlinkElements |
| **Draw Order, Info Strings, URLs** | SetDrawOrder, SetElementInfoStrings, Get/SetURLReferencesOfElements, GetGraphicalOverrideStyleOfElements |
| **Library Part of Element** | Get/SetGDLParameters, ChangeLibraryPartOfElements, GetLibPartTransformations, RunParameterScriptOfElements |
| **Hierarchical Editing** | EditHierarchicalElement, FinishHierarchicalEditing, GetSubelementsOfHierarchicalElements, GetHierarchicalElementOwners |
| **Solid Operations** | Trim/Merge/Unmerge, CreateSolidOperations, Create/Remove/GetSolidElementLinks, RemoveElementTrims, RemoveElementTrimDirection, GetElementTrims, GetMergedElements (11 components, 1 new) |
| **Element State and Notifications** | Capture/ReleaseElementState, Set/RemoveElementNotificationClient |
| **Preview Images** | GetElementPreviewImage, GetRoomImage |
| **Delete Elements (kept separate)** | DeleteElements, DeleteSelectedElements, DeleteUserDataOfElements |

### 9. Attributes (Attributes (79) → 15)

One component per attribute type, as in Archicad's Attribute Manager. Every type component carries the actions all attributes share (rename, move, duplicate, reindex, folders, user data, used / unused / missing, import, consolidate, replace), so the common code is written once and the component is built from a table, like the tool components.

| New component | Replaces |
|---|---|
| **Layers** | Get/Create/Modify/Set/ReindexLayers, GetLayersDetails, Get/Set LayerOfElementDefaults |
| **Layer Combinations** | Get/Set/ActivateLayerCombination(s), GetCurrentLayerCombination |
| **Pens and Pen Tables** | GetPens, SetPens, ModifyPens, GetPenTables, CreatePenTables, GetCurrentPenTable |
| **Line Types** | GetLines, CreateLines, ConsolidateLines |
| **Fill Types** | GetFills, CreateFills, ConsolidateFills |
| **Surfaces** | GetSurfaces, CreateSurfaces |
| **Building Materials** | GetBuildingMaterials, CreateBuildingMaterials, GetBuildingMaterialPhysicalProperties |
| **Composites** | GetComposites, CreateComposites |
| **Profiles** | GetProfiles, CreateProfiles |
| **Zone Categories** | GetZoneCategories, CreateZoneCategories |
| **MEP Systems** | GetMEPSystems, CreateMEPSystems |
| **Graphic Override Rules** | Create/Get/Modify/Move GraphicOverrideRules, SetGraphicOverrideRuleOrder |
| **Graphic Override Rule Groups** | Create/Get/Rename/Delete GraphicOverrideRuleGroups, SetGraphicOverrideRuleGroupOrder |
| **Graphic Override Combinations** | Create/Get/Modify/Delete GraphicOverrideCombinations, Get/SetActiveGraphicalOverrideCombination (from Navigator) |
| **Delete Attributes (kept separate)** | DeleteAttributes, DeleteAndReplaceAttributes, DeleteAttributeFolders |

- The shared commands (GetAttributesByType, RenameAttributes, MoveAttributesAndFolders, DuplicateAttributes, Reindex..., CreateAttributeFolders, ...UserDataOfAttributes, GetUnused/Used/MissingAttributes, ImportAttributesFromProject, Consolidation) are an action of every type component, not a component of their own.

### 10. Data (Classifications (21) + Properties (35) + IFC (15) + Keynotes (9) → 9)

Information attached to elements and attributes.

| New component | Replaces |
|---|---|
| **Classification Systems (systems and items)** | Get/Create/Update/DeleteClassificationSystems, ...ClassificationItems, FindClassificationItemById, GetClassificationItemParents, GetClassificationItemVisibility, ImportClassificationsXml, GetAllClassifications |
| **Classify (a Target list: elements, attributes, tool defaults)** | Get/SetClassificationsOfElements, ...OfAttributes, ...OfElementDefaults, GetClassificationsOfToolDefaults, GetClassificationOfAttributesInSystem |
| **Property Definitions (groups and definitions)** | Create/Update/Delete/Get/Search property definitions and groups, FindPropertyByGuid/Name, ImportPropertiesXml, GetAllProperties, GetPropertyExpressionReferences |
| **Property Values (a Target list: elements, components, attributes, defaults)** | Get/Set/Modify ...PropertyValuesOf... (14), CheckPropertyValues, GetTypedPropertyValuesOfElements, GetPropertyEditability, GetPropertyValueSummary |
| **Property Availability** | Make(Un)AvailableForElements, GetPropertyAvailabilityOfDefaults, Add/RemovePropertyTo/FromAttributes |
| **IFC** | 13 IFC components except the export ones |
| **IFC Export** | GetIFCExportTranslators, IFCFileOperation, ShowIFCExportSettings |
| **Keynotes** | the 9 Keynotes components |
| **User Data (a Target list: elements, groups)** | Get/SetElementUserData, Get/SetUserDataOfGroups |

### 11. Navigator (Navigator (about 70) → 10)

The navigator palettes and the window settings. The Viewpoint tools and the graphic overrides moved out.

| New component | Replaces |
|---|---|
| **Navigator Tree** | GetNavigatorTree, GetNavigatorItemTree, GetNavigatorParentItems, FindNavigatorItem, Rename/Move/ReorderNavigatorItems, DeleteNavigatorItems, GetDatabases, GetSchedules |
| **View Map** | CreateViewMapFolder, CreateViewsInViewMap, CloneProjectMapItemToViewMap |
| **3D Window** | Get/Set3DProjectionSettings, Get/Set3DCutPlanes, Get/Set3DFilterAndCutSettings, Get/Set3DWindowSettings, ShowElementsIn3D |
| **3D Documents** | Create3DDocuments, Get/Set3DDocumentSettings, Get/SetDocumentFrom3DDefaults |
| **3D Styles** | Get/Create/Change3DStyles, Get3DStyleDetails, SetCurrent3DStyle |
| **View Settings (view settings, view options, structure display, ghost story, grid, zoom, rotation)** | Get/Set/StoreViewSettings, Get/SetViewOptions, Get/SetStructureDisplay, Get/SetGhostStorySettings, Get/SetGridSettings, GetView2DTransformations, SetZoom, ResetZoom, FitInWindow, SetViewRotation |
| **Model View Options** | GetModelViewOptions, GetModelViewOptionDetails, FindModelViewOption, GetRenovationFilters |
| **Layouts (layouts, subsets, master layouts)** | CreateLayout, Get/SetLayoutSettings, CreateLayoutSubset, Get/ChangeLayoutSubsetSettings, GetLayoutCustomScheme, SetMasterLayoutContext |
| **Publisher** | GetPublisherSets, PublishPublisherSet |
| **Add-On Viewpoints** | the 7 AddOnViewpoint components |

### 12. Library (Library (52) → 8)

Libraries and library parts.

| New component | Replaces |
|---|---|
| **Libraries** | Get/Set/ModifyLibraries, AddLibraries, ReloadLibraries, ResetLibraries, CheckLibraries, GetLibrariesOfLibParts |
| **Library Parts (find, search, details, identity, metadata, usage)** | GetLibraryPart... (about 12), Find/SearchLibraryParts, GetAvailableLibraryParts, GetUnusedLibraryParts, GetMissingLibPartNames, CompareLibraryPartUnIds, IsLibraryPartSubtypeOf |
| **Library Part Parameters** | GetLibraryPartParameterValues, SetLibraryPartParameters, GetGDLParametersOfLibraryParts |
| **Library Part Scripts (sections, scripts, 2D primitives)** | Get/SetLibraryPartScripts, GetLibraryPartSection(s), UpdateLibraryPartSections, Get/SetLibraryPartCustomSection, GetLibraryPart2DPrimitives |
| **Create Library Parts** | CreateLibraryPart(s), CreateLibraryPartFromElements, CopyLibraryParts, OpenLibraryPartInEditor |
| **Embedded Library** | AddFilesToEmbeddedLibrary, CopyFilesIntoEmbeddedLibrary, CreateFolderInEmbeddedLibrary, DeleteEmbeddedLibraryItems, GetLastValidEmbeddedLibraryPartName |
| **GDL** | Get/SetGDLDate, GetGDLUserGlobals, InterpretGDLScript3D, IsUsableGDLString |
| **Library Part Pictures** | Get/SetLibraryPartPictures, SetLibraryPartPictureImages |

### 13. Collaboration (Issues (11) + Revision (10) + Design Options (30) → 7)

Issues, revisions and design options.

| New component | Replaces |
|---|---|
| **Issues (issues, comments, attached elements)** | CreateIssue, GetAllIssues, AddCommentToIssue, GetCommentsOfIssue, Attach/DetachElementsToIssue, GetElementsAttachedToIssue |
| **Delete Issue (kept separate)** | DeleteIssue |
| **BCF and Markups** | ExportIssuesToBCF, ImportIssuesFromBCF, ImportMarkupsFromPDF |
| **Revisions (issues, changes, change markers)** | the 10 Revision components |
| **Design Options (sets, options, combinations)** | about 25 of the 30 Design Options components |
| **Design Options of Elements** | Get/MoveElementsToDesignOptions, CanMoveElementsToDesignOptions, GetDesignOptionForElements, GetElementsOfDesignOptions |
| **Hotlink Design Options** | Get/SetHotlinkDesignOptionTable(s) |

### 14. Teamwork (Teamwork (5) + Project (4) + General → 3)

Everything that exists only in a Teamwork project. In Archicad it has a menu of its own. The four reservation commands sat in Project, though their descriptions say they work in Teamwork.

| New component | Replaces |
|---|---|
| **Teamwork Status** | GetTeamworkStatus |
| **Access Rights and Owners** | GetTeamworkAccessRights, GetTeamworkRightsOfObjects, GetTeamworkOwnersOfDatabases |
| **Project Data Reservation (reserve, release, request, grant)** | ReserveProjectData, ReleaseProjectData, RequestProjectData, GrantProjectData |

- Reserving elements is not a Tapir command yet; when it comes it belongs here.

### 15. Favorites (Favorites (27) → 4)

Archicad's Favorites palette.

| New component | Replaces |
|---|---|
| **Favorites** | about 15: get, create, rename, move, search, update from elements, contents, preview, settings, defaults |
| **Favorite Folders** | Create/Rename/Move/DeleteFavoriteFolder, GetFavoriteFolders |
| **Apply Favorites** | ApplyFavorites, ApplyFavoritesToElements, ApplyFavoriteToToolDefault |
| **Favorites File** | ImportFavorites, ExportFavorites, ReadFavoritesFile |

### 16. Utilities (Utilities (13) + ExecuteCommands → 13)

Grasshopper helpers that call nothing in Archicad move here unchanged. Command sends any JSON command to Archicad or the Tapir add-on: it is the long tail (a command with no component, an AI-written definition, a command of the next release).

| New component | Replaces |
|---|---|
| **Utilities (filters, tree tools, colours, text, images, snapping)** | the 13 existing helpers, unchanged |
| **Command** | ExecuteCommands, with its list filled from GetCommands |

## Open for the task force

1. **Query components**: *Find Elements* and *Element Info* with a *what* list keep the ribbon small, but the definitions are harder to read than with a few components by question.
2. **Names of the MEP tools** (Pipes, Ducts, …) to be checked against the MEP Modeler.
3. **Delete** as one separate component per tab (this proposal) or one for elements and one for attributes only.
4. **Sixteen tabs**: if the ribbon is too wide, MEP and Analytical could be panels of Design Tools; they stay separate here.
