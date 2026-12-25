package com.paddymaddy.vets.domain;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

/** The service's own data, in its own database (PostgreSQL; H2 in tests). Nobody else reads these tables. */
@Repository
public class ClinicianRepository {

    private final JdbcClient jdbc;

    public ClinicianRepository(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    public List<Clinician> findAll() {
        Map<UUID, Clinician> byId = new LinkedHashMap<>();
        jdbc.sql("""
                select c.id, c.given_name, c.family_name, c.legacy_vet_id, s.code, s.label, s.legacy_id
                from clinician c
                left join clinician_specialty cs on cs.clinician_id = c.id
                left join specialty s on s.code = cs.specialty_code
                order by c.legacy_vet_id nulls last, c.family_name, s.label
                """).query((rs, n) -> {
            UUID id = rs.getObject("id", UUID.class);
            Clinician c = byId.computeIfAbsent(id, k -> {
                try {
                    return new Clinician(k, rs.getString("given_name"), rs.getString("family_name"), new ArrayList<>(),
                            (Integer) rs.getObject("legacy_vet_id"));
                }
                catch (java.sql.SQLException e) {
                    throw new IllegalStateException(e);
                }
            });
            if (rs.getString("code") != null) {
                c.specialties().add(new Specialty(rs.getString("code"), rs.getString("label"), (Integer) rs.getObject("legacy_id")));
            }
            return id;
        }).list();
        byId.values().forEach(c -> c.specialties().sort(Comparator.comparing(Specialty::label)));
        return List.copyOf(byId.values());
    }

    /** Insert or update one clinician and its specialties. Re-running with the same input changes nothing. */
    @Transactional
    public boolean upsert(Clinician c) {
        for (Specialty s : c.specialties()) {
            jdbc.sql("""
                    merge into specialty t
                    using (select cast(:code as varchar(40)) as code, cast(:label as varchar(80)) as label, cast(:legacy as integer) as legacy_id) s
                    on t.code = s.code
                    when matched then update set label = s.label, legacy_id = s.legacy_id
                    when not matched then insert (code, label, legacy_id) values (s.code, s.label, s.legacy_id)""")
                .param("code", s.code()).param("label", s.label()).param("legacy", s.legacyId()).update();
        }
        int changed = jdbc.sql("""
                merge into clinician t
                using (select cast(:id as uuid) as id, cast(:given as varchar(80)) as given_name,
                              cast(:family as varchar(80)) as family_name, cast(:legacy as integer) as legacy_vet_id) s
                on t.id = s.id
                when matched then update set given_name = s.given_name, family_name = s.family_name, legacy_vet_id = s.legacy_vet_id
                when not matched then insert (id, given_name, family_name, legacy_vet_id)
                    values (s.id, s.given_name, s.family_name, s.legacy_vet_id)""")
            .param("id", c.id()).param("given", c.givenName()).param("family", c.familyName()).param("legacy", c.legacyVetId())
            .update();
        jdbc.sql("delete from clinician_specialty where clinician_id = :id").param("id", c.id()).update();
        for (Specialty s : c.specialties()) {
            jdbc.sql("insert into clinician_specialty (clinician_id, specialty_code) values (:id, :code)")
                .param("id", c.id()).param("code", s.code()).update();
        }
        return changed > 0;
    }
}
