package com.paddymaddy.vets.acl;

import java.util.List;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonPropertyOrder;

/**
 * The monolith's /vets JSON contract, exactly as its clients see it today (recorded in golden/legacy-java8.json),
 * including the odd "new": false flag that leaked from its JPA base class. Only the ACL package knows this shape.
 */
public record LegacyVets(List<LegacyVet> vetList) {

    @JsonPropertyOrder({ "id", "firstName", "lastName", "specialties", "nrOfSpecialties", "new" })
    public record LegacyVet(int id, String firstName, String lastName, List<LegacySpecialty> specialties, int nrOfSpecialties,
            @JsonProperty("new") boolean isNew) {
    }

    @JsonPropertyOrder({ "id", "name", "new" })
    public record LegacySpecialty(int id, String name, @JsonProperty("new") boolean isNew) {
    }
}
