TASK: Find the connections between module {{MODULE}} and the other modules.
Its code is in folder: {{FOLDER}}
Other modules: {{OTHERS}}

List every connection you can prove from the code, both incoming and outgoing:
function calls, shared buffers, ports or interfaces, callbacks, and status flags.

JSON shape:
{"links": [
  {"from": "MODULE_NAME", "to": "MODULE_NAME", "what": "what moves between them",
   "via": "function, port, or variable name", "cite": "path/file.c:LINE"}
]}
