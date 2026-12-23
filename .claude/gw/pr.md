# pr — notas del proyecto

- **Crear, editar o fusionar un PR, en dos llamadas** (retro 0.15.0, Q-97): la primera escribe el cuerpo en un archivo
  del scratchpad; la segunda es solo la orden de `gh`, sin `&&` ni variables, con `--body-file` y la ruta absoluta
  literal. Los ganchos leen el archivo antes de que corra la orden, así que tiene que existir ya.
