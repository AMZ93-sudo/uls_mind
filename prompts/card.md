TASK: Build the module card for module {{MODULE}}.
Its code is in folder: {{FOLDER}}
Other modules in the system: {{OTHERS}}

Answer four questions, 2 to 6 items each:
- in: what data or calls come into this module (format, rate, source)?
- do: what does the module do, step by step?
- out: what goes out, and to which module or interface?
- fail: how are failures detected and handled?

JSON shape:
{"module": "{{MODULE}}",
 "summary": "one sentence on the module's job",
 "in":   [{"text": "...", "cite": "path/file.c:LINE"}],
 "do":   [{"text": "...", "cite": "path/file.c:LINE"}],
 "out":  [{"text": "...", "cite": "path/file.c:LINE"}],
 "fail": [{"text": "...", "cite": "path/file.c:LINE"}]}
