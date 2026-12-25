#!/usr/bin/env python3
"""Synthetic branch model of VaultSet at the pinned upstream commit.

This harness is synthetic: it does not execute postfiatd, does not open a
ledger, and observes no ledger state. It mirrors, in source order, the
branch structure of checkExtraFeatures, preflight, preclaim and doApply in
src/xrpld/app/tx/detail/VaultSet.cpp plus the generic flag-mask check, using
plain Python values. Amounts are modelled as plain numbers; the real type
is a ledger Number. Effects are recorded as an ordered tuple of labels so
that effect ordering (including in-memory mutation before a late failure)
can be asserted.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
MAX_DATA = 256  # maxDataPayloadLength, include/xrpl/protocol/Protocol.h:261
TF_UNIVERSAL = 0x80000000 | 0x40000000  # placeholder bits for universal flags
TF_VAULT_PRIVATE = 0x00010000

DEFAULTS = dict(
    feature_single=True,
    feature_domain=True,
    flags=0,
    vault_id_zero=False,
    data_present=True,
    data_len=10,
    assets_max_present=False,
    assets_max=0,
    domain_present=False,
    domain_zero=False,
    vault_exists=True,
    is_owner=True,
    issuance_exists=True,
    vault_private=True,
    domain_exists=True,
    issuance_require_auth=True,
    apply_vault_exists=True,
    apply_issuance_exists=True,
    assets_total=100,
    issuance_domain_present=False,
)


def flow(**over):
    """Return (result, effects tuple) mirroring source order."""
    s = dict(DEFAULTS)
    s.update(over)
    effects = []

    # Macro feature gate: featureSingleAssetVault (transactions.macro:873).
    # Generic dispatch handling is modelled abstractly, not as a TER.
    if not s["feature_single"]:
        return "gate_rejected", tuple(effects)

    # checkExtraFeatures (VaultSet.cpp:35-42)
    if s["domain_present"] and not s["feature_domain"]:
        return "extra_feature_rejected", tuple(effects)

    # Generic flag mask: no VaultSet getFlagsMask override, so the base
    # tfUniversalMask applies (Transactor.cpp:302-306, TxFlags.h:62-63);
    # preflight0 rejects masked bits (Transactor.cpp:88-94).
    if s["flags"] & ~TF_UNIVERSAL:
        return "temINVALID_FLAG", tuple(effects)

    # preflight (VaultSet.cpp:44-80), in source order
    if s["vault_id_zero"]:
        return "temMALFORMED", tuple(effects)
    if s["data_present"]:
        if s["data_len"] == 0 or s["data_len"] > MAX_DATA:
            return "temMALFORMED", tuple(effects)
    if s["assets_max_present"]:
        if s["assets_max"] < 0:
            return "temMALFORMED", tuple(effects)
    if not (s["domain_present"] or s["assets_max_present"]
            or s["data_present"]):
        return "temMALFORMED", tuple(effects)

    # preclaim (VaultSet.cpp:82-135), in source order
    if not s["vault_exists"]:
        return "tecNO_ENTRY", tuple(effects)
    if not s["is_owner"]:
        return "tecNO_PERMISSION", tuple(effects)
    if not s["issuance_exists"]:
        return "tefINTERNAL", tuple(effects)
    if s["domain_present"]:
        if not s["vault_private"]:
            return "tecNO_PERMISSION", tuple(effects)
        if not s["domain_zero"]:
            if not s["domain_exists"]:
                return "tecOBJECT_NOT_FOUND", tuple(effects)
        if not s["issuance_require_auth"]:
            return "tefINTERNAL", tuple(effects)

    # doApply (VaultSet.cpp:137-200), in source order
    if not s["apply_vault_exists"]:
        return "tefINTERNAL", tuple(effects)
    if not s["apply_issuance_exists"]:
        return "tefINTERNAL", tuple(effects)
    if s["data_present"]:
        effects.append("set_vault_data")
    if s["assets_max_present"]:
        if s["assets_max"] != 0 and s["assets_max"] < s["assets_total"]:
            # Data was already assigned in memory; no update() has run.
            return "tecLIMIT_EXCEEDED", tuple(effects)
        effects.append("set_vault_assets_maximum")
    if s["domain_present"]:
        if not s["domain_zero"]:
            effects.append("set_issuance_domain")
        elif s["issuance_domain_present"]:
            effects.append("remove_issuance_domain")
        effects.append("update_issuance")
    effects.append("update_vault")
    effects.append("associate_asset")
    return "tesSUCCESS", tuple(effects)


# Each case: (name, kwargs, expected_result, expected_effects or None)
U = ("update_vault", "associate_asset")
CASES = [
    ("gate_single_asset_vault_off", dict(feature_single=False),
     "gate_rejected", ()),
    ("gate_single_on_data_update", dict(), "tesSUCCESS",
     ("set_vault_data",) + U),
    ("extra_domain_present_domain_feature_off",
     dict(domain_present=True, feature_domain=False, data_present=False),
     "extra_feature_rejected", ()),
    ("extra_domain_present_domain_feature_on",
     dict(domain_present=True, data_present=False), "tesSUCCESS",
     ("set_issuance_domain", "update_issuance") + U),
    ("extra_no_domain_domain_feature_off_ok",
     dict(feature_domain=False), "tesSUCCESS", ("set_vault_data",) + U),
    ("extra_gate_order_single_before_domain_feature",
     dict(feature_single=False, domain_present=True, feature_domain=False),
     "gate_rejected", ()),
    ("flags_universal_bits_ok", dict(flags=TF_UNIVERSAL), "tesSUCCESS",
     ("set_vault_data",) + U),
    ("flags_vault_private_bit_rejected", dict(flags=TF_VAULT_PRIVATE),
     "temINVALID_FLAG", ()),
    ("flags_arbitrary_bit_rejected", dict(flags=0x1),
     "temINVALID_FLAG", ()),
    ("preflight_zero_vault_id", dict(vault_id_zero=True),
     "temMALFORMED", ()),
    ("preflight_zero_vault_id_beats_bad_data",
     dict(vault_id_zero=True, data_len=0), "temMALFORMED", ()),
    ("preflight_data_empty", dict(data_len=0), "temMALFORMED", ()),
    ("preflight_data_len_1_ok", dict(data_len=1), "tesSUCCESS",
     ("set_vault_data",) + U),
    ("preflight_data_len_256_ok", dict(data_len=256), "tesSUCCESS",
     ("set_vault_data",) + U),
    ("preflight_data_len_257_rejected", dict(data_len=257),
     "temMALFORMED", ()),
    ("preflight_data_absent_assets_max_only",
     dict(data_present=False, assets_max_present=True, assets_max=200),
     "tesSUCCESS", ("set_vault_assets_maximum",) + U),
    ("preflight_assets_max_negative",
     dict(data_present=False, assets_max_present=True, assets_max=-1),
     "temMALFORMED", ()),
    ("preflight_assets_max_zero_ok",
     dict(data_present=False, assets_max_present=True, assets_max=0),
     "tesSUCCESS", ("set_vault_assets_maximum",) + U),
    ("preflight_assets_max_positive_ok",
     dict(data_present=False, assets_max_present=True, assets_max=1,
          assets_total=0),
     "tesSUCCESS", ("set_vault_assets_maximum",) + U),
    ("preflight_nothing_updated", dict(data_present=False),
     "temMALFORMED", ()),
    ("preflight_domain_only_counts_as_update",
     dict(data_present=False, domain_present=True), "tesSUCCESS",
     ("set_issuance_domain", "update_issuance") + U),
    ("preflight_bad_data_beats_negative_assets_max",
     dict(data_len=0, assets_max_present=True, assets_max=-5),
     "temMALFORMED", ()),
    ("preflight_negative_assets_max_beats_nothing_check",
     dict(data_present=False, assets_max_present=True, assets_max=-5),
     "temMALFORMED", ()),
    ("preclaim_vault_missing", dict(vault_exists=False),
     "tecNO_ENTRY", ()),
    ("preclaim_vault_missing_beats_non_owner",
     dict(vault_exists=False, is_owner=False), "tecNO_ENTRY", ()),
    ("preclaim_non_owner", dict(is_owner=False),
     "tecNO_PERMISSION", ()),
    ("preclaim_non_owner_beats_missing_issuance",
     dict(is_owner=False, issuance_exists=False), "tecNO_PERMISSION", ()),
    ("preclaim_issuance_missing", dict(issuance_exists=False),
     "tefINTERNAL", ()),
    ("preclaim_issuance_missing_without_domain",
     dict(issuance_exists=False, domain_present=False),
     "tefINTERNAL", ()),
    ("preclaim_domain_vault_not_private",
     dict(domain_present=True, vault_private=False, data_present=False),
     "tecNO_PERMISSION", ()),
    ("preclaim_domain_zero_vault_not_private",
     dict(domain_present=True, domain_zero=True, vault_private=False,
          data_present=False),
     "tecNO_PERMISSION", ()),
    ("preclaim_domain_nonzero_missing",
     dict(domain_present=True, domain_exists=False, data_present=False),
     "tecOBJECT_NOT_FOUND", ()),
    ("preclaim_domain_zero_skips_domain_lookup",
     dict(domain_present=True, domain_zero=True, domain_exists=False,
          data_present=False, issuance_domain_present=True),
     "tesSUCCESS", ("remove_issuance_domain", "update_issuance") + U),
    ("preclaim_domain_issuance_not_require_auth",
     dict(domain_present=True, issuance_require_auth=False,
          data_present=False),
     "tefINTERNAL", ()),
    ("preclaim_domain_zero_still_checks_require_auth",
     dict(domain_present=True, domain_zero=True,
          issuance_require_auth=False, data_present=False),
     "tefINTERNAL", ()),
    ("preclaim_no_domain_skips_private_and_auth_checks",
     dict(vault_private=False, issuance_require_auth=False,
          domain_exists=False),
     "tesSUCCESS", ("set_vault_data",) + U),
    ("preclaim_not_private_beats_missing_domain",
     dict(domain_present=True, vault_private=False, domain_exists=False,
          data_present=False),
     "tecNO_PERMISSION", ()),
    ("preclaim_missing_domain_beats_require_auth",
     dict(domain_present=True, domain_exists=False,
          issuance_require_auth=False, data_present=False),
     "tecOBJECT_NOT_FOUND", ()),
    ("apply_vault_peek_missing", dict(apply_vault_exists=False),
     "tefINTERNAL", ()),
    ("apply_issuance_peek_missing", dict(apply_issuance_exists=False),
     "tefINTERNAL", ()),
    ("apply_assets_max_below_total",
     dict(data_present=False, assets_max_present=True, assets_max=99,
          assets_total=100),
     "tecLIMIT_EXCEEDED", ()),
    ("apply_assets_max_equal_total_ok",
     dict(data_present=False, assets_max_present=True, assets_max=100,
          assets_total=100),
     "tesSUCCESS", ("set_vault_assets_maximum",) + U),
    ("apply_assets_max_above_total_ok",
     dict(data_present=False, assets_max_present=True, assets_max=101,
          assets_total=100),
     "tesSUCCESS", ("set_vault_assets_maximum",) + U),
    ("apply_assets_max_zero_bypasses_total",
     dict(data_present=False, assets_max_present=True, assets_max=0,
          assets_total=100),
     "tesSUCCESS", ("set_vault_assets_maximum",) + U),
    ("apply_limit_failure_after_data_assignment_no_updates",
     dict(assets_max_present=True, assets_max=50, assets_total=100),
     "tecLIMIT_EXCEEDED", ("set_vault_data",)),
    ("apply_domain_set_effect_order",
     dict(domain_present=True), "tesSUCCESS",
     ("set_vault_data", "set_issuance_domain", "update_issuance") + U),
    ("apply_domain_zero_remove_present",
     dict(domain_present=True, domain_zero=True, data_present=False,
          issuance_domain_present=True),
     "tesSUCCESS", ("remove_issuance_domain", "update_issuance") + U),
    ("apply_domain_zero_remove_absent_still_updates_issuance",
     dict(domain_present=True, domain_zero=True, data_present=False,
          issuance_domain_present=False),
     "tesSUCCESS", ("update_issuance",) + U),
    ("apply_all_three_fields_effect_order",
     dict(domain_present=True, assets_max_present=True, assets_max=200),
     "tesSUCCESS",
     ("set_vault_data", "set_vault_assets_maximum",
      "set_issuance_domain", "update_issuance") + U),
    ("negative_space_never_touches_assets_total_or_owner",
     dict(domain_present=True, assets_max_present=True, assets_max=200),
     "tesSUCCESS",
     ("set_vault_data", "set_vault_assets_maximum",
      "set_issuance_domain", "update_issuance") + U),
]


def main():
    results = []
    for name, kwargs, expected, expected_effects in CASES:
        result, effects = flow(**kwargs)
        ok = result == expected
        if expected_effects is not None:
            ok = ok and effects == expected_effects
        # Negative-space guard on every case: these effects never occur.
        ok = ok and not any(
            e in effects for e in
            ("set_assets_total", "set_owner", "set_vault_private",
             "create_vault", "delete_vault", "transfer_assets"))
        results.append({
            "case": name,
            "detail": "result=%s effects=%s" % (result, ",".join(effects)),
            "pass": bool(ok),
        })
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    digest = hashlib.sha256(
        json.dumps(results, sort_keys=True,
                   separators=(",", ":")).encode()).hexdigest()
    out = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    print(json.dumps(out, sort_keys=True, indent=2))
    print("HARNESS PASS: %d/%d cases passed" % (passed, total),
          file=sys.stderr)
    print("digest: %s" % digest, file=sys.stderr)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
