package com.paddymaddy.vets;

import java.nio.charset.StandardCharsets;

import com.paddymaddy.vets.acl.LegacyVets;
import com.paddymaddy.vets.acl.LegacyVetsController;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.core.io.ClassPathResource;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class SpecialtyControllerTest {

    @Autowired
    MockMvc mvc;

    @Autowired
    LegacyVetsController acl;

    @Test
    void countsCliniciansPerSpecialty() throws Exception {
        String recorded = new ClassPathResource("legacy-vets.json").getContentAsString(StandardCharsets.UTF_8);
        acl.importAll(JsonMapper.builder().build().readValue(recorded, LegacyVets.class));
        mvc.perform(get("/api/v2/specialties")).andExpect(status().isOk()).andExpect(content().json("""
                [{"code": "dentistry", "clinicians": 1}, {"code": "radiology", "clinicians": 2}, {"code": "surgery", "clinicians": 2}]
                """));
    }
}
