#!/bin/bash
echo "(С) Максим Ботников 3515"
read -r -p "Введите путь к файлу: " p
ok=1
case "$p" in
    /*)
        case "$p" in
            "$HOME"|"$HOME"/*) ok=1 ;;
            *) ok=0 ;;
        esac
        ;;
esac
if [ $ok -eq 0 ]
then
    echo "Ошибка: путь не принадлежит домашнему каталогу"
    exit 1
fi
if [ -e "$p" ]
then
    cat "$p"
else
    echo "$1" > "$p"
fi
