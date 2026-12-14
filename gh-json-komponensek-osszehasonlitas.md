# Serialize / Deserialize JSON (jSwan) és Settings / Read Settings (Tapir) összehasonlítása

Írva: neked, a #4005/#4008 kipróbálása után. Forrás: a jSwan repo (`jSwan/Serialize.cs`, `Deserialize.cs`, `LockableJSwanComponent.cs`, `Utilities.cs`) és a #4008 ág (`SettingsComponent.cs`, `ReadSettingsComponent.cs`, `ToolSettingsComponentBase.cs`).

## 1. Röviden

| | **Settings / Read Settings** (Tapir, #4008) | **Serialize / Deserialize JSON** (jSwan) |
|---|---|---|
| Mire való | Egy Archicad eszköz (Wall, Slab…) beállító-ablakának **egy paneljét** adja át/olvassa vissza | **Bármilyen JSON** írása/olvasása |
| Alak | Rögzített: az `ToolSettings/<Tool>.json` táblából (25 eszköz × 4 panel) | Az adatból jön létre (Deserialize), vagy te alakítod ki (Serialize) |
| Be- és kimenetek | Egy bemenet/kimenet beállításonként, a **GUI felirattal** elnevezve | Egy kimenet/bemenet JSON-tulajdonságonként, a tulajdonság nevével |
| Típus | Típusos (szám, szint-index, attribútum-GUID…), hibaüzenettel | Nincs típus: egész → `Int64`, tört → `double`, szöveg, logikai, a többi JSON-szöveg |
| Beágyazott JSON | Nem (egy panel lapos) | Igen: az objektumok JSON-ként kijönnek, és a következő Deserialize tovább bontja |
| Hozzáadás/törlés | Nem lehet (a bemenetek a panelt követik) | Serialize: bemenet hozzáadása/törlése a ZUI-val, elemenként vagy listaként |
| Fájl | Nem | Deserialize: `.json` fájl elérési útját is elfogadja |
| Összekötés a párjával | Kézzel: a két komponensen ugyanazt az eszközt és panelt kell kiválasztani | **Sync**: a Serialize a Deserialize alakját automatikusan átveszi |

## 2. A Sync opció részletesen

**Mi a Sync?** A Deserialize első kimenete és a Serialize első bemenete `Sync` nevű. Ezen **adat nem megy át**, csak az alak: a Deserialize siker esetén egy `true` logikai értéket ad ki (`DA.SetData(0, new GH_Boolean(true))`), a Serialize pedig ebből csak azt használja, honnan jött a vezeték.

**Mit csinál?**
1. Ha a Serialize `Sync` bemenetére rákötsz egy Deserialize `Sync` kimenetet (`Params_ParameterSourcesChanged`), a Serialize **törli a saját dinamikus bemeneteit**, és minden Deserialize-kimenetről létrehoz egy ugyanolyan nevűt és hozzáférésű (item/list) bemenetet (`SyncInputsWith`).
2. Ha később a Deserialize alakja megváltozik (más adat, más tulajdonságok), a kimenetek újraépítése után **minden rákötött Serialize-t újra szinkronizál** (`SyncDownstreamSerializeComponents`).
3. A vezeték a szinkron után is maradhat, de nem kötelező: a bemenetek akkor is megmaradnak, ha leveszed.

**A használata:** Deserialize → (értékek módosítása) → Serialize. Pontosan az, amit a Tapirnál az *olvasd ki a beállításokat, módosítsd, írd vissza* kör jelent, de **nincs szükség eszköz- és panelválasztásra**: az alakot az adat adja.

**Mire figyelj (a kód alapján):**
- A szinkron **újraépíti a Serialize bemeneteit**, ezért a rájuk kötött vezetékek elveszhetnek (a `UnregisterInputParameter` az összes dinamikus bemenetet eltávolítja). A Tapir Settings `Rebuild`-je ezzel szemben név szerint megtartja a vezetékeket.
- A kézzel hozzáadott vagy átnevezett Serialize-bemeneteket a következő szinkron felülírja.
- Csak **közvetlen** vezetéket néz (`GetTopLevel.DocObject is Deserialize`): közbülső komponensen át nem működik.
- A Deserialize kimenetei csak akkor jönnek létre, ha az első megoldáskor **van adat**. A mentett definíció megtartja a kimeneteket, de új alakot csak az Archicadből frissített JSON ad.
- A `Lock Outputs` / `Lock Structure` menü: a zárolt Deserialize nem változtatja az alakját; a zárolt Serialize a **null és üres tulajdonságokat is beírja**. A Tapirnál ez veszélyes lehet, mert a tool komponensek csak a megadott kulcsokat írják, és egy `null` értéket az Add-On felé is elküldhetne. Alapértelmezetten a Serialize kihagyja a null értékeket, ami pont megfelel a Tapir "csak a megadott kulcsok íródnak" szabályának.

**A Tapir oldalán nincs Sync-megfelelő:** a Settings és a Read Settings ikerpár, de az eszköz és a panel mindkettőn külön van tárolva. Ha az egyiken átváltod, a másik nem követi.

## 3. A két JSON-komponens előnyei a Settings / Read Settings-szel szemben

1. **Általános, nem csak a beállító-ablakokra.** A Settings csak azt a 25 eszközt ismeri, amelynek van `ToolSettings/*.json` táblája, és csak a 4 panelt. A Deserialize minden Tapir-parancs JSON válaszát (pl. `GetDetailsOfElements`, a `Command` komponens kimenetét) és bármilyen más JSON-t is szétszed.
2. **Nem kell hozzá felirat-tábla.** A Settings kulcsai a GUI feliratok, amelyeket kézzel kell felvenni a táblába (és a `null` feliratú mezők az API nevével jelennek meg). A Deserialize a JSON valódi kulcsait mutatja, így az Add-On egy új mezője **azonnal látszik**, a plugin frissítése nélkül.
3. **Sync: egy kattintás helyett nulla.** A Serialize az alakot a Deserialize-ból veszi át, és követi, ha az változik. A Settings párosnál mindkét komponensen külön kell kiválasztani az eszközt és a panelt.
4. **Beágyazott adat.** A tömbök listaként, az objektumok JSON-ként jönnek ki, láncolhatóan. A Settings lapos, ezért a többszintű mezőkhöz (rétegszerkezet, poligon, több elemű tömb) nem elég.
5. **Szabad alakítás.** A Serialize-nak bármennyi bemenete lehet, egyenként elemként vagy listaként kezelhető, a nevük szabad, a pontokat és vektorokat pedig automatikusan `X/Y/Z` objektummá alakítja.
6. **Más rendszerekkel is használható.** A Deserialize `.json` fájlt is olvas, a Serialize kimenete pedig bármilyen webes szolgáltatásnak vagy Pythonnak átadható.
7. **Stabil definíció.** A `Lock` beállítások rögzítik az alakot, így egy kész definíció nem változik meg váratlanul.

## 4. Amiben a Settings / Read Settings jobb (hogy a kép pontos legyen)

- **Típusos és ellenőrzött:** tudja, melyik mező szám, szint-index vagy attribútum-GUID, és érthető hibát ad (`"The Height input has a value that is not a number"`). A JSON-os pár nem ellenőriz.
- **Options list** (a #4005): a legördülő lista a Settings bemenetekre tehető, mert ismeri a mező fajtáját.
- **Elem-párosítás szabálya:** 1 érték mindenkinek, vagy pontosan annyi, ahány elem van, másképp hiba. A Serialize a Grasshopper szokásos listaillesztését használja, ami a hibát elrejtheti.
- **Csak írható mezők** a Settingsben, az "Archicad csak olvassa" mezők a Read Settingsben.
- **Megőrzi a vezetékeket**, ha eszközt vagy panelt váltasz.
- **Mindig ugyanaz az alak:** a definíció Archicad nélkül is megnyílik, a kimenetek nem függnek az adattól.

## 5. Javaslat

A kettő **kiegészíti egymást**, nem helyettesíti. A Settings az útmutatott, ellenőrzött, GUI feliratos út kezdőknek. A két JSON-komponens az általános, adatvezérelt út haladóknak, és ez fedi le azt a körforgást is, amire most nincs megoldás: **Refresh → Deserialize → módosítás → Serialize (Sync) → Execute** bármelyik tool komponensen és bármelyik panelen.

Szükséges kérdések a megvalósításhoz:
- A jSwan és a Tapir is **MIT** licenc alatt van (jSwan: © 2024 Andrew Heumann). A kód átvehető a jSwan szerzői jogi sorának megtartásával és a szerző említésével, vagy újraírható. A legszebb megoldás a szerző megkérdezése.
- Ha a jSwan és a Tapir is telepítve van, a két komponens neve **ütközhet** (mindkettő `Serialize Json`). Új GUID kell, és a Tapiré más nevet kapjon (pl. egy `Tapir` előtaggal vagy a Tapir-konvenciónak megfelelő névvel).
- A Serialize kimenete egy `JDictGoo`, nem szöveg. A tool komponensek `…_JSON` bemenete szöveglistát vár, ezért a Tapirba szánt változatnak **szöveget** kell kiadnia (vagy bizonyítottan átalakíthatónak kell lennie), és ezt Rhinóban ki kell próbálni.
- A jSwan .NET Framework 4.8-ra készült. A Tapir `net7.0-windows;net7.0;net48` célokat fordít, ezért a `dynamic` használatot érdemes kiváltani.
