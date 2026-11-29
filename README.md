# Unreal Codex Bridge

> **Status: Experimental**  
> An open-source integration connecting OpenAI Codex to Unreal Engine via Epic Games' native Model Context Protocol (`ModelContextProtocol`) and `AllToolsets` plugins, enabling AI-assisted game development, Blueprint authoring, project intelligence, and live editor automation.

---

## 1. Project Overview

The **Unreal Codex Bridge** enables OpenAI Codex (CLI, desktop integrations, or Unreal Engine 5.9's in-editor Assistant) to inspect, query, author, and playtest inside a running Unreal Engine Editor without custom engine patches or binary injectors.

It supports two complementary workflows:

1. **External Codex via Loopback MCP (UE 5.8+, Windows & macOS):** Codex CLI or desktop clients connect to `http://127.0.0.1:8000/mcp` over Streamable HTTP/SSE, backed by cross-platform OS adapters, process/identity verification, persistent SQLite project indexing, declarative Blueprint DSL authoring, automated gameplay pipelines, and transactional auto-saving.
2. **In-Editor via Native ACP (UE 5.9+, Windows):** Codex runs directly inside **Window > Unreal Assistant** through `@agentclientprotocol/codex-acp`, while the bundled skills and `scripts/install.py` configure project plugins, local marketplace metadata, and editor automation conventions.

---

## 2. Compatibility & Prerequisites

- **Supported Platforms:** Windows 10/11 (`x86_64`, `arm64`) and macOS (Apple Silicon `arm64`, Intel `x86_64`; live Mac editor hardware testing remains conditional on hardware availability).
- **Unreal Engine Target:**
  - **Primary Verified Target:** **Unreal Engine 5.8** (verified against **UE 5.8.4 CL 58902052** on Windows).
  - **In-Editor ACP Path:** **Unreal Engine 5.9+** with **Unreal Assistant** and `@agentclientprotocol/codex-acp`.
- **Required Native Engine Plugins:**
  - `ModelContextProtocol` (`Engine/Plugins/Experimental/ModelContextProtocol/ModelContextProtocol.uplugin`)
  - `AllToolsets` (`Engine/Plugins/Experimental/Toolsets/AllToolsets/AllToolsets.uplugin`)
  - `ToolsetRegistry` (`Engine/Plugins/Experimental/ToolsetRegistry/ToolsetRegistry.uplugin`)
- **Python Runtime:** Python **3.10+** (standard library only on 3.11+; `tomli` backport supported on 3.10 via `scripts/compat_toml.py`). Tested across Python `3.10`, `3.11`, and `3.12` in CI.
- **Node.js / Codex CLI:** `@openai/codex` authenticated via `codex login` (plus `@agentclientprotocol/codex-acp` for UE 5.9 in-editor ACP).

---

## 3. Architecture & Safeguards

```
+--------------------------------------------------------------------------+
|                     OpenAI Codex / Codex CLI Agent                       |
|        (Codex CLI, Desktop Client, or UE 5.9 Unreal Assistant ACP)       |
+------------------------------------+-------------------------------------+
                                     |
                   Loopback Streamable HTTP / SSE (127.0.0.1:8000/mcp)
                                     |
                                     v
+--------------------------------------------------------------------------+
|                 Lifecycle, Intelligence & Guardrail Layer                |
|  - editor_lifecycle.py + platform_adapter/ (Windows & macOS)             |
|  - bridge_mcp.py + unreal_session.py (JSON-RPC 2.0, schema & identity)   |
|  - project_index.py / project_dependencies.py / blueprint_parser.py      |
|  - editor_state_guard.py / level_transaction.py / auto_save_manager.py   |
+------------------------------------+-------------------------------------+
                                     |
                                     v
+--------------------------------------------------------------------------+
|                           Unreal Engine Editor                           |
|  - ModelContextProtocol Native Plugin (Loopback HTTP + JSON-RPC 2.0)     |
|  - ToolsetRegistry + AllToolsets (Dynamic toolsets & call_tool dispatch) |
+--------------------------------------------------------------------------+
```

### Key Safety & Reliability Guardrails
1. **Loopback-Only Transport (`scripts/bridge_mcp.py`, `scripts/configure.py`):** Refuses remote hosts, redirects, wildcard bindings (`0.0.0.0`, `::`), and public listener overrides. Epic's native MCP endpoint is unauthenticated—never expose it beyond `127.0.0.1`.
2. **Two-Factor Project Identity Verification (`scripts/unreal_session.py`, `scripts/platform_adapter/`):** Verifies both the OS process listening on the MCP port (`UnrealEditor.exe` via Windows CIM/`netstat` or `UnrealEditor` via macOS `lsof`/`ps`/Kernel `libproc`) and active editor telemetry (`LogsToolset.GetLogEntries`) before allowing mutations.
3. **Transactional Saves & Level Guardrails (`scripts/editor_state_guard.py`, `scripts/level_transaction.py`, `scripts/auto_save_manager.py`):** Enforces save-before-load journaling, automatic persistence verification for newly created entities (Actors, Blueprints, Materials, Components, Assets), and protection against overwriting unrelated or dirty startup maps.
4. **Isolated Test & Blueprint Roots (`scripts/live_test.py`, `scripts/blueprint_spec.py`):** Confines automated test levels and generated Blueprints to `/Game/CodexBridgeTests/` and `/Game/ARC02_Tests/`.

See [`docs/SECURITY.md`](docs/SECURITY.md), [`docs/architecture.md`](docs/architecture.md), and [`docs/integration/CROSS_PLATFORM_ARCHITECTURE.md`](docs/integration/CROSS_PLATFORM_ARCHITECTURE.md) for full details.

---

## 4. Repository Contents

### Core Scripts (`scripts/`)
| Script / Package | Purpose |
| :--- | :--- |
| `editor_lifecycle.py` | Unified cross-platform lifecycle CLI (`detect`, `prepare`, `launch`, `connect`, `doctor`, `status`, `uninstall`). |
| `platform_adapter/` | OS abstraction layer (`base.py`, `detect.py`, `windows.py`, `macos.py`) for engine discovery, Codex resolution, and process verification. |
| `bridge_mcp.py` | Loopback-enforced Streamable HTTP and SSE MCP client with JSON-RPC 2.0 session handling. |
| `unreal_session.py` | Dynamic on-demand toolset discovery, JSON schema input validation, and two-factor identity verification. |
| `configure.py` | Backed-up `.uproject`, editor INI, and `.codex/config.toml` configurator with `guard_listener_overrides` security checks. |
| `install.py` | Portable project installer enabling MCP plugins, auto-start INI settings, `.codex-plugins/unreal-codex`, marketplace entry, `.codex/config.toml`, and `AGENTS.md` guidance. |
| `doctor.py` | Read-only preflight diagnostics for Python, Codex CLI, `.uproject` plugins, UE 5.8 install, Codex MCP config, TCP reachability, MCP handshake, identity, and scene checks. |
| `compat_toml.py` | Cross-version TOML compatibility helper (`tomllib` on Python 3.11+, `tomli` fallback on Python 3.10). |
| `inspect_project.py` | Read-only scene hierarchy, `/Game` asset inventory, and Blueprint graph/variable extractor. |
| `project_dependencies.py` | Asset reference graph builder with Tarjan's SCC cycle detection, bounded BFS, reverse referencers, and blast-radius analysis. |
| `blueprint_parser.py` | Epic S-expression tokenizer, nested list AST visitor, cyclomatic complexity calculator, and compact summarizer. |
| `blueprint_spec.py` | Bounded declarative Actor Blueprint graph specification validator (multi-event chains, components, variables). |
| `blueprint_codegen.py` | Deterministic Epic S-expression DSL generator from validated Blueprint specs. |
| `blueprint_mutation.py` | Guarded Blueprint creation/DSL compilation helper with cross-process `AssetLock` and pre-flight validation. |
| `blueprint_verify.py` | Semantic graph, component, variable, and compilation verification against live editor state. |
| `gameplay_automation.py` | End-to-end 8-stage declarative gameplay pipeline (`VALIDATE -> CREATE -> CONNECT -> COMPILE -> SAVE -> RELOAD -> PLAYTEST -> VERIFY`) with `ErrorRecoveryManager`. |
| `project_index.py` | Persistent SQLite + FTS5 project index with deterministic SHA-256 IDs and incremental `mtime` refresh. |
| `query_project_index.py` | Sub-10ms deterministic multi-tier context search enriched with dependency/referencer relationships. |
| `generate_project_digest.py` | Token-budgeted Markdown project context digest generator for Codex prompts. |
| `editor_state_guard.py` | Platform-neutral preflight dirtiness and PIE state guards for level transitions and package saves. |
| `level_transaction.py` | Resumable, lock-guarded save-before-load level transition manager with journaling. |
| `auto_save_manager.py` | Centralized automatic entity save manager and persistence verifier across creation transactions. |
| `playtest.py` | Cross-platform Play-In-Editor (PIE) session runner (`PIEState` lifecycle) and `Saved/Logs` telemetry harvester. |
| `live_test.py` | End-to-end live smoke test for level duplication, actor placement, transforms, saving, and reload persistence. |
| `validate_macos.py` | Native Darwin validation check exercising `MacOSAdapter` and kernel `libproc` `proc_pidpath` resolution. |

### Codex Skills (`skills/`)
| Skill | Purpose |
| :--- | :--- |
| `unreal-mcp` | Live Unreal Editor control via MCP, including `references/setup.md`, `references/operations.md`, `references/automatic-startup.md` (engine/project discovery & launch), `references/resource-management.md` (Windows memory/GPU awareness & cleanup guardrails), automatic saving, and guarded level transitions. |
| `unreal-game` | End-to-end game-authoring workflow from natural-language prompts across Windows and macOS. |
| `unreal-playtest` | Play-In-Editor (PIE) verification workflow, log scanning, and reflected state validation. |
| `create-toolset` | Guide for extending Unreal's `ToolsetRegistry` with new AI-callable static C++ or Python tools and automation tests. |
| `unreal-skill` | Guide for authoring Unreal Engine `UAgentSkill` Python classes and Content Browser UAsset skills (`AgentSkillToolset`). |

### Offline Unit Test Suite (`tests/`)
24 test modules totaling **225 unit tests**:

- `test_auto_save_manager.py` (32) — package path extraction, entity auto-save, multi-step transactions, persistence verification
- `test_blueprint_authoring.py` (26) — declarative Blueprint specs, multi-event chains, DSL generation
- `test_blueprint_mutation.py` (17) — asset locks, pre-flight AST validation, guarded mutations
- `test_macos_adapter.py` (15) — Darwin discovery, `lsof`/`ps`, kernel `proc_pidpath`, path/prefix spoofing rejection
- `test_gameplay_automation.py` (13) — 8-stage pipeline, error classification, bounded recovery retries
- `test_diagnostics.py` (9) — engine version/plugin checks, process identity rejection, dynamic toolset loading
- `test_level_transaction.py` (9) — journaled save-before-load, lock files, interrupt recovery
- `test_query_index.py` (9) — ranked deterministic search, relationship enrichment, JSON/Markdown output
- `test_bridge.py` (8) — JSON-RPC 2.0 unpacking, loopback enforcement, error mapping
- `test_configure.py` (8) — backed-up config updates, TOML idempotence, listener override guards
- `test_dependencies.py` (8) — dependency graph, Tarjan's SCC cycle detection, blast radius
- `test_playtest.py` (8) — log resolution, telemetry regex parsing, PIE lifecycle guards
- `test_windows_adapter.py` (8) — Launcher manifests, `codex.cmd`, `netstat`/CIM inspection
- `test_inspect_project.py` (7) — read-only project/scene/asset/Blueprint inspection
- `test_project_index.py` (7) — SQLite schema, FTS5 indexing, incremental updates
- `test_platform_detect.py` (6) — OS detection and adapter factory routing
- `test_transport.py` (6) — HTTP/SSE handshake, redirect refusal, pagination
- `test_blueprint_parser.py` (5) — S-expression tokenizer, AST visitor, cyclomatic complexity
- `test_editor_lifecycle.py` (5) — `detect`, `prepare`, `launch`, `status`, `uninstall` CLI flows
- `test_digest.py` (4) — token-budgeted 10-section digest generation
- `test_install.py` (4) — `.uproject` plugin enabling, INI auto-start, marketplace/TOML/AGENTS merging
- `test_plugin_packaging.py` (4) — `.codex-plugin/plugin.json`, `marketplace.json`, `.mcp.json`, and skill frontmatter validation
- `test_workflows.py` (4) — TOML array-table preservation, backslash-safe updates, offline `doctor.py` failure exit
- `test_live_guards.py` (3) — non-colliding test map naming and transform guards

---

## 5. Installation & Quick Start

### Option A: Unified Cross-Platform Lifecycle CLI (Recommended for UE 5.8+)

1. Detect local Unreal Engine installations, Codex CLI, and `.uproject` files:
   ```bash
   python scripts/editor_lifecycle.py detect
   ```
2. Prepare a project (creates backups before editing `.uproject` and INI files, enforces loopback binding):
   ```bash
   python scripts/editor_lifecycle.py prepare --project "/path/to/MyGame.uproject"
   ```
3. Launch the editor and run full preflight diagnostics:
   ```bash
   python scripts/editor_lifecycle.py launch --project "/path/to/MyGame.uproject"
   python scripts/editor_lifecycle.py doctor --project "/path/to/MyGame.uproject"
   ```
   Or invoke `scripts/doctor.py` directly:
   ```bash
   python scripts/doctor.py --project "D:\Path\To\MyGame.uproject" --engine "D:\UE_5.8"
   ```

Platform guides: [`docs/integration/INSTALL_WINDOWS.md`](docs/integration/INSTALL_WINDOWS.md) | [`docs/integration/INSTALL_MACOS.md`](docs/integration/INSTALL_MACOS.md) | [`docs/integration/TROUBLESHOOTING.md`](docs/integration/TROUBLESHOOTING.md)

### Option B: Portable Project Plugin & Skill Installer
To install the bundled plugin metadata (`.codex-plugins/unreal-codex`), skills, `.agents/plugins/marketplace.json`, `.codex/config.toml`, `AGENTS.md` guidance block, and Windows editor MCP auto-start into any Unreal project:

```powershell
python scripts/install.py --project "D:\UnrealProjects\MyGame\MyGame.uproject"
```

Add `--port <port>` to use a non-default MCP port or `--no-autostart` to leave editor auto-start INI settings unchanged.

### Option C: Unreal Engine 5.9 In-Editor ACP
On Windows with UE 5.9 (`Unreal Assistant`, `ModelContextProtocol`, and `AllToolsets` enabled):

```powershell
npm install -g @openai/codex
codex login
npm install -g @agentclientprotocol/codex-acp
```

Restart Unreal Editor, open **Window > Unreal Assistant**, select **Codex** under **Edit > Editor Preferences > General > Unreal Assistant > External Agent**, enable **Use External Agent**, and verify with a read-only prompt. See [`skills/unreal-mcp/references/setup.md`](skills/unreal-mcp/references/setup.md) for details.

### Running the Offline Test Suite

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 6. Development Status & Milestones

- **ARC 01 — Baseline MCP Connectivity & Scene Manipulation:** Verified JSON-RPC 2.0 Streamable HTTP/SSE handshake, dynamic discovery across 53 native toolsets (832 tools), template map duplication, actor spawning, property reflection, and `.umap` save/reload persistence.
- **ARC 01.5 — Stabilization & Security Hardening:** Added `guard_listener_overrides`, safe `codex.cmd` Windows resolution, and on-demand `UnrealSession.load_toolset`.
- **ARC 02 Phase 2 — Project Intelligence & Context Engine:** Implemented `inspect_project.py`, Tarjan SCC dependency graphs (`project_dependencies.py`), S-expression AST parsing (`blueprint_parser.py`), SQLite + FTS5 indexing (`project_index.py`), sub-10ms retrieval (`query_project_index.py`), and token-budgeted digests (`generate_project_digest.py`).
- **ARC 02 Phase 3 — Declarative Blueprint Authoring & Verification:** Implemented bounded specs (`blueprint_spec.py`), DSL generation (`blueprint_codegen.py`), guarded mutation (`blueprint_mutation.py`), and live semantic verification (`blueprint_verify.py`).
- **ARC 02 Phase 4 — Automated Gameplay & Auto-Save Hardening:** Implemented the 8-stage gameplay automation pipeline with `ErrorRecoveryManager` (`gameplay_automation.py`), centralized entity auto-saving (`auto_save_manager.py`), and resumable level transitions (`level_transaction.py`, `editor_state_guard.py`).
- **Integration Sprint 01 — Cross-Platform Packaging & CI:** Added Windows/macOS platform adapters, `editor_lifecycle.py`, official `.codex-plugin/plugin.json` packaging, `unreal-game`/`unreal-playtest` skills, the five-star collection benchmark (`benchmarks/five_star_game/`), and GitHub Actions CI (`.github/workflows/ci.yml` on `windows-latest`, `macos-latest`, and `macos-15`).

---

## 7. Known Limitations

- **Experimental Engine APIs:** Epic's `ModelContextProtocol` and `AllToolsets` plugins are marked Experimental and may change schemas or tool names between engine builds.
- **Unauthenticated Local Server:** The native Unreal MCP HTTP listener has no built-in authentication; keep it bound strictly to `127.0.0.1` (`docs/SECURITY.md`).
- **Single Default Port:** Running multiple Unreal Editor instances simultaneously requires distinct per-project MCP ports (`-ModelContextProtocolPort=<port>`).
- **Game Thread Serialization:** Long-running editor operations execute on Unreal's game thread and should be batched sequentially to prevent timeouts.
- **macOS Hardware Execution:** The macOS adapter is covered by offline unit tests and Darwin CI `validate_macos.py` checks; live macOS Unreal Editor verification depends on physical Mac hardware availability.

---

## 8. Roadmap

- [x] **ARC 01 & 01.5:** Loopback guards, Windows CLI detection, dynamic toolset discovery, live editor verification
- [x] **ARC 02 Phase 2:** Project intelligence, Tarjan SCC dependency mapping, S-expression AST parser, SQLite FTS5 index, compact context digest
- [x] **Integration Sprint 01:** Cross-platform Windows/macOS adapters, lifecycle CLI, plugin manifests, PIE playtest runner
- [x] **ARC 02 Phase 3 & 4:** Declarative Blueprint authoring/verification, automated 8-stage gameplay pipeline, centralized `AutoSaveManager`
- [x] **Cross-Platform CI:** GitHub Actions matrix across Windows and macOS (`windows-latest`, `macos-latest`, `macos-15`)
- [ ] **Multi-Instance Port Routing:** Automatic port discovery and collision resolution across concurrent Unreal Editor instances
- [ ] **Full UE 5.9 ACP Bridge Tooling:** Automated `codex-acp` verification and lifecycle integration beyond skill/installer support

---

## 9. Credits and Licensing

- **Original Epic Games Skills:** Portions of the bundled skills (`create-toolset`, `unreal-skill`, `unreal-mcp` baseline) are adapted from Epic Games' MIT-licensed `unreal-engine-skills-for-claude-code-plugin`.
- **License:** Released under the [MIT License](LICENSE). Copyright (c) 2026 Epic Games, Inc. and contributors.
- **Disclaimer:** Independent community project; not officially affiliated with or endorsed by Epic Games or OpenAI.
