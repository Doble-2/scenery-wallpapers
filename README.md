<div align="center">

# 🌄 Scenery
### The Wallpaper Manager for Power Users

![Platform](https://img.shields.io/badge/Platform-Linux-black?style=for-the-badge&logo=linux&logoColor=white)
![Hyprland](https://img.shields.io/badge/Hyprland-Ready-00a4a6?style=for-the-badge&logo=archlinux&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)

<p align="center">
  <em>Organiza, indexa y despliega tu colección de fondos de pantalla con la potencia de CLI.</em>
</p>

<!-- TODO: Replace placeholder with actual screenshot -->
<img src="cli-preview.png" alt="Scenery CLI Demo" width="50%">

</div>

---

## ⚡ ¿Qué es Scenery?

**Scenery** no es solo una carpeta de imágenes. Es un motor de indexado inteligente diseñado para entornos minimalistas (**Arch Linux, Hyprland, Sway**). 

Resuelve el caos de tener miles de imágenes con nombres como `wallhaven-8392.jpg`. Scenery analiza tus imágenes, extrae sus colores predominantes, calcula su resolución y te permite inyectarlas en tu escritorio con comandos simples.

### 🚀 Características "Galaxy Brain"

* **🔍 Búsqueda Visual CLI:** Una interfaz hermosa impulsada por `Rich` que muestra metadatos y previsualizaciones en terminal.
* **🎨 Extracción de Color:** Detecta automáticamente si un wallpaper es `dark`, `red` o `nord` mediante análisis de paleta.
* **🛡️ Integridad MD5:** ¿Moviste archivos? ¿Renombraste carpetas? Scenery usa hashes, no nombres, así que tu base de datos nunca se rompe.
* **🤖 Importación Inteligente:** Escanea recursivamente tu vieja carpeta de wallpapers, detecta duplicados y organiza todo automáticamente.
* **pipe-friendly:** Diseñado para encadenarse. `scenery get` devuelve rutas limpias, perfectas para `swww`, `feh` o `hyprpaper`.

---

## 🖼️ Previews (colección actual)

<p align="center">
    <a href="assets/games/cozy-minecraft.png"><img src="assets/games/cozy-minecraft.png" width="24%" alt="cozy-minecraft" /></a>
    <a href="assets/anime/00339.jpg"><img src="assets/anime/00339.jpg" width="24%" alt="anime-00339" /></a>
    <a href="assets/space/moon.png"><img src="assets/space/moon.png" width="24%" alt="moon" /></a>
    <a href="assets/brand/arch_purple.png"><img src="assets/brand/arch_purple.png" width="24%" alt="arch-purple" /></a>
</p>

<p align="center">
    <a href="assets/space/00367.png"><img src="assets/space/00367.png" width="24%" alt="space-00367" /></a>
    <a href="assets/abstract/minimal_gradient.png"><img src="assets/abstract/minimal_gradient.png" width="24%" alt="minimal-gradient" /></a>
    <a href="assets/nature/alena-aenami-away.jpg"><img src="assets/nature/alena-aenami-away.jpg" width="24%" alt="alena-aenami-away" /></a>
    <a href="assets/abstract/platforms.png"><img src="assets/abstract/platforms.png" width="24%" alt="platforms" /></a>
</p>

---

## 🛠️ Stack Tecnológico

Construido con librerías modernas para asegurar estabilidad y velocidad:

* **[Typer](https://typer.tiangolo.com/):** Para una CLI robusta y autocompletable.
* **[Rich](https://rich.readthedocs.io/):** Para una UI de terminal hermosa.
* **[Pillow](https://python-pillow.org/):** Procesamiento de imágenes.
* **[Colorgram](https://github.com/obskyr/colorgram.py):** Extracción de paletas de color.

---

## 📦 Instalación Rápida

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/Doble-2/scenery-wallpapers.git
    cd scenery-wallpapers
    ```

2.  **Preparar el entorno (recomendado en Arch por PEP 668):**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -U pip
    python -m pip install -r requirements.txt
    ```

**Opcional (preview en terminal):**
```bash
sudo pacman -S chafa
```

3.  **Configurar Rutas:**
    Crea tu archivo `.env` para proteger tu privacidad.
    ```bash
    cp .env.example .env
    # Edita .env y pon la ruta de tu carpeta vieja de wallpapers

    # IMPORTANTE: Usa rutas absolutas (ej: /home/tu-usuario/Pictures/Wallpapers)
    ```

---

## 🎮 Guía de Uso

Asegúrate de tener el entorno activado. Aquí tienes el flujo de trabajo típico de un Arquitecto:

### 1. Ingesta de Datos (Import)
Trae tus viejos fondos de pantalla al siglo XXI. Scenery los copiará, evitará duplicados y organizará la estructura.
```bash
python scenery.py import --verbose
```

### 2. Indexado (Index)
Analiza los archivos en `assets/`, extrae colores y genera la base de datos `manifest.yaml`.
```bash
python scenery.py index
```

### 3. Búsqueda y Filtrado
¿Buscas algo oscuro para codear de noche?
```bash
python scenery.py search --tag dark --tag minimalist
```
Salida por defecto (más simple): nombre clickeable, resolución, tags y colores.

Flags útiles:
```bash
# Ver preview (usa chafa si estás en VS Code terminal)
python scenery.py search --tag minecraft --preview

# Controlar tamaño del preview
python scenery.py search --tag minecraft --preview --preview-width 50 --preview-height 12

# Mostrar columnas extra (si las necesitás)
python scenery.py search --tag minecraft --show-path --show-id
```

### 4. Integración (La Magia)
Usa scenery dentro de tus scripts de Hyprland o configuración de inicio.

**Ejemplo: Cambiar fondo aleatorio con SWWW**
```bash
swww img $(python scenery.py get --random) --transition-type grow
```

**Ejemplo: Fondo específico de tema "Nord"**
```bash
swww img $(python scenery.py get --tag "nord" --random)
```

---

## 📂 Estructura del Repositorio

```plaintext
scenery-wallpapers/
├── assets/          # 🖼️ Tu santuario de imágenes (Gestionado por Scenery)
├── src/             # 🧠 Lógica del Core y CLI
├── manifest.yaml    # 🗃️ Base de datos portable (YAML)
└── scenery.py       # 🚀 Entry point
```

## 🤝 Contribuciones

¿Tienes una idea para mejorar el algoritmo de color o soportar más formatos? ¡Los PRs son bienvenidos!

1.  Haz un Fork.
2.  Crea tu rama (`git checkout -b feature/AmazingFeature`).
3.  Commit (`git commit -m 'Add AmazingFeature'`).
4.  Push (`git push origin feature/AmazingFeature`).
5.  Abre un Pull Request.

<div align="center"> Creado con 🖤 y Python por <a href="https://github.com/Doble-2">Doble-2</a> </div>
