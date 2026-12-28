# Python 3.14 is pinned deliberately -- see docs/adr/0003-python-pin.md
PY := ./.venv/bin/python
PIP := ./.venv/bin/pip
PYTEST := ./.venv/bin/pytest

.PHONY: help install up down logs test test-unit health clean reset-db ingest eval bakeoff handcheck extract ollama train-reranker agent-eval

help:
	@echo "install   Install pinned deps into .venv"
	@echo "up        Start Neo4j, wait until it answers queries"
	@echo "down      Stop Neo4j"
	@echo "logs      Tail Neo4j logs"
	@echo "health    Check Neo4j + Ollama reachability"
	@echo "test      Run all tests (needs Neo4j + Ollama up)"
	@echo "test-unit Run only tests that need no services"
	@echo "ingest    Build the HotpotQA corpus and load it into Neo4j"
	@echo "eval      Run the baseline eval set -> results/*.csv"
	@echo "ollama    Restart Ollama with the perf flags extraction needs"
	@echo "bakeoff   Compare extraction models on 30 gold chunks"
	@echo "handcheck Write results/handcheck.md for manual review"
	@echo "extract   Full extraction pass (HOURS, resumable)"
	@echo "train-reranker  Fine-tune the cross-encoder (~42 min on MPS)"
	@echo "agent-eval      Decomposition agent vs one-shot (~28 min)"
	@echo "reset-db  DESTRUCTIVE: wipe the Neo4j volume"

install:
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install -e .
	@echo "--- installed versions (record these) ---"
	$(PIP) freeze > results/pinned-versions.txt
	@echo "wrote results/pinned-versions.txt"

up:
	docker compose up -d
	@echo "waiting for Neo4j to accept queries..."
	@until docker compose exec -T neo4j cypher-shell -u neo4j -p hopragdev "RETURN 1" >/dev/null 2>&1; do printf "."; sleep 3; done
	@echo ""
	@echo "Neo4j ready -> http://localhost:7474  (neo4j / hopragdev)"

down:
	docker compose down

logs:
	docker compose logs -f neo4j

health:
	$(PY) -m hoprag.health

ingest:
	$(PY) scripts/ingest_baseline.py

eval:
	$(PY) scripts/run_eval.py

ollama:
	-pkill -f "ollama serve" 2>/dev/null; pkill -f llama-server 2>/dev/null; sleep 2
	OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 OLLAMA_KEEP_ALIVE=30m \
	  OLLAMA_NUM_PARALLEL=4 nohup ollama serve > /tmp/ollama.log 2>&1 &
	@sleep 5 && curl -s http://localhost:11434/api/version && echo " <- ollama ready (flash attn, 4 parallel)"

bakeoff:
	$(PY) scripts/bakeoff.py

handcheck:
	$(PY) scripts/extract_sample.py

extract:
	$(PY) scripts/extract_all.py

agent-eval:
	$(PY) scripts/run_agent_eval.py --n 150 --max-hops 3

train-reranker:
	$(PY) scripts/build_training_data.py --questions 6000 --random-negs 8
	$(PY) scripts/train_reranker.py --epochs 2
	$(PY) scripts/eval_reranker.py

test:
	$(PYTEST)

test-unit:
	$(PYTEST) -m "not integration"

reset-db:
	@echo "This deletes ./neo4j/data. Ctrl-C to abort."
	@read -p "Type 'yes' to continue: " ans && [ "$$ans" = "yes" ]
	docker compose down -v
	rm -rf ./neo4j/data ./neo4j/logs
	@echo "wiped."

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache
