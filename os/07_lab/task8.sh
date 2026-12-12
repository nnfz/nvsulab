#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "N: " N
K=0
while [ $N -gt 1 ]
do
    N=$((N / 2))
    K=$((K + 1))
done
echo "K = $K"
