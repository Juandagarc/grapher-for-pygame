# Grapher — Graficador

Python project for drawing shapes and strokes using Pygame. This project separates logic into modules to improve maintainability, extensibility, and testability.

Features

- Tools: pencil, line, rectangle, triangle, polygon, circle, ellipse, Bezier curve, and eraser.
- Color palette and toolbar with icons.
- Support for smooth strokes and drawable shapes.
- Modular structure: separation between configuration, drawing logic, canvas, and UI.

Technologies and dependencies

- Python 3.8+
- Pygame

Installation

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # macOS / Linux
   .venv\Scripts\activate     # Windows
   ```

2. Install dependencies:

   ```bash
   pip install pygame
   ```

Running the app

- Run the application from the project root:

   ```bash
   python app.py
   ```

Project structure

- app.py, main.py — application entry points.
- config.py — constants and configuration (sizes, palette, tools).
- assets/ — icons and resources (pen.png, eraser.png, broom.png).
- drawing/ — drawing module
  - canvas.py — canvas management and interaction
  - figures.py — shapes and stroke implementations
- ui/ — UI components
  - button.py — reusable button class
  - toolbar.py — toolbar and color palette

Basic usage

- Select a tool in the toolbar.
- Choose a color in the palette.
- Click and drag on the canvas to draw.
- Tools like polygon and curve use successive clicks to define points.

Development and testing

- Keep the virtual environment active and run linters/tests if added.
- To further improve visual quality, consider rendering at a higher resolution and downscaling, or enhancing anti-aliasing in drawing/figures.py.

Contributing

- Open issues for bugs or feature requests.
- Submit pull requests with small, focused changes.

License

- MIT by default. Update this file if you prefer a different license.
