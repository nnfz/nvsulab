#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "Радиус R: " R
L=$(echo "2*3.14159265*$R" | bc -l)
S=$(echo "3.14159265*$R*$R" | bc -l)
echo "L = $L"
echo "S = $S"
