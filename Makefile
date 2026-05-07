build:
	docker compose build

build-attack:
	docker compose build attacker

build-client:
	docker compose build client

build-server:
	docker compose build server

build-monitor:
	docker compose build monitor

up:
	docker compose up -d server client monitor

attack: up
	docker compose run --rm attacker scripts/manual.sh

attack-auto: up
	docker compose up -d attacker-auto

train:
	docker compose run --rm monitor python train.py

analyze: up
	docker compose run --rm monitor python analyze.py

down:
	docker compose down

logs:
	docker compose logs -f

clean:
	docker compose down -v --remove-orphans

ps:
	docker ps