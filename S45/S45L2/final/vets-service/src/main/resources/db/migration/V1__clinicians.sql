-- vets-service owns these tables. The monolith keeps its own vets tables until cutover; the ACL sync copies them here.
create table specialty (
    code       varchar(40) primary key,
    label      varchar(80) not null,
    legacy_id  integer unique              -- monolith specialties.id, only for the legacy contract
);

create table clinician (
    id             uuid primary key,
    given_name     varchar(80) not null,
    family_name    varchar(80) not null,
    legacy_vet_id  integer unique,         -- monolith vets.id; null for clinicians created after cutover
    created_at     timestamp default current_timestamp not null
);

create table clinician_specialty (
    clinician_id    uuid not null references clinician (id) on delete cascade,
    specialty_code  varchar(40) not null references specialty (code),
    primary key (clinician_id, specialty_code)
);
