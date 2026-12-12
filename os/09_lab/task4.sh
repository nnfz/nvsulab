#!/bin/bash
echo "(С) Максим Ботников 3515"
read -r -p "Введите строку: " s
if [ "$s" = "$1" ]
then
    echo "Строки совпадают, повторите ввод"
elif [ ${#s} -eq ${#2} ]
then
    rev=""
    for ((i=${#s}-1; i>=0; i--))
    do
        rev="$rev${s:i:1}"
    done
    echo "$rev"
fi
