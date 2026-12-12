#!/bin/bash
echo "(С) Максим Ботников 3515"
read -r -p "Введите строку: " s
echo "Старое содержимое:"
cat "$1"
count=0
tmp=$(mktemp)
while IFS= read -r line
do
    if [ "$line" = "$s" ]
    then
        echo "$2" >> "$tmp"
        count=$((count+1))
    else
        echo "$line" >> "$tmp"
    fi
done < "$1"
mv "$tmp" "$1"
echo "Новое содержимое:"
cat "$1"
echo "Найдено совпадений: $count"
