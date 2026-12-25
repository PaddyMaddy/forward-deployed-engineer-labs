# Coding-agent prompts used in discovery (review every answer against the code)

## 1. Map the batch flow
Read the JCL in app/jcl and list, in run order, the jobs that touch interest, the program each step runs, and the
datasets each step reads and writes. Cite file names. Do not guess run order from names: say "order unknown" if the
JCL does not show it.

## 2. Explain one program
Explain app/cbl/CBACT04C.cbl to a business analyst: inputs, outputs, each business rule with the paragraph name and
line numbers, and anything that looks unfinished. List every place where a number is rounded or truncated.

## 3. Find the copybook users
Which programs COPY CVTRA01Y or CVACT01Y? For each, is it batch or CICS online?
