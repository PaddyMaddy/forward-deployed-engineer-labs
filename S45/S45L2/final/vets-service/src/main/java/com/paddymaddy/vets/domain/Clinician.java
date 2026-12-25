package com.paddymaddy.vets.domain;

import java.util.List;
import java.util.UUID;

/**
 * The new service's own model. It does not copy the monolith's shape: a stable UUID instead of a database sequence,
 * a display name, and specialties as codes. The monolith's id is kept only as a reference for the anti-corruption layer.
 */
public record Clinician(UUID id, String givenName, String familyName, List<Specialty> specialties, Integer legacyVetId) {

    public String displayName() {
        return givenName + " " + familyName;
    }
}
