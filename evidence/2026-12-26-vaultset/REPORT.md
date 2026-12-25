# VaultSet transactor rules at the pinned upstream commit

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`.
All line citations below were taken by reading that local checkout.
Labels: [FAKTA] = fact read directly from the cited source;
[ANALISIS] = modelled inference drawn from that source;
[ESTIMASI] = numeric example used only to exercise a boundary.

The accompanying harness (`harness/model.py`) is synthetic. It does not
execute postfiatd, does not open a ledger, and no ledger state was
observed. It mirrors branch order and effect order with plain values so
each rule below has a checkable case.

## A1. Transaction format, feature gates and flags

- [FAKTA] The transaction is registered as `ttVAULT_SET`, numeric type 66, class `VaultSet`,
  delegatable, gated on `featureSingleAssetVault`, with privilege `mustModifyVault`
  (`include/xrpl/protocol/detail/transactions.macro:871-874`).
- [FAKTA] Its fields are `sfVaultID` (required) and three optional update fields: `sfAssetsMaximum`,
  `sfDomainID`, `sfData` (`include/xrpl/protocol/detail/transactions.macro:875-880`).
- [FAKTA] `featureSingleAssetVault` and `featurePermissionedDomains` are both declared supported
  with default-no voting (`include/xrpl/protocol/detail/features.macro:52` and
  `include/xrpl/protocol/detail/features.macro:59`).
- [FAKTA] The class derives from `Transactor`, uses the normal consequences factory, and declares
  `checkExtraFeatures`, `preflight`, `preclaim` and `doApply`
  (`src/xrpld/app/tx/detail/VaultSet.h:27-46`).
- [FAKTA] `checkExtraFeatures` adds a second, field-conditional gate: if `sfDomainID` is present
  while `featurePermissionedDomains` is disabled, it returns false; in every other combination it
  returns true (`src/xrpld/app/tx/detail/VaultSet.cpp:34-42`). So a data-only or assets-maximum-only
  update does not need the domains feature.
- [FAKTA] VaultSet defines no `getFlagsMask` override, so the base implementation returning
  `tfUniversalMask` applies (`src/xrpld/app/tx/detail/Transactor.cpp:302-306`;
  `include/xrpl/protocol/TxFlags.h:62-63`). Generic preflight rejects any masked flag bit with
  `temINVALID_FLAG` (`src/xrpld/app/tx/detail/Transactor.cpp:88-94`).
- [ANALISIS] Consequently the VaultCreate flag `tfVaultPrivate` (`0x00010000`,
  `include/xrpl/protocol/TxFlags.h:270-273`) is not a legal VaultSet flag; setting it is rejected
  before VaultSet's own preflight logic matters. There is no flag by which VaultSet makes a vault
  private or public.
- [FAKTA] The vault ledger entry is `ltVAULT` (`0x0084`) with required `sfOwner`, `sfAccount`,
  `sfAsset`, `sfShareMPTID` and `sfWithdrawalPolicy`, optional `sfData`, and defaulted
  `sfAssetsTotal`, `sfAssetsAvailable`, `sfAssetsMaximum`, `sfLossUnrealized` and `sfScale`
  (`include/xrpl/protocol/detail/ledger_entries.macro:494-512`).
- [FAKTA] The same entry format notes there is never a permissioned-domain field on the vault
  itself; the domain lives on the share issuance object
  (`include/xrpl/protocol/detail/ledger_entries.macro:510-512`).
- [FAKTA] `lsfVaultPrivate` is `0x00010000` on `ltVAULT` and `lsfMPTRequireAuth` is `0x00000004` on
  the issuance entry (`include/xrpl/protocol/LedgerFormats.h:185` and
  `include/xrpl/protocol/LedgerFormats.h:207`).

## A2. Preflight, in source order

[FAKTA] `preflight` returns `NotTEC` and runs four checks in this exact
order (`src/xrpld/app/tx/detail/VaultSet.cpp:44-80`):

1. A zero `sfVaultID` returns `temMALFORMED` (`src/xrpld/app/tx/detail/VaultSet.cpp:47-51`). This
  check is first, so it wins over every other malformed field.
2. If `sfData` is present and either empty or longer than `maxDataPayloadLength`, it returns
  `temMALFORMED` (`src/xrpld/app/tx/detail/VaultSet.cpp:53-60`). [FAKTA] `maxDataPayloadLength` is
  256 (`include/xrpl/protocol/Protocol.h:261`), so lengths 1 and 256 pass and 0 and 257 fail.
3. If `sfAssetsMaximum` is present and negative, it returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/VaultSet.cpp:62-69`). Zero and positive values pass preflight; the
  comparison against assets already in the vault is not done here.
4. If none of `sfDomainID`, `sfAssetsMaximum` and `sfData` is present, it returns `temMALFORMED` for
  updating nothing (`src/xrpld/app/tx/detail/VaultSet.cpp:71-77`). Any single one of the three,
  including a domain-only update, satisfies this check.

- [ANALISIS] Ordering consequence: a transaction with both empty data and a negative assets maximum
  fails on the data check, and one with a negative assets maximum and no other field fails on the
  sign check, not the nothing-updated check, because both run earlier.
- [FAKTA] Preflight performs no ledger reads: it never checks that the vault exists, who owns it, or
  whether a named domain exists. Those are preclaim concerns.
- [FAKTA] Passing all four checks returns `tesSUCCESS` (`src/xrpld/app/tx/detail/VaultSet.cpp:79`).

## A3. Preclaim, in source order

[FAKTA] `preclaim` reads the vault by `keylet::vault(sfVaultID)` and
then runs these checks in order
(`src/xrpld/app/tx/detail/VaultSet.cpp:82-135`):

1. A missing vault returns `tecNO_ENTRY` (`src/xrpld/app/tx/detail/VaultSet.cpp:85-87`), before any
  ownership question can be asked.
2. If `sfAccount` differs from the vault's `sfOwner`, it returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/VaultSet.cpp:89-94`). Only the owner may update the vault; there is no
  other authorised role in this code.
3. The share issuance named by the vault's `sfShareMPTID` is read; if it is missing, the result is
  `tefINTERNAL` (`src/xrpld/app/tx/detail/VaultSet.cpp:96-104`). This read happens even when no
  domain update is requested.
4. Only if `sfDomainID` is present, three further checks run: - a vault without `lsfVaultPrivate`
  returns `tecNO_PERMISSION`, because a domain can only be set on an originally private vault
  (`src/xrpld/app/tx/detail/VaultSet.cpp:106-113`); - a non-zero domain that does not exist returns
  `tecOBJECT_NOT_FOUND` (`src/xrpld/app/tx/detail/VaultSet.cpp:115-121`), while a zero domain skips
  this lookup entirely; - an issuance without `lsfMPTRequireAuth` returns `tefINTERNAL`, described
  in source as a sanity check that VaultCreate should already enforce
  (`src/xrpld/app/tx/detail/VaultSet.cpp:123-131`). This check runs for a zero domain too.
- [ANALISIS] Ordering consequence inside the domain block: the not-private rejection wins over a
  missing domain, and a missing domain wins over the require-auth sanity check.
- [ANALISIS] Without `sfDomainID`, none of the private, domain-exists or require-auth conditions is
  consulted, so a public vault with a non-authorised issuance can still receive data and
  assets-maximum updates from its owner.
- [FAKTA] Passing everything returns `tesSUCCESS` (`src/xrpld/app/tx/detail/VaultSet.cpp:134`).

## A4. Apply: vault fields

[FAKTA] `doApply` re-peeks both objects rather than trusting preclaim
(`src/xrpld/app/tx/detail/VaultSet.cpp:137-161`):

- A vault that cannot be peeked returns `tefINTERNAL`
  (`src/xrpld/app/tx/detail/VaultSet.cpp:147-149`), and likewise a missing share issuance returns
  `tefINTERNAL` (`src/xrpld/app/tx/detail/VaultSet.cpp:153-161`).
- [FAKTA] The vault asset is captured before any mutation
  (`src/xrpld/app/tx/detail/VaultSet.cpp:151`) for later association.
- [FAKTA] If `sfData` is present it is assigned onto the vault first
  (`src/xrpld/app/tx/detail/VaultSet.cpp:163-165`).
- [FAKTA] If `sfAssetsMaximum` is present, a non-zero value strictly below the vault's
  `sfAssetsTotal` returns `tecLIMIT_EXCEEDED`; otherwise the new maximum is assigned
  (`src/xrpld/app/tx/detail/VaultSet.cpp:166-172`).
- [ESTIMASI] With `sfAssetsTotal` modelled as 100: a maximum of 99 fails, 100 passes (equal is
  allowed), 101 passes, and 0 passes because the zero case is explicitly exempted from the
  comparison, which is how the cap is cleared.
- [ANALISIS] Effect ordering on the limit failure matters: data has already been assigned in memory
  when `tecLIMIT_EXCEEDED` is returned, but no `update` call has run yet, so the modelled effect
  list contains the data assignment and no persistence step. The domain block below is also never
  reached on this path.
- [FAKTA] This is the only `tec` result produced inside `doApply` itself; the comment at its head
  states apply results must be `tec`, `ter` or `tes`
  (`src/xrpld/app/tx/detail/VaultSet.cpp:140-142`).

## A5. Apply: domain on the issuance, and finalisation

- [FAKTA] If `sfDomainID` is present and non-zero, it is written onto the share issuance object, not
  the vault (`src/xrpld/app/tx/detail/VaultSet.cpp:174-184`). Source comments state the private flag
  itself cannot be removed this way and the issuance domain can be freely updated
  (`src/xrpld/app/tx/detail/VaultSet.cpp:178-182`).
- [FAKTA] If `sfDomainID` is present and zero and the issuance currently has a domain field, that
  field is made absent (`src/xrpld/app/tx/detail/VaultSet.cpp:185-188`).
- [FAKTA] Whenever `sfDomainID` is present, the issuance is marked updated, including the
  zero-domain case where no domain field existed to remove
  (`src/xrpld/app/tx/detail/VaultSet.cpp:189`).
- [FAKTA] The vault object is then always marked updated, even for a domain-only change, so vault
  invariants can verify the operation (`src/xrpld/app/tx/detail/VaultSet.cpp:192-195`).
- [FAKTA] Finally the captured asset is associated with the vault's asset-bearing fields and
  `tesSUCCESS` is returned (`src/xrpld/app/tx/detail/VaultSet.cpp:197-199`).
- [ANALISIS] Full effect order for an all-fields update is therefore: assign data, assign assets
  maximum, set issuance domain, update issuance, update vault, associate asset. A domain-only update
  still ends with update-vault and associate-asset.

## A6. Result codes and negative cases

- [FAKTA] `temMALFORMED` (`include/xrpl/protocol/TER.h:87`) covers the zero vault id, bad data
  length, negative assets maximum and nothing-updated preflight failures.
- [FAKTA] `temINVALID_FLAG` covers non-universal flag bits via the generic mask check
  (`src/xrpld/app/tx/detail/Transactor.cpp:88-94`).
- [FAKTA] `tecNO_PERMISSION` (139) covers both the non-owner submitter and setting a domain on a
  non-private vault; `tecNO_ENTRY` (140) covers the missing vault; `tecOBJECT_NOT_FOUND` (160)
  covers the missing non-zero domain; `tecLIMIT_EXCEEDED` (195) covers a new maximum below assets
  total (`include/xrpl/protocol/TER.h:305-306`, `include/xrpl/protocol/TER.h:326`,
  `include/xrpl/protocol/TER.h:361`).
- [FAKTA] `tefINTERNAL` covers the three should-not-happen states: missing issuance in preclaim,
  issuance without require-auth during a domain update, and missing vault or issuance at apply time
  (`src/xrpld/app/tx/detail/VaultSet.cpp:98-104`, `src/xrpld/app/tx/detail/VaultSet.cpp:124-131`,
  `src/xrpld/app/tx/detail/VaultSet.cpp:147-161`).
- [FAKTA] `tesSUCCESS` is 0 (`include/xrpl/protocol/TER.h:244`).
- [ANALISIS] Negative space: VaultSet never creates or deletes a vault, never transfers assets,
  never changes `sfOwner`, `sfAssetsTotal`, `sfAsset` or the private flag, and never writes a domain
  field onto the vault entry. Its entire write set is vault `sfData`, vault `sfAssetsMaximum`, and
  issuance `sfDomainID`, followed by the two update marks and asset association.
- [ANALISIS] A subtle asymmetry: clearing the domain (zero `sfDomainID`) still requires a private
  vault and a require-auth issuance in preclaim, even though it removes rather than adds a
  restriction; only the domain-existence lookup is skipped for zero.

## A7. Limitations

- [ANALISIS] The harness is a synthetic branch model. Amounts are plain numbers, not ledger `Number`
  values, so rounding, scale and asset-specific precision of `sfAssetsMaximum` comparisons are out
  of scope.
- [ANALISIS] Generic dispatch around the macro feature gate is modelled abstractly as a gate
  rejection rather than a specific result code; the conditional domains gate and the flag mask are
  modelled from their cited source.
- [ANALISIS] Signature, fee, sequence, delegation-permission and invariant-check behaviour live
  outside VaultSet's own functions and are not modelled, beyond the flag mask noted in A1. The
  `mustModifyVault` privilege is recorded as a format fact only.
- [ANALISIS] No ledger was observed and postfiatd was not executed; every behavioural claim rests on
  the cited pinned source and the synthetic cases that mirror it.
