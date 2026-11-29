---
name: unreal-mcp
description: Automatically locate and launch Unreal Editor for project or environment creation requests, then inspect and modify the project through Unreal MCP. Use for creating or editing levels, actors, Blueprints, widgets, assets, materials, Niagara, Sequencer, animation, gameplay systems, or running editor tests; not for unrelated conceptual questions.
---

# Unreal MCP for Codex

This skill guides Codex when working with Epic's `ModelContextProtocol` and `AllToolsets` Unreal Editor plugins. In Unreal Engine 5.9, Codex may run inside **Window > Unreal Assistant** through ACP; alternatively, a local Codex client can reach `http://127.0.0.1:8000/mcp` through its own MCP configuration.

## Resource-aware execution

Before launch and during substantial scene construction, follow [resource management](references/resource-management.md). Low free RAM alone is not a blocker: adapt workload, save progress, and continue while the editor is healthy.

## Automatic startup for creation requests

When the user asks to create an Unreal project, game, level, or environment, treat opening the required editor as part of the request. Do not stop merely because Unreal is closed or MCP is disconnected. Follow [automatic startup](references/automatic-startup.md) to discover the engine, resolve or create the project, launch it, and establish a live connection before authoring content.

## Start by establishing reality

1. Confirm `unreal-mcp` is connected. If missing, perform `references/automatic-startup.md` first; use `references/setup.md` for remaining connection setup. Never pretend tools ran.
2. Discover available toolsets. Versions differ: recent servers may expose `list_toolsets`, `describe_toolsets`, `describe_tools`, and `call_tool`; some prior builds expose `describe_toolset` instead. Inspect actual live schemas rather than assuming a name or parameter.
3. Identify the active Unreal editor project and level, particularly if several editors are open. Ask for the user's intended project only if ambiguous after inspecting tools/metadata.
4. Perform one read-only tool call to validate the editor is live (e.g., actors or selections). A connected proxy or cached catalog alone is insufficient proof.

## Automatic saving and recovery

Save task-owned assets and levels after creation and each coherent build stage without waiting for a manual save request. Verify package dirty state and disk persistence. For an untitled active level, use Save Current Level As to preserve it under a unique `/Game/Recovery/` name before switching maps. Do not discard it or disable the state guard. If native tools cannot save an untitled level, use the editor UI when available; ask only when the actual save cannot be completed. Preserve all unrelated packages and avoid blanket Save All. After a successful build, reload the map, verify expected actors and assets, and set the project startup map to the completed scene. When available, use AutoSaveManager, EditorStateGuard, and LevelTransaction with the real project paths and task-owned package list. Check interrupted operations before retrying and never substitute an always-false verification callback.

## Create and edit

- Inspect before changing. Use toolset discovery and descriptions, then invoke actual tools using the exact discovered schemas. Common domains include actor/scene composition, Blueprint graph construction, content assets, UMG widgets, materials, Niagara, Sequencer, PCG, meshes, and automation tests.
- Treat tools as the authority: never claim a Blueprint was compiled, a mesh imported, or a level saved unless the corresponding live call succeeded.
- For multi-step work, establish dependencies and make ordered calls. Do not issue overlapping tool calls against the same editor state; the engine typically executes tool calls on the game thread.
- Use sensible Unreal names and folders (`BP_`, `WBP_`, `M_`, `MI_`, `SM_`, `/Game/...`) while respecting existing project conventions.
- Prefer the engine's native tools. If a capability is not exposed, inspect available toolsets before proposing an extension via `create-toolset`.
- For any bulk/dangerous change, make a recoverable source-control commit or backup first. Ask before deleting or replacing significant existing content. Minimize use of privileged Python execution inside the editor.
- Save changed assets and levels. Compile Blueprints or use Live Coding only when available and safe, then run appropriate tests. Capture tool outputs and describe what succeeded versus what is unverified.

## User-facing response

Summarize created asset paths, important decisions, validation performed, and anything the user still needs to do. A failed tool call is a failure, not a partial success. Do not describe impossible capabilities as available without a live discovery result.

## Setup and recovery

See `references/setup.md` for UE 5.9 panel and external-client setup. See `references/operations.md` for server recovery, toolset discovery, multi-editor ports, and security.

## Level transitions

Use `editor_state_guard.EditorStateGuard` and `level_transaction.LevelTransaction` with the existing UnrealSession transport. Duplicate/create -> save exact task-owned package -> verify clean -> guarded load -> verify current level -> reconcile/create actors -> save exact packages -> verify. Never call save_assets with an empty array. Reconcile interrupted writes before retrying. A matching unsaved-target load error permits one guarded save/retry only. Never discard dirty startup maps. The current native package checks do not establish complete world/sublevel/external-actor dirtiness; obtain independent evidence before setting complete_world_state_verified. Never infer that evidence from a clean current package alone. Native Windows/macOS identity verification remains delegated to UnrealSession.
