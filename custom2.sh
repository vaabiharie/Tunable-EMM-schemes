#!/bin/bash

if [ "$1" == "range_brc" ]; then 
	echo "Running the Range-BRC scheme on custom single 2 value dataset."
	python -m ers.schemes.original_benchmark data/small_single2.pickle -1 range_brc runquery 100 small
elif [ "$1" == "linear" ]; then 
	echo "Running the Linear scheme on custom dataset."
	python -m ers.schemes.benchmark data/synth4.pickle -1 linear runquery 100 small
elif [ "$1" == "qdag_src" ]; then 
	echo "Running the Qdag-SRC scheme on custom dataset."
	python -m ers.schemes.benchmark data/synth4.pickle -1 qdag_src runquery 100 small
elif [ "$1" == "tdag_src" ]; then 
	echo "Running the Tdag-SRC scheme on custom dataset."
	python -m ers.schemes.benchmark data/synth4.pickle -1 tdag_src runquery 100 small
elif [ "$1" == "quad_brc" ]; then 
	echo "Running the Quad-BRC scheme on custom single value dataset."
	python -m ers.schemes.original_benchmark data/cali-8x8.pickle -1 quad_brc runquery 100 small
else {
   # Display Help
   echo "Please specify one of the schemes below as an argument:"
   echo "	linear"
   echo "	range_brc"
   echo "	quad_brc"
   echo "	qdag_src"
   echo "	tdag_src"
}
fi
