#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "a: " a
read -p "b: " b
a=${a#-}
b=${b#-}
echo "Сумма: $(echo "$a+$b" | bc -l)"
echo "Разность: $(echo "$a-$b" | bc -l)"
echo "Произведение: $(echo "$a*$b" | bc -l)"
echo "Частное: $(echo "$a/$b" | bc -l)"
