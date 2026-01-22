<div align="center">

# 🌄 Scenery
### The Wallpaper Manager for Power Users

![Platform](https://img.shields.io/badge/Platform-Linux-black?style=for-the-badge&logo=linux&logoColor=white)
![Hyprland](https://img.shields.io/badge/Hyprland-Ready-00a4a6?style=for-the-badge&logo=archlinux&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)

<p align="center">
    <em>Organize, index, and deploy your wallpaper collection with the power of the CLI.</em>
</p>

<!-- TODO: Replace placeholder with an actual screenshot -->
<img src="cli-preview.png" alt="Scenery CLI Demo" width="50%">

</div>

---

## ⚡ What is Scenery?

**Scenery** isn’t just an image folder. It’s an intelligent indexing engine designed for minimalist setups (**Arch Linux, Hyprland, Sway**).

It fixes the chaos of having thousands of images named like `wallhaven-8392.jpg`. Scenery analyzes your images, extracts dominant colors, computes their resolution, and lets you inject them into your desktop with simple commands.

### 🚀 “Galaxy Brain” Features

* **🔍 Visual CLI Search:** A beautiful `Rich`-powered UI that shows metadata and terminal previews.
* **🎨 Color Extraction:** Automatically detects whether a wallpaper is `dark`, `red`, or `nord` through palette analysis.
* **🛡️ MD5 Integrity:** Moved files? Renamed folders? Scenery uses hashes, not names, so your database never breaks.
* **🤖 Smart Import:** Recursively scans your old wallpaper folder, detects duplicates, and organizes everything automatically.
* **pipe-friendly:** Designed for chaining. `scenery get` outputs clean paths, perfect for `swww`, `feh`, or `hyprpaper`.

---

## 🖼️ Previews (current collection)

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

## 🛠️ Tech Stack

Built with modern libraries to ensure stability and speed:

* **[Typer](https://typer.tiangolo.com/):** For a robust CLI with autocomplete.
* **[Rich](https://rich.readthedocs.io/):** For a beautiful terminal UI.
* **[Pillow](https://python-pillow.org/):** Image processing.
* **[Colorgram](https://github.com/obskyr/colorgram.py):** Color palette extraction.

---

## 📦 Quick Install

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Doble-2/scenery-wallpapers.git
    cd scenery-wallpapers
    ```

2.  **Set up the environment (recommended on Arch due to PEP 668):**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -U pip
    python -m pip install -r requirements.txt
    ```

**Optional (terminal preview):**
```bash
sudo pacman -S chafa
```

3.  **Configure Paths:**
    Create your `.env` file to protect your privacy.
    ```bash
    cp .env.example .env
    # Edit .env and set the path to your old wallpapers folder

    # IMPORTANT: Use absolute paths (e.g. /home/your-user/Pictures/Wallpapers)
    ```

---

## 🎮 Usage Guide

Make sure your environment is activated. Here’s the typical workflow of an Architect:

### 1. Data Ingestion (Import)
Bring your old wallpapers into the 21st century. Scenery will copy them, avoid duplicates, and organize the structure.
```bash
python scenery.py import --verbose
```

### 2. Indexing (Index)
Analyzes files in `assets/`, extracts colors, and generates the `manifest.yaml` database.
```bash
python scenery.py index
```

### 3. Search and Filtering
Looking for something dark to code at night?
```bash
python scenery.py search --tag dark --tag minimalist
```
Default output (simpler): clickable name, resolution, tags, and colors.

Useful flags:
```bash
# Show preview (uses chafa if you’re in the VS Code terminal)
python scenery.py search --tag minecraft --preview

# Control preview size
python scenery.py search --tag minecraft --preview --preview-width 50 --preview-height 12

# Show extra columns (if you need them)
python scenery.py search --tag minecraft --show-path --show-id
```

### 4. Integration (The Magic)
Use scenery inside your Hyprland scripts or startup configuration.

**Example: Change to a random wallpaper with SWWW**
```bash
swww img $(python scenery.py get --random) --transition-type grow
```

**Example: Specific “Nord” themed wallpaper**
```bash
swww img $(python scenery.py get --tag "nord" --random)
```

---

## 📂 Repository Structure

```plaintext
scenery-wallpapers/
├── assets/          # 🖼️ Your image sanctuary (managed by Scenery)
├── src/             # 🧠 Lógica del Core y CLI
├── manifest.yaml    # 🗃️ Portable database (YAML)
└── scenery.py       # 🚀 Entry point
```

## 🤝 Contributing

Got an idea to improve the color algorithm or support more formats? PRs are welcome!

1.  Fork the repo.
2.  Create your branch (`git checkout -b feature/AmazingFeature`).
3.  Commit (`git commit -m 'Add AmazingFeature'`).
4.  Push (`git push origin feature/AmazingFeature`).
5.  Open a Pull Request.

<div align="center"> Built with 🖤 and Python by <a href="https://github.com/Doble-2">Doble-2</a> </div>
