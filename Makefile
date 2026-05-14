.PHONY: run clean

run:
	python3 -m src.main

clean:
	rm -f data/prices.csv results/*.csv results/*.json results/*.png results/*.md

