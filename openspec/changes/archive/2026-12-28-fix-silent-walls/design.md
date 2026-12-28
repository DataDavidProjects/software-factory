# Design

- The launcher is POSIX shell, so it runs when no good Python exists.
- Claude Code puts the `bin/` folder of a plugin on the PATH of its shell. The hooks and the roles use the same command.
- Only the guard fails closed. A crash at the start or the end of a role shows an error, but does not block.
- claude.ai and Cowork do not install a plugin with a `bin/` folder. The factory is for Claude Code only.
