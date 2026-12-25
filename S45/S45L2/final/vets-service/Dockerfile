# The extracted vets-service. Build the jar first: mvn -B package (see build_all.sh).
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY target/vets-service-1.0.0.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
