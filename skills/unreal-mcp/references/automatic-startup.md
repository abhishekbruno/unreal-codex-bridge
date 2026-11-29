# Automatic Unreal startup

Use this workflow when a creation request requires Unreal and there is no verified editor connection. Opening the editor and creating a fresh project are authorized by a request to create a project; do not ask for redundant permission.

## Discover before asking

- Inspect available Unreal MCP tools, running UnrealEditor process command lines, the current workspace for `.uproject` files, and any project path already provided in the conversation.
- On Windows, discover installed engines from Epic Launcher installation records under `C:/ProgramData/Epic/UnrealEngineLauncher/LauncherInstalled.dat`, the `HKCU/Software/Epic Games/Unreal Engine/Builds` registry key, and installed Epic Games directories. Validate the actual `Engine/Binaries/Win64/UnrealEditor.exe` path and engine version. Do not assume a version is installed based on these guides.
- Prefer the engine associated with an existing project. Never silently upgrade its EngineAssociation. If multiple existing projects remain equally plausible, ask which one while continuing read-only engine discovery.

## Resolve or create the project

- Reuse the user's specified project or the unambiguous active workspace project for requests to add content. For an explicit new-project request, create a fresh project rather than repurposing an existing one.
- When no project exists and the request is to create a scene/game/environment, choose a descriptive project name and a new folder under the user's Documents/Unreal Projects directory, announce that choice, and proceed. Use a unique suffix if the folder already exists; never overwrite it.
- Use the installed engine's supported project creation workflow or a verified Blueprint-only template. Inspect template instructions before copying; resolve placeholders and EngineAssociation correctly. If no usable creation mechanism is available, report the exact missing component instead of fabricating a working project descriptor.
- Check that ModelContextProtocol and AllToolsets actually exist in this engine before enabling them. Back up an existing `.uproject` before modifying plugin settings. Use the integration installer when its real path is available; do not invent helper script locations. Configure loopback MCP auto-start using settings supported by that installation. If native MCP is absent, explain the installed version/plugin limitation; do not download an engine or substitute an unverified server automatically.

## Launch and verify

- Reuse an editor already running the intended project. Do not start duplicate instances or close another editor with possible unsaved work.
- Launch the verified UnrealEditor executable with the absolute `.uproject` path as a separately quoted argument. The Unreal Editor is an interactive application and should be visible; keep any helper processes hidden. Do not use shell-built command strings containing untrusted paths.
- Check progress in short intervals with user updates. Allow up to five minutes for ordinary startup, inspecting the project's Saved/Logs if startup fails or stalls. Do not restart repeatedly. If shaders are still compiling, report that evidence before choosing an additional bounded wait.
- Discover the actual endpoint from project settings/logs. A TCP listener alone does not establish MCP readiness. Confirm a successful MCP handshake, discover tools from live schemas, then make a read-only call identifying the active project and level before changing assets.
- If this chat lacks newly installed MCP tools, verify local configuration and use an available supported connection route. If a Codex restart/new chat is needed to load them, state that specific remaining step. Do not claim opening Unreal made tools available in this chat.
- Continue the original creation task after the connection is verified, save the new level/assets, and report verified results. If blocked, distinguish project creation, editor launch, connection, and content creation accurately.
