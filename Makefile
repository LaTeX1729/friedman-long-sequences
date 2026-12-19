CC ?= gcc
# LuaLaTeX gives New Computer Modern Book where installed; use LATEXMK='latexmk -xelatex' or -pdf otherwise
LATEXMK ?= latexmk -lualatex
CFLAGS ?= -O2
BIN = bin/lfs bin/lfs2 bin/rle bin/sweep bin/special bin/macro
all: $(BIN)
bin/%: src/%.c src/core.h
	@mkdir -p bin
	$(CC) $(CFLAGS) -o $@ $<
# Re-verify the stored sequences (the brute-force checks take a few minutes).
verify: all
	bin/lfs2 check 4 data/m4_1310741.txt
	bin/lfs  check 2 4 data/m4_1310741.txt
	bin/lfs2 check 4 data/m4_245779.txt
	python3 scripts/to_special.py data/m4_245779.txt /tmp/special_check.txt 0
	python3 scripts/verify_independent.py data/special_245772.txt special
selftest: all
	python3 scripts/verify_independent.py --selftest
paper:
	python3 scripts/make_tex_fragments.py > /dev/null
	cd paper && $(LATEXMK) -interaction=nonstopmode friedman-n3-note.tex
notes:
	cd notes && $(LATEXMK) -interaction=nonstopmode friedman-large-integers.tex
small: all
	for n in 1 2 3; do bin/lfs2 search $$n 60; done
clean:
	rm -rf bin
.PHONY: all verify selftest paper notes small clean
