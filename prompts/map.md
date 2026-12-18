TASK: Build a mind map of module {{MODULE}}.
Its code is in folder: {{FOLDER}}

Structure:
- Level 1: the module's main components or processing stages (3 to 8), in data-flow order.
- Level 2: the key functions, data structures, or parameters inside each one (at most 6 each).
- Level 3 only where it really helps understanding (at most 4 each).
Use real identifiers from the code as names where possible.

JSON shape:
{"name": "{{MODULE}}",
 "children": [
   {"name": "component", "note": "what it does", "cite": "path/file.c:LINE",
    "children": [{"name": "function_or_data", "note": "what it does", "cite": "path/file.c:LINE"}]}
 ]}
