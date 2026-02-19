.PHONY: dev build down logs clean

dev:
	docker compose up --build

build:
	docker compose build

down:
	docker compose down

logs:
	docker compose logs -f

clean:
	docker compose down -v

# Load a regulation (XML or PDF):
#   make seed FILE=data/regulations/air_ops.xml
#   make seed FILE=data/regulations/part_oro.pdf NAME="Part-ORO"
seed:
	docker compose exec backend python /scripts/seed_regulations.py /data/regulations/$(notdir $(FILE)) $(if $(NAME),--name "$(NAME)") $(if $(SHORT),--short-name "$(SHORT)")
