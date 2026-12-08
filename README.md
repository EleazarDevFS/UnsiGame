# UnsiGame — Sobrevive el Semestre

Arcade top-down retro por oleadas para una kermés universitaria. El objetivo es sobrevivir oleadas cortas (partidas de **1 a 3 minutos**), sumar puntos y registrar tu nombre y carrera en el **Top 10**. El tono es humorístico y ligero: no hay violencia gráfica. Los enemigos son Examen Sorpresa, Tarea de Última Hora, Bug, Trámite Burocrático, Sueño de las 7am, Plática Larga, Fila, Proyector Dañado y obstáculos académicos inventados. Los ataques son sellos, jeringas de juguete, código, calculadoras conceptuales, frutas, pasta dental, formatos, votos y símbolos retro; no representan violencia real.

- **Resolución:** 1280×720
- **Velocidad:** 60 FPS
- **Pantalla completa:** F11
- **Pantalla completa al inicio:** no; F11 la activa
- **Assets incluidos:** sprites v2 de personajes, proyectiles, impactos, efectos y barras de vida; sonidos generados por código
- **Escenario:** UNSIS / kermés, con nombres, jefes, aliados y frases ficticios

## Instalación

Requiere **Python 3.10+**, `pygame` y `Pillow`.

### Linux / macOS · scripts incluidos

```bash
cd UnsiGame
chmod +x instalar.sh ejecutar.sh
./instalar.sh       # primera vez
./ejecutar.sh       # jugar
```

`instalar.sh` crea/reutiliza `.venv`, instala `requirements.txt`, y si `python3-venv`/`ensurepip` no está disponible instala `pygame` en `.deps` sin usar `sudo`. `ejecutar.sh` elige `.venv`, `.deps` o un `pygame` ya instalado. `R`, `F11`, ESC y los demás controles funcionan igual. `PYTHON=python3.12`, `VENV_DIR`, `LOCAL_DEPS_DIR` son opcionales.

### Linux / macOS · instalación manual

```bash
cd UnsiGame
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

### Windows

```powershell
cd UnsiGame
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

No hay que crear `assets/`. Si existe, sus contenidos son opcionales.

## Flujo de pantallas

1. **Carga** con consejos aleatorios del semestre.
2. **Título animado UnsiGame**: `Presiona ENTER para jugar`, modo kermés, Ranking Top 10.
3. **Género**: **Hombre / Mujer**. No cambia habilidades; cambia color y forma del sprite.
4. **Carrera**: nombre, sprite propio, ataque básico, poder especial, cooldown, vida y velocidad. Flechas o WASD + ENTER.
5. **Partida por oleadas**. Cada **5 oleadas** aparece un jefe; los jefes rotan. Jefe final en la **oleada 20+**: **El Sinodal Implacable**. Cada jefe tiene **2–3 fases**, barra de vida, diálogo retro con su nombre/apodo efectivo, ataques temáticos y cartel **¡Aprobado con 6!**.
6. **Game Over / victoria**: puntaje, oleada alcanzada, carrera, logros, **nombre + carrera**, guardado en `scores.json`, Top 10.

En el menú, **ESC** sale. **R** reinicio rápido. **R** durante una partida reinicia inmediatamente con los mismos personajes. **R** al terminar reinicia; después de enviar nombre y carrera, R puede reiniciar. En cualquier pantalla dentro del juego, **ESC** o el botón **INICIO** vuelve al inicio, pero primero pide confirmación. Kermés: cada jugador puede empezar sin leer mucho.

### Modo atracción

En el título, **30 segundos sin actividad** activan una demo rotativa. Muestra Ranking Top 10 y personajes, género, habilidades y posgrados. Cualquier tecla, mouse o control vuelve al menú.

### Secretos de posgrado

Se desbloquean al llegar a la **oleada 10** o con **código Konami** en el menú. El progreso se guarda en `data/progress.json`. También se puede elegir **2 jugadores** y los personajes disponibles incluyen los posgrados.

Código Konami:

```text
↑ ↑ ↓ ↓ ← → ← → B A
```

Posgrados:

- **Maestría en Administración Universitaria** — *Auditoría total*: ralentiza, daña, recupera energía y bonifica puntos.
- **Maestría en Gobierno Electrónico** — *Expediente electrónico*: atrae enemigos, daña, escuda y limpia proyectiles.
- **Maestría en Planeación Estratégica Municipal** — *Plan maestro*: crea varias zonas de impacto y ralentiza.
- **Maestría en Salud Pública** — *Vacunación*: cura, protege, invulnerable breve, limpia confusión y daña en área; ayuda al equipo.
- **Doctorado en Gobierno Electrónico** (más fuerte) — *Gobierno 360°*: mega limpieza, daño total, confusión, escudo, curación, invulnerabilidad, daño/velocidad/puntos durante 8 s.

## Personajes base

Todas las carreras tienen versión **hombre y mujer**, con color/forma diferente, sin imágenes externas. Sus poderes no cambian por género.

| Carrera | Ataque básico | Especial (ESPACIO, cooldown) |
|---|---|---|
| **Administración Pública** | Sellos oficiales en línea recta | **Oficio urgente**: frena enemigos 3 s |
| **Ciencias Biomédicas** | Probetas que dejan charco dañino para enemigos | **Cultivo**: zona de daño continuo |
| **Ciencias Empresariales** | Monedas | **Inversión**: duplica puntos 8 s |
| **Enfermería** | Jeringas de juguete | **Botiquín**: recupera vida |
| **Gobierno y Desarrollo Municipal** | Boletas / votos | **Mitin**: enemigos cercanos quedan confundidos |
| **Informática** | Líneas de código rápidas | **Ctrl+Z**: borra proyectiles enemigos + invulnerable 2 s |
| **Medicina** | Estetoscopio en área reducido + lanzamiento; alcance ampliado | **Reanimación**: ayuda + permite revivir una vez por partida |
| **Nutrición** | Frutas | **Dieta balanceada**: más velocidad y daño 6 s |
| **Odontología** | Pasta dental en abanico | **Limpieza profunda**: daño en área alrededor del jugador |

## Jefes configurables

Rotación:

1. **Dr. P-Valor** (Bioestadística, dificultad altísima) — *campanas de Gauss*, *desviaciones estándar* rebotadoras, *tablas de distribución* sobre zonas del piso. Frase: **“Esto es significativo... para reprobarte.”**
2. **Maestro Segfault** (Programación, dificultad alta) — *bugs* que se multiplican, *punteros nulos* que teletransportan, *ciclos infinitos* en espiral. Frase: **“Compila a la primera, si puedes.”**
3. **Prof. Fórmula** (Matemáticas, dificultad altísima) — fórmulas en espiral, *examen sorpresa* que aparece de la nada. Frase: **“Y esto va en el examen.”**
4. **Directora Burocracia** — formatos y sellos; *filas* como muros móviles. Frase: **“Falta una copia de su copia.”**
5. **El Sinodal Implacable** (final, oleada 20+) — combina ataques de todos; acelera por fases.

Nombres son **ficticios**. No incluyas nombres ni apodos de personas reales sin permiso individual. La hoja extra `data/README_profesores.txt` incluye el recordatorio requerido. Todos los chistes deben ser afectuosos, nunca sobre físico, apariencia o vida personal.

## Aliados aleatorios

Aparecen periódicamente como NPC power-up y también pueden soltarse ocasionalmente. Frases cortas, simpáticas y configurables:

- **Profe Buena Onda** — invulnerable breve.
- **Profe Café** — curación + velocidad.
- **Maestra Querida** — curación completa + mensaje motivador.
- **Maestra Chispa** — doble daño 10 s.
- **Asesor de Tesis** — escudo.

## Mecánicas

- **Movimiento:** WASD y/o flechas; diagonal normalizada.
- **Ataque básico automático.** Se apunta al cursor del mouse cuando hay actividad de mouse; en **modo teclado puro** o con gamepad se apunta automáticamente al enemigo vivo más cercano. Si no hay enemigo, se usa la dirección actual.
- **Cooldowns** básicos y especiales; indicador ESPACIO / ENTER.
- **Dificultad progresiva:** vida, velocidad, cantidad, resistencia, frecuencia de ataque y fases por oleada; jefes más exigentes según configuración.
- **Puntos por kills + puntaje de jefes.** **Combo** por matar seguidos; se reinicia tras unos segundos sin kills. Multiplicador de combo + bonificaciones (Inversión, Maestra Chispa, Gobierno 360°). Floating texts `+N`.
- **Power-ups soltados por enemigos:** **Café** = velocidad; **Torta** = vida; **“10 de calificación”** = invulnerable breve. También aparecen power-ups en jefes.
- **Vida** individual; escudo; invulnerable; revive. En 2P, el juego termina cuando no queda nadie con vida; un aliado/especial puede ayudar al equipo.
- **Efectos:** partículas, screen shake leve, explosiones no violentas, textos flotantes, animación de sprites, pixel retro, scanlines, cartel de jefe/aliado/victoria.
- **Logro:** **Aprobado en extraordinario** al ganar con **1 de vida**; se guarda en `data/progress.json`.
- **Pantalla de carga:** consejos como “Nunca confíes en ‘es fácil, solo es un parcial’”.

## Controles

### Un jugador

| Acción | Teclado | Mouse / gamepad |
|---|---|---|
| Mover | WASD o flechas | Stick izquierdo / D-pad |
| Apuntar | Enemigo más cercano en teclado puro | Mouse; gamepad auto-apunta |
| Especial | ESPACIO | Botón de confirmación / acción |
| Jugar | ENTER | Botón de confirmación |
| Menú 2P | `2` o `C` | Shoulder buttons en menú |
| Reinicio | `R` | — |
| Pantalla completa | `F11` | — |
| Ir al inicio | `ESC` o botón **INICIO**; confirmar | Botón atrás; confirmar |
| Género/carrera | Flechas o WASD + ENTER | D-pad + confirmar |
| Nombre + carrera | Nombre escrito · `TAB` · flechas · retroceso · ENTER | Confirmar |

### 2 jugadores locales

Elige **2 jugadores** en el menú (`2`, `C`, ENTER + ENTER en selección o gamepad shoulder buttons). P1 y P2 eligen género + carrera. Puntaje compartido.

| Jugador | Movimiento | Especial |
|---|---|---|
| **J1** | **WASD** | **ESPACIO** |
| **J2** | **Flechas** | **ENTER** |

En 2P, el disparo básico es automático hacia el enemigo más cercano. No se pisan controles: con 2P, las flechas no mueven a J1; WASD no mueve a J2. 

### Gamepad opcional

`pygame.joystick`. Un control para J1, dos para J1/J2. Soporta stick izquierdo, D-pad, confirmación, atrás y botones de acción; botones extra para J2. Un control USB en kermés funciona sin configuración. Si no hay control, todo sigue por teclado/mouse. Errores de gamepad no interrumpen la partida.

## Sprites reemplazables por PNG

No se necesita nada, pero puedes crear `assets/sprites/`. Nombre recomendado:

```text
assets/sprites/informatica_h.png
assets/sprites/informatica_m.png
assets/sprites/administracion_publica_h.png
assets/sprites/administracion_publica_m.png
assets/sprites/ciencias_biomedicas_h.png
...
```

Patrón general:

```text
assets/sprites/{id_carrera}_{h|m}.png
```

IDs base:

```text
administracion_publica
ciencias_biomedicas
ciencias_empresariales
enfermeria
gobierno_desarrollo_municipal
informatica
medicina
nutricion
odontologia
```

IDs posgrado:

```text
maestria_administracion_universitaria
maestria_gobierno_electronico
maestria_planeacion_estrategica_municipal
maestria_salud_publica
doctorado_gobierno_electronico
```

El cargador usa `pygame.image.load(...).convert_alpha()`, escala con `pygame.transform.scale`, cachea y **nunca truena si falta o está dañado**. Si existe un PNG válido, sustituye al dibujo; no se necesita tocar código. Para volver al dibujo propio, quita el PNG. PNGs cuadrados con transparencia funcionan mejor. `Hombre`/`Mujer` corresponde a `_h` / `_m`. La función `draw_sprite()` mantiene el mismo punto de reemplazo.

Sonido: si se agregan assets en otras extensiones, el juego funciona igual; no hay ningún sonido externo obligatorio. Los efectos se sintetizan con `array`, ondas y envolventes en `game/sound.py`, protegidos para sistemas sin mixer.

## Sonidos y accesibilidad kermés

Sonidos generados para selección, disparo, impacto, daño, power-up, aliado, especial, oleada, jefe, derrota, combo, victoria y game over. No hay música ni audio grabado. Velocidad `dt` limitada, 60 FPS, `clock.tick(60)`, controles simples, textos grandes, iconos/formas redundantes, diálogos retro. La información nunca depende solo de sonido. La pantalla se puede reiniciar rápido.

## `data/profesores.json`

Configuración **todos los nombres, frases, colores, valores y ataques de jefes y aliados**. Si falta, está vacío o el JSON está dañado, se cargan valores por defecto internos ficticios. Una lista con entradas incompletas se mezcla por `id` con los valores por defecto. No es necesario reescribir todos los campos.

### Jefes

```json
{
  "jefes": [
    {
      "id": "pvalor",
      "nombre": "Dr. P-Valor",
      "apodo_personalizado": "",
      "frase": "Esto es significativo... para reprobarte.",
      "color": "#7ED6A5",
      "vida": 430,
      "ataques": ["gauss", "desviacion", "tabla"],
      "velocidad": 62,
      "ataque_velocidad": 1.55,
      "fases": 3,
      "valor": 500
    }
  ],
  "aliados": []
}
```

Si `"aliados"` se omite, se conservan aliados por defecto; si se incluye, las entradas se mezclan por id. `apodo_personalizado` es **opcional**; vacío o ausente muestra `nombre`. Si tiene texto, se usa en **barra de vida, diálogo inicial, diálogo de aliado, cartel de victoria**. `nombre`, `frase`, `color`, `vida`, `ataques`, `velocidad`, `ataque_velocidad`, `fases`, `valor`; `apodo_personalizado`. No cambia reglas de honestidad ni tono.

### Aliados

```json
{
  "id": "buena_onda",
  "nombre": "Profe Buena Onda",
  "apodo_personalizado": "",
  "frase": "¡Ánimo! Hoy también se aprende.",
  "color": "#FFD166",
  "efecto": "invulnerable",
  "duracion": 5,
  "valor": 1
}
```

Efectos incluidos: `invulnerable`, `curacion_velocidad`, `curacion_total`, `doble_dano`, `escudo`. `nombre`, `frase`, `color`, `efecto`, `duracion`, `valor`, `apodo_personalizado`. `apodo_personalizado` reemplaza `nombre` en la presentación. 

### Nombres reales y tono

Lee **`data/README_profesores.txt`**. Su recordatorio es:

> Para usar apodos de personas reales, pide permiso a cada persona antes de escribirlos aquí. Mantén siempre un tono afectuoso y evita apodos sobre el físico.

No incluyas nombres ni apodos reales en código ni valores por defecto. No hagas chistes sobre físico, apariencia o vida personal. Los nombres ficticios, el tono afectuoso y la comedia académica son parte del diseño.

### Ataques de jefe disponibles

- P-Valor: `gauss`, `desviacion`, `tabla`
- Segfault: `bugs`, `punteros_nulos`, `ciclos_infinitos`
- Fórmula: `formulas_espiral`, `examen_sorpresa`
- Burocracia: `formatos`, `sellos`, `filas`
- Sinodal: todos los anteriores
- Entrada desconocida: patrón retro alternativo seguro

## Puntuaciones y progreso

- `scores.json` en la raíz: lista Top 10. Campos `name`, `score`, `wave`, `career`, `two_player`, `won`, `achievement`. `name` es el **nombre del jugador** (no solo iniciales); `career` registra **de qué carrera es**. Se ordena por puntaje y oleada. Se recupera si falta o está dañado; las escrituras son atómicas cuando es posible. Las puntuaciones antiguas con iniciales siguen pudiendo leerse.
- `data/progress.json`: `max_wave_reached`, `secrets_unlocked`, `konami_unlocked`, `achievements`.
- `data/profesores.json`: configuración de profesores ficticios.
- `data/README_profesores.txt`: permiso, tono y apodo.
- Borra `scores.json` + `data/progress.json` para una kermés limpia; el juego recrea valores seguros. Para conservar ranking del evento, respalda `scores.json`.

## Arquitectura del código

```text
UnsiGame/
├── main.py                 # pantallas, eventos, gamepad, Konami, ciclo 60 FPS
├── requirements.txt        # solo pygame
├── README.md
├── scores.json             # Top 10
├── assets/sprites/         # PNG opcionales
├── data/
│   ├── profesores.json     # jefes + aliados
│   ├── progress.json       # desbloqueos / logros
│   └── README_profesores.txt
└── game/
    ├── config.py           # constantes, colores, JSON seguro, valores internos
    ├── characters.py       # 9 licenciaturas + 5 posgrados; h/m; PNG/dibujo
    ├── player.py           # movimiento, ataques, vida, buffs, especiales
    ├── enemies.py          # enemigos, spawn, steering, confusión/lento, Bug split
    ├── bosses.py           # 5 jefes, fases, ataques, configuración, nombres
    ├── projectiles.py      # proyectiles, zonas, muros; formas por tipo
    ├── powerups.py         # Café, Torta, 10 de calificación
    ├── allies.py           # NPC aliados configurables
    ├── screens.py          # título, carga, selección, ranking, fin, attract
    ├── ranking.py          # Top 10 + progreso + logros
    ├── effects.py          # partículas, shake, floating texts, UI helpers
    ├── sound.py            # sonidos sintetizados seguros
    └── game.py             # WaveGame: oleadas, colisiones, combo, especiales, render
```

## Pruebas rápidas

```bash
python -m py_compile main.py game/*.py
```

Smoke test headless en Linux:

```bash
SDL_VIDEODUMMY=1 SDL_AUDIODRIVER=dummy python main.py
```

Para probar con dummy driver, ejecuta `timeout 5`. Errores de assets o audio no deben interrumpir. 

## Comentarios

Código comentado en español. `display_name()` centraliza `apodo_personalizado or nombre`. `safe_color()`, `safe_float()`, `safe_int()` protegen configuración. `_load_optional_sprite()` aísla PNG inválidos. `Game` no requiere internet, cuentas, fuentes, imágenes ni periféricos externos.
