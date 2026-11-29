# Resource management for Unreal creation

## Measure and continue

On Windows, inspect `Win32_OperatingSystem` free physical and virtual memory, available commit headroom, Unreal process working set and responsiveness, and GPU memory through `nvidia-smi` when available. Missing GPU telemetry is not a failure. Sample before launch, after startup, and between substantial build/compile/PIE stages. Record measurements with timestamps in the task report; avoid continuous polling.

Do not refuse or pause a task merely because free physical RAM is below an arbitrary threshold. Free RAM is not the same as available commit capacity. Continue with a small batch and observe responsiveness, memory trend, logs, and tool outcomes. Preserve the requested deliverables and work through them until verified, unless a concrete failure prevents safe progress.

Under pressure, use small sequential batches, reusable materials, primitive proxy assets, mesh instances, limited foliage and texture sizes. Discover supported native tools before reducing editor viewport scalability or realtime rendering. Record original settings and scope changes to the task editor; restore temporary settings after work. Do not silently lower requested final output quality. Save task-owned packages at checkpoints; verify save results and reload persistence before reporting completion. Never claim that a crash can be bypassed by ignoring memory limits.

If allocation errors, exhausted commit capacity, repeated editor failures, or sustained unresponsiveness occur, stop adding load, inspect the logs, save through a responsive editor when possible, and attempt a bounded recovery. Do not blindly repeat uncertain mutations or force-close an editor with unsaved work. Report an actual remaining blocker if recovery fails.

## Process cleanup

Inspect process identity, command line, ownership, and memory before considering cleanup. Automatically end only helpers launched for this task that are confirmed idle/completed and have no unsaved output. Prefer graceful shutdown. A process name or high RAM usage does not establish that it is unnecessary.

Never bulk-kill processes by memory rank. Preserve Codex/ChatGPT, Unreal instances, browsers with user sessions, OS services, security software, drivers, and unrelated applications. For other applications, identify specific candidates and ask the user to choose before graceful closure; the generic instruction to remove unnecessary processes does not identify which personal work may be discarded. Do not disable security, pagefiles, or memory protections; do not use memory-cleaner utilities or forced working-set trimming.

## Network diagnosis and tuning

Check `netsh wlan show interfaces`, active network adapters, routes and connection status. If disconnected, do not invent a signal measurement or connect to an arbitrary saved network. Local Unreal MCP runs over loopback and does not depend on Wi-Fi signal strength.

When an actual connected Wi-Fi problem affects downloads or cloud calls, inspect link signal, band, rates, and adapter-supported settings. There is no universal priority-for-signal-strength setting. Profile priority selects preferred networks; interface metric selects routes; neither increases radio signal strength. Do not describe those changes as stronger Wi-Fi.

Only apply a reversible adapter setting when the observed problem and supported values justify it. Capture the old value, explain the concrete change and any expected disconnect, and verify connectivity afterward; restore the old value if it worsens service. Ask for the desired network when ambiguous. Do not disable adapters, change DNS/routing, elevate process priority, or select arbitrary bands as a generic Unreal optimization. Continue offline/local Unreal work while unrelated Wi-Fi issues remain.
