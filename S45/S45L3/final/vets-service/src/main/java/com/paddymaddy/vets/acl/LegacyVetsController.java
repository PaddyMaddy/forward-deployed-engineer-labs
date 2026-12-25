package com.paddymaddy.vets.acl;

import java.util.Map;

import com.paddymaddy.vets.domain.ClinicianRepository;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClient;

/**
 * The legacy face of the new service. GET /vets answers with the monolith's contract, so the gateway can move existing
 * clients here without them noticing. POST /internal/sync-from-legacy copies the monolith's vets through its own API
 * (never its database tables): re-runnable, the monolith stays the system of record until cutover.
 * The gateway never routes /internal/*.
 */
@RestController
public class LegacyVetsController {

    private final ClinicianRepository repository;

    private final RestClient legacy;

    public LegacyVetsController(ClinicianRepository repository, RestClient.Builder builder, @Value("${legacy.base-url}") String legacyUrl) {
        this.repository = repository;
        this.legacy = builder.baseUrl(legacyUrl).build();
    }

    @GetMapping(path = "/vets", produces = "application/json")
    public LegacyVets vets() {
        return LegacyTranslator.toLegacy(repository.findAll());
    }

    @PostMapping("/internal/sync-from-legacy")
    public Map<String, Object> sync() {
        LegacyVets source = legacy.get().uri("/vets").header("Accept", "application/json").retrieve().body(LegacyVets.class);
        return importAll(source);
    }

    /** Imports a legacy document (also used by the tests with the recorded golden file). */
    public Map<String, Object> importAll(LegacyVets source) {
        source.vetList().stream().map(LegacyTranslator::fromLegacy).forEach(repository::upsert);
        long specialties = source.vetList().stream().flatMap(v -> v.specialties().stream()).map(s -> s.id()).distinct().count();
        return Map.of("clinicians", source.vetList().size(), "specialties", specialties, "source", "monolith GET /vets");
    }
}
