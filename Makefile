.PHONY: image clean

ENGINE ?= podman

.DELETE_ON_ERROR:

# The Dockerfile is generated from the m4 sources (-P prefixes the m4 builtins with m4_).
docker/Dockerfile: $(wildcard docker/*.m4)
	m4 -P -I docker docker/Dockerfile.m4 > $@


image: docker/Dockerfile
	$(ENGINE) build --file docker/Dockerfile --tag polyglot:dev .

clean:
	$(RM) docker/Dockerfile