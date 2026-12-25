package com.paddymaddy.vets.acl;

import java.nio.charset.StandardCharsets;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;

import com.paddymaddy.vets.acl.LegacyVets.LegacySpecialty;
import com.paddymaddy.vets.acl.LegacyVets.LegacyVet;
import com.paddymaddy.vets.domain.Clinician;
import com.paddymaddy.vets.domain.Specialty;

/**
 * Anti-corruption layer: the only place where the monolith's model and ours meet. Inbound it turns legacy vets into
 * clinicians (stable UUIDs derived from the legacy id, so a re-sync never duplicates); outbound it rebuilds the legacy
 * contract byte for byte in meaning (ids, name order, specialties sorted by name, the count, the "new" flag).
 */
public final class LegacyTranslator {

    private LegacyTranslator() {
    }

    public static UUID clinicianId(int legacyVetId) {
        return UUID.nameUUIDFromBytes(("petclinic-vet:" + legacyVetId).getBytes(StandardCharsets.UTF_8));
    }

    public static Clinician fromLegacy(LegacyVet v) {
        List<Specialty> specialties = v.specialties().stream()
            .map(s -> new Specialty(s.name().trim().toLowerCase(), s.name(), s.id()))
            .toList();
        return new Clinician(clinicianId(v.id()), v.firstName().trim(), v.lastName().trim(), specialties, v.id());
    }

    public static LegacyVets toLegacy(List<Clinician> clinicians) {
        List<LegacyVet> vets = clinicians.stream()
            .filter(c -> c.legacyVetId() != null)       // clinicians created after cutover have no legacy id: see README
            .map(c -> {
                List<LegacySpecialty> specs = c.specialties().stream()
                    .sorted(Comparator.comparing(Specialty::label))
                    .map(s -> new LegacySpecialty(s.legacyId(), s.label(), false))
                    .toList();
                return new LegacyVet(c.legacyVetId(), c.givenName(), c.familyName(), specs, specs.size(), false);
            })
            .toList();
        return new LegacyVets(vets);
    }
}
