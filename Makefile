.PHONY: run instances test experiments
INSTANCE ?= instances/n10.json
ALG ?= sa

run:
	python3 run.py $(INSTANCE) --alg $(ALG)
instances:
	python3 -m common.generate
test:
	python3 -m unittest discover -s tests -t .
experiments:
	for n in 10 15 20 25; do for a in bb geo sa; do python3 experiments.py run $$n $$a; done; done
	python3 experiments.py report
