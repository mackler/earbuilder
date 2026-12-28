BUILD ?= .build
GHCFLAGS = -O1 -i. -i../experiments/slice
.PHONY: build test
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
	VOCAB_CORE="$(abspath $(BUILD)/vocab-core)" python3 -m unittest discover -s tests -p '*.py'
	$(MAKE) -C ../launcher test
