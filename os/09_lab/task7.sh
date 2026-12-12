#!/bin/bash
echo "(С) Максим Ботников 3515"
read -r -p "Введите имя файла: " name
found=$(find "$HOME" -type f -name "$name" | head -n 1)
if [ -n "$found" ]
then
    cat "$found"
    target=$found
else
    target="$HOME/$name"
    echo "Введите текст (завершить: Ctrl+D):"
    cat > "$target"
fi
chmod "$1" "$target"
