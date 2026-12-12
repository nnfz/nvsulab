#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "A B: " A B
for ((i=A; i<=B; i++))
do
    echo $i
done
echo "N = $((B - A + 1))"
