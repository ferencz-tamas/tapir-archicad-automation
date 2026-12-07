#include "RawElementDump.hpp"
#include "MigrationHelper.hpp"

// The field list (RawElementFields.inc) is generated from the AC28 DevKit by tools/gen_raw_dump_fields.py,
// so the real implementation is only compiled for Archicad 28; other versions get a stub.
#if defined (ServerMainVers_2800) && !defined (ServerMainVers_2900)
#define RAW_ELEMENT_DUMP_AVAILABLE
#include "RawElementFields.inc"

#include <cstdint>
#include <cstdio>
#include <string>
#include <type_traits>

namespace {

template<typename T>
typename std::enable_if<std::is_same<T, bool>::value>::type AddRawValue (GS::ObjectState& os, const char* name, const T& value)
{
    os.Add (name, value);
}

template<typename T>
typename std::enable_if<std::is_floating_point<T>::value>::type AddRawValue (GS::ObjectState& os, const char* name, const T& value)
{
    os.Add (name, static_cast<double> (value));
}

template<typename T>
typename std::enable_if<(std::is_integral<T>::value && !std::is_same<T, bool>::value) || std::is_enum<T>::value>::type AddRawValue (GS::ObjectState& os, const char* name, const T& value)
{
    os.Add (name, static_cast<double> (static_cast<long long> (value)));
}

// Structs and arrays: little-endian hex of the raw bytes ("hex:0a000000") up to 32 bytes, otherwise a content hash
// ("hash:<fnv-1a 64> (<n> bytes)") - enough to see THAT a big member changed.
template<typename T>
typename std::enable_if<!std::is_arithmetic<T>::value && !std::is_enum<T>::value>::type AddRawValue (GS::ObjectState& os, const char* name, const T& value)
{
    static const char digits[] = "0123456789abcdef";
    const unsigned char* bytes = reinterpret_cast<const unsigned char*> (&value);
    std::string text;
    if constexpr (sizeof (T) <= 32) {
        text = "hex:";
        for (size_t i = 0; i < sizeof (T); ++i) {
            text += digits[bytes[i] >> 4];
            text += digits[bytes[i] & 0xF];
        }
    } else {
        std::uint64_t hash = 1469598103934665603ULL;
        for (size_t i = 0; i < sizeof (T); ++i) {
            hash = (hash ^ bytes[i]) * 1099511628211ULL;
        }
        text = "hash:";
        for (int shift = 60; shift >= 0; shift -= 4) {
            text += digits[(hash >> shift) & 0xF];
        }
        text += " (" + std::to_string (sizeof (T)) + " bytes)";
    }
    os.Add (name, GS::UniString (text.c_str ()));
}

// Archicad attribute index (the number of a pen-independent attribute: layer, composite, building material, ...)
void AddRawValue (GS::ObjectState& os, const char* name, const API_AttributeIndex& value)
{
    os.Add (name, static_cast<double> (GetAttributeIndex (value)));
}

// GUIDs as text
void AddRawValue (GS::ObjectState& os, const char* name, const API_Guid& value)
{
    os.Add (name, APIGuidToString (value));
}

// "Overridden" pens / attributes: the value, or the text (not overridden)
template<typename T>
void AddRawValue (GS::ObjectState& os, const char* name, const APIOptional<T>& value)
{
    if (value.hasValue) {
        AddRawValue (os, name, value.value);
    } else {
        os.Add (name, GS::UniString ("(not overridden)"));
    }
}

// 8-bit text members
template<size_t N>
void AddRawValue (GS::ObjectState& os, const char* name, const char (&value)[N])
{
    size_t length = 0;
    while (length < N && value[length] != '\0') {
        ++length;
    }
    os.Add (name, GS::UniString (std::string (value, length).c_str ()));
}

// Unicode text members (zone name / number, ...)
template<size_t N>
void AddRawValue (GS::ObjectState& os, const char* name, const GS::uchar_t (&value)[N])
{
    os.Add (name, GS::UniString (value));
}

// The polygon of the element as readable text: poly.coords = "(x, y); (x, y); ..." (several polygons separated by " | "),
// poly.arcs = "corner 1->2: 48.1 deg; ...". Both keys are always present, empty when the element has no polygon memo.
void AddPolygonText (const API_Guid& guid, GS::ObjectState& os)
{
    const double pi = 3.14159265358979323846;
    std::string coords, arcs;
    const auto polygons = GetPolygonsFromMemoCoords (guid);
    char buf[128];
    for (size_t p = 0; p < polygons.size (); ++p) {
        if (p > 0) {
            coords += " | ";
            arcs += " | ";
        }
        for (size_t i = 0; i < polygons[p].coords.size (); ++i) {
            std::snprintf (buf, sizeof (buf), "%s(%.4f, %.4f)", i > 0 ? "; " : "", polygons[p].coords[i].x, polygons[p].coords[i].y);
            coords += buf;
        }
        for (size_t i = 0; i < polygons[p].arcs.size (); ++i) {
            const API_PolyArc& a = polygons[p].arcs[i];
            std::snprintf (buf, sizeof (buf), "%scorner %d->%d: %.2f deg", i > 0 ? "; " : "", static_cast<int> (a.begIndex), static_cast<int> (a.endIndex), a.arcAngle * 180.0 / pi);
            arcs += buf;
        }
    }
    os.Add ("poly.coords", GS::UniString (coords.c_str ()));
    os.Add ("poly.arcs", GS::UniString (arcs.c_str ()));
}

}

#define RAW_FIELD(name, member) AddRawValue (fields, name, member);
// position (offset:size) of a top-level member inside the element struct, for the raw byte dump
#define RAW_MEMBER(name, whole, member) layout += std::string (name) + ":" + std::to_string (reinterpret_cast<const char*> (&(member)) - reinterpret_cast<const char*> (&(whole))) + ":" + std::to_string (sizeof (member)) + ";";
#endif

DumpRawElementFieldsCommand::DumpRawElementFieldsCommand () :
    CommandBase (CommonSchema::Used)
{
}

GS::String DumpRawElementFieldsCommand::GetName () const
{
    return "DumpRawElementFields";
}

GS::Optional<GS::UniString> DumpRawElementFieldsCommand::GetInputParametersSchema () const
{
    return R"({
        "type": "object",
        "properties": {
            "elementId": {
                "$ref": "#/ElementId"
            }
        },
        "additionalProperties": false
    })";
}

GS::Optional<GS::UniString> DumpRawElementFieldsCommand::GetRawResponseSchema () const
{
    return R"({
        "type": "object",
        "properties": {
            "type": {
                "type": "string"
            },
            "fields": {
                "type": "object",
                "description": "Every member of the raw API element struct by its native name (shared base structs flattened as openingBase.*/shellBase.*, union members as u.<member>.*). Numbers and booleans as such, texts as strings, small structs/arrays as little-endian hex (hex:...), big ones as a content hash (hash:...)."
            }
        },
        "additionalProperties": false,
        "required": [
            "type",
            "fields"
        ]
    })";
}

GS::ObjectState DumpRawElementFieldsCommand::Execute (const GS::ObjectState& parameters, GS::ProcessControl& /*processControl*/) const
{
#ifdef RAW_ELEMENT_DUMP_AVAILABLE
    API_Guid guid = APINULLGuid;
    const GS::ObjectState* elementId = parameters.Get ("elementId");
    if (elementId != nullptr) {
        guid = GetGuidFromObjectState (*elementId);
    } else {
        API_SelectionInfo selectionInfo;
        GS::Array<API_Neig> selectedNeigs;
        const GSErrCode selErr = ACAPI_Selection_Get (&selectionInfo, &selectedNeigs, false);
        if (selErr != NoError || selectedNeigs.IsEmpty ()) {
            return CreateErrorResponse (APIERR_BADPARS, "Pass an elementId or select an element.");
        }
        guid = selectedNeigs[0].guid;
    }

    API_Element elem = {};
    elem.header.guid = guid;
    const GSErrCode err = ACAPI_Element_Get (&elem);
    if (err != NoError) {
        return CreateErrorResponse (err, "Failed to get the element.");
    }

    const API_ElemTypeID typeID = GetElemTypeId (elem.header);

    GS::ObjectState fields;
    const unsigned char* rawBase = nullptr;
    size_t rawSize = 0;
    std::string layout;
    RAW_HEAD_FIELDS
    switch (typeID) {
        case API_WallID:         RAW_FIELDS_API_WallID RAW_LAYOUT_API_WallID break;
        case API_ColumnID:       RAW_FIELDS_API_ColumnID RAW_LAYOUT_API_ColumnID break;
        case API_BeamID:         RAW_FIELDS_API_BeamID RAW_LAYOUT_API_BeamID break;
        case API_WindowID:       RAW_FIELDS_API_WindowID RAW_LAYOUT_API_WindowID break;
        case API_DoorID:         RAW_FIELDS_API_DoorID RAW_LAYOUT_API_DoorID break;
        case API_ObjectID:       RAW_FIELDS_API_ObjectID RAW_LAYOUT_API_ObjectID break;
        case API_LampID:         RAW_FIELDS_API_LampID RAW_LAYOUT_API_LampID break;
        case API_SlabID:         RAW_FIELDS_API_SlabID RAW_LAYOUT_API_SlabID break;
        case API_RoofID:         RAW_FIELDS_API_RoofID RAW_LAYOUT_API_RoofID break;
        case API_MeshID:         RAW_FIELDS_API_MeshID RAW_LAYOUT_API_MeshID break;
        case API_ZoneID:         RAW_FIELDS_API_ZoneID RAW_LAYOUT_API_ZoneID break;
        case API_CurtainWallID:  RAW_FIELDS_API_CurtainWallID RAW_LAYOUT_API_CurtainWallID break;
        case API_ShellID:        RAW_FIELDS_API_ShellID RAW_LAYOUT_API_ShellID break;
        case API_MorphID:        RAW_FIELDS_API_MorphID RAW_LAYOUT_API_MorphID break;
        case API_SkylightID:     RAW_FIELDS_API_SkylightID RAW_LAYOUT_API_SkylightID break;
        case API_StairID:        RAW_FIELDS_API_StairID RAW_LAYOUT_API_StairID break;
        case API_RailingID:      RAW_FIELDS_API_RailingID RAW_LAYOUT_API_RailingID break;
        case API_OpeningID:      RAW_FIELDS_API_OpeningID RAW_LAYOUT_API_OpeningID break;
        case API_DimensionID:    RAW_FIELDS_API_DimensionID RAW_LAYOUT_API_DimensionID break;
        case API_LevelDimensionID:RAW_FIELDS_API_LevelDimensionID RAW_LAYOUT_API_LevelDimensionID break;
        case API_RadialDimensionID:RAW_FIELDS_API_RadialDimensionID RAW_LAYOUT_API_RadialDimensionID break;
        case API_AngleDimensionID:RAW_FIELDS_API_AngleDimensionID RAW_LAYOUT_API_AngleDimensionID break;
        case API_TextID:         RAW_FIELDS_API_TextID RAW_LAYOUT_API_TextID break;
        case API_LabelID:        RAW_FIELDS_API_LabelID RAW_LAYOUT_API_LabelID break;
        case API_LineID:         RAW_FIELDS_API_LineID RAW_LAYOUT_API_LineID break;
        case API_ArcID:          RAW_FIELDS_API_ArcID RAW_LAYOUT_API_ArcID break;
        case API_CircleID:       RAW_FIELDS_API_CircleID RAW_LAYOUT_API_CircleID break;
        case API_PolyLineID:     RAW_FIELDS_API_PolyLineID RAW_LAYOUT_API_PolyLineID break;
        case API_SplineID:       RAW_FIELDS_API_SplineID RAW_LAYOUT_API_SplineID break;
        case API_PictureID:      RAW_FIELDS_API_PictureID RAW_LAYOUT_API_PictureID break;
        case API_DrawingID:      RAW_FIELDS_API_DrawingID RAW_LAYOUT_API_DrawingID break;
        case API_HatchID:        RAW_FIELDS_API_HatchID RAW_LAYOUT_API_HatchID break;
        case API_HotspotID:      RAW_FIELDS_API_HotspotID RAW_LAYOUT_API_HotspotID break;
        case API_CutPlaneID:     RAW_FIELDS_API_CutPlaneID RAW_LAYOUT_API_CutPlaneID break;
        case API_ElevationID:    RAW_FIELDS_API_ElevationID RAW_LAYOUT_API_ElevationID break;
        case API_InteriorElevationID:RAW_FIELDS_API_InteriorElevationID RAW_LAYOUT_API_InteriorElevationID break;
        case API_DetailID:       RAW_FIELDS_API_DetailID RAW_LAYOUT_API_DetailID break;
        case API_WorksheetID:    RAW_FIELDS_API_WorksheetID RAW_LAYOUT_API_WorksheetID break;
        case API_CameraID:       RAW_FIELDS_API_CameraID RAW_LAYOUT_API_CameraID break;
        default:
            return CreateErrorResponse (APIERR_BADPARS, GS::UniString::Printf ("Element type %s is not supported yet.", GetElementTypeNonLocalizedName (typeID).ToCStr ().Get ()));
    }

    if (rawBase != nullptr) {   // the complete struct as bytes, with the position of every member (also the reserved fillers)
        static const char digits[] = "0123456789abcdef";
        std::string bytes;
        bytes.reserve (rawSize * 2);
        for (size_t i = 0; i < rawSize; ++i) {
            bytes += digits[rawBase[i] >> 4];
            bytes += digits[rawBase[i] & 0xF];
        }
        fields.Add ("raw.bytes", GS::UniString (bytes.c_str ()));
        fields.Add ("raw.layout", GS::UniString (layout.c_str ()));
    }

    switch (typeID) {   // polygon (coordinates + arcs) of the polygon based elements
        case API_WallID:
        case API_SlabID:
        case API_MeshID:
        case API_ZoneID:
        case API_HatchID:
        case API_PolyLineID:
            AddPolygonText (elem.header.guid, fields);
            break;
        default:
            break;
    }

    {   // the Info Box ID (memo)
        API_ElementMemo memo = {};
        const GS::OnExit guard ([&memo] () { ACAPI_DisposeElemMemoHdls (&memo); });
        ACAPI_Element_GetMemo (elem.header.guid, &memo, APIMemoMask_ElemInfoString);
        fields.Add ("memo.elemInfoString", memo.elemInfoString != nullptr ? *memo.elemInfoString : GS::EmptyUniString);
    }

    GS::ObjectState response;
    response.Add ("type", GetElementTypeNonLocalizedName (typeID));
    response.Add ("fields", fields);
    return response;
#else
    return CreateErrorResponse (APIERR_NOTSUPPORTED, "DumpRawElementFields is only available in the Archicad 28 build.");
#endif
}
