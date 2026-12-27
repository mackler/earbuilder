# The launcher is generated from src/ by Bashly; the tests run the committed
# launcher against the fake docker in test/bin/ and need only bash and bats.
.PHONY: generate test
generate:
	bashly generate

test:
	bats test
