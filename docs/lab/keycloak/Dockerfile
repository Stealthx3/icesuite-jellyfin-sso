# Keycloak with the IceSuite theme JAR, as the theme's DEPLOYMENT.md describes.
# The JAR is built from the private theme repository and copied in next to this file at run time
# (git-ignored); it is never committed here.
ARG KEYCLOAK_IMAGE=quay.io/keycloak/keycloak:26.8.2
FROM ${KEYCLOAK_IMAGE} AS builder
COPY icesuite-keycloak-theme-*.jar /opt/keycloak/providers/
RUN /opt/keycloak/bin/kc.sh build

FROM ${KEYCLOAK_IMAGE}
COPY --from=builder /opt/keycloak/ /opt/keycloak/
