# Prompt: explain one legacy program for modernization (use with any coding agent that can read the repo)

You are documenting the COBOL program {PROGRAM} in this repository for a modernization team.

Rules:
1. Read the program and every copybook it COPYs before writing. Do not guess from names.
2. Write bullets only. Every bullet cites the exact lines it is based on as [FILE:START-END].
3. Put identifiers in backticks and literals in single quotes exactly as they appear in the source.
4. Separate "What it does", "Business rules" (conditions + outcome codes/messages) and "Posting / side effects".
5. If something is unclear (dynamic calls, data from other programs), write "UNKNOWN:" and what you would need.
6. Do not describe rules you cannot cite. A short, fully cited answer beats a long one.
