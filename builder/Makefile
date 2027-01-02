BUILD ?= .build
CORE = $(abspath $(BUILD)/vocab-core)
GHCFLAGS = -O1 -i. -i../experiments/slice
.PHONY: build test
SMOKE := $(sort $(wildcard scaffold/*_smoke.py))
build: $(BUILD)/vocab-core

$(BUILD)/vocab-core: Main.hs Core.hs Lifecycle.hs Progression.hs ../experiments/slice/Mutation.hs
	mkdir -p "$(BUILD)"
	ghc $(GHCFLAGS) -outputdir "$(BUILD)" Main.hs -o "$@"

test: build
	runghc -i. -i../experiments/slice tests/CoreTest.hs
	runghc -i. tests/GateTest.hs
	runghc -i. tests/ProgressionTest.hs
	node tests/policy-browser.cjs
	node tests/player-browser.cjs
	VOCAB_CORE="$(CORE)" python3 -m unittest discover -s tests -p '*.py'
	export VOCAB_CORE="$(CORE)"; $(foreach t,$(SMOKE),python3 $(t) &&) true
	$(MAKE) -C ../launcher test
