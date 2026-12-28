# Tools (checked 2026-12-27)

| Tool | Version | Path | Used for |
|---|---|---|---|
| Python | 3.12.10 | `%LOCALAPPDATA%\Programs\Python\Python312\python.exe` | build and checks (plain `python` opens the Store alias) |
| Node.js | 24.24.0 | inside the Codex app (`WindowsApps\OpenAI.Codex_...\cua_node\bin`) | packer `optimal29.cjs`. **Goes away or moves when Codex updates**: the project needs its own copy |
| asar | 1.91 per project notes | `work\asar\asar.exe`, SHA-256 `ecb04bce...96e8` | 65816 assembler |
| Snes9x and DeSmuME libretro cores | in `work\snes9x`, `work\ndscore09` | driven by the Python tests | game tests |
| ndspy, MobiclipDecoder, DualRip | in `work` | | DS files, films, sound |
| Chrono Trigger disassembly (dscotton) | `work\disasm\ct_disassembly-HEAD` | licence CC0 1.0 | reference |
| Git 2.56.1, GitHub CLI 2.105.0, CMake 4.4.4, .NET SDK 10.0.404, VS Build Tools 2022, WSL Ubuntu | installed | | available |

**Not found:** Unity, Unity Hub, Godot, Blender, NitroPaint, ChronoDuo, CTViewer (on PATH, in the installed-app list or in their usual folders).
**Graphics card:** GTX 1650, 4 GB. The plan's TRELLIS.2 option asks for 24 GB, so it cannot run here.
**Disk:** C: 38 GB free, D: 72 GB free.
