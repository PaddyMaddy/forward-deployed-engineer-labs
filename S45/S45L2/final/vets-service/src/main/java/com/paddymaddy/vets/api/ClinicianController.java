package com.paddymaddy.vets.api;

import java.util.List;
import java.util.UUID;

import com.paddymaddy.vets.domain.Clinician;
import com.paddymaddy.vets.domain.ClinicianRepository;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** The new contract (v2). New clients use this; it is free to evolve without touching the monolith. */
@RestController
public class ClinicianController {

    public record ClinicianView(UUID id, String name, List<String> specialties) {
    }

    private final ClinicianRepository repository;

    public ClinicianController(ClinicianRepository repository) {
        this.repository = repository;
    }

    @GetMapping("/api/v2/clinicians")
    public List<ClinicianView> clinicians() {
        return repository.findAll().stream()
            .map((Clinician c) -> new ClinicianView(c.id(), c.displayName(), c.specialties().stream().map(s -> s.code()).toList()))
            .toList();
    }
}
