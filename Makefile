.PHONY: lint shell-check monitoring-config
lint:
	ansible-lint ansible

shell-check:
	find ansible scripts monitoring -type f -name '*.sh' -exec bash -c 'for script do bash -n "$$script" || exit; done' _ {} +

monitoring-config:
	cd monitoring && docker compose config --quiet

.PHONY: syntax
syntax:
	cd ansible && ansible-playbook -i inventory/example.yml --syntax-check provision.yml lab/guest.yml lab/guest-stop.yml lab/guest-cleanup.yml lab/raid.yml
