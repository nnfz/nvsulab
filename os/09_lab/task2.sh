#!/bin/bash
echo "(С) Максим Ботников 3515"
read -r -p "Введите первую строку: " s1
read -r -p "Введите вторую строку: " s2
n1=${s1//"$1"/" "}
n2=${s2//"$1"/" "}
a=($n1)
b=($n2)
max=${#a[@]}
if [ ${#b[@]} -gt $max ]
then
    max=${#b[@]}
fi
res=""
for ((i=0; i<max; i++))
do
    [ -n "${a[i]}" ] && res="$res ${a[i]}"
    [ -n "${b[i]}" ] && res="$res ${b[i]}"
done
echo "Строка 1: $s1"
echo "Строка 2: $s2"
echo "Новая строка:${res}"
