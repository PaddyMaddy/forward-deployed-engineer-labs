# The upgraded PetClinic monolith (Java 21, Spring Boot 4) as a container. Build the jar first: see build_all.sh.
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY petclinic/target/spring-petclinic-2.7.3.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
