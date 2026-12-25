package com.paddymaddy.vets;

import java.util.List;
import java.util.UUID;

import com.paddymaddy.vets.acl.LegacyTranslator;
import com.paddymaddy.vets.acl.LegacyVets;
import com.paddymaddy.vets.domain.Clinician;
import com.paddymaddy.vets.domain.Specialty;
import org.junit.jupiter.api.Test;
import org.skyscreamer.jsonassert.JSONAssert;
import org.skyscreamer.jsonassert.JSONCompareMode;
import tools.jackson.databind.json.JsonMapper;

import org.springframework.core.io.ClassPathResource;

import static org.assertj.core.api.Assertions.assertThat;

class LegacyTranslatorTest {

    private final JsonMapper json = JsonMapper.builder().build();

    @Test
    void roundTripKeepsTheLegacyContract() throws Exception {
        String recorded = new ClassPathResource("legacy-vets.json").getContentAsString(java.nio.charset.StandardCharsets.UTF_8);
        LegacyVets legacy = json.readValue(recorded, LegacyVets.class);
        List<Clinician> clinicians = legacy.vetList().stream().map(LegacyTranslator::fromLegacy).toList();
        JSONAssert.assertEquals(recorded, json.writeValueAsString(LegacyTranslator.toLegacy(clinicians)), JSONCompareMode.STRICT);
    }

    @Test
    void idsAreStableAndSpecialtiesSortedByName() {
        assertThat(LegacyTranslator.clinicianId(3)).isEqualTo(LegacyTranslator.clinicianId(3)).isNotEqualTo(LegacyTranslator.clinicianId(4));
        Clinician c = new Clinician(UUID.randomUUID(), "Linda", "Douglas",
                List.of(new Specialty("surgery", "surgery", 2), new Specialty("dentistry", "dentistry", 3)), 3);
        assertThat(LegacyTranslator.toLegacy(List.of(c)).vetList().getFirst().specialties()).extracting(s -> s.name())
            .containsExactly("dentistry", "surgery");
    }

    @Test
    void cliniciansWithoutALegacyIdAreNotInTheLegacyView() {
        Clinician newHire = new Clinician(UUID.randomUUID(), "Morgan", "Hayes", List.of(), null);
        assertThat(LegacyTranslator.toLegacy(List.of(newHire)).vetList()).isEmpty();
    }
}
