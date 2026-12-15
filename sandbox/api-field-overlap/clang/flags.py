"""Compile flags of the add-on for libclang, read from the Visual Studio project CMake writes
(cmake -S archicad-addon -B <dir>/cfg<NN> -G "Visual Studio 18 2026" -A x64 -T v143 -DAC_VERSION=NN -DAC_API_DEVKIT_DIR=...).
Archicad 28 and older check the MSVC version in their headers (v142 toolset), so they are parsed
as MSVC 19.29 with C++17; 29 and newer as MSVC 19.44 with C++20."""
import re, glob, os, sys

MSVC_ROOT = r'C:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC'


def load(cfg_dir, ac_version=None):
    ac_version = str(ac_version or os.environ.get('TAPIR_AC') or re.search(r'cfg(\d+)', cfg_dir).group(1))
    old = int(ac_version) <= 28
    proj = open(os.path.join(cfg_dir, 'AddOn.vcxproj'), encoding='utf-8').read()
    inc, defs = [], []
    m = re.search(r'<AdditionalIncludeDirectories>([^<]*)', proj)
    for p in m.group(1).split(';'):
        if p and not p.startswith('%'): inc.append(p)
    m = re.search(r'<PreprocessorDefinitions>([^<]*)', proj)
    for d in m.group(1).split(';'):
        if d and not d.startswith('%') and 'CMAKE_INTDIR' not in d: defs.append(d)
    for p in re.findall(r'/external:I "([^"]+)"', proj): inc.append(p.replace('/', os.sep))
    msvc = os.path.join(MSVC_ROOT, '14.29.30133' if old else '14.44.35207', 'include')
    sdk = sorted(glob.glob(r'C:\Program Files (x86)\Windows Kits\10\Include\10.*'))[-1]
    sysinc = [msvc] + [os.path.join(sdk, x) for x in ('ucrt', 'um', 'shared')]
    args = ['-x', 'c++', '-std=c++17' if old else '-std=c++20', '-fms-compatibility', '-fms-extensions',
            '-fms-compatibility-version=19.29' if old else '-fms-compatibility-version=19.44',
            '-Wno-everything', '-ferror-limit=0',
            '-D_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH', '-D_ALLOW_KEYWORD_MACROS',
            '-D_HAS_AUTO_PTR_ETC=1', '-D_SILENCE_CXX17_ITERATOR_BASE_CLASS_DEPRECATION_WARNING',
            '-DWINDOWS', '-D_M_X64', '-D_WIN64', '-DWIN64']
    args += ['-D' + d for d in defs]
    args += ['-I' + p for p in inc]
    args += ['-isystem' + p for p in sysinc]
    return args
