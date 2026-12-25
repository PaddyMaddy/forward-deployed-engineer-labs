package com.paddymaddy.vets.domain;

/** A specialty in the new model: a code (stable, lower case) and a label. legacyId is only for the ACL. */
public record Specialty(String code, String label, Integer legacyId) {
}
