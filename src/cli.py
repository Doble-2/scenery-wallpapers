import typer
import random
import os
import shutil
import subprocess
from typing import Optional, List
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import box
from rich.text import Text
try:
    from rich.image import Image as RichImage
except Exception:  # pragma: no cover - optional rich image support
    RichImage = None


from src.core import WallpaperManager, is_valid_image
from src.config import LEGACY_PATH, IMPORTED_PATH, PROJECT_ROOT
from src.utils import setup_logging, get_logger

app = typer.Typer()
console = Console()
logger = get_logger(__name__)

@app.command(name="import")
def import_wallpapers(
    source: Path = typer.Option(LEGACY_PATH, help="Source directory to import from"),
    verbose: bool = False
):
    """Recursively scans and imports wallpapers from the source directory."""
    setup_logging(verbose)
    manager = WallpaperManager()
    
    if not source.exists():
        console.print(f"[bold red]Error:[/bold red] Source path {source} does not exist.")
        raise typer.Exit(code=1)

    # Collect files first (to know total for progress bar)
    console.print(f"[yellow]Scanning {source}...[/yellow]")
    files_to_process = []
    
    # Simple recursive walk
    for root, _, files in os.walk(source):
        for file in files:
            files_to_process.append(Path(root) / file)
            
    added_count = 0
    skipped_count = 0
    errors_count = 0
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True
    ) as progress:
        task = progress.add_task(f"Importing {len(files_to_process)} files...", total=len(files_to_process))
        
        for src_path in files_to_process:
            progress.update(task, advance=0, description=f"Processing {src_path.name}")
            
            try:
                success, msg = manager.add_imported_file(src_path, IMPORTED_PATH)
                if success:
                    added_count += 1
                else:
                    skipped_count += 1
                    logger.debug(f"Skipped {src_path.name}: {msg}")
            except Exception as e:
                errors_count += 1
                logger.error(f"Error importing {src_path}: {e}")
            
            progress.update(task, advance=1)
            
    console.print(f"\n[bold green]Import Completed[/bold green]")
    console.print(f"Added: {added_count}")
    console.print(f"Skipped (Duplicates/Invalid): {skipped_count}")
    console.print(f"Errors: {errors_count}")


@app.command()
def index(verbose: bool = False):
    """Scans the assets directory and updates the manifest.yaml database."""
    setup_logging(verbose)
    manager = WallpaperManager()
    from src.config import ASSETS_PATH

    with console.status("[bold green]Indexing wallpapers... (This might act slow for color extraction)[/bold green]", spinner="dots"):
        manager.scan_and_index(ASSETS_PATH)
    
    console.print(f"[bold green]Index updated successfully![/bold green] ({len(manager.manifest)} entries)")


@app.command()
def search(
    tags: List[str] = typer.Option([], "--tag", help="Filter by tag (auto or manual). Repeatable: --tag minecraft --tag cozy"),
    color: Optional[str] = typer.Option(None, help="Filter by color (approx hex or simple name logic todo)"),
    size: Optional[str] = typer.Option(None, help="Filter by size (e.g., 1920x1080)"),
    date: Optional[str] = typer.Option(None, help="Filter by date added (YYYY-MM-DD)"),
    filename : Optional[str] = typer.Option(None, help="Filter by filename (partial match)"),
    random_pick: bool = typer.Option(False, "--random", help="Pick a random result"),
    limit: int = typer.Option(10, help="Max results to show"),
    preview: bool = typer.Option(False, "--preview", help="Show image previews (terminal support required)"),
    preview_width: Optional[int] = typer.Option(None, "--preview-width", help="Preview width in terminal cells (default: auto)"),
    preview_height: Optional[int] = typer.Option(None, "--preview-height", help="Preview height in terminal cells (default: auto)"),
    show_path: bool = typer.Option(False, "--show-path", help="Show full absolute path column"),
    show_id: bool = typer.Option(False, "--show-id", help="Show MD5 ID column"),
    verbose: bool = False
):
    """Search for wallpapers in the index."""
    setup_logging(verbose)
    manager = WallpaperManager()
    results = []

    # Filtering Logic
    for md5, data in manager.manifest.items():
        match = True
        
        # Tag Filter (repeatable)
        if tags:
            haystack = [t.lower() for t in data.get("auto_tags", []) + data.get("manual_tags", [])]
            for needle in tags:
                needle_l = needle.lower()
                if needle_l in haystack:
                    continue
                # Partial match support
                if not any(needle_l in t for t in haystack):
                    match = False
                    break
        
        # Color Filter (Simple placeholder logic for now)
        if color and match:
            # Check if color string is in hex colors provided
            # data['colors'] is a list of hex strings e.g. ["#aabbcc", ...]
            # If user searches "red", this won't match. 
            # Implementing a basic hex check.
            found_color = False
            for c in data.get("colors", []):
                if color.lower() in c.lower():
                    found_color = True
                    break
            if not found_color:
                match = False
        if size and match:
            if data.get("resolution") != size:
                match = False
        if date and match:
            if data.get("date_added", "") != date:
                match = False
        if name and match:
            if name.lower() not in Path(data.get("path", "")).name.lower():
                match = False
        if match:
            results.append((md5, data))

    if not results:
        console.print("[yellow]No wallpapers found matching criteria.[/yellow]")
        return

    if random_pick:
        results = [random.choice(results)]

    # Display Table (user-friendly defaults)
    table = Table(title=f"Search Results ({len(results)})", box=box.ROUNDED)
    if show_id:
        table.add_column("ID", style="dim", width=8, overflow="ellipsis")
    table.add_column("Wallpaper", style="cyan")
    if show_path:
        table.add_column("Path", style="blue")
    table.add_column("Resolution", style="green")
    table.add_column("Tags", style="magenta")
    table.add_column("Colors")

    for i, (md5, data) in enumerate(results):
        if i >= limit and not random_pick:
            break
            
        path = Path(data.get("path", ""))
        filename = path.name
        resolution = data.get("resolution", "N/A")
        auto_tags_list = data.get("auto_tags", [])
        manual_tags_list = data.get("manual_tags", [])
        manual_tags = ", ".join(manual_tags_list[:6])
        auto_tag = auto_tags_list[0] if auto_tags_list else ""

        tag_text = manual_tags
        if auto_tag:
            tag_text = f"{tag_text} (auto: {auto_tag})" if tag_text else f"auto: {auto_tag}"

        abs_path = path
        if not abs_path.is_absolute():
            abs_path = (PROJECT_ROOT / abs_path).resolve()
        abs_path_str = str(abs_path)
        try:
            link_path = abs_path.as_uri()
        except ValueError:
            link_path = f"file://{abs_path_str}"
        filename_link = Text(filename, style=f"link {link_path}")
        path_link = Text(abs_path_str, style=f"link {link_path}")
        
        row: List[object] = []
        if show_id:
            row.append(md5[:8])
        row.append(filename_link)
        if show_path:
            row.append(path_link)
        row.append(resolution)
        row.append(tag_text)

        colors = data.get("colors", [])
        color_cell = Text()
        for c in colors:
            color_cell.append("   ", style=f"on {c}")
            color_cell.append(" ")
        row.append(color_cell)

        table.add_row(*row)

    console.print(table)

    if preview:
        use_chafa = False
        chafa_path = shutil.which("chafa")
        if RichImage is None:
            use_chafa = chafa_path is not None
            if not use_chafa:
                console.print(
                    "[yellow]Preview not available.[/yellow]\n"
                    "- Install a terminal previewer like 'chafa' (recommended for VS Code terminal)\n"
                    "- Example (Arch): sudo pacman -S chafa"
                )
                return

        term_size = shutil.get_terminal_size(fallback=(120, 40))
        # Smaller defaults (more usable in VS Code terminal)
        target_width = preview_width if preview_width is not None else min(40, max(16, term_size.columns - 20))
        target_height = preview_height if preview_height is not None else min(10, max(6, term_size.lines // 5))

        for i, (md5, data) in enumerate(results):
            if i >= limit and not random_pick:
                break
            path = Path(data.get("path", ""))
            if not path.is_absolute():
                path = (PROJECT_ROOT / path).resolve()
            if not path.exists():
                console.print(f"[yellow]Preview skipped (missing): {path}[/yellow]")
                continue
            console.print(f"\n[bold]{path.name}[/bold]")
            try:
                if use_chafa:
                    subprocess.run(
                        [chafa_path, "-s", f"{target_width}x{target_height}", str(path)],
                        check=False,
                    )
                else:
                    console.print(RichImage.from_path(str(path)))
            except Exception as e:
                console.print(f"[yellow]Preview failed for {path.name}: {e}[/yellow]")


@app.command()
def get(
    tag: Optional[str] = typer.Option(None),
    random_pick: bool = typer.Option(False, "--random"),
    verbose: bool = False
):
    """Returns the absolute path of a wallpaper (useful for piping)."""
    # Silent logging
    # We should not print anything else to stdout
    manager = WallpaperManager()
    candidates = []
    
    for md5, data in manager.manifest.items():
        match = True
        if tag:
            tags = [t.lower() for t in data.get("auto_tags", []) + data.get("manual_tags", [])]
            if not any(tag.lower() in t for t in tags):
                match = False
        
        if match:
            candidates.append(data.get("path"))
            
    if not candidates:
        return # Print nothing or stderr? Better nothing or simple exit 1

    selected_path = candidates[0]
    if random_pick:
        selected_path = random.choice(candidates)
    elif len(candidates) > 1 and not tag:
         # If multiple and no specific filter, default to random? 
         # Or just the first one? User said "wallpaper seleccionado".
         # Usually implies filtering down.
         pass

    # Convert to absolute path
    # Assuming stored path is relative to PROJECT_ROOT
    abs_path = (PROJECT_ROOT / selected_path).resolve()
    print(str(abs_path))

if __name__ == "__main__":
    app()
