package com.paddymaddy.vets;

import java.nio.charset.StandardCharsets;
import java.util.Map;

import com.paddymaddy.vets.acl.LegacyVets;
import com.paddymaddy.vets.acl.LegacyVetsController;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.test.web.servlet.MockMvc;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class VetsServiceTests {

    @Autowired
    MockMvc mvc;

    @Autowired
    LegacyVetsController acl;

    @Autowired
    JdbcClient jdbc;

    @Test
    void importTwiceThenServeTheLegacyContractAndTheNewOne() throws Exception {
        String recorded = new ClassPathResource("legacy-vets.json").getContentAsString(StandardCharsets.UTF_8);
        LegacyVets legacy = JsonMapper.builder().build().readValue(recorded, LegacyVets.class);
        Map<String, Object> first = acl.importAll(legacy);
        acl.importAll(legacy);                                   // re-running the sync must not duplicate
        assertThat(first).containsEntry("clinicians", 6).containsEntry("specialties", 3L);
        assertThat(jdbc.sql("select count(*) from clinician").query(Long.class).single()).isEqualTo(6);
        assertThat(jdbc.sql("select count(*) from clinician_specialty").query(Long.class).single()).isEqualTo(5);

        mvc.perform(get("/vets")).andExpect(status().isOk()).andExpect(content().json(recorded, org.springframework.test.json.JsonCompareMode.STRICT));
        mvc.perform(get("/api/v2/clinicians"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.length()").value(6))
            .andExpect(jsonPath("$[2].name").value("Linda Douglas"))
            .andExpect(jsonPath("$[2].specialties[0]").value("dentistry"));
    }

    @Test
    void healthIsUp() throws Exception {
        mvc.perform(get("/actuator/health")).andExpect(status().isOk()).andExpect(jsonPath("$.status").value("UP"));
    }
}
