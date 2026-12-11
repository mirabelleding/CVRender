set -e

mkdir -p examples/previews

for theme in default blue burgundy green mi77 orange slate teal; do
    echo "Rendering ${theme}.pdf..."
    uv run cvrender examples/profile.yml "examples/previews/${theme}.pdf" \
        --theme "$theme"
done

echo "Rendering custom.pdf..."
uv run cvrender examples/profile.yml examples/previews/custom.pdf \
    --css examples/custom.css

echo "Rendering mi77.html..."
uv run cvrender examples/profile.yml examples/previews/mi77.html \
    --theme mi77

echo "All previews generated successfully."