.PHONY: help render iso compose-up compose-down gen-ssh-key

help:
	@echo "Targets:"
	@echo "  render        Render answer files from cluster.toml"
	@echo "  iso           Build the auto-install ISO (requires HOST_IP or ANSWER_URL)"
	@echo "  compose-up    Start local answer/script servers"
	@echo "  compose-down  Stop local answer/script servers"

render:
	@ANSWERS_DIR=$${ANSWERS_DIR:-/app/answers} python3 scripts/render-answers.py

iso:
	./build_iso.sh

compose-up:
	docker compose up -d

compose-down:
	docker compose down

gen-ssh-key:
	./scripts/gen-root-ssh-key.sh
