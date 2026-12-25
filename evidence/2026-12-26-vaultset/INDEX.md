# VaultSet claim index

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths below are relative to the upstream repository root; the transactor
source is `src/xrpld/app/tx/detail/VaultSet.cpp` unless a full path is given.
One row per harness case in `harness/model.py`.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| gate single asset vault off | transactions.macro:871-874; `gate_single_asset_vault_off` | gate_rejected; effects: no effects | verified |
| gate single on data update | transactions.macro:871-874; `gate_single_on_data_update` | tesSUCCESS; effects: set_vault_data,update_vault,associate_asset | verified |
| extra domain present domain feature off | VaultSet.cpp:34-42; `extra_domain_present_domain_feature_off` | extra_feature_rejected; effects: no effects | verified |
| extra domain present domain feature on | VaultSet.cpp:34-42; `extra_domain_present_domain_feature_on` | tesSUCCESS; effects: set_issuance_domain,update_issuance,update_vault,associate_asset | verified |
| extra no domain domain feature off ok | VaultSet.cpp:34-42; `extra_no_domain_domain_feature_off_ok` | tesSUCCESS; effects: set_vault_data,update_vault,associate_asset | verified |
| extra gate order single before domain feature | VaultSet.cpp:34-42; `extra_gate_order_single_before_domain_feature` | gate_rejected; effects: no effects | verified |
| flags universal bits ok | Transactor.cpp:88-94,302-306; TxFlags.h:62-63,270-273; `flags_universal_bits_ok` | tesSUCCESS; effects: set_vault_data,update_vault,associate_asset | verified |
| flags vault private bit rejected | Transactor.cpp:88-94,302-306; TxFlags.h:62-63,270-273; `flags_vault_private_bit_rejected` | temINVALID_FLAG; effects: no effects | verified |
| flags arbitrary bit rejected | Transactor.cpp:88-94,302-306; TxFlags.h:62-63,270-273; `flags_arbitrary_bit_rejected` | temINVALID_FLAG; effects: no effects | verified |
| preflight zero vault id | VaultSet.cpp:47-51; `preflight_zero_vault_id` | temMALFORMED; effects: no effects | verified |
| preflight zero vault id beats bad data | VaultSet.cpp:47-51; `preflight_zero_vault_id_beats_bad_data` | temMALFORMED; effects: no effects | verified |
| preflight data empty | VaultSet.cpp:53-60; Protocol.h:261; `preflight_data_empty` | temMALFORMED; effects: no effects | verified |
| preflight data len 1 ok | VaultSet.cpp:53-60; Protocol.h:261; `preflight_data_len_1_ok` | tesSUCCESS; effects: set_vault_data,update_vault,associate_asset | verified |
| preflight data len 256 ok | VaultSet.cpp:53-60; Protocol.h:261; `preflight_data_len_256_ok` | tesSUCCESS; effects: set_vault_data,update_vault,associate_asset | verified |
| preflight data len 257 rejected | VaultSet.cpp:53-60; Protocol.h:261; `preflight_data_len_257_rejected` | temMALFORMED; effects: no effects | verified |
| preflight data absent assets max only | VaultSet.cpp:53-60; Protocol.h:261; `preflight_data_absent_assets_max_only` | tesSUCCESS; effects: set_vault_assets_maximum,update_vault,associate_asset | verified |
| preflight assets max negative | VaultSet.cpp:62-69; `preflight_assets_max_negative` | temMALFORMED; effects: no effects | verified |
| preflight assets max zero ok | VaultSet.cpp:62-69; `preflight_assets_max_zero_ok` | tesSUCCESS; effects: set_vault_assets_maximum,update_vault,associate_asset | verified |
| preflight assets max positive ok | VaultSet.cpp:62-69; `preflight_assets_max_positive_ok` | tesSUCCESS; effects: set_vault_assets_maximum,update_vault,associate_asset | verified |
| preflight nothing updated | VaultSet.cpp:71-77; `preflight_nothing_updated` | temMALFORMED; effects: no effects | verified |
| preflight domain only counts as update | VaultSet.cpp:71-77; `preflight_domain_only_counts_as_update` | tesSUCCESS; effects: set_issuance_domain,update_issuance,update_vault,associate_asset | verified |
| preflight bad data beats negative assets max | VaultSet.cpp:53-69; `preflight_bad_data_beats_negative_assets_max` | temMALFORMED; effects: no effects | verified |
| preflight negative assets max beats nothing check | VaultSet.cpp:62-77; `preflight_negative_assets_max_beats_nothing_check` | temMALFORMED; effects: no effects | verified |
| preclaim vault missing | VaultSet.cpp:85-87; `preclaim_vault_missing` | tecNO_ENTRY; effects: no effects | verified |
| preclaim vault missing beats non owner | VaultSet.cpp:85-87; `preclaim_vault_missing_beats_non_owner` | tecNO_ENTRY; effects: no effects | verified |
| preclaim non owner | VaultSet.cpp:89-94; `preclaim_non_owner` | tecNO_PERMISSION; effects: no effects | verified |
| preclaim non owner beats missing issuance | VaultSet.cpp:89-94; `preclaim_non_owner_beats_missing_issuance` | tecNO_PERMISSION; effects: no effects | verified |
| preclaim issuance missing | VaultSet.cpp:96-104; `preclaim_issuance_missing` | tefINTERNAL; effects: no effects | verified |
| preclaim issuance missing without domain | VaultSet.cpp:96-104; `preclaim_issuance_missing_without_domain` | tefINTERNAL; effects: no effects | verified |
| preclaim domain vault not private | VaultSet.cpp:106-113; `preclaim_domain_vault_not_private` | tecNO_PERMISSION; effects: no effects | verified |
| preclaim domain zero vault not private | VaultSet.cpp:106-113; `preclaim_domain_zero_vault_not_private` | tecNO_PERMISSION; effects: no effects | verified |
| preclaim domain nonzero missing | VaultSet.cpp:115-121; `preclaim_domain_nonzero_missing` | tecOBJECT_NOT_FOUND; effects: no effects | verified |
| preclaim domain zero skips domain lookup | VaultSet.cpp:115-121,185-189; `preclaim_domain_zero_skips_domain_lookup` | tesSUCCESS; effects: remove_issuance_domain,update_issuance,update_vault,associate_asset | verified |
| preclaim domain issuance not require auth | VaultSet.cpp:123-131; `preclaim_domain_issuance_not_require_auth` | tefINTERNAL; effects: no effects | verified |
| preclaim domain zero still checks require auth | VaultSet.cpp:115-131; `preclaim_domain_zero_still_checks_require_auth` | tefINTERNAL; effects: no effects | verified |
| preclaim no domain skips private and auth checks | VaultSet.cpp:106-132; `preclaim_no_domain_skips_private_and_auth_checks` | tesSUCCESS; effects: set_vault_data,update_vault,associate_asset | verified |
| preclaim not private beats missing domain | VaultSet.cpp:106-121; `preclaim_not_private_beats_missing_domain` | tecNO_PERMISSION; effects: no effects | verified |
| preclaim missing domain beats require auth | VaultSet.cpp:115-131; `preclaim_missing_domain_beats_require_auth` | tecOBJECT_NOT_FOUND; effects: no effects | verified |
| apply vault peek missing | VaultSet.cpp:147-149; `apply_vault_peek_missing` | tefINTERNAL; effects: no effects | verified |
| apply issuance peek missing | VaultSet.cpp:153-161; `apply_issuance_peek_missing` | tefINTERNAL; effects: no effects | verified |
| apply assets max below total | VaultSet.cpp:166-172; `apply_assets_max_below_total` | tecLIMIT_EXCEEDED; effects: no effects | verified |
| apply assets max equal total ok | VaultSet.cpp:166-172; `apply_assets_max_equal_total_ok` | tesSUCCESS; effects: set_vault_assets_maximum,update_vault,associate_asset | verified |
| apply assets max above total ok | VaultSet.cpp:166-172; `apply_assets_max_above_total_ok` | tesSUCCESS; effects: set_vault_assets_maximum,update_vault,associate_asset | verified |
| apply assets max zero bypasses total | VaultSet.cpp:166-172; `apply_assets_max_zero_bypasses_total` | tesSUCCESS; effects: set_vault_assets_maximum,update_vault,associate_asset | verified |
| apply limit failure after data assignment no updates | VaultSet.cpp:163-172; `apply_limit_failure_after_data_assignment_no_updates` | tecLIMIT_EXCEEDED; effects: set_vault_data | verified |
| apply domain set effect order | VaultSet.cpp:174-195; `apply_domain_set_effect_order` | tesSUCCESS; effects: set_vault_data,set_issuance_domain,update_issuance,update_vault,associate_asset | verified |
| apply domain zero remove present | VaultSet.cpp:174-195; `apply_domain_zero_remove_present` | tesSUCCESS; effects: remove_issuance_domain,update_issuance,update_vault,associate_asset | verified |
| apply domain zero remove absent still updates issuance | VaultSet.cpp:174-195; `apply_domain_zero_remove_absent_still_updates_issuance` | tesSUCCESS; effects: update_issuance,update_vault,associate_asset | verified |
| apply all three fields effect order | VaultSet.cpp:163-199; `apply_all_three_fields_effect_order` | tesSUCCESS; effects: set_vault_data,set_vault_assets_maximum,set_issuance_domain,update_issuance,update_vault,associate_asset | verified |
| negative space never touches assets total or owner | VaultSet.cpp:163-199; `negative_space_never_touches_assets_total_or_owner` | tesSUCCESS; effects: set_vault_data,set_vault_assets_maximum,set_issuance_domain,update_issuance,update_vault,associate_asset | verified |
