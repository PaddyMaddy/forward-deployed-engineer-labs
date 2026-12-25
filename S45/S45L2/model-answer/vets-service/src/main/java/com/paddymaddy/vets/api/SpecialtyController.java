package com.paddymaddy.vets.api;

import java.util.List;
import java.util.TreeMap;
import java.util.stream.Collectors;

import com.paddymaddy.vets.domain.ClinicianRepository;
import com.paddymaddy.vets.domain.Specialty;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Part of the new contract (v2): every specialty code with the number of clinicians who have it, sorted by code. */
@RestController
public class SpecialtyController {

    public record SpecialtyView(String code, long clinicians) {
    }

    private final ClinicianRepository repository;

    public SpecialtyController(ClinicianRepository repository) {
        this.repository = repository;
    }

    @GetMapping("/api/v2/specialties")
    public List<SpecialtyView> specialties() {
        TreeMap<String, Long> counts = repository.findAll().stream()
            .flatMap(c -> c.specialties().stream())
            .collect(Collectors.groupingBy(Specialty::code, TreeMap::new, Collectors.counting()));
        return counts.entrySet().stream().map(e -> new SpecialtyView(e.getKey(), e.getValue())).toList();
    }
}
