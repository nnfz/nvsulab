#!/bin/bash
echo "(С) Максим Ботников 3515"

if [ $# -ne 3 ] || [ -z "$1" ]
then
    echo "Использование: $0 подстрока символ_для_вставки символ_для_удаления"
    exit 1
fi

shopt -u patsub_replacement 2>/dev/null

sub=$1
ins=$2
del=$3
repl="$sub$ins"

read -p "Введите строку: " str

new=${str//"$sub"/"$repl"}
new=${new//"$del"/}

echo "Введенная строка: $str"
echo "Новая строка: $new"
