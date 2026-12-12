#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "Цена 1 кг: " P
for i in 1 2 3 4 5 6 7 8 9 10
do
    echo "$i кг: $(echo "$P*$i" | bc -l)"
done
