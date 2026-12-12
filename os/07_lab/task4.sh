#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "a b c: " a b c
if [ $a -eq $b ] && [ $b -eq $c ]
then
    echo "Равносторонний"
else
    echo "Не равносторонний"
fi
