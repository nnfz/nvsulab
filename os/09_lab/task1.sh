#!/bin/bash
echo "(С) Максим Ботников 3515"
n=$1
sub=$2
rep=$3
for ((i=1; i<=n; i++))
do
    read -r -p "Введите строку $i: " line
    new=${line//"$sub"/"$rep"}
    echo "Исходная строка: $line"
    echo "Новая строка: $new"
done
