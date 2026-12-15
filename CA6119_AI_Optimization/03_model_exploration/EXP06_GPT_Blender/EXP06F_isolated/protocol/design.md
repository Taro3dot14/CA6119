# EXP06F · Pre-run protocol

Use GPT-6.3 Astra via a new ephemeral CLI invocation in a neutral working directory containing only the unchanged registered PNG. Pass one image and the generic task in task.txt. Request no tools, no memory, no browsing or other product data. Suppress local instruction discovery, use read-only mode, disable tool features and capture the JSON event stream. Reject a trial if it invokes any tools or imports assets besides that image. Preserve the first completed answer, extracting only its Python code if fenced. No render feedback or quality-based retries. Startup failures without a generated answer may be retried. If an execution error requires repair, retain the submitted script and disclose every change.

Use an independent offline execution directory. Verify the sandbox's project-read denial with a harmless test before execution. Run Blender with factory defaults, seal initial BLEND/OBJ/MTL and report any technical limitations. Do not alter the submitted appearance or geometry. Apply one uniform scale to the comparison copy after sealing. Evaluate as in EXP06E. Keep author time separate from Blender runtime and retain poor results.

Registered SHA-256 of the sole product image: 988cb5937a4af1640bb9c0a6a47d272e96b7a8bad624c3a3549a9a5910edd4a0
