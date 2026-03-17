up:
	docker compose -f deploy/docker-compose/docker-compose.yml up --build -d

down:
	docker compose -f deploy/docker-compose/docker-compose.yml down

logs:
	docker compose -f deploy/docker-compose/docker-compose.yml logs -f

smoke:
	chmod +x scripts/smoke-test.sh && ./scripts/smoke-test.sh

terraform-init:
	cd infra/terraform/envs/dev && terraform init

terraform-plan:
	cd infra/terraform/envs/dev && terraform plan

terraform-apply:
	cd infra/terraform/envs/dev && terraform apply