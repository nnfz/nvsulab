#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "a: " a
read -p "b: " b
echo "Среднее: $(echo "($a+$b)/2" | bc -l)"
